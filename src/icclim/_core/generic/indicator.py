"""Contain the GenericIndicator class."""

from __future__ import annotations

import contextlib
import logging
from collections.abc import Sequence
from copy import deepcopy
from functools import reduce
from typing import TYPE_CHECKING, Any, Literal
from warnings import warn

import numpy as np
import xarray as xr
from jinja2 import Environment
from pint.errors import DimensionalityError, UndefinedUnitError
from xarray import DataArray

# xclim imports are deferred to avoid triggering fire module load (and numba cache errors) on import.
from icclim._core.climate_variable import must_run_bootstrap
from icclim._core.constants import (
    GROUP_BY_REF_AND_RESAMPLE_STUDY_METHOD,
    MIN_LEN_FOR_FREQ_INFERENCE,
    RESAMPLE_METHOD,
)
from icclim._core.generic.functions import check_freq
from icclim._core.generic.generic_templates import INDICATORS_TEMPLATES_EN
from icclim._core.model.indicator import Indicator
from icclim._core.model.subdaily_guard import check_subdaily_input_supported
from icclim.exception import InvalidIcclimArgumentError
from icclim.frequency import canonicalize_frequency

logger = logging.getLogger(__name__)

if TYPE_CHECKING:
    from collections.abc import Callable

    import jinja2

    from icclim._core.climate_variable import ClimateVariable
    from icclim._core.model.index_config import (
        CompletenessPolicy,
        IndexConfig,
        WmoAggregationKind,
    )
    from icclim._core.model.standard_index import StandardIndex
    from icclim._core.model.threshold import Threshold
    from icclim.frequency import Frequency


def _get_ureg() -> Any:  # noqa: ANN401
    """Lazily initialize the unit registry and its hydro context."""
    from xclim.core.units import units as ureg  # noqa: PLC0415

    if "hydro" not in ureg._contexts:  # noqa: SLF001
        context_hydro = ureg.Context("hydro")
        context_hydro.add_transformation(
            "[mass] / [length] ** 2",
            "[length]",
            lambda ureg, x: x * ureg("1 mm") / ureg("1 kg / m^2"),
        )
        context_hydro.add_transformation(
            "[length]",
            "[mass] / [length] ** 2",
            lambda ureg, x: x * ureg("1 kg / m^2") / ureg("1 mm"),
        )
        context_hydro.add_transformation(
            "[mass] / [length] ** 2 / [time]",
            "[length] / [time]",
            lambda ureg, x: x * ureg("1 mm / s") / ureg("1 kg / m^2 / s"),
        )
        context_hydro.add_transformation(
            "[length] / [time]",
            "[mass] / [length] ** 2 / [time]",
            lambda ureg, x: x * ureg("1 kg / m^2 / s") / ureg("1 mm / s"),
        )
        ureg.add_context(context_hydro)
    return ureg


jinja_env = Environment(autoescape=True)


class GenericIndicator(Indicator):
    """
    GenericIndicator are climate indicators wich are not specific to a particular domain.

    They can be computed from any climate variable and are combined with `Threshold` objects
    to create personalized indicators.

    Parameters
    ----------
    name: str
        The name of the indicator.
    process: Callable[..., DataArray]
        The function that processes the indicator.
    definition: str
        The definition of the indicator.
    check_vars: Callable[[list[ClimateVariable], GenericIndicator], None], optional
        A function that checks if the variables meet the indicator requirements.
        Defaults to None.
    sampling_methods: list[str], optional
        A list of sampling methods that can be used with the indicator.
        Defaults to None.
    missing: str, optional
        The method for handling missing values. Defaults to "any".
    missing_options: dict, optional
        Additional options for handling missing values. Defaults to None.
    qualifiers: tuple, optional
        Additional qualifiers for the indicator. Defaults to ().


    Attributes
    ----------
    missing: str
        The method for handling missing values.
    missing_options: dict | None
        Additional options for handling missing values.
    wmo_aggregation: WmoAggregationKind
        Aggregation class used by the WMO completeness profile.
    """

    missing: str
    missing_options: dict | None

    def __init__(
        self,
        name: str,
        process: Callable[..., DataArray],
        definition: str,
        check_vars: (
            Callable[[list[ClimateVariable], GenericIndicator], None] | None
        ) = None,
        sampling_methods: list[str] | None = None,
        missing: str = "any",
        missing_options: dict | None = None,
        qualifiers: tuple = (),
        wmo_aggregation: WmoAggregationKind = "other",
    ) -> None:
        """
        Initialize a GenericIndicator object.

        Parameters
        ----------
        name : str
            The name of the indicator.
        process : Callable[..., DataArray]
            The processing function of the indicator.
        definition : str
            A definition for the indicator.
        check_vars : Callable[[list[ClimateVariable], GenericIndicator], None] | None, optional
            A function that checks the variables used by the indicator, by default None.
        sampling_methods : list[str] | None, optional
            The sampling methods used by the indicator, by default None.
        missing : str, optional
            The method for handling missing values, by default "any".
        missing_options : Any, optional
            The options for handling missing values, by default None.
        qualifiers : tuple, optional
            The qualifiers for the indicator, by default ().
        wmo_aggregation : {"mean", "count", "sum", "extreme", "other"}, optional
            Aggregation class used by the WMO completeness profile. Custom
            indicators default to the conservative ``"other"`` class.

        Raises
        ------
        ValueError
            If `missing_options` is set with `missing` method being from context.

        Notes
        -----
        See the `GenericIndicatorRegistry` class for a list of available indicators.

        Examples
        --------
        >>> from icclim._core.generic.indicator import GenericIndicator
        >>> def process(climate_vars, resample_freq):
        ...     out = climate_vars[0].studied_data + climate_vars[1].studied_data
        ...     out.resample(time=resample_freq).mean()
        ...     return out
        >>> def check_vars(climate_vars, indicator):
        ...     if len(climate_vars) != 2:
        ...         raise ValueError(
        ...             "This indicator requires exactly 2 climate variables."
        ...         )
        >>> indicator = GenericIndicator(
        ...     name="count_occurrences",
        ...     process=process,
        ...     definition="This is a test indicator",
        ...     check_vars=check_vars,
        ...     sampling_methods=["daily"],
        ...     missing="skip",
        ...     missing_options=None,
        ...     qualifiers=(),
        ... )

        """
        super().__init__()
        self.missing_options = missing_options

        self.missing = missing or "any"
        if wmo_aggregation not in {"mean", "count", "sum", "extreme", "other"}:
            msg = f"Unknown WMO aggregation class: {wmo_aggregation!r}."
            raise ValueError(msg)
        self.wmo_aggregation = wmo_aggregation
        en_indicator_templates = deepcopy(INDICATORS_TEMPLATES_EN[name])
        self.name = name
        self.process = process
        self.standard_name = en_indicator_templates.get("standard_name", "")
        self.cell_methods = en_indicator_templates["cell_methods"]
        self.long_name = en_indicator_templates["long_name"]
        self.check_vars = check_vars
        self.definition = definition
        self.qualifiers = qualifiers
        self.sampling_methods = (
            sampling_methods if sampling_methods is not None else [RESAMPLE_METHOD]
        )

    def __hash__(self) -> int:
        """Return the hash of the indicator."""
        return hash(self.name)

    def preprocess(
        self,
        climate_vars: list[ClimateVariable],
        jinja_scope: dict[str, Any],
        output_frequency: Frequency,
        src_freq: Frequency,
        output_unit: str | None,
        coef: float | None,
        sampling_method: str,
        standard_index: StandardIndex | None = None,
    ) -> list[ClimateVariable]:
        """
        Preprocesses the climate variables before computing the indicator.

        Parameters
        ----------
        climate_vars : list[ClimateVariable]
            The list of climate variables to be preprocessed.
        jinja_scope : dict[str, Any]
            The Jinja scope used for formatting the template.
        output_frequency : Frequency
            The desired frequency of the output.
        src_freq : Frequency
            The source frequency of the climate variables.
        output_unit : str | None
            The desired output unit of the indicator. If None, no unit conversion is
            performed.
        coef : float | None
            The coefficient to multiply the climate variable data with. If None,
            no multiplication is performed.
        sampling_method : str
            The sampling method used for some specific indicators.
            See `difference_of_means` for example.
        standard_index : StandardIndex | None
            The standard index being computed, used to reject sub-daily input for
            the indices that do not support it yet.

        Returns
        -------
        list[ClimateVariable]
            The preprocessed climate variables.

        """
        self._check_for_invalid_setup(climate_vars, sampling_method)
        climate_vars = self._apply_transforms(climate_vars, output_unit, coef)
        if output_frequency.indexer:
            from xclim.core.calendar import select_time  # noqa: PLC0415

            for climate_var in climate_vars:
                climate_var.studied_data = select_time(
                    climate_var.studied_data,
                    **output_frequency.indexer,
                    drop=True,
                )
        if output_frequency.seasonal_bounds:
            _apply_seasonal_mask(climate_vars, output_frequency.seasonal_bounds)
        _check_data(climate_vars, src_freq.pandas_freq, standard_index)
        _check_cf(climate_vars)
        self._format_template(jinja_scope=jinja_scope)
        return climate_vars

    def _apply_transforms(
        self,
        climate_vars: list[ClimateVariable],
        output_unit: str | None,
        coef: float | None,
    ) -> list[ClimateVariable]:
        if output_unit is not None:
            if _is_amount_unit(output_unit):
                climate_vars = _convert_rates_to_amounts(
                    climate_vars=climate_vars,
                    output_unit=output_unit,
                )
            elif _is_a_diff_indicator(self) and output_unit != "%":
                from xclim.core.units import convert_units_to  # noqa: PLC0415

                # [gh:255] Indicators computing the difference between two
                # variables must first convert the units of input variables
                # to the expected output unit in order to avoid converting
                # the output of the difference.
                # In other words: a 15 Kelvin difference *is* equivalent
                # to a 15 degC difference, but if we would convert the unit after
                # computing the difference, we could get -258.15 degC from the
                # 15 Kelvin.
                for climate_var in climate_vars:
                    climate_var.studied_data = convert_units_to(
                        climate_var.studied_data,
                        target=output_unit,
                        context="hydro",
                    )
                    if climate_var.threshold is not None:
                        climate_var.threshold.unit = output_unit
        if coef is not None:
            for climate_var in climate_vars:
                climate_var.studied_data = coef * climate_var.studied_data
        return climate_vars

    def postprocess(
        self,
        result: DataArray,
        climate_vars: list[ClimateVariable],
        output_freq: str,
        src_freq: str,
        indexer: dict[Any, Any] | None,
        out_unit: str | None,
        allow_partial_seasons: bool | Literal["start", "end"],
        completeness_policy: CompletenessPolicy,
        allow_partial_final_period: bool,
        warn_on_missing_periods: bool,
        seasonal_bounds: tuple[DataArray, DataArray] | None,
        sampling_method: str = RESAMPLE_METHOD,
    ) -> DataArray:
        """
        Postprocesses the result of the indicator computation.

        Parameters
        ----------
        result : DataArray
            The result of the indicator computation.
        climate_vars : list[ClimateVariable]
            The list of climate variables used for the computation.
        output_freq : str
            The desired output frequency of the postprocessed result.
        src_freq : str
            The source frequency of the input data.
        indexer : dict
            The indexer used to subset the input data.
        out_unit : str | None
            The desired output unit of the postprocessed result.
            If None, no unit conversion is performed.

        Returns
        -------
        DataArray
            The postprocessed result.
        """
        """
        >>> PATCHED: Difference-aware postprocess
        Convert absolute temperatures to degC at the very end.
        Temperature differences (deltaT) remain in K (numerically identical to degC differences).
        Precipitation / amounts handled normally using hydro context.
        """
        from xclim.core.units import convert_units_to  # noqa: PLC0415

        ureg = _get_ureg()

        if out_unit is not None and _is_amount_unit(out_unit):
            # Use Pint dimensionality + hydro context for precipitation-like units
            current_unit = result.attrs.get("units", None)
            if current_unit is not None:
                try:
                    q = 1 * ureg(current_unit)
                    if q.check("[mass] / [length] ** 2 / [time]") or q.check(
                        "[mass] / [length] ** 2"
                    ):
                        # Always use hydro context for rates and amounts
                        with ureg.context("hydro"):
                            result = convert_units_to(result, out_unit, context="hydro")
                    else:
                        result = convert_units_to(result, out_unit, context="hydro")
                except (
                    DimensionalityError,
                    UndefinedUnitError,
                    ValueError,
                    AttributeError,
                    KeyError,
                ) as e:
                    logger.warning(
                        "Unit conversion failed for unit '%s': %s",
                        current_unit,
                        e,
                        exc_info=True,
                    )
            else:
                result = convert_units_to(result, out_unit, context="hydro")
        elif out_unit is not None:
            result = convert_units_to(result, out_unit, context="hydro")

        result = self._annotate_temperature_semantics(result)

        if completeness_policy.is_applied:
            # reference variable is a subset of the studied variable,
            # so no need to check it.
            study_variables = _variables_checked_for_completeness(
                climate_vars, sampling_method
            )
            das = [
                _prepare_data_for_completeness(
                    cv.studied_data,
                    seasonal_bounds=seasonal_bounds,
                    missing_method=completeness_policy.method,
                )
                for cv in study_variables
            ]
            if "time" in result.dims:
                # If src_freq cannot be inferred by xclim, fall back to universal check_freq
                if src_freq is None:
                    try:
                        src_freq = check_freq(result, dim="time")
                    except (ValueError, TypeError, AttributeError, KeyError):
                        src_freq = "D"  # safe fallback: daily

                result = self._handle_missing_values(
                    in_data=das,
                    out_data=result,
                    resample_freq=output_freq,
                    src_freq=src_freq,
                    indexer=indexer or {},
                    allow_partial_seasons=allow_partial_seasons,
                    allow_partial_final_period=allow_partial_final_period,
                    warn_on_missing_periods=warn_on_missing_periods,
                    missing_method=completeness_policy.method,
                    missing_options=completeness_policy.options,
                    completeness_policy_name=completeness_policy.name,
                    source_frequency_was_inferred=all(
                        cv.source_frequency_was_inferred for cv in study_variables
                    ),
                )

        self._set_templated_attributes(result)
        result.attrs.update(completeness_policy.metadata())
        result.attrs["history"] = ""
        return result

    def _set_templated_attributes(self, result: DataArray) -> None:
        for prop in self.templated_properties:
            value = getattr(self, prop)
            if prop == "standard_name" and not value:
                continue  # no CF standard name for this indicator
            result.attrs[prop] = value

    def _annotate_temperature_semantics(self, result: DataArray) -> DataArray:
        """Record whether a temperature result is on-scale or a difference."""
        if self._is_a_diff_indicator() or self.name == "standard_deviation":
            semantics = "temperature: difference"
        elif self.name in {
            "average",
            "maximum",
            "minimum",
            "percentile",
            "max_of_rolling_average",
            "min_of_rolling_average",
        }:
            semantics = "temperature: on_scale"
        else:
            return result
        unit = result.attrs.get("units")
        if unit is None:
            return result
        from xclim.core.units import units2pint  # noqa: PLC0415

        try:
            is_temperature = "[temperature]" in units2pint(unit).dimensionality
        except (KeyError, TypeError, UndefinedUnitError, ValueError):
            return result
        if is_temperature:
            result.attrs["units_metadata"] = semantics
        return result

    # >>> PATCHED helper: difference-aware flag
    def _is_a_diff_indicator(self: Indicator) -> bool:
        return "compute_diff" in self.qualifiers

    def __call__(self, config: IndexConfig) -> DataArray:
        """
        Compute the indicator based on the given configuration.

        Parameters
        ----------
        config : IndexConfig
            The configuration object containing the settings for computing the
            indicator.

        Returns
        -------
        DataArray
            The computed indicator as a DataArray.
        """
        src_freq = config.climate_variables[0].source_frequency
        base_jinja_scope = {
            "np": np,
            "enumerate": enumerate,
            "len": len,
            "output_freq": config.frequency,
            "source_freq": src_freq,
        }
        _warn_combined_percentile_bootstrap(config.climate_variables)
        climate_vars_meta = _get_climate_vars_metadata(
            config.climate_variables,
            src_freq,
            base_jinja_scope,
            jinja_env,
        )
        jinja_scope: dict[str, Any] = {
            "min_spell_length": config.min_spell_length,
            "rolling_window_width": config.rolling_window_width,
            "climate_vars": climate_vars_meta,
            "is_compared_to_reference": config.is_compared_to_reference,
            "reference_period": config.reference_period,
        }
        jinja_scope.update(base_jinja_scope)
        climate_vars = self.preprocess(
            climate_vars=config.climate_variables,
            jinja_scope=jinja_scope,
            output_frequency=config.frequency,
            src_freq=src_freq,
            output_unit=config.out_unit,
            coef=config.coef,
            sampling_method=config.sampling_method,
            standard_index=config.standard_index,
        )
        result = self.process(
            climate_vars=climate_vars,
            resample_freq=config.frequency,
            min_spell_length=config.min_spell_length,
            rolling_window_width=config.rolling_window_width,
            group_by_freq=config.frequency.group_by_key,
            is_compared_to_reference=config.is_compared_to_reference,
            logical_link=config.logical_link,
            date_event=config.date_event,
            source_freq_delta=src_freq.delta,
            to_percent=config.out_unit == "%",
            sampling_method=config.sampling_method,
            run_index=config.run_index,
            split_runs_at_period_boundary=config.split_runs_at_period_boundary,
        )
        return self.postprocess(
            result,
            climate_vars=climate_vars,
            output_freq=config.frequency.pandas_freq,
            src_freq=src_freq.pandas_freq,
            indexer=config.frequency.indexer,
            out_unit=config.out_unit,
            allow_partial_seasons=config.allow_partial_seasons,
            completeness_policy=config.completeness_policy,
            allow_partial_final_period=config.allow_partial_final_period,
            warn_on_missing_periods=config.warn_on_missing_periods,
            seasonal_bounds=config.frequency.seasonal_bounds,
            sampling_method=config.sampling_method,
        )

    def __eq__(self, other: object) -> bool:
        """
        Check if two GenericIndicator objects are equal.

        Parameters
        ----------
        other : Any
            The object to compare with.

        Returns
        -------
        bool
            True if the two objects are equal, False otherwise.
        """
        return (
            isinstance(other, GenericIndicator)
            and self.long_name == other.long_name
            and self.standard_name == other.standard_name
            and self.process == other.process
        )

    def __str__(self) -> str:
        """
        Return the name of the indicator.

        Returns
        -------
        str
            The name of the indicator.
        """
        return self.name

    def _check_for_invalid_setup(
        self,
        climate_vars: list[ClimateVariable],
        sampling_method: str,
    ) -> None:
        if not _same_freq_for_all(climate_vars):
            msg = (
                "All variables must have the same time frequency (for example daily) to"
                " be compared with each others, but this was not the case."
            )
            raise InvalidIcclimArgumentError(msg)
        if sampling_method not in self.sampling_methods:
            msg = (
                f"{self.name} can only be computed with the following"
                f" sampling_method(s): {self.sampling_methods}"
            )
            raise InvalidIcclimArgumentError(msg)
        if self.check_vars is not None:
            # Run indicator specific check method
            self.check_vars(climate_vars, self)

    def _format_template(self, jinja_scope: dict) -> None:
        for templated_property in self.templated_properties:
            template = jinja_env.from_string(
                getattr(self, templated_property),
                globals=jinja_scope,
            )
            setattr(self, templated_property, template.render())

    def _handle_missing_values(
        self,
        in_data: Sequence[DataArray] | DataArray,
        out_data: DataArray,
        resample_freq: str | None = None,
        src_freq: str | None = None,
        indexer: dict[Any, Any] | None = None,
        allow_partial_seasons: bool | Literal["start", "end"] = False,
        allow_partial_final_period: bool = False,
        warn_on_missing_periods: bool = False,
        missing_method: str | None = None,
        missing_options: dict | None = None,
        completeness_policy_name: str = "strict",
        source_frequency_was_inferred: bool = True,
    ) -> DataArray:
        """
        Handle missing values in climate index computations.

        Parameters
        ----------
        in_data : list[xr.DataArray]
            Input DataArrays with time coordinates.
        out_data : xr.DataArray
            Output DataArray from the index computation.
        resample_freq : str, optional
            Target resampling frequency (e.g. "M", "Y").
        src_freq : str, optional
            Source timestep frequency (e.g. "D").
        indexer : dict, optional
            Extra arguments used by some missing value methods.
        """
        from xclim.core.missing import MISSING_METHODS  # noqa: PLC0415

        if missing_method is None:
            msg = "An applied completeness policy must define a missing-data method."
            raise ValueError(msg)
        missing_class = MISSING_METHODS[missing_method]

        # We flag periods according to the missing method. Skip variables without a time coordinate.
        miss = (
            self._compute_missing_mask(
                missing_class,
                da,
                resample_freq,
                src_freq,
                indexer or {},
                missing_options or {},
            )
            for da in (in_data if isinstance(in_data, Sequence) else [in_data])
            if "time" in da.coords
        )

        # Reduce by logical OR across all input masks
        mask = reduce(np.logical_or, miss)

        # Reindex mask to match output if needed
        if isinstance(mask, DataArray) and mask.time.size < out_data.time.size:
            mask = mask.reindex(time=out_data.time, fill_value=True)

        mask = _allow_requested_partial_periods(
            mask,
            allow_partial_seasons=allow_partial_seasons,
            allow_partial_final_period=allow_partial_final_period,
        )

        if warn_on_missing_periods:
            _warn_if_incomplete_without_computing(
                mask,
                completeness_policy_name=completeness_policy_name,
                source_frequency_was_inferred=source_frequency_was_inferred,
            )

        return out_data.where(~mask)

    def _compute_missing_mask(
        self,
        missing_class: type,
        da: DataArray,
        resample_freq: str | None,
        src_freq: str | None,
        indexer: dict[Any, Any],
        missing_options: dict | None = None,
    ) -> DataArray:
        missing_options = missing_options or {}
        if missing_class.__name__ == "MissingWMO":
            return self._compute_wmo_missing_mask(
                da,
                resample_freq=resample_freq,
                indexer=indexer,
                missing_options=missing_options,
            )
        try:
            missing_obj = missing_class(**missing_options)
        except TypeError:
            missing_obj = missing_class(
                da,
                freq=resample_freq,
                src_timestep=src_freq,
                **indexer,
            )
            # xclim < 0.59 configures missing-method options at call time.
            return missing_obj(**missing_options)
        return missing_obj(
            da,
            freq=resample_freq,
            src_timestep=src_freq,
            **indexer,
        )

    def _compute_wmo_missing_mask(
        self,
        da: DataArray,
        *,
        resample_freq: str | None,
        indexer: dict[Any, Any],
        missing_options: dict[str, Any],
    ) -> DataArray:
        """Apply WMO's monthly 11/5 rule lazily without optional flox."""
        from xclim.core.calendar import select_time  # noqa: PLC0415

        nm = missing_options.get("nm", 11)
        nc = missing_options.get("nc", 5)
        # Materialize only the coordinate, never data. Cover the complete first
        # and last output periods so partial boundary periods and omitted dates
        # become explicit missing days before applying an optional season.
        period_freq = resample_freq or "MS"
        period_labels = da.time.resample(time=period_freq).count().time
        first_period = period_labels.values[0]
        last_period = period_labels.values[-1]
        first_source_time = da.time.values[0]
        if isinstance(first_source_time, np.datetime64):
            time_of_day = first_source_time - first_source_time.astype("datetime64[D]")
        else:
            midnight = first_source_time.replace(
                hour=0,
                minute=0,
                second=0,
                microsecond=0,
            )
            time_of_day = first_source_time - midnight
        first_period += time_of_day
        next_period = xr.date_range(
            start=last_period,
            periods=2,
            freq=period_freq,
            calendar=da.time.dt.calendar,
            use_cftime=da.time.dtype == object,
        ).values[-1]
        next_period += time_of_day
        period_delta = next_period - first_period
        if isinstance(period_delta, np.timedelta64):
            periods = int(period_delta / np.timedelta64(1, "D"))
        else:
            periods = period_delta.days
        complete_time = xr.date_range(
            start=first_period,
            periods=periods,
            freq="D",
            calendar=da.time.dt.calendar,
            use_cftime=da.time.dtype == object,
        )
        if not da.indexes["time"].equals(complete_time):
            da = da.reindex(time=complete_time)
        # Drop dates outside a requested season. Keeping them as NaN would make
        # complete seasons fail WMO checks because non-season months appeared
        # to be missing observations.
        selected = select_time(da, drop=True, **indexer) if indexer else da
        valid = selected.notnull()
        # Expected observations depend only on the selected calendar axis. Keep
        # this one-dimensional so Dask does not repeat the same count in every
        # spatial cell.
        expected = valid.time.resample(time="MS").count(dim="time")
        valid_count = valid.resample(time="MS").sum(dim="time")
        too_many_missing = (expected - valid_count) >= nm
        missing = ~valid
        missing_run_end = missing
        for offset in range(1, nc):
            missing_run_end = missing_run_end & missing.shift(
                time=offset,
                fill_value=False,
            )
        year = valid.time.dt.year
        month = valid.time.dt.month
        run_stays_in_month = (year == year.shift(time=nc - 1)) & (
            month == month.shift(time=nc - 1)
        )
        has_consecutive_missing = (
            (missing_run_end & run_stays_in_month)
            .astype("int8")
            .resample(time="MS")
            .max(dim="time")
            # Resampling a selected season creates empty bins between seasons.
            # An empty, out-of-season month is not a failed WMO month.
            .fillna(0)
            .astype(bool)
        )
        monthly_mask = too_many_missing | has_consecutive_missing

        # A coarser period is invalid when any constituent month is invalid.
        # The complete daily axis above ensures that absent whole months exist
        # in this monthly mask, without relying on version-specific xclim aliases.
        if resample_freq is None:
            return monthly_mask.any(dim="time")
        # Integer max avoids an incorrect all-True boolean ``Resample.any``
        # result in the xarray version paired with xclim 0.53.
        return (
            monthly_mask.astype("int8")
            .resample(time=resample_freq)
            .max(dim="time")
            .astype(bool)
        )


def _allow_requested_partial_periods(
    mask: DataArray,
    *,
    allow_partial_seasons: bool | Literal["start", "end"],
    allow_partial_final_period: bool,
) -> DataArray:
    if allow_partial_seasons is True:
        mask = xr.where(
            (mask.time == mask.time[0]) | (mask.time == mask.time[-1]),
            False,
            mask,
        )
    elif allow_partial_seasons == "start":
        mask = xr.where(mask.time == mask.time[0], False, mask)
    elif allow_partial_seasons == "end":
        mask = xr.where(mask.time == mask.time[-1], False, mask)
    if allow_partial_final_period:
        mask = xr.where(mask.time == mask.time[-1], False, mask)
    return mask


def _variables_checked_for_completeness(
    climate_vars: list[ClimateVariable],
    sampling_method: str,
) -> list[ClimateVariable]:
    """Select the variables whose missing values mask the output periods."""
    study_variables = [cv for cv in climate_vars if not cv.is_reference]
    if sampling_method == GROUP_BY_REF_AND_RESAMPLE_STUDY_METHOD:
        # The second variable is a reference (a "normal") that may cover a
        # different period than the study. Output periods are the study ones,
        # so only the study variable decides which are complete.
        return study_variables[:1]
    return study_variables


def _warn_if_incomplete_without_computing(
    mask: DataArray,
    *,
    completeness_policy_name: str,
    source_frequency_was_inferred: bool,
) -> None:
    """Emit available completeness diagnostics without evaluating lazy data."""
    if not source_frequency_was_inferred:
        message = (
            "icclim could not infer a regular source time frequency. The "
            f"'{completeness_policy_name}' completeness policy will mask "
            "incomplete output periods. Pass completeness='none' to compute "
            "from available timesteps."
        )
    elif mask.chunks is None and bool(mask.any().item()):
        message = (
            "icclim masked one or more output periods because the source time "
            "series is incomplete. Pass completeness='none' to compute "
            "those periods from the available timesteps."
        )
    else:
        return
    warn(message, UserWarning, stacklevel=4)


def _same_freq_for_all(climate_vars: list[ClimateVariable]) -> bool:
    if len(climate_vars) == 1:
        return True
    freqs = [xr.infer_freq(a.studied_data.time) for a in climate_vars]
    return all(x == freqs[0] for x in freqs[1:])


COMBINED_PERCENTILE_BOOTSTRAP_WARNING = (
    "The percentile bootstrap is applied to a combination of thresholds (a bounded "
    "threshold, thresholds on several variables, or CD, CW, WD, WW). For the years "
    "inside the base period, each threshold is averaged over the bootstrap replicates "
    "and the resulting masks are then combined, instead of combining the masks of "
    "each replicate and averaging afterwards. The counts of these years are therefore "
    "not paired per replicate and can differ from combining the thresholds per "
    "bootstrap replicate. The years outside the base period are not affected. See "
    "https://github.com/cerfacs-globc/icclim/issues/724."
)


def _threshold_leaves(threshold: Threshold | None) -> list[Threshold]:
    """Thresholds that are combined together, a bounded one gives its two parts."""
    from icclim._core.generic.threshold.bounded import (  # noqa: PLC0415
        BoundedThreshold,
    )

    if threshold is None:
        return []
    if isinstance(threshold, BoundedThreshold):
        return _threshold_leaves(threshold.left_threshold) + _threshold_leaves(
            threshold.right_threshold
        )
    return [threshold]


def _warn_combined_percentile_bootstrap(climate_vars: list[ClimateVariable]) -> None:
    """
    Warn once when the bootstrap runs on thresholds that are combined (issue #724).

    No numerical change: the warning only tells that the in-base counts of combined
    thresholds are not paired per bootstrap replicate.
    """
    leaves = [
        (c_var, leaf)
        for c_var in climate_vars
        for leaf in _threshold_leaves(c_var.threshold)
    ]
    if len(leaves) > 1 and any(
        must_run_bootstrap(c_var.studied_data, leaf, c_var.bootstrap)
        for c_var, leaf in leaves
    ):
        warn(COMBINED_PERCENTILE_BOOTSTRAP_WARNING, UserWarning, stacklevel=2)


def _get_climate_vars_metadata(
    climate_vars: list[ClimateVariable],
    resample_freq: Frequency,
    jinja_scope: dict[str, Any],
    jinja_env: jinja2.Environment,
) -> list[dict[str, Any]]:
    return [
        c_var.build_indicator_metadata(
            resample_freq,
            must_run_bootstrap(c_var.studied_data, c_var.threshold, c_var.bootstrap),
            jinja_scope,
            jinja_env,
        )
        for c_var in climate_vars
    ]


def _convert_rates_to_amounts(
    climate_vars: list[ClimateVariable], output_unit: str
) -> list[ClimateVariable]:
    """
    Convert rate-like climate variables to amount units using xclim's rate2amount.

    Handles both classic rates (e.g., mm/s) and precipitation (kg m-2 / time)
    using a dedicated Pint context.
    """
    from xclim.core.units import rate2amount  # noqa: PLC0415

    ureg = _get_ureg()

    for climate_var in climate_vars:
        # Get the current unit of the variable
        current_unit = climate_var.studied_data.attrs.get("units", None)
        if current_unit is None:
            continue

        # Skip conversion if already an amount
        if _is_amount_unit(current_unit):
            continue

        try:
            # Clean unit string for Pint parsing
            unit_clean = current_unit.replace(" ", "*").replace("-", "**")
            q = 1 * ureg(unit_clean)
            dims = q.dimensionality

            # Determine if this is a precipitation-like unit (mass/area or mass/area/time)
            is_precip = (
                dims == ureg("kg / m^2").dimensionality
                or dims == ureg("kg / m^2 / s").dimensionality
                or "kg/m2" in current_unit.replace(" ", "").lower()
            )

            if is_precip:
                # >>> Hydro context applied here
                logger.info(
                    "Converting %s: %s -> %s with hydro context",
                    climate_var.name,
                    current_unit,
                    output_unit,
                )
                with ureg.context("hydro"):
                    da = rate2amount(climate_var.studied_data, out_units=output_unit)
            else:
                # Non-precipitation rates: normal conversion
                da = rate2amount(climate_var.studied_data, out_units=output_unit)

            # Update the variable with converted data
            climate_var.studied_data = da.astype("float64")

        except (
            TypeError,
            ValueError,
            AttributeError,
            KeyError,
            DimensionalityError,
            UndefinedUnitError,
        ) as e:
            # Skip on error but report it
            logger.warning(
                "_convert_rates_to_amounts: exception for unit '%s', skipping: %s",
                current_unit,
                e,
                exc_info=True,  # optional: include traceback
            )
            continue

    return climate_vars


def _is_amount_unit(unit: str) -> bool:
    """
    Return True if `unit` is an amount unit (length-like), False otherwise.
    """
    ureg = _get_ureg()
    unit = unit.strip()
    offset_units = ["K", "degC", "degree_Celsius", "C", "?C"]
    if any(u in unit for u in offset_units):
        return False
    try:
        # Fix for Pint parsing: replace spaces with * and '-' with '**'
        unit_clean = unit.replace(" ", "*").replace("-", "**")
        q = 1 * ureg(unit_clean)
        # Compare to the dimensionality of 1 meter
        return q.dimensionality == (1 * ureg("m")).dimensionality
    except (DimensionalityError, UndefinedUnitError, AttributeError, TypeError) as e:
        logger.warning(
            "_is_amount_unit: exception for unit '%s', returning False: %s", unit, e
        )
        return False


def _check_cf(climate_vars: list[ClimateVariable]) -> None:
    """Compare metadata attributes to CF-Convention standards.

    Default cfchecks use the specifications in `xclim.core.utils.VARIABLES`,
    assuming the indicator's inputs are using the CMIP6/xclim variable names
    correctly.
    Variables absent from these default specs are silently ignored.

    When subclassing this method, use functions decorated using
    `xclim.core.options.cfcheck`.
    """
    from xclim.core.cfchecks import cfcheck_from_name  # noqa: PLC0415

    for da in climate_vars:
        with contextlib.suppress(KeyError):
            # Silently ignore unknown variables.
            cfcheck_from_name(str(da.name), da.studied_data)


def _check_data(
    climate_vars: list,
    src_freq: str,
    standard_index: StandardIndex | None = None,
) -> None:
    if src_freq is None:
        return
    check_subdaily_input_supported(standard_index, src_freq)
    expected_freq = canonicalize_frequency(src_freq)
    for climate_var in climate_vars:
        da = climate_var.studied_data
        if (
            "time" in da.coords
            and da.time.ndim == 1
            and len(da.time) > MIN_LEN_FOR_FREQ_INFERENCE
        ):
            inferred_freq = canonicalize_frequency(
                check_freq(da, dim="time", strict=True)
            )
            if inferred_freq != expected_freq:
                msg = (
                    f"[icclim] Frequency mismatch for variable '{climate_var.name}': "
                    f"expected '{expected_freq}', inferred '{inferred_freq}'"
                )
                raise InvalidIcclimArgumentError(msg)


def _is_a_diff_indicator(indicator: Indicator) -> bool:
    return "compute_diff" in indicator.qualifiers


def _apply_seasonal_mask(
    climate_vars: list[ClimateVariable],
    seasonal_bounds: tuple[DataArray, DataArray],
) -> None:
    start_da, end_da = seasonal_bounds
    for climate_var in climate_vars:
        da = climate_var.studied_data
        mask = _spatial_season_mask(da, start_da, end_da)
        climate_var.studied_data = da.where(mask)


def _prepare_data_for_completeness(
    da: DataArray,
    *,
    seasonal_bounds: tuple[DataArray, DataArray] | None,
    missing_method: str | None,
) -> DataArray:
    """Exclude intentionally out-of-season cells from strict missing checks."""
    if seasonal_bounds is None or missing_method != "any":
        return da
    expected = _spatial_season_mask(da, *seasonal_bounds)
    return da.where(expected, other=0)


def _spatial_season_mask(
    da: DataArray,
    start_da: DataArray,
    end_da: DataArray,
) -> DataArray:
    doy = da.time.dt.dayofyear
    return xr.where(
        start_da <= end_da,
        (doy >= start_da) & (doy <= end_da),
        (doy >= start_da) | (doy <= end_da),
    )
