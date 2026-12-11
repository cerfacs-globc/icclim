# ruff: noqa: A001, E501, N803
"""
icclim's API for dcsc indices.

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
    "tav",
    "txav",
    "trav",
    "tx10",
    "tx90",
    "tn10",
    "tn90",
    "tnfd",
    "txfd",
    "sd",
    "tx35",
    "tr",
    "txnd",
    "tnht",
    "tnnd",
    "tncwd",
    "txhwd",
    "hdd",
    "cdd",
    "pav",
    "pint",
    "rr",
    "rr1mm",
    "pn20mm",
    "pxcdd",
    "pxcwd",
    "r99",
    "pfl90",
    "pq90",
    "pq99",
    "ffav",
    "ff98",
]


def tav(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Moyenne de la température moyenne.

    TAV: Moyenne de la température moyenne.
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TAV,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="degree_Celsius",
    )


def txav(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Moyenne de la température maximale.

    TXAV: Moyenne de la température maximale.
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TXAV,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="degree_Celsius",
    )


def trav(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Moyenne de l'amplitude thermique: valeur absolue de la moyenne de Tx - Tn.

    TRAV: Moyenne de l'amplitude thermique: valeur absolue de la moyenne de Tx - Tn.
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    .. note::
       ``TRAV`` is the absolute value of the mean of ``TX - TN``, the daily maximum
       minus the daily minimum temperature: the daily differences are averaged over
       each period, then the absolute value is taken for each grid point. It is
       always positive and it does not depend on the order of ``var_name``:
       ``icclim.dcsc.trav(ds, var_name=["tasmax", "tasmin"])`` and
       ``icclim.dcsc.trav(ds, var_name=["tasmin", "tasmax"])`` give the same result.
       The data are not checked: if ``TX`` is below ``TN`` everywhere, the result is
       positive all the same and it is not flagged.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TRAV,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="degree_Celsius",
    )


def tx10(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Extrême froid de la température maximale journalière (10e centile de la température maximale).

    TX10: Extrême froid de la température maximale journalière (10e centile de la température maximale).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TX10,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="< 10 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        out_unit="day",
    )


def tx90(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Extrême chaud de la température maximale journalière (90e centile de la température maximale).

    TX90: Extrême chaud de la température maximale journalière (90e centile de la température maximale).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TX90,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 90 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        out_unit="day",
    )


def tn10(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Extrême froid de la température minimale  journalière (10e centile de la température minimale).

    TN10: Extrême froid de la température minimale  journalière (10e centile de la température minimale).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TN10,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="< 10 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        out_unit="day",
    )


def tn90(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Extrême chaud de la température minimale journalière (90e centile de la température minimale).

    TN90: Extrême chaud de la température minimale journalière (90e centile de la température minimale).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TN90,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 90 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        out_unit="day",
    )


def tnfd(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de jours de gel (température minimale <= 0°C).

    TNFD: Nombre de jours de gel (température minimale <= 0°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TNFD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="< 0 degree_Celsius",
        ),
        out_unit="day",
    )


def txfd(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de jours sans dégel (température maximale <= 0°C).

    TXFD: Nombre de jours sans dégel (température maximale <= 0°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TXFD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="< 0 degree_Celsius",
        ),
        out_unit="day",
    )


def sd(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de journées d'été (température maximale > 25°C).

    SD: Nombre de journées d'été (température maximale > 25°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.SD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 25 degree_Celsius",
        ),
        out_unit="day",
    )


def tx35(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de jours de forte chaleur (température maximale > 35°C).

    TX35: Nombre de jours de forte chaleur (température maximale > 35°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TX35,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 35 degree_Celsius",
        ),
        out_unit="day",
    )


def tr(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de nuits tropicales (température minimale > 20°C).

    TR: Nombre de nuits tropicales (température minimale > 20°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.TR,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 20 degree_Celsius",
        ),
        out_unit="day",
    )


def txnd(
    in_files: InFileLike,
    normal: str | Sequence[str],
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    normal_var_name: str | None = None,
) -> Dataset:
    """Nombre de jours anormalement chauds (température maximale >= normale + 5°C).

    TXND: Nombre de jours anormalement chauds (température maximale >= normale + 5°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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
    normal : Union[str, Sequence[str], Dataset, DataArray]
        The normal to be compared to.
        Typically, the expected normal dataset should have one value per `lat, lon` couple.
        Can be a path or a list of paths to netCDF datasets or a xarray Dataset or DataArray.
    normal_var_name : str | None, optional
        The name of the normal variable.
        If missing, icclim will try to guess which variable must be used in the `normal` dataset.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    standard_index = DcscIndexRegistry.TXND
    normal_da = get_dataarray_from_dataset(
        normal_var_name, normal, standard_index.input_variables[0]
    )
    threshold = standard_index.threshold
    threshold.prepare(normal_da)
    return icclim.index(
        index_name=DcscIndexRegistry.TXND,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="day",
    )


def tnht(
    in_files: InFileLike,
    normal: str | Sequence[str],
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    normal_var_name: str | None = None,
) -> Dataset:
    """Nombre de nuits anormalement chaudes (température minimale >= normale + 5°C).

    TNHT: Nombre de nuits anormalement chaudes (température minimale >= normale + 5°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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
    normal : Union[str, Sequence[str], Dataset, DataArray]
        The normal to be compared to.
        Typically, the expected normal dataset should have one value per `lat, lon` couple.
        Can be a path or a list of paths to netCDF datasets or a xarray Dataset or DataArray.
    normal_var_name : str | None, optional
        The name of the normal variable.
        If missing, icclim will try to guess which variable must be used in the `normal` dataset.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    standard_index = DcscIndexRegistry.TNHT
    normal_da = get_dataarray_from_dataset(
        normal_var_name, normal, standard_index.input_variables[0]
    )
    threshold = standard_index.threshold
    threshold.prepare(normal_da)
    return icclim.index(
        index_name=DcscIndexRegistry.TNHT,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="day",
    )


def tnnd(
    in_files: InFileLike,
    normal: str | Sequence[str],
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    normal_var_name: str | None = None,
) -> Dataset:
    """Nombre de jours anormalement froids (température minimale inférieure ou égale à la normale - 5°C).

    TNND: Nombre de jours anormalement froids (température minimale inférieure ou égale à la normale - 5°C).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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
    normal : Union[str, Sequence[str], Dataset, DataArray]
        The normal to be compared to.
        Typically, the expected normal dataset should have one value per `lat, lon` couple.
        Can be a path or a list of paths to netCDF datasets or a xarray Dataset or DataArray.
    normal_var_name : str | None, optional
        The name of the normal variable.
        If missing, icclim will try to guess which variable must be used in the `normal` dataset.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    standard_index = DcscIndexRegistry.TNND
    normal_da = get_dataarray_from_dataset(
        normal_var_name, normal, standard_index.input_variables[0]
    )
    threshold = standard_index.threshold
    threshold.prepare(normal_da)
    return icclim.index(
        index_name=DcscIndexRegistry.TNND,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="day",
    )


def tncwd(
    in_files: InFileLike,
    normal: str | Sequence[str],
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    split_runs_at_period_boundary: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    normal_var_name: str | None = None,
) -> Dataset:
    """Nombre de jours d'une vague de froid (température min <= normale - 5°C pdt plus de 5 jours consécutifs).

    TNCWD: Nombre de jours d'une vague de froid (température min <= normale - 5°C pdt plus de 5 jours consécutifs).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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
    normal : Union[str, Sequence[str], Dataset, DataArray]
        The normal to be compared to.
        Typically, the expected normal dataset should have one value per `lat, lon` couple.
        Can be a path or a list of paths to netCDF datasets or a xarray Dataset or DataArray.
    normal_var_name : str | None, optional
        The name of the normal variable.
        If missing, icclim will try to guess which variable must be used in the `normal` dataset.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    standard_index = DcscIndexRegistry.TNCWD
    normal_da = get_dataarray_from_dataset(
        normal_var_name, normal, standard_index.input_variables[0]
    )
    threshold = standard_index.threshold
    threshold.prepare(normal_da)
    return icclim.index(
        index_name=DcscIndexRegistry.TNCWD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        split_runs_at_period_boundary=split_runs_at_period_boundary,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="day",
    )


def txhwd(
    in_files: InFileLike,
    normal: str | Sequence[str],
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    split_runs_at_period_boundary: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
    normal_var_name: str | None = None,
) -> Dataset:
    """Nombre de jours d'une vague de chaleur (température max >= normale + 5°C pdt plus de 5 jours consécutifs).

    TXHWD: Nombre de jours d'une vague de chaleur (température max >= normale + 5°C pdt plus de 5 jours consécutifs).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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
    normal : Union[str, Sequence[str], Dataset, DataArray]
        The normal to be compared to.
        Typically, the expected normal dataset should have one value per `lat, lon` couple.
        Can be a path or a list of paths to netCDF datasets or a xarray Dataset or DataArray.
    normal_var_name : str | None, optional
        The name of the normal variable.
        If missing, icclim will try to guess which variable must be used in the `normal` dataset.
    
    Notes
    -----
    This function has been auto-generated.

    """
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    standard_index = DcscIndexRegistry.TXHWD
    normal_da = get_dataarray_from_dataset(
        normal_var_name, normal, standard_index.input_variables[0]
    )
    threshold = standard_index.threshold
    threshold.prepare(normal_da)
    return icclim.index(
        index_name=DcscIndexRegistry.TXHWD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        split_runs_at_period_boundary=split_runs_at_period_boundary,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="day",
    )


def hdd(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Degrés-jours de chauffage (Cumul sur la période des écarts négatifs au seuil de < 17°C par la température qt moyenne).

    HDD: Degrés-jours de chauffage (Cumul sur la période des écarts négatifs au seuil de < 17°C par la température qt moyenne).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.HDD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="17 degree_Celsius",
        ),
        out_unit="degree_Celsius day",
    )


def cdd(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Degrés-jours de climatisation(Cumul sur la période des dépassements du seuil de > 18°C par la température qt moyenne).

    CDD: Degrés-jours de climatisation(Cumul sur la période des dépassements du seuil de > 18°C par la température qt moyenne).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.CDD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="18 degree_Celsius",
        ),
        out_unit="degree_Celsius day",
    )


def pav(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Précipitations quotidiennes moyennes.

    PAV: Précipitations quotidiennes moyennes.
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PAV,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="mm/day",
    )


def pint(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Précipitation moyenne des jours pluvieux (RR > 1 mm).

    PINT: Précipitation moyenne des jours pluvieux (RR > 1 mm).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PINT,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query=">= 1 mm/day",
        ),
        out_unit="mm/day",
    )


def rr(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Cumul de précipitation.

    RR: Cumul de précipitation.
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.RR,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="mm",
    )


def rr1mm(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de jours de pluie (précipitations >= 1 mm).

    RR1MM: Nombre de jours de pluie (précipitations >= 1 mm).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.RR1MM,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query=">= 1 mm/day",
        ),
        out_unit="day",
    )


def pn20mm(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de jours de fortes précipitations (précipitations >= 20 mm).

    PN20MM: Nombre de jours de fortes précipitations (précipitations >= 20 mm).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PN20MM,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query=">= 20 mm/day",
        ),
        out_unit="day",
    )


def pxcdd(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = None,
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    split_runs_at_period_boundary: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Période de sécheresse (Max [Nbj consécutifs RR < 1 mm]).

    PXCDD: Période de sécheresse (Max [Nbj consécutifs RR < 1 mm]).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PXCDD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        split_runs_at_period_boundary=split_runs_at_period_boundary,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="< 1 mm/day",
        ),
        out_unit="day",
    )


def pxcwd(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = None,
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    split_runs_at_period_boundary: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre maximum de jours pluvieux consécutifs (Max [Nbj consécutifs RR > 1 mm]).

    PXCWD: Nombre maximum de jours pluvieux consécutifs (Max [Nbj consécutifs RR > 1 mm]).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PXCWD,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        split_runs_at_period_boundary=split_runs_at_period_boundary,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query=">= 1 mm/day",
        ),
        out_unit="day",
    )


def r99(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de jours de précipitations extrêmes.

    R99: Nombre de jours de précipitations extrêmes.
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.R99,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 99 period_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
            threshold_min_value="1 millimeter / day",
        ),
        out_unit="day",
    )


def pfl90(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Fraction des précipitations journalières intenses.

    PFL90: Fraction des précipitations journalières intenses.
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PFL90,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 90 period_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
            threshold_min_value="1 millimeter / day",
        ),
        out_unit="%",
    )


def pq90(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Précipitation quotidienne intense (90e centile des précipitations).

    PQ90: Précipitation quotidienne intense (90e centile des précipitations).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PQ90,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 90 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
            threshold_min_value="1 millimeter / day",
        ),
        out_unit="mm/day",
    )


def pq99(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Précipitation quotidienne extrême (99e centile des précipitations).

    PQ99: Précipitation quotidienne extrême (99e centile des précipitations).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.PQ99,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 99 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
            threshold_min_value="1 millimeter / day",
        ),
        out_unit="mm/day",
    )


def ffav(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    ignore_Feb29th: bool = False,
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    sampling_method: SamplingMethodLike = "groupby_ref_and_resample_study",
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Écart de la vitesse du vent moyenne journalière (par rapport à une periode de référence).

    FFAV: Écart de la vitesse du vent moyenne journalière (par rapport à une periode de référence).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    netcdf_version : str | NetcdfVersion
        ``optional`` NetCDF version to create (default: "NETCDF3_CLASSIC").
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
        (default: "groupby_ref_and_resample_study")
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.FFAV,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        ignore_Feb29th=ignore_Feb29th,
        netcdf_version=netcdf_version,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        sampling_method=sampling_method,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="m s-1",
    )


def ff98(
    in_files: InFileLike,
    var_name: str | Sequence[str] | None = None,
    slice_mode: FrequencyLike | Frequency = "year",
    time_range: Sequence[dt.datetime | str] | None = None,
    out_file: str | None = None,
    base_period_time_range: Sequence[dt.datetime] | Sequence[str] | None = None,
    bootstrap: bool | None = None,
    only_leap_years: bool = False,
    ignore_Feb29th: bool = False,
    interpolation: str | QuantileInterpolation = "median_unbiased",
    netcdf_version: str | NetcdfVersion = "NETCDF4",
    save_thresholds: bool = False,
    logs_verbosity: Verbosity | str = "LOW",
    date_event: bool = False,
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Nombre de jours de vent fort (vent ≥ 98e centile de la période de référence).

    FF98: Nombre de jours de vent fort (vent ≥ 98e centile de la période de référence).
    Source: Portail DRIAS, DCSC, MeteoFrance.

    
    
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
    only_leap_years : bool
        ``optional`` Option for February 29th (default: False).
    ignore_Feb29th : bool
        ``optional`` Ignoring or not February 29th (default: False).
    interpolation : str | QuantileInterpolation | None, default="median_unbiased"
        ``optional`` Interpolation method to compute percentile values:
        ``{"linear", "median_unbiased"}``
        Default is "median_unbiased", a.k.a type 8 or method 8.
        Ignored for non-percentile-based indices.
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

    """  # noqa: D401
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=DcscIndexRegistry.FF98,
        in_files=in_files,
        var_name=var_name,
        slice_mode=slice_mode,
        time_range=time_range,
        out_file=out_file,
        base_period_time_range=base_period_time_range,
        bootstrap=bootstrap,
        only_leap_years=only_leap_years,
        ignore_Feb29th=ignore_Feb29th,
        interpolation=interpolation,
        netcdf_version=netcdf_version,
        save_thresholds=save_thresholds,
        logs_verbosity=logs_verbosity,
        date_event=date_event,
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        threshold=build_threshold(
            query="> 98 period_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
            threshold_min_value="1 knot",
        ),
        out_unit="days",
    )
