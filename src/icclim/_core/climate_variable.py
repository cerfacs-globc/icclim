"""
Contain the ClimateVariable class and its related functions.

A climate variable is a structure that contains all the pre-processed input varaible to
compute a climate index.
A climate index may require one or more climate variables to be computed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import numpy as np
import xarray

from icclim._core.constants import REFERENCE_PERIOD_INDEX, UNITS_KEY
from icclim._core.generic.threshold.percentile import PercentileThreshold
from icclim._core.input_parsing import (
    DEFAULT_INPUT_FREQUENCY,
    build_reference_da,
    build_studied_data,
    guess_standard_variable,
    read_dataset,
)
from icclim._core.model.subdaily_guard import is_not_yet_subdaily_capable
from icclim._core.subdaily_aggregation import (
    TIMESTEP,
    AggregationPlan,
    aggregate_with_plan,
    format_step,
    is_daily_target,
    is_subdaily_data,
    source_step,
    validate_aggregation_method,
    validate_min_valid_fraction,
)
from icclim.exception import InvalidIcclimArgumentError
from icclim.frequency import Frequency, FrequencyRegistry
from icclim.threshold.factory import build_threshold

if TYPE_CHECKING:
    from collections.abc import Sequence
    from datetime import datetime

    import jinja2
    from xarray import Dataset
    from xarray.core.dataarray import DataArray

    from icclim._core.model.global_metadata import GlobalMetadata
    from icclim._core.model.icclim_types import InFileBaseType
    from icclim._core.model.in_file_dictionary import InFileDictionary
    from icclim._core.model.standard_index import StandardIndex
    from icclim._core.model.standard_variable import StandardVariable
    from icclim._core.model.threshold import Threshold


@dataclass
class ClimateVariable:
    """
    ClimateVariable is a dataclass that represents a climate variable used to compute a climate index.

    It groups together the input variable (studied_data), its associated metadata
    (standard_var) if any, the threshold it must be compared to.

    Attributes
    ----------
    name: str
        Name of the variable.
    standard_var: StandardVariable
        CF metadata bounded to the standard variable used for this ClimateVariable.
    studied_data: DataArray
        The variable studied.
    threshold: Threshold | None
        thresholds for this variable
    reference_period: Sequence of str | None
        The reference period to consider
    """

    name: str
    standard_var: StandardVariable | None
    studied_data: DataArray
    global_metadata: GlobalMetadata
    source_frequency: Frequency
    threshold: Threshold | None = None
    reference_period: Sequence[datetime | str] | None = None
    is_reference: bool = False
    bootstrap: bool | None = None
    source_frequency_was_inferred: bool = True
    aggregation_plan: AggregationPlan | None = None

    def build_indicator_metadata(
        self,
        src_freq: Frequency,
        must_run_bootstrap: bool,
        jinja_scope: dict[str, Any],
        jinja_env: jinja2.Environment,
    ) -> dict[str, str | dict]:
        """
        Build the metadata for the indicator that will be computed with this variable.

        Parameters
        ----------
        src_freq: Frequency
            The frequency of the source data.
        must_run_bootstrap: bool
            Whether the bootstrap method must be run.
        jinja_scope: dict
            The scope to use for jinja templating.
        jinja_env: jinja2.Environment
            The environment to use for jinja templating.

        Returns
        -------
        dict of str, str | dict
            The metadata for the indicator.
        """
        metadata: dict[str, Any] = {"threshold": {}}
        if self.standard_var is None:
            metadata.update(
                {
                    "standard_name": "unknown_variable",
                    "long_name": "unknown variable",
                    "short_name": "input",
                },
            )
        else:
            metadata.update(self.standard_var.get_metadata())
        if self.threshold is not None:
            metadata.update(
                {
                    "threshold": self.threshold.format_metadata(
                        src_freq=src_freq,
                        must_run_bootstrap=must_run_bootstrap,
                        jinja_scope=jinja_scope,
                        jinja_env=jinja_env,
                    ),
                },
            )
        return metadata


def build_climate_vars(
    climate_vars_dict: dict[str, InFileDictionary],
    ignore_feb29th: bool,
    time_range: Sequence[datetime | str] | None,
    base_period: Sequence[str] | None,
    standard_index: StandardIndex | None,
    is_compared_to_reference: bool,
    bootstrap: bool | None = None,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> list[ClimateVariable]:
    """
    Build a list of ClimateVariable from a dictionary of input files.

    Parameters
    ----------
    climate_vars_dict: dict of str, InFileDictionary
        The dictionary of input files.
    ignore_feb29th: bool
        Whether to ignore February 29th.
    time_range: Sequence of datetime | str | None
        The time range to consider.
    base_period: Sequence of str | None
        The base period to consider, used to build a reference variable for indices such
         as anomaly.
    standard_index: StandardIndex | None
        The standard index to compute.
    daily_aggregation: str | None
        For a generic index only, how sub-daily input is reduced to daily values.
    aggregation_min_valid_fraction: float
        Minimum fraction of valid time steps in a day to give a daily value.

    Returns
    -------
    list of ClimateVariable that will be used to compute the climate index.
    """
    from icclim.ecad.binding import (  # noqa: PLC0415
        StandardizedPrecipitationIndex3,
        StandardizedPrecipitationIndex6,
    )

    if (
        standard_index is not None
        and standard_index.input_variables is not None
        and len(standard_index.input_variables) > len(climate_vars_dict)
    ):
        msg = (
            f"Index {standard_index.short_name} needs"
            f" {len(standard_index.input_variables)} variables."
            f" Please provide them with an xarray.Dataset, netCDF file(s) or a"
            f" zarr store."
        )
        raise InvalidIcclimArgumentError(msg)
    aggregation_method = validate_aggregation_method(aggregation_method)
    aggregation_min_valid_fraction = validate_min_valid_fraction(
        aggregation_min_valid_fraction
    )
    is_standard = standard_index is not None
    if is_not_yet_subdaily_capable(standard_index):
        # The guard raises its own clear error: do not aggregate only some variables.
        aggregation_frequency = TIMESTEP
    acc = []
    for i, raw_climate_var in enumerate(climate_vars_dict.items()):
        if standard_index is not None and standard_index.input_variables is not None:
            standard_var = standard_index.input_variables[i]
        else:
            standard_var = None

        # For SPI, attach reference_period directly to the study variable
        if standard_index is not None and standard_index.short_name.lower() in (
            "spi3",
            "spi6",
        ):
            reference_period = base_period
        else:
            reference_period = None

        cv = build_climate_var(
            raw_climate_var[0],
            raw_climate_var[1],
            ignore_feb29th=ignore_feb29th,
            time_range=time_range,
            standard_var=standard_var,
            reference_period=reference_period,
            bootstrap=bootstrap,
            aggregation_method=aggregation_method,
            aggregation_frequency=aggregation_frequency,
            aggregation_min_valid_fraction=aggregation_min_valid_fraction,
            is_standard_index=is_standard,
        )

        acc.append(cv)

    # Only add a reference variable for non-SPI indices
    if not isinstance(
        standard_index,
        (StandardizedPrecipitationIndex3, StandardizedPrecipitationIndex6),
    ):
        if _standard_index_needs_ref(
            standard_index, is_compared_to_reference
        ) or _generic_index_needs_ref(standard_index, is_compared_to_reference):
            standard_var = (
                standard_index.input_variables[0]
                if standard_index and standard_index.input_variables
                else None
            )
            added_var = _build_reference_variable(
                base_period,
                climate_vars_dict,
                standard_var=standard_var,  # type: ignore[arg-type]
                bootstrap=bootstrap,
                aggregation_method=aggregation_method,
                aggregation_frequency=aggregation_frequency,
                aggregation_min_valid_fraction=aggregation_min_valid_fraction,
                is_standard_index=is_standard,
            )
            acc.append(added_var)

    return acc


def build_climate_var(
    climate_var_name: str,
    climate_var_data: InFileDictionary | InFileBaseType,
    ignore_feb29th: bool,
    time_range: Sequence[datetime | str] | None,
    standard_var: StandardVariable | None,
    reference_period: Sequence[datetime | str] | None = None,
    bootstrap: bool | None = None,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    is_standard_index: bool = False,
) -> ClimateVariable:
    """
    Build a ClimateVariable object.

    Parameters
    ----------
    climate_var_name : str
        The name of the climate variable.
    climate_var_data : InFileDictionary | InFileBaseType
        The input data for the climate variable. It can be either a dictionary
        or a file.
    ignore_feb29th : bool
        Flag indicating whether to ignore February 29th in the time range.
    time_range : Sequence[datetime | str] | None
        The time range to consider for the climate variable. It can be a sequence
        of datetime objects or strings, or None to consider the entire time range.
    standard_var : StandardVariable | None
        The standard variable to use for the climate variable. If None, the input
        data will be used to guess the standard variable.
    aggregation_method : str | None
        ``max``, ``min``, ``mean`` or ``sum``: how sub-daily data are reduced. By
        default the ``daily_aggregation`` of the standard variable.
    aggregation_frequency : str | None
        ``"daily"`` (default), ``"timestep"`` to keep the time step, or a frequency such as
        ``"6h"`` (generic indices only).
    aggregation_min_valid_fraction : float
        Minimum fraction of valid time steps in a day to give a daily value.
    is_standard_index : bool
        Whether the variable is an input of an ECA&D or DCSC index.

    Returns
    -------
    ClimateVariable
        The built ClimateVariable object.

    Notes
    -----
    This function builds a ClimateVariable object based on the provided inputs.
    It reads the input data, determines the standard variable, builds the studied
    data, and sets the threshold and global metadata.

    If the input data is a dictionary, it is assumed to have a 'study' key
    containing the study data and an optional 'thresholds' key containing the
    threshold data.

    If the input data is a file, it is assumed to contain the study data.

    The standard variable is used to determine the conversion unit for the
    threshold data.

    The studied data is built based on the study data, time range, ignore_feb29th
    flag, and standard variable.

    If a threshold is provided in the dictionary, it is added to the ClimateVariable.

    Examples
    --------
    >>> import pandas as pd
    >>> import xarray as xr
    >>> from icclim._core.model.standard_variable import StandardVariableRegistry
    >>> climate_var_name = "tas"
    >>> study = xr.DataArray(
    ...     [300.15, 301.15, 302.15],
    ...     coords={"time": pd.date_range("2000-01-01", periods=3)},
    ...     dims="time",
    ...     name="tas",
    ...     attrs={"units": "K"},
    ... )
    >>> climate_var_data = {"study": study, "thresholds": ">= 27 degC"}
    >>> ignore_feb29th = False
    >>> time_range = ["2000-01-01", "2000-01-03"]
    >>> standard_var = StandardVariableRegistry.TAS
    >>> climate_var = build_climate_var(
    ...     climate_var_name, climate_var_data, ignore_feb29th, time_range, standard_var
    ... )
    >>> climate_var.name
    'tas'
    """
    study_ds, climate_var_thresh = _read_study_dataset_and_threshold(
        climate_var_data,
        standard_var,
        climate_var_name,
    )
    standard_var = standard_var or guess_standard_variable(study_ds[climate_var_name])
    studied_data = build_studied_data(
        study_ds[climate_var_name],
        time_range,
        ignore_feb29th,
        standard_var.default_units if standard_var else None,
        standard_var=standard_var,
    )
    plan = _resolve_aggregation_plan(
        studied_data,
        standard_var,
        climate_var_name,
        aggregation_method,
        aggregation_frequency,
        aggregation_min_valid_fraction,
        is_standard_index=is_standard_index,
    )
    studied_data = aggregate_with_plan(studied_data, plan)
    if climate_var_thresh is not None:
        threshold_prepare_data = _build_threshold_prepare_data(
            original_data=study_ds[climate_var_name],
            studied_data=studied_data,
            ignore_feb29th=ignore_feb29th,
            standard_var=standard_var,
        )
        # the percentile thresholds are computed from the daily values
        threshold_prepare_data = aggregate_with_plan(threshold_prepare_data, plan)
        climate_var_thresh = _prepare_climate_variable_threshold(
            climate_var_thresh=climate_var_thresh,
            original_data=threshold_prepare_data,
            conversion_unit=studied_data.attrs[UNITS_KEY],
        )
    source_frequency_was_inferred = _set_source_frequency_metadata(studied_data)
    return ClimateVariable(
        name=climate_var_name,
        standard_var=standard_var,
        studied_data=studied_data,
        threshold=climate_var_thresh,
        reference_period=reference_period,
        global_metadata={
            "history": study_ds.attrs.get("history", None),
            "source": study_ds.attrs.get("source", None),
            "time_encoding": study_ds.time.encoding,
        },
        source_frequency=FrequencyRegistry.lookup(  # type: ignore[arg-type]
            studied_data.time.attrs.get("freq", DEFAULT_INPUT_FREQUENCY)
        ),
        bootstrap=bootstrap,
        source_frequency_was_inferred=source_frequency_was_inferred,
        aggregation_plan=plan,
    )


def _resolve_aggregation_plan(
    data: DataArray,
    standard_var: StandardVariable | None,
    variable_name: str,
    aggregation_method: str | None,
    aggregation_frequency: str | None,
    min_valid_fraction: float,
    *,
    is_standard_index: bool,
) -> AggregationPlan | None:
    """
    Find how to reduce sub-daily ``data``, None when the data are kept as they are.

    By default sub-daily data are reduced to daily values with the aggregation of the
    standard variable. A standard index is daily by definition, so it only accepts the
    daily target or ``"timestep"`` (the time step, which the guard of the indices that are
    not sub-daily capable may still reject). A generic index also accepts another
    target frequency, and an explicit aggregation function for any variable. A generic
    index on a variable without a standard aggregation is not changed unless the
    function is given.
    """
    if not is_subdaily_data(data):
        return None
    target = (aggregation_frequency or "daily").strip()
    if target.lower() == TIMESTEP:
        return None
    standard = standard_var.daily_aggregation if standard_var is not None else None
    is_daily = is_daily_target(target)
    if is_standard_index:
        if not is_daily:
            msg = (
                "[icclim] A standard index is defined on daily values:"
                f" aggregation_frequency='{target}' is only for generic indices."
                " Accepted values: 'daily' (default) or 'timestep'."
            )
            raise InvalidIcclimArgumentError(msg)
        if aggregation_method is not None and aggregation_method != standard:
            msg = (
                "[icclim] aggregation_method is only for generic indices: the"
                f" standard variable {getattr(standard_var, 'short_name', None)} is"
                f" aggregated with {standard!r} by the standard indices."
            )
            raise InvalidIcclimArgumentError(msg)
        how = standard
    else:
        how = aggregation_method or standard
        if how is None:
            if is_daily:
                return None  # no known aggregation: unchanged until it is defined
            msg = (
                f"[icclim] aggregation_frequency='{target}' needs"
                f" aggregation_method for the variable '{variable_name}'."
            )
            raise InvalidIcclimArgumentError(msg)
    if how is None:
        return None
    step = source_step(data)
    return AggregationPlan(
        how=how,
        target_frequency="daily" if is_daily else target,
        min_valid_fraction=min_valid_fraction,
        source_step=format_step(step),  # type: ignore[arg-type]
        variable=variable_name,
    )


def _read_study_dataset_and_threshold(
    climate_var_data: InFileDictionary | InFileBaseType,
    standard_var: StandardVariable | None,
    climate_var_name: str,
) -> tuple[Dataset, Threshold | str | dict | None]:
    if isinstance(climate_var_data, dict):
        study_ds = read_dataset(
            climate_var_data["study"],
            standard_var,
            climate_var_name,
        )
        return study_ds, climate_var_data.get("thresholds")
    study_ds = read_dataset(climate_var_data, standard_var, climate_var_name)
    return study_ds, None


def _set_source_frequency_metadata(studied_data: DataArray) -> bool:
    if "time" not in studied_data.coords:
        return True
    inferred_freq = xarray.infer_freq(studied_data.time)
    studied_data.time.attrs["freq"] = inferred_freq or DEFAULT_INPUT_FREQUENCY
    return inferred_freq is not None


def must_run_bootstrap(
    da: DataArray, threshold: Threshold | None, bootstrap: bool | None = None
) -> bool:
    """
    Determine whether to run the bootstrap method.

    Parameters
    ----------
    da : DataArray
        The studied data.
    threshold : Threshold | None
        The threshold that contains the reference period.

    Returns
    -------
    bool
        Whether to run the bootstrap method.

    Notes
    -----
    This function is used to avoid bootstrapping if there is one single year
    overlapping or no year overlapping or all year overlapping between the studied
    data `da` and the reference period defined by the threshold.
    """
    # TODO @bzah: Don't run bootstrap when not on extreme percentile
    #       (run only below 20? 10? and above 80? 90?)
    # https://github.com/cerfacs-globc/icclim/issues/289
    if threshold is None:
        return False
    from icclim._core.generic.threshold.bounded import BoundedThreshold  # noqa: PLC0415

    if isinstance(threshold, BoundedThreshold):
        child_thresholds = (
            threshold.left_threshold,
            threshold.right_threshold,
        )
        return any(
            must_run_bootstrap(da, child, bootstrap) for child in child_thresholds
        )
    if not _is_day_of_year_percentile_threshold(threshold):
        return False
    if bootstrap is False or (time_index := da.indexes.get("time")) is None:
        return False
    study_years = np.unique(time_index.year)
    ref_slice = _get_ref_period_slice_from_percentile_threshold(threshold, da)
    ref_idx = da.sel(time=ref_slice).indexes.get("time")
    if ref_idx is None:
        return False
    overlapping_years = np.unique(ref_idx.year)
    sample_years = threshold.bootstrap_sample_years(da)
    if sample_years is not None:
        # only the years of the sample are replaced by the bootstrap (the other
        # years of the base period are treated like the years outside of it)
        overlapping_years = np.intersect1d(overlapping_years, sample_years)
    return 1 < len(overlapping_years) < len(study_years)


def _is_day_of_year_percentile_threshold(
    threshold: Threshold,
) -> bool:
    return isinstance(threshold, PercentileThreshold) and threshold.is_doy_per_threshold


def _standard_index_needs_ref(
    standard_index: StandardIndex | None, is_compared_to_reference: bool
) -> bool:
    return bool(
        standard_index
        and standard_index.qualifiers
        and REFERENCE_PERIOD_INDEX in standard_index.qualifiers
        and is_compared_to_reference
    )


def _generic_index_needs_ref(
    standard_index: StandardIndex | None, is_compared_to_reference: bool
) -> bool:
    return standard_index is None and is_compared_to_reference


def _build_reference_variable(
    reference_period: Sequence[str] | None,
    in_files: dict[str, InFileDictionary],
    standard_var: StandardVariable,
    bootstrap: bool | None = None,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    is_standard_index: bool = False,
) -> ClimateVariable:
    """
    Add a secondary variable for indices such as anomaly.

    This kind of indices require exactly two variables, but the second variable can
    just be a subset of the first one.
    """
    if reference_period is None:
        msg = "Can't build a reference variable without a `base_period_time_range`"
        raise InvalidIcclimArgumentError(msg)
    var_name = next(iter(in_files.keys()))
    if isinstance(in_files, dict):
        study_ds = read_dataset(
            next(iter(in_files.values()))["study"],
            standard_var=standard_var,
            var_name=var_name,
        )
    else:
        study_ds = read_dataset(
            next(iter(in_files.values())),
            standard_var=standard_var,
            var_name=var_name,
        )
    reference_source = study_ds[var_name]
    plan = _resolve_aggregation_plan(
        reference_source,
        standard_var,
        var_name,
        aggregation_method,
        aggregation_frequency,
        aggregation_min_valid_fraction,
        is_standard_index=is_standard_index,
    )
    reference_source = aggregate_with_plan(reference_source, plan)
    studied_data = build_reference_da(
        reference_source,
        reference_period,
        only_leap_years=False,
        percentile_min_value=None,
    )
    return ClimateVariable(
        name=var_name + "_reference",
        standard_var=standard_var,
        studied_data=studied_data,
        threshold=None,
        reference_period=reference_period,
        global_metadata={
            "history": study_ds.attrs.get("history", None),
            "source": study_ds.attrs.get("source", None),
            "time_encoding": study_ds.time.encoding,
        },
        source_frequency=FrequencyRegistry.lookup(  # type: ignore[arg-type]
            xarray.infer_freq(studied_data.time) or DEFAULT_INPUT_FREQUENCY,
        ),
        is_reference=True,
        bootstrap=bootstrap,
    )


def _prepare_climate_variable_threshold(
    climate_var_thresh: str | Threshold | dict,
    original_data: DataArray,
    conversion_unit: str,
) -> Threshold:
    from icclim._core.generic.threshold.bounded import BoundedThreshold  # noqa: PLC0415

    res: Threshold
    if isinstance(climate_var_thresh, str):
        res = build_threshold(climate_var_thresh)
    elif isinstance(climate_var_thresh, dict):
        res = build_threshold(**climate_var_thresh)
    else:
        res = climate_var_thresh

    if isinstance(res, BoundedThreshold):
        res.left_threshold = _prepare_climate_variable_threshold(
            res.left_threshold,
            original_data,
            conversion_unit,
        )
        res.right_threshold = _prepare_climate_variable_threshold(
            res.right_threshold,
            original_data,
            conversion_unit,
        )
        return res
    if isinstance(res, PercentileThreshold) and not res.is_ready:
        res.set_prepare_context(original_data, conversion_unit)
        return res
    if res.prepare is not None and not res.is_ready:
        res.prepare(original_data)
    res.unit = conversion_unit
    return res


def _build_threshold_prepare_data(
    original_data: DataArray,
    studied_data: DataArray,
    ignore_feb29th: bool,
    standard_var: StandardVariable | None,
) -> DataArray:
    if standard_var is None or standard_var.default_units != "degree_Celsius":
        return original_data
    return build_studied_data(
        original_data,
        time_range=None,
        ignore_feb29th=ignore_feb29th,
        default_units=studied_data.attrs.get(UNITS_KEY, None),
        standard_var=standard_var,
    )


def _get_ref_period_slice(da: DataArray) -> slice:
    if (bds := da.attrs.get("climatology_bounds", None)) is not None:
        return slice(*bds)
    time_length = len(da.time)
    return slice(*da.time[0 :: time_length - 1].dt.strftime("%Y-%m-%d").to_numpy())


def _get_ref_period_slice_from_percentile_threshold(
    threshold: PercentileThreshold,
    study_data: DataArray,
) -> slice:
    return slice(*threshold.climatology_bounds(study_data))
