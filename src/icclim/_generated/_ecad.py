# ruff: noqa: A001, E501, N803
"""
icclim's API for ECAD indices.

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
    "tg",
    "tn",
    "tx",
    "dtr",
    "etr",
    "vdtr",
    "su",
    "tr",
    "wsdi",
    "tg90p",
    "tn90p",
    "tx90p",
    "txx",
    "tnx",
    "csu",
    "gd4",
    "fd",
    "cfd",
    "hd17",
    "id",
    "tg10p",
    "tn10p",
    "tx10p",
    "txn",
    "tnn",
    "csdi",
    "cdd",
    "prcptot",
    "rr1",
    "sdii",
    "cwd",
    "rr",
    "r10mm",
    "r20mm",
    "rx1day",
    "rx5day",
    "r75p",
    "r75ptot",
    "r95p",
    "r95ptot",
    "r99p",
    "r99ptot",
    "sd",
    "sd1",
    "sd5cm",
    "sd50cm",
    "cd",
    "cw",
    "wd",
    "ww",
    "fxx",
    "fg6bft",
    "fgcalm",
    "fg",
    "ddnorth",
    "ddeast",
    "ddsouth",
    "ddwest",
    "gsl",
    "spi6",
    "spi3",
    "pp",
    "ss",
    "rh",
    "hi",
    "bedd",
]


def tg(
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
    """Mean of daily mean temperature.

    TG: Mean of daily mean temperature.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TG,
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


def tn(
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
    """Mean of daily minimum temperature.

    TN: Mean of daily minimum temperature.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TN,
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


def tx(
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
    """Mean of daily maximum temperature.

    TX: Mean of daily maximum temperature.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TX,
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


def dtr(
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
    """Mean Diurnal Temperature Range.

    DTR: Mean Diurnal Temperature Range.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``DTR`` is the mean of ``TX - TN``. The first name is the daily
       maximum temperature (``TX``), the second name is the daily minimum
       temperature (``TN``), for example ``icclim.dtr(ds, var_name=["tasmax",
       "tasmin"])``. With the names in the other order, the result is the mean of
       ``TN - TX``, negative.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.DTR,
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


def etr(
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
    """Intra-period extreme temperature range.

    ETR: Intra-period extreme temperature range.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``ETR`` is ``max(TX) - min(TN)`` over each period. The first name is
       the daily maximum temperature (``TX``), whose maximum is taken, the second
       name is the daily minimum temperature (``TN``), whose minimum is taken, for
       example ``icclim.etr(ds, var_name=["tasmax", "tasmin"])``. With the names in
       the other order, the result is ``max(TN) - min(TX)``, a different quantity,
       not the opposite of ``ETR``.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.ETR,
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


def vdtr(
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
    """Mean day-to-day variation in Diurnal Temperature Range, using only differences within each output period and dividing by the number of valid differences (not the ATBD's number of days in the period).

    vDTR: Mean day-to-day variation in Diurnal Temperature Range, using only differences within each output period and dividing by the number of valid differences (not the ATBD's number of days in the period).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.VDTR,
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


def su(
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
    """Number of Summer Days (Tmax > 25C).

    SU: Number of Summer Days (Tmax > 25C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SU,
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
    """Number of Tropical Nights (Tmin > 20C).

    TR: Number of Tropical Nights (Tmin > 20C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TR,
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


def wsdi(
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
    split_runs_at_period_boundary: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Warm-spell duration index (days).

    WSDI: Warm-spell duration index (days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.WSDI,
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
        split_runs_at_period_boundary=split_runs_at_period_boundary,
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


def tg90p(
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
    """Days when Tmean > 90th percentile.

    TG90p: Days when Tmean > 90th percentile.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TG90P,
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


def tn90p(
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
    """Days when Tmin > 90th percentile.

    TN90p: Days when Tmin > 90th percentile.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TN90P,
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


def tx90p(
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
    """Days when Tmax > 90th daily percentile.

    TX90p: Days when Tmax > 90th daily percentile.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TX90P,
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


def txx(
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
    """Maximum daily maximum temperature.

    TXx: Maximum daily maximum temperature.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TXX,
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


def tnx(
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
    """Maximum daily minimum temperature.

    TNx: Maximum daily minimum temperature.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TNX,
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


def csu(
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
    """Maximum number of consecutive summer days (Tmax >25 C).

    CSU: Maximum number of consecutive summer days (Tmax >25 C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.CSU,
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
            query="> 25 degree_Celsius",
        ),
        out_unit="day",
    )


def gd4(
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
    """Growing degree days (sum of Tmean > 4 C).

    GD4: Growing degree days (sum of Tmean > 4 C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.GD4,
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
            query="4 degree_Celsius",
        ),
        out_unit="degree_Celsius day",
    )


def fd(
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
    """Number of Frost Days (Tmin < 0C).

    FD: Number of Frost Days (Tmin < 0C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.FD,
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


def cfd(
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
    """Maximum number of consecutive frost days (Tmin < 0 C).

    CFD: Maximum number of consecutive frost days (Tmin < 0 C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.CFD,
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
            query="< 0 degree_Celsius",
        ),
        out_unit="day",
    )


def hd17(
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
    """Heating degree days (sum of Tmean < 17 C).

    HD17: Heating degree days (sum of Tmean < 17 C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.HD17,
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


def id(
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
    """Number of sharp Ice Days (Tmax < 0C).

    ID: Number of sharp Ice Days (Tmax < 0C).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.ID,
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


def tg10p(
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
    """Days when Tmean < 10th percentile.

    TG10p: Days when Tmean < 10th percentile.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TG10P,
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


def tn10p(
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
    """Days when Tmin < 10th percentile.

    TN10p: Days when Tmin < 10th percentile.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TN10P,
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


def tx10p(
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
    """Days when Tmax < 10th percentile.

    TX10p: Days when Tmax < 10th percentile.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TX10P,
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


def txn(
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
    """Minimum daily maximum temperature.

    TXn: Minimum daily maximum temperature.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TXN,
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


def tnn(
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
    """Minimum daily minimum temperature.

    TNn: Minimum daily minimum temperature.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.TNN,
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


def csdi(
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
    split_runs_at_period_boundary: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Cold-spell duration index (days).

    CSDI: Cold-spell duration index (days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.CSDI,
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
        split_runs_at_period_boundary=split_runs_at_period_boundary,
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
    run_index: str | None = None,
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    split_runs_at_period_boundary: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """Maximum consecutive dry days (Precip < 1mm).

    CDD: Maximum consecutive dry days (Precip < 1mm).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.CDD,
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


def prcptot(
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
    """Total precipitation during Wet Days.

    PRCPTOT: Total precipitation during Wet Days.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.PRCPTOT,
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
        out_unit="mm",
    )


def rr1(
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
    """Number of Wet Days (precip >= 1 mm).

    RR1: Number of Wet Days (precip >= 1 mm).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.RR1,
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


def sdii(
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
    """Average precipitation during Wet Days (SDII).

    SDII: Average precipitation during Wet Days (SDII).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SDII,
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


def cwd(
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
    """Maximum consecutive wet days (Precip >= 1mm).

    CWD: Maximum consecutive wet days (Precip >= 1mm).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.CWD,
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
    """Precipitation sum (mm).

    RR: Precipitation sum (mm).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.RR,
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


def r10mm(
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
    """Number of heavy precipitation days (Precip >=10mm).

    R10mm: Number of heavy precipitation days (Precip >=10mm).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R10MM,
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
            query=">= 10 mm/day",
        ),
        out_unit="day",
    )


def r20mm(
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
    """Number of very heavy precipitation days (Precip >= 20mm).

    R20mm: Number of very heavy precipitation days (Precip >= 20mm).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R20MM,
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


def rx1day(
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
    """Maximum 1-day total precipitation.

    RX1day: Maximum 1-day total precipitation.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.RX1DAY,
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


def rx5day(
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
    """Maximum 5-day total precipitation.

    RX5day: Maximum 5-day total precipitation.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.RX5DAY,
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


def r75p(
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
    """Days with RR > 75th percentile of daily amounts (moderate wet days).

    R75p: Days with RR > 75th percentile of daily amounts (moderate wet days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R75P,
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
        out_unit="day",
    )


def r75ptot(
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
    """Precipitation fraction due to moderate wet days (> 75th percentile).

    R75pTOT: Precipitation fraction due to moderate wet days (> 75th percentile).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R75PTOT,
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
        out_unit="%",
    )


def r95p(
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
    """Days with RR > 95th percentile of daily amounts (very wet days).

    R95p: Days with RR > 95th percentile of daily amounts (very wet days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R95P,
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
        out_unit="day",
    )


def r95ptot(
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
    """Precipitation fraction due to very wet days (> 95th percentile).

    R95pTOT: Precipitation fraction due to very wet days (> 95th percentile).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R95PTOT,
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
        out_unit="%",
    )


def r99p(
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
    """Days with RR > 99th percentile of daily amounts (extremely wet days).

    R99p: Days with RR > 99th percentile of daily amounts (extremely wet days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R99P,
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
        out_unit="day",
    )


def r99ptot(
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
    """Precipitation fraction due to extremely wet days (> 99th percentile).

    R99pTOT: Precipitation fraction due to extremely wet days (> 99th percentile).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.R99PTOT,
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
        out_unit="%",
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
    """Mean of daily snow depth.

    SD: Mean of daily snow depth.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SD,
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
        out_unit="cm",
    )


def sd1(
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
    """Snow days (SD >= 1 cm).

    SD1: Snow days (SD >= 1 cm).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SD1,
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
            query=">= 1 cm",
        ),
        out_unit="day",
    )


def sd5cm(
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
    """Number of days with snow depth >= 5 cm.

    SD5cm: Number of days with snow depth >= 5 cm.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SD5CM,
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
            query=">= 5 cm",
        ),
        out_unit="day",
    )


def sd50cm(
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
    """Number of days with snow depth >= 50 cm.

    SD50cm: Number of days with snow depth >= 50 cm.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SD50CM,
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
            query=">= 50 cm",
        ),
        out_unit="day",
    )


def cd(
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
    """Days with TG < 25th percentile of daily mean temperature and RR < 25th percentile of wet-day precipitation (RR >= 1 mm) (cold/dry days).

    CD: Days with TG < 25th percentile of daily mean temperature and RR < 25th percentile of wet-day precipitation (RR >= 1 mm) (cold/dry days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``CD`` counts the days when the temperature and the precipitation
       are both beyond their percentile. The first name is the daily mean
       temperature (``TG``), the second name is the daily precipitation (``pr``),
       for example ``icclim.cd(ds, var_name=["tas", "pr"],
       base_period_time_range=["1961-01-01", "1990-12-31"])``. The two variables are
       not interchangeable: with the names in the other order, the temperature is
       compared with a precipitation threshold, which fails on the units.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.CD,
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
        threshold=[
        build_threshold(
            query="< 25 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        build_threshold(
            query="< 25 period_per",
            threshold_min_value="1 millimeter / day",
        )
    ],
        out_unit="day",
    )


def cw(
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
    """Days with TG < 25th percentile of daily mean temperature and RR > 75th percentile of wet-day precipitation (RR >= 1 mm) (cold/wet days).

    CW: Days with TG < 25th percentile of daily mean temperature and RR > 75th percentile of wet-day precipitation (RR >= 1 mm) (cold/wet days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``CW`` counts the days when the temperature and the precipitation
       are both beyond their percentile. The first name is the daily mean
       temperature (``TG``), the second name is the daily precipitation (``pr``),
       for example ``icclim.cw(ds, var_name=["tas", "pr"],
       base_period_time_range=["1961-01-01", "1990-12-31"])``. The two variables are
       not interchangeable: with the names in the other order, the temperature is
       compared with a precipitation threshold, which fails on the units.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.CW,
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
        threshold=[
        build_threshold(
            query="< 25 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        build_threshold(
            query="> 75 period_per",
            threshold_min_value="1 millimeter / day",
        )
    ],
        out_unit="day",
    )


def wd(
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
    """Days with TG > 75th percentile of daily mean temperature and RR < 25th percentile of wet-day precipitation (RR >= 1 mm) (warm/dry days).

    WD: Days with TG > 75th percentile of daily mean temperature and RR < 25th percentile of wet-day precipitation (RR >= 1 mm) (warm/dry days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``WD`` counts the days when the temperature and the precipitation
       are both beyond their percentile. The first name is the daily mean
       temperature (``TG``), the second name is the daily precipitation (``pr``),
       for example ``icclim.wd(ds, var_name=["tas", "pr"],
       base_period_time_range=["1961-01-01", "1990-12-31"])``. The two variables are
       not interchangeable: with the names in the other order, the temperature is
       compared with a precipitation threshold, which fails on the units.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.WD,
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
        threshold=[
        build_threshold(
            query="> 75 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        build_threshold(
            query="< 25 period_per",
            threshold_min_value="1 millimeter / day",
        )
    ],
        out_unit="day",
    )


def ww(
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
    """Days with TG > 75th percentile of daily mean temperature and RR > 75th percentile of wet-day precipitation (RR >= 1 mm) (warm/wet days).

    WW: Days with TG > 75th percentile of daily mean temperature and RR > 75th percentile of wet-day precipitation (RR >= 1 mm) (warm/wet days).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    .. note::
       ``var_name`` is positional: the order of its names is the order of the
       formula. ``WW`` counts the days when the temperature and the precipitation
       are both beyond their percentile. The first name is the daily mean
       temperature (``TG``), the second name is the daily precipitation (``pr``),
       for example ``icclim.ww(ds, var_name=["tas", "pr"],
       base_period_time_range=["1961-01-01", "1990-12-31"])``. The two variables are
       not interchangeable: with the names in the other order, the temperature is
       compared with a precipitation threshold, which fails on the units.

    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.WW,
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
        threshold=[
        build_threshold(
            query="> 75 doy_per",
            doy_window_width=5,
            only_leap_years=only_leap_years,
            interpolation=interpolation,
            reference_period=base_period_time_range,
        ),
        build_threshold(
            query="> 75 period_per",
            threshold_min_value="1 millimeter / day",
        )
    ],
        out_unit="day",
    )


def fxx(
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
    """Maximum value of daily maximum wind gust.

    FXx: Maximum value of daily maximum wind gust.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.FXX,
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
        out_unit="m s-1",
    )


def fg6bft(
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
    """Days with daily averaged wind ≥ 6 Bft (10.8 m s-1).

    FG6Bft: Days with daily averaged wind ≥ 6 Bft (10.8 m s-1).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.FG6BFT,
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
            query=">= 10.8 m s-1",
        ),
        out_unit="day",
    )


def fgcalm(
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
    """Calm days, days with daily averaged wind <= 2 m s-1.

    FGcalm: Calm days, days with daily averaged wind <= 2 m s-1.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.FGCALM,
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
            query="<= 2 m s-1",
        ),
        out_unit="day",
    )


def fg(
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
    """Mean of daily mean wind strength.

    FG: Mean of daily mean wind strength.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.FG,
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
        out_unit="m s-1",
    )


def ddnorth(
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
    """Days with northerly winds (DD > 315° or DD ≤ 45°).

    DDnorth: Days with northerly winds (DD > 315° or DD ≤ 45°).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.DDNORTH,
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
            query="> 315 degree OR <= 45 degree",
        ),
        out_unit="day",
    )


def ddeast(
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
    """Days with easterly winds (45° < DD <= 135°).

    DDeast: Days with easterly winds (45° < DD <= 135°).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.DDEAST,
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
            query="> 45 degree AND <= 135 degree",
        ),
        out_unit="day",
    )


def ddsouth(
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
    """Days with southerly winds (135° < DD <= 225°).

    DDsouth: Days with southerly winds (135° < DD <= 225°).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.DDSOUTH,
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
            query="> 135 degree AND <= 225 degree",
        ),
        out_unit="day",
    )


def ddwest(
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
    """Days with westerly winds (225° < DD <= 315°).

    DDwest: Days with westerly winds (225° < DD <= 315°).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.DDWEST,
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
            query="> 225 degree AND <= 315 degree",
        ),
        out_unit="day",
    )


def gsl(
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
    """Growing season length.

    GSL: Growing season length.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.GSL,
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


def spi6(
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
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """6-Month Standardized Precipitation Index.

    SPI6: 6-Month Standardized Precipitation Index.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SPI6,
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
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="",
    )


def spi3(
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
    run_index: str | None = "first",
    allow_partial_seasons: bool | Literal['start', 'end'] | None = None,
    completeness: CompletenessLike = None,
    allow_missing_periods: bool | None = None,
    allow_partial_final_period: bool = False,
    aggregation_frequency: str | None = "daily",
    aggregation_min_valid_fraction: float = 1.0,
) -> Dataset:
    """3-Month Standardized Precipitation Index.

    SPI3: 3-Month Standardized Precipitation Index.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SPI3,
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
        run_index=run_index,
        allow_partial_seasons=allow_partial_seasons,
        completeness=completeness,
        allow_missing_periods=allow_missing_periods,
        allow_partial_final_period=allow_partial_final_period,
        aggregation_frequency=aggregation_frequency,
        aggregation_min_valid_fraction=aggregation_min_valid_fraction,
        out_unit="",
    )


def pp(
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
    """Mean of daily sea level pressure (hPa).

    PP: Mean of daily sea level pressure (hPa).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.PP,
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
        out_unit="hPa",
    )


def ss(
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
    """Sunshine duration (hours).

    SS: Sunshine duration (hours).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.SS,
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
        out_unit="hours",
    )


def rh(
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
    """Mean of daily relative humidity (%).

    RH: Mean of daily relative humidity (%).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.RH,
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
        out_unit="%",
    )


def hi(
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
    """Huglin Index (degree_Celsius day): sum from 1 April to 30 September of ((TG - 10) + (TX - 10)) / 2 * K, K being the daylength coefficient of the latitude (1.00 up to 40 N, 1.02 up to 42 N, 1.03 up to 44 N, 1.04 up to 46 N, 1.05 up to 48 N and 1.06 up to 50 N; each band includes its upper boundary). The index is defined for the northern hemisphere only: the result is missing at latitudes below 0 (southern hemisphere) and above 50 degrees north.

    HI: Huglin Index (degree_Celsius day): sum from 1 April to 30 September of ((TG - 10) + (TX - 10)) / 2 * K, K being the daylength coefficient of the latitude (1.00 up to 40 N, 1.02 up to 42 N, 1.03 up to 44 N, 1.04 up to 46 N, 1.05 up to 48 N and 1.06 up to 50 N; each band includes its upper boundary). The index is defined for the northern hemisphere only: the result is missing at latitudes below 0 (southern hemisphere) and above 50 degrees north.
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.HI,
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
        out_unit="degree_Celsius day",
    )


def bedd(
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
    """Biologically Effective Degree Days (degree_Celsius day): sum from 1 April to 30 September of min(max((TX + TN) / 2 - 10, 0), 9).

    BEDD: Biologically Effective Degree Days (degree_Celsius day): sum from 1 April to 30 September of min(max((TX + TN) / 2 - 10, 0), 9).
    Source: ECA&D, Algorithm Theoretical Basis Document (ATBD) v11.

    
    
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
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415
    return icclim.index(
        index_name=EcadIndexRegistry.BEDD,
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
        out_unit="degree_Celsius day",
    )
