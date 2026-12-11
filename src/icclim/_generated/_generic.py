# ruff: noqa: A001, E501, N803
"""
icclim's API for generic indices.

This module has been auto-generated.
To modify these, edit the extractor tool in `tools/extract-icclim-funs.py`.
This module exposes each climate index as individual functions for convenience.
"""

from __future__ import annotations
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from xarray import Dataset, DataArray
import icclim
from icclim._core.input_parsing import get_dataarray_from_dataset
from icclim.threshold.factory import build_threshold

if TYPE_CHECKING:
    import datetime as dt
    from collections.abc import Sequence

    from icclim.logger import Verbosity
    from icclim._core.model.icclim_types import FrequencyLike, InFileLike, SamplingMethodLike
    from icclim._core.model.index_config import CompletenessLike
    from icclim.frequency import Frequency
    from icclim._core.model.netcdf_version import NetcdfVersion
    from icclim._core.model.quantile_interpolation import QuantileInterpolation
    from icclim._core.legacy.user_index.model import UserIndexDict
    from icclim._core.model.threshold import Threshold
__all__ = [
    "count_occurrences",
    "max_consecutive_occurrence",
    "sum_of_spell_lengths",
    "excess",
    "deficit",
    "fraction_of_total",
    "maximum",
    "minimum",
    "average",
    "sum",
    "standard_deviation",
    "max_of_rolling_sum",
    "min_of_rolling_sum",
    "max_of_rolling_average",
    "min_of_rolling_average",
    "mean_of_difference",
    "absolute_mean_of_difference",
    "difference_of_extremes",
    "mean_of_absolute_one_time_step_difference",
    "difference_of_means",
    "percentile",
    "custom_index",
]


def count_occurrences(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Count occurrences when threshold(s) are met (e.g. SU, Tx90p, RR1).

    count_occurrences: Count occurrences when threshold(s) are met (e.g. SU, Tx90p, RR1).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.CountOccurrences,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def max_consecutive_occurrence(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = None,
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    split_runs_at_period_boundary: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Count the maximum number of consecutive occurrences when threshold(s) are met (e.g. CDD, CSU, CWD).

    max_consecutive_occurrence: Count the maximum number of consecutive occurrences when threshold(s) are met (e.g. CDD, CSU, CWD).

    
    .. warning::
       Since icclim 7.4.0, the default is ``run_index="last"``: a run crossing
       a period boundary is counted in the period where it ends. A dry spell
       from December 2000 to January 2001 therefore counts toward 2001. For a
       dry spell from 2001-10-01 through 2002-04-30, yearly results changed from
       ``[212, 0]`` to ``[0, 212]``; ``split_runs_at_period_boundary=True`` gives
       ``[92, 120]``. Use ``run_index="first"`` for the pre-7.4.0 behavior.

       ECA&D ATBD v11, pp. 20--21, the RClimDex manual (Appendix C), and
       climdex.pcic specify end-period attribution for CDD/CWD. CFD, CSU,
       PXCDD, PXCWD and this generic operation use the same convention for
       consistency; the ATBD does not require it for those indices.

    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    split_runs_at_period_boundary : bool, default=since
        ``optional`` Only used by the indices based on ``max_consecutive_occurrence``
        (``CDD``, ``CWD``, ``CFD``, ``CSU``) and on ``sum_of_spell_lengths``
        (``WSDI``, ``CSDI``), ignored otherwise.
        When ``False`` (default), a run of consecutive days that crosses the end of
        an output period is counted whole in a single period: the one where the run
        starts with ``run_index="first"``, or the one where it ends with
        ``run_index="last"`` (the default since 7.4.0). The following (or preceding) period then gets no
        credit for the days of that run, so its value can be 0.
        With ``run_index="first"`` or ``"last"``, the value of a period can exceed the
        length of the period, because the whole run is counted in it. A period that
        no run is attributed to gets 0, as does a period without any event. The value
        is NaN (not reported) when every day of the period belongs to a run that is
        attributed to another period, that is when the period is wholly traversed by
        one continuous run: with yearly output, a three-year run gives
        ``[1095, NaN, NaN]`` with ``"first"`` and ``[NaN, NaN, 1095]`` with
        ``"last"``.
        When ``True``, runs are cut at the boundary of every output period and each
        period gets the longest run found inside it, so every period gets a value
        (``[365, 365, 365]`` in the example above). ``run_index`` then has no
        effect on the values.
        For ``WSDI`` and ``CSDI`` the runs are cut first and only the pieces of at
        least 6 days are summed (the pieces, not the whole spell, must reach 6 days).
        Default is ``False``.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.MaxConsecutiveOccurrence,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        split_runs_at_period_boundary=split_runs_at_period_boundary,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def sum_of_spell_lengths(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    min_spell_length: int | None = 6,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    split_runs_at_period_boundary: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Sum the lengths of each consecutive occurrence spell when threshold(s) are met. The minimum spell length is controlled by `min_spell_length` (e.g. WSDI, CSDI).

    sum_of_spell_lengths: Sum the lengths of each consecutive occurrence spell when threshold(s) are met. The minimum spell length is controlled by `min_spell_length` (e.g. WSDI, CSDI).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    min_spell_length : int
        ``optional`` Minimum spell duration to be taken into account when computing
        the sum_of_spell_lengths.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    split_runs_at_period_boundary : bool, default=since
        ``optional`` Only used by the indices based on ``max_consecutive_occurrence``
        (``CDD``, ``CWD``, ``CFD``, ``CSU``) and on ``sum_of_spell_lengths``
        (``WSDI``, ``CSDI``), ignored otherwise.
        When ``False`` (default), a run of consecutive days that crosses the end of
        an output period is counted whole in a single period: the one where the run
        starts with ``run_index="first"``, or the one where it ends with
        ``run_index="last"`` (the default since 7.4.0). The following (or preceding) period then gets no
        credit for the days of that run, so its value can be 0.
        With ``run_index="first"`` or ``"last"``, the value of a period can exceed the
        length of the period, because the whole run is counted in it. A period that
        no run is attributed to gets 0, as does a period without any event. The value
        is NaN (not reported) when every day of the period belongs to a run that is
        attributed to another period, that is when the period is wholly traversed by
        one continuous run: with yearly output, a three-year run gives
        ``[1095, NaN, NaN]`` with ``"first"`` and ``[NaN, NaN, 1095]`` with
        ``"last"``.
        When ``True``, runs are cut at the boundary of every output period and each
        period gets the longest run found inside it, so every period gets a value
        (``[365, 365, 365]`` in the example above). ``run_index`` then has no
        effect on the values.
        For ``WSDI`` and ``CSDI`` the runs are cut first and only the pieces of at
        least 6 days are summed (the pieces, not the whole spell, must reach 6 days).
        Default is ``False``.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.SumOfSpellLengths,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        min_spell_length=min_spell_length,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        split_runs_at_period_boundary=split_runs_at_period_boundary,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def excess(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Compute the excess over the given threshold. The excess is `sum(x[x>t] - t)` where x is the studied variable and t the threshold (e.g. GD4).

    excess: Compute the excess over the given threshold. The excess is `sum(x[x>t] - t)` where x is the studied variable and t the threshold (e.g. GD4).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.Excess,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def deficit(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Compute the deficit below the given threshold. The deficit is `sum(t - x[x<t])` where x is the studied variable and t the threshold (e.g. HD17).

    deficit: Compute the deficit below the given threshold. The deficit is `sum(t - x[x<t])` where x is the studied variable and t the threshold (e.g. HD17).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.Deficit,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def fraction_of_total(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Compute the fraction of values meeting threshold(s) over the sum of every values (e.g. R75pTOT, R95pTOT).

    fraction_of_total: Compute the fraction of values meeting threshold(s) over the sum of every values (e.g. R75pTOT, R95pTOT).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.FractionOfTotal,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def maximum(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Maximum of values that met threshold(s), if threshold(s) are given (e.g. Txx, Tnx).

    maximum: Maximum of values that met threshold(s), if threshold(s) are given (e.g. Txx, Tnx).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.Maximum,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def minimum(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Minimum of values that met threshold(s), if threshold(s) are given (e.g. Txn, Tnn).

    minimum: Minimum of values that met threshold(s), if threshold(s) are given (e.g. Txn, Tnn).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.Minimum,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def average(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Average of values that met threshold(s), if threshold(s) are given (e.g. Tx, Tn).

    average: Average of values that met threshold(s), if threshold(s) are given (e.g. Tx, Tn).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.Average,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def sum(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Sum of values that met threshold(s), if threshold(s) are given (e.g. PRCPTOT, RR).

    sum: Sum of values that met threshold(s), if threshold(s) are given (e.g. PRCPTOT, RR).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.Sum,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def standard_deviation(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Standard deviation of values that met threshold(s), if threshold(s) are given.

    standard_deviation: Standard deviation of values that met threshold(s), if threshold(s) are given.

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.StandardDeviation,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def max_of_rolling_sum(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    rolling_window_width: int | None = 5,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Maximum of rolling sum over time dimension (e.g. RX5DAY: maximum 5 days window of precipitation accumulation).

    max_of_rolling_sum: Maximum of rolling sum over time dimension (e.g. RX5DAY: maximum 5 days window of precipitation accumulation).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    rolling_window_width : int
        ``optional`` Window width of the rolling window for indicators such as
        `{max_of_rolling_sum, max_of_rolling_average, min_of_rolling_sum, min_of_rolling_average}`
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.MaxOfRollingSum,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        rolling_window_width=rolling_window_width,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def min_of_rolling_sum(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    rolling_window_width: int | None = 5,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Minimum of rolling sum over time dimension.

    min_of_rolling_sum: Minimum of rolling sum over time dimension.

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    rolling_window_width : int
        ``optional`` Window width of the rolling window for indicators such as
        `{max_of_rolling_sum, max_of_rolling_average, min_of_rolling_sum, min_of_rolling_average}`
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.MinOfRollingSum,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        rolling_window_width=rolling_window_width,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def max_of_rolling_average(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    rolling_window_width: int | None = 5,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Maximum of rolling average over time dimension.

    max_of_rolling_average: Maximum of rolling average over time dimension.

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    rolling_window_width : int
        ``optional`` Window width of the rolling window for indicators such as
        `{max_of_rolling_sum, max_of_rolling_average, min_of_rolling_sum, min_of_rolling_average}`
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.MaxOfRollingAverage,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        rolling_window_width=rolling_window_width,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def min_of_rolling_average(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    rolling_window_width: int | None = 5,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Minimum of rolling average over time dimension.

    min_of_rolling_average: Minimum of rolling average over time dimension.

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    rolling_window_width : int
        ``optional`` Window width of the rolling window for indicators such as
        `{max_of_rolling_sum, max_of_rolling_average, min_of_rolling_sum, min_of_rolling_average}`
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.MinOfRollingAverage,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        rolling_window_width=rolling_window_width,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def mean_of_difference(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Average of the difference between two variables, or one variable and it's reference period values (e.g. DTR: `mean(tasmax - tasmin)`).

    mean_of_difference: Average of the difference between two variables, or one variable and it's reference period values (e.g. DTR: `mean(tasmax - tasmin)`).

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``mean_of_difference`` is the mean of ``first - second``. The first
       name is the minuend, the second name is the subtrahend, for example
       ``icclim.mean_of_difference(ds, var_name=["tasmax", "tasmin"])``. With the
       names in the other order, the result is the opposite.

    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.MeanOfDifference,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def absolute_mean_of_difference(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Absolute value of the average of the difference between two variables: the mean of the daily differences is taken for each period, then its absolute value for each grid point. The result is always non-negative and does not depend on the order of the two variables (e.g. TRAV: `abs(mean(tasmax - tasmin))`).

    absolute_mean_of_difference: Absolute value of the average of the difference between two variables: the mean of the daily differences is taken for each period, then its absolute value for each grid point. The result is always non-negative and does not depend on the order of the two variables (e.g. TRAV: `abs(mean(tasmax - tasmin))`).

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.AbsoluteMeanOfDifference,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def difference_of_extremes(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Difference of extremes between two variables, or one variable and it's reference period values. The extremes are always `maximum` for the first variable and `minimum` for the second variable (e.g. ETR: `max(tasmax) - min(tasmin)`).

    difference_of_extremes: Difference of extremes between two variables, or one variable and it's reference period values. The extremes are always `maximum` for the first variable and `minimum` for the second variable (e.g. ETR: `max(tasmax) - min(tasmin)`).

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``difference_of_extremes`` is ``max(first) - min(second)`` over each
       period. The first name is the variable whose maximum is taken, the second
       name is the variable whose minimum is taken, for example
       ``icclim.difference_of_extremes(ds, var_name=["tasmax", "tasmin"])``. With
       the names in the other order, the result is ``max(second) - min(first)``, a
       different quantity, not the opposite.

    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.DifferenceOfExtremes,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def mean_of_absolute_one_time_step_difference(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Average of the absolute one time step by one time step difference between two variables, or one variable and it's reference period values (e.g. vDTR: `mean((tasmax[i] - tasmin[i]) - (tasmax[i-1] - tasmin[i-1])` ; where i is a time step within the output period). The first time step of each period contributes no difference, and the mean divides by the number of valid differences, not by the period's number of time steps.

    mean_of_absolute_one_time_step_difference: Average of the absolute one time step by one time step difference between two variables, or one variable and it's reference period values (e.g. vDTR: `mean((tasmax[i] - tasmin[i]) - (tasmax[i-1] - tasmin[i-1])` ; where i is a time step within the output period). The first time step of each period contributes no difference, and the mean divides by the number of valid differences, not by the period's number of time steps.

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.MeanOfAbsoluteOneTimeStepDifference,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def difference_of_means(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    sampling_method: SamplingMethodLike = "resample",
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Difference of the average between two variables, or one variable and it's reference period values (e.g. anomaly: `mean(tasmax) - mean(tasmax_ref]))`.

    difference_of_means: Difference of the average between two variables, or one variable and it's reference period values (e.g. anomaly: `mean(tasmax) - mean(tasmax_ref]))`.

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. When two variables are given, ``difference_of_means`` is the mean of
       the study minus the mean of the reference over each period, an anomaly: the
       order is part of the definition. The first name is the study, the second name
       is the reference, for example ``icclim.difference_of_means(ds,
       var_name=["tas_scenario", "tas_reference"])``. With the names in the other
       order, the result is the opposite anomaly.

    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    sampling_method : str
        Choose whether the output sampling configured in `slice_mode` is a
        `groupby` operation or a `resample` operation (as per xarray definitions).
        Possible values:
        ``{"groupby", "resample", "groupby_ref_and_resample_study"}``
        (default: "resample")
        `groupby_ref_and_resample_study` may only be used when computing the
        `difference_of_means` (a.k.a the anomaly).
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.DifferenceOfMeans,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        sampling_method=sampling_method,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def percentile(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    threshold: str | Threshold | Sequence[str | Threshold] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    ) -> Dataset:
    """Percentile of a variable.

    percentile: Percentile of a variable.

    
    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    threshold : float | list[float] | None, default=depend
        ``optional`` User defined threshold for certain indices.
        Default depend on the index, see their individual definition.
        When a list of threshold is provided, the index will be computed for each
        thresholds.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.generic.registry import GenericIndicatorRegistry  # noqa: PLC0415

    return icclim.index(
        index_name=GenericIndicatorRegistry.Percentile,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        threshold=threshold,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
    )


def custom_index(
        user_index: UserIndexDict,
        in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    doy_window_width: int = 5,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    out_unit: str | None = None,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    min_spell_length: int | None = 6,
    rolling_window_width: int | None = 5,
    sampling_method: SamplingMethodLike = "resample",
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_method: str | None = None,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Compute custom indices using simple operators.

    .. warning::
       Deprecated since 7.1.8, emits a ``FutureWarning`` since 7.5.0, and its
       support ends in icclim 7.6.0. Use ``icclim.index`` with ``index_name`` and
       thresholds, or the ``icclim.generic`` functions, instead (see
       :ref:`custom_indices_recipes`).

    Use the `user_index` parameter to describe how the index should be computed.
    You can find some examples in icclim documentation at :ref:`custom indices`

    
    Parameters
    ----------
    in_files : str | list[str] | Dataset | DataArray | InputDictionary
        Absolute path(s) to NetCDF dataset(s), including OPeNDAP URLs,
        or path to zarr store, or xarray.Dataset or xarray.DataArray.
    var_name : str | list[str] | None
        ``optional`` Target variable name to process corresponding to ``in_files``.
        If None (default) on ECA&D index, the variable is guessed based on the
        climate index wanted. When no variable has an expected name and the dataset
        has exactly one data variable, that variable is used and a ``UserWarning``
        says so (``icclim.indices`` never does this).
        For the indices that take two variables, the order of the names is
        positional: the first name is the first term of the formula (for example
        ``var_name=["tasmax", "tasmin"]`` for ``DTR``, the mean of ``TX - TN``).
        See the documentation of each index.
        Mandatory for the deprecated ``user_index`` bridge.
    slice_mode : FrequencyLike | Frequency, default="year"
        Type of temporal aggregation:
        The possible values are ``{"year", "month", "DJF", "MAM", "JJA", "SON",
        "ONDJFM" or "AMJJAS", ("season", [1,2,3]), ("month", [1,2,3,])}``
        (where season and month lists can be customized) or any valid pandas
        frequency.
        A season can also be defined between two exact dates:
        ``("season", ("19 july", "14 august"))``.
        Spatially varying seasons can be defined by providing a tuple of
        two ``xarray.DataArray`` objects (start day-of-year and end day-of-year):
        ``(start_da, end_da)``.
        Default is "year".
        See :ref:`slice_mode` for details.
    time_range : list[datetime.datetime ] | list[str]  | tuple[str, str] | None, default=is
        ``optional`` Temporal range: upper and lower bounds for temporal subsetting.
        If ``None``, whole period of input files will be processed.
        The dates can either be given as instance of datetime.datetime or as string
        values. For strings, many format are accepted.
        Default is ``None``.
    out_file : str | None, default="icclim_out.nc"
        Output NetCDF file name (default: "icclim_out.nc" in the current directory).
        Default is "icclim_out.nc".
        If the input ``in_files`` is a ``Dataset``, ``out_file`` field is ignored.
        Use the function returned value instead to retrieve the computed value.
        If ``out_file`` already exists, icclim will overwrite it!
    base_period_time_range : list[datetime.datetime ] | list[str] | tuple[str, str] | None
        ``optional`` Temporal range of the reference period.
        The dates can either be given as instance of datetime.datetime or as string
        values.
        It is used either:
        #. to compute percentiles if threshold is filled. It is required for the ECA&D
        percentile indices (such as TX90p, R95p, WSDI), for the DCSC percentile indices
        (TX10, TX90, TN10, TN90, R99, PFL90, FF98) and for the generic indicators with a
        percentile threshold: when missing, an `InvalidIcclimArgumentError` is raised.
        The ECA&D convention is a 30-year base period such as
        ``["1961-01-01", "1990-12-31"]``.
        For day of year percentiles (doy_per), on extreme percentiles the
        overlapping period between `base_period_time_range` and the study period is
        bootstrapped.
        #. to compute a reference period for indices such as difference_of_mean
        (that is, an anomaly) if a single variable is given in input.
    aggregation_frequency : str | None
        ``optional`` Only for input with a time step finer than one day. The frequency
        the input is reduced to before the index is computed. ``"daily"`` (default,
        also ``"day"``, ``"days"``, ``"d"``): one value per UTC calendar day, which is
        what the ECA&D and DCSC indices are defined on; a warning tells that the input
        was aggregated. ``"timestep"``: keep the time step of the data, without
        aggregation (the behaviour before icclim 7.6; a standard index that is not
        sub-daily capable then still raises its error). A standard index accepts only
        these two values. A generic index also accepts a multiple of the time step,
        such as ``"6h"``; it then needs ``aggregation_method`` for a variable that has
        no standard aggregation. This argument is unrelated to the WMO completeness
        profile. See :ref:`sub_daily_input`.
    aggregation_method : str | None, default=the
        ``optional`` Only for sub-daily input. How the steps of a period are reduced:
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``. By default the aggregation of the
        standard variable (``tasmax``: ``"max"``, ``tasmin``: ``"min"``, ``tas``:
        ``"mean"``). A standard index only accepts its own aggregation. A generic index
        on a variable with no standard aggregation is left unchanged unless this is
        given.
    aggregation_min_valid_fraction : float, default=1.0
        ``optional`` Only for sub-daily input that is reduced. The minimum fraction of
        valid (not missing) time steps that a period must have to give a value, between
        0 (exclusive) and 1. Default 1.0: a day with a missing time step is missing
        (NaN). For example ``0.75`` accepts a day with at least 6 valid steps out of 8
        (3-hourly input).
    bootstrap : bool | None
        ``optional`` Override bootstrap behavior for day-of-year percentile thresholds.
        Use ``None`` (default) to rely on icclim's overlap-based bootstrap logic,
        ``False`` to disable bootstrap, or ``True`` to force it when supported by the
        threshold type. For dask-backed percentile count indices, icclim automatically
        uses bounded spatial tiles so users do not have to find a working dask chunking
        strategy by trial and error. The safe path derives its spatial tile size from
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY`` (default: ``2GB``), unless
        ``ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS`` is set as an expert override.
        Set ``ICCLIM_BOOTSTRAP_MODE=default`` only for diagnostics to keep the reference bootstrap
        dask graph path. ``bootstrap=False`` should only be used as an explicit user
        shortcut for fast exploratory assessments, because disabling bootstrap removes
        the overlap correction and can bias percentile-based results.
    doy_window_width : int, default=5
        ``optional`` Window width used to aggregate day-of-year values when computing
        day of year percentiles (doy_per)
        Default: 5 (5 days).
    min_spell_length : int
        ``optional`` Minimum spell duration to be taken into account when computing
        the sum_of_spell_lengths.
    rolling_window_width : int
        ``optional`` Window width of the rolling window for indicators such as
        `{max_of_rolling_sum, max_of_rolling_average, min_of_rolling_sum, min_of_rolling_average}`
    run_index : str | None, default=attribution
        ``optional`` The index used to attribute a run that crosses an output-period
        boundary. Since icclim 7.4.0, omitting this argument selects ``"last"`` for
        ``CDD``, ``CWD``, ``CFD``, ``CSU``, ``PXCDD``, ``PXCWD`` and
        ``max_consecutive_occurrence``: the whole run is counted in the period where
        it ends. Pass ``run_index="first"`` for the pre-7.4.0 behavior, or pass
        ``split_runs_at_period_boundary=True`` to cut runs at every boundary.
        The default attribution of ``WSDI`` and ``CSDI`` is unchanged. ECA&D ATBD v11, pp. 20--21 specifies
        end-period attribution for CDD and CWD; the same convention is applied to
        CFD, CSU, PXCDD, PXCWD and the generic function for consistency.
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
    out_unit : str | None
        ``optional`` Output unit for certain indices: "days" or "%"
        (default: "days").
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
    save_thresholds : bool
        ``optional`` True if the thresholds should be saved within the resulting
        netcdf file (default: False).
    date_event : bool
        When True the date of the event (such as when a maximum is reached) will be
        stored in coordinates variables.
        **warning** This option may significantly slow down computation.
    logs_verbosity : str | Verbosity
        ``optional`` Configure how verbose icclim is.
        Possible values: ``{"LOW", "HIGH", "SILENT"}`` (default: "LOW")
    sampling_method : str
        Choose whether the output sampling configured in `slice_mode` is a
        `groupby` operation or a `resample` operation (as per xarray definitions).
        Possible values:
        ``{"groupby", "resample", "groupby_ref_and_resample_study"}``
        (default: "resample")
        `groupby_ref_and_resample_study` may only be used when computing the
        `difference_of_means` (a.k.a the anomaly).
    allow_partial_seasons : bool | "start" | "end", default=False
        Flag indicating whether to allow partial seasons to be included in the
        index calculation.
        - True: Unmasks both the first and last periods.
        - False: Masks any incomplete periods (standard behavior).
        - "start": Unmasks only the first period.
        - "end": Unmasks only the last period.
        Default is False.
    completeness : {"ecad", "wmo", "strict", "none"} | float | None
        Completeness rule used to decide whether an output period has enough
        source observations to be calculated. ``None`` selects the ECA&D ATBD
        profile automatically: at least 350 daily values for a year, 175 for a
        half-year, 85 for a three-month season, and 25 for a month. ``strict``
        requires every expected value. ``wmo`` applies the aggregation-specific
        WMO-No. 1203 rules: the 11-day/5-consecutive-day monthly rule for means
        and counts, complete data for sums, and no completeness mask for simple
        extrema. Unclassified operations, unsupported period types, non-daily
        WMO inputs, and spatially varying seasons safely fall back to strict.
        ``none`` always computes from available values, and a fraction in
        ``(0, 1]`` sets a configurable minimum valid fraction. Do not combine
        this parameter with the legacy ``allow_missing_periods`` parameter.
    allow_missing_periods : bool | None
        Compatibility parameter for 7.2 workflows. An explicit False selects
        strict completeness, while True computes from available source values.
        None delegates to ``completeness`` and therefore uses ECA&D by default.
        When neither parameter is explicit, icclim warns if an irregular source
        time coordinate is detected or an already-eager mask shows an incomplete
        period. Lazy inputs are not evaluated solely to emit a warning.
    allow_partial_final_period : bool
        When True, incomplete historical output periods are still masked, but
        the final output period is allowed to be computed from available source
        timesteps. This is useful for an ongoing month or year at the end of a
        time series. Ignored when ``allow_missing_periods=True``.
    
    Notes
    -----
    This function has been auto-generated.

    """
    return icclim.index(
        user_index=user_index,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        doy_window_width=doy_window_width,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        out_unit=out_unit,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        min_spell_length=min_spell_length,
        rolling_window_width=rolling_window_width,
        sampling_method=sampling_method,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_method=aggregation_method,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction
    )
    
