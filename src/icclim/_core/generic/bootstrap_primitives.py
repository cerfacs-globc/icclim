"""Reusable threshold and indexing helpers for percentile bootstrap.

These helpers keep bootstrap workflow steps visible in domain language:

1. build the reference sample used by bootstrap;
2. build the temporal indexing needed by bootstrap kernels;
3. let family-specific implementations focus on their own reducer logic.
"""

from __future__ import annotations

import warnings
from dataclasses import dataclass
from typing import TYPE_CHECKING, Protocol

import numpy as np
import pandas as pd

if TYPE_CHECKING:
    from xarray import DataArray

    from icclim._core.generic.threshold.percentile import PercentileThreshold


class BootstrapTimeAxis(Protocol):
    year: np.ndarray
    dayofyear: np.ndarray
    month: np.ndarray
    day: np.ndarray

    def __len__(self) -> int: ...

    def __getitem__(self, key: object) -> BootstrapTimeAxis: ...


LEAP_YEAR_DAY_COUNT = 366
NON_LEAP_YEAR_DAY_COUNT = 365
MIN_COMPLETE_BOOTSTRAP_EPOCH = 360
PREFERRED_BOOTSTRAP_TIME_LOAD_BLOCK = 365


@dataclass(frozen=True)
class BootstrapReferenceSample:
    """Reference-period data prepared for bootstrap threshold generation."""

    study: DataArray
    climatology_bounds: tuple[str, str]
    reference_sample: DataArray
    filtered_reference_sample: DataArray
    threshold_floor_in_reference_units: float | None


@dataclass(frozen=True)
class BootstrapTemporalIndexing:
    """Year and resampling indexes shared by bootstrap implementations."""

    reference_year_indices: dict[object, np.ndarray]
    study_year_indices: dict[object, np.ndarray]
    output_group_indices: list[np.ndarray]
    output_group_labels: list[object]
    output_groups_cross_bootstrap_epochs: bool
    study_year_starts: np.ndarray
    study_year_lengths: np.ndarray
    output_starts: np.ndarray
    output_lengths: np.ndarray
    output_years: np.ndarray
    bootstrap_years: np.ndarray
    year_group_starts: np.ndarray
    year_group_stops: np.ndarray
    year_max_day_of_years: np.ndarray
    year_to_reference_index: np.ndarray
    study_day_of_years: np.ndarray
    sample_indices_by_day_of_year: np.ndarray
    reference_index_year: np.ndarray
    reference_index_position: np.ndarray
    substitute_alignment: np.ndarray


@dataclass(frozen=True)
class BootstrapArrayInputs:
    """Flattened arrays shared by optimized bootstrap kernels."""

    flat_study: np.ndarray
    flat_reference_raw: np.ndarray
    flat_reference_filtered: np.ndarray
    spatial_shape: tuple[int, ...]


@dataclass(frozen=True)
class BootstrapPreparedInputs:
    """Prepared bootstrap arrays and indexes shared across reducers."""

    reference_sample: BootstrapReferenceSample
    temporal_indexing: BootstrapTemporalIndexing
    array_inputs: BootstrapArrayInputs


def build_bootstrap_output(
    *,
    flat_result: np.ndarray,
    reference_sample: BootstrapReferenceSample,
    temporal_indexing: BootstrapTemporalIndexing,
    spatial_shape: tuple[int, ...],
    units: str,
) -> DataArray:
    """Rebuild an xarray result from bootstrap kernel output."""
    import xarray as xr  # noqa: PLC0415

    data = flat_result.reshape(
        (len(temporal_indexing.output_group_labels), *spatial_shape)
    )
    output = xr.DataArray(
        data,
        dims=reference_sample.study.dims,
        coords={
            "time": temporal_indexing.output_group_labels,
            **{
                coord: reference_sample.study.coords[coord]
                for coord in reference_sample.study.dims
                if coord != "time"
            },
        },
        attrs={
            "units": units,
            "climatology_bounds": reference_sample.climatology_bounds,
        },
    )
    for coord in reference_sample.study.coords:
        if (
            coord not in output.coords
            and "time" not in reference_sample.study[coord].dims
        ):
            output = output.assign_coords({coord: reference_sample.study[coord]})
    return output


def build_bootstrap_reference_sample(
    study: DataArray,
    threshold: PercentileThreshold,
    *,
    prefer_file_reopen: bool = False,
) -> BootstrapReferenceSample:
    """Load and prepare the reference-period sample for bootstrap."""
    loaded_study = _materialize_bootstrap_study(
        study,
        prefer_file_reopen=prefer_file_reopen,
    )
    climatology_bounds = threshold.climatology_bounds(loaded_study)
    reference_sample = loaded_study.sel(time=slice(*climatology_bounds))
    sample_years = threshold.bootstrap_sample_years(loaded_study)
    if sample_years is not None:
        # only_leap_years: the replicates are built from the leap years of the base
        reference_sample = reference_sample.sel(
            time=reference_sample.time.dt.year.isin(sample_years)
        )
    threshold_floor = _threshold_min_value_in_reference_units(
        threshold,
        reference_sample,
    )
    filtered_reference_sample = reference_sample
    if threshold_floor is not None:
        filtered_reference_sample = reference_sample.where(
            reference_sample >= threshold_floor,
            np.nan,
        )
    return BootstrapReferenceSample(
        study=loaded_study,
        climatology_bounds=climatology_bounds,
        reference_sample=reference_sample,
        filtered_reference_sample=filtered_reference_sample,
        threshold_floor_in_reference_units=threshold_floor,
    )


def materialize_bootstrap_study(
    study: DataArray,
    *,
    prefer_file_reopen: bool = False,
) -> DataArray:
    """Load study data through the internal bootstrap materialization path."""
    return _materialize_bootstrap_study(
        study,
        prefer_file_reopen=prefer_file_reopen,
    )


def _materialize_bootstrap_study(
    study: DataArray,
    *,
    prefer_file_reopen: bool = False,
) -> DataArray:
    """Load study data through a stable internal bootstrap layout."""
    normalized = study.transpose("time", ...)
    if not prefer_file_reopen or not hasattr(normalized.data, "chunks"):
        return normalized.load()
    reopened = _reopen_file_backed_study(normalized)
    if reopened is not None:
        return reopened.load()
    return normalized.load()


def _block_slices(
    *,
    size: int,
    preferred_block_size: int,
) -> list[slice]:
    block_size = min(size, preferred_block_size)
    return [
        slice(start, min(size, start + block_size))
        for start in range(0, size, block_size)
    ]


def _day_of_year(time: pd.Index) -> np.ndarray | pd.Index:
    """
    Day of the year of a time index.

    ``DatetimeIndex.dayofyear`` is deprecated since pandas 3.1, ``day_of_year`` exists
    on every supported pandas. A ``CFTimeIndex`` only has ``dayofyear`` before xarray
    2026.9 (and it is not deprecated there).
    """
    if isinstance(time, pd.DatetimeIndex):
        return time.day_of_year
    return time.dayofyear


def _preferred_spatial_block_sizes(study: DataArray) -> dict[str, int]:
    preferred_chunks = study.encoding.get("preferred_chunks")
    if not isinstance(preferred_chunks, dict):
        return {}
    return {
        dim: min(study.sizes[dim], int(preferred_chunks[dim]))
        for dim in study.dims
        if dim != "time" and dim in preferred_chunks
    }


def _reopen_file_backed_study(study: DataArray) -> DataArray | None:
    source_files, variable_name = _file_backed_bootstrap_sources(study)
    if not source_files or variable_name is None:
        return None
    import xarray as xr  # noqa: PLC0415

    with warnings.catch_warnings():
        # The chunks of the re-open are chosen for the bootstrap tiles, not for the
        # layout of the files: when they do not line up with the stored chunks xarray
        # warns, and the user cannot act on it. Only this message is ignored.
        warnings.filterwarnings(
            "ignore",
            message="The specified chunks separate the stored chunks",
            category=UserWarning,
        )
        # data_vars and compat are the current defaults of xarray, given explicitly so
        # that xarray does not warn about the change of these defaults.
        reopened = xr.open_mfdataset(
            source_files,
            combine="by_coords",
            chunks=_bootstrap_reopen_chunks(study),
            data_vars="all",
            compat="no_conflicts",
        )[variable_name]
    selection = _selection_for_reopened_study(reopened, study)
    if selection:
        reopened = reopened.sel(selection)
    reopened = reopened.transpose(*study.dims)
    if any(reopened.sizes[dim] != study.sizes[dim] for dim in study.dims):
        return None
    reopened = reopened.assign_coords(
        {dim: study.coords[dim] for dim in study.dims if dim in study.coords}
    )
    reopened.attrs = dict(study.attrs)
    return reopened


def _bootstrap_reopen_chunks(study: DataArray) -> dict[str, int]:
    chunks = {"time": min(study.sizes["time"], PREFERRED_BOOTSTRAP_TIME_LOAD_BLOCK)}
    chunks.update(_preferred_spatial_block_sizes(study))
    return chunks


def _selection_for_reopened_study(
    reopened: DataArray,
    study: DataArray,
) -> dict[str, object]:
    selection: dict[str, object] = {}
    for dim in study.dims:
        if dim not in reopened.dims:
            continue
        if dim == "time":
            if study.sizes["time"] == reopened.sizes["time"]:
                continue
            selection[dim] = slice(
                str(study[dim].values[0]),
                str(study[dim].values[-1]),
            )
            continue
        selection[dim] = study.indexes[dim]
    return selection


def _file_backed_bootstrap_sources(
    study: DataArray,
) -> tuple[list[str], str | None]:
    dask_graph = getattr(getattr(study, "data", None), "dask", None)
    if dask_graph is None:
        return [], None
    source_files: list[str] = []
    variable_name: str | None = None
    for layer_name, layer in dask_graph.layers.items():
        if not layer_name.startswith("original-open_dataset-"):
            continue
        _, layer_value = next(iter(layer.items()))
        wrapper = _unwrap_file_backed_array_wrapper(layer_value)
        if wrapper is None or not hasattr(wrapper, "datastore"):
            return [], None
        file_path = getattr(wrapper.datastore, "_filename", None)
        current_variable_name = getattr(wrapper, "variable_name", None)
        if file_path is None or current_variable_name is None:
            return [], None
        if variable_name is None:
            variable_name = str(current_variable_name)
        elif variable_name != str(current_variable_name):
            return [], None
        source_files.append(str(file_path))
    return source_files, variable_name


def _unwrap_file_backed_array_wrapper(obj: object) -> object | None:
    current = obj
    for _ in range(12):
        if hasattr(current, "datastore") and hasattr(current, "variable_name"):
            return current
        if not hasattr(current, "array"):
            break
        current = current.array
    return None


def build_bootstrap_array_inputs(
    reference_sample: BootstrapReferenceSample,
    *,
    dtype: np.dtype = np.float64,
) -> BootstrapArrayInputs:
    """Build flattened arrays consumed by optimized bootstrap kernels."""
    study = reference_sample.study.transpose("time", ...)
    reference_raw = reference_sample.reference_sample.transpose("time", ...)
    reference_filtered = reference_sample.filtered_reference_sample.transpose(
        "time", ...
    )
    return BootstrapArrayInputs(
        flat_study=np.asarray(study.data, dtype=dtype).reshape(
            study.sizes["time"],
            -1,
        ),
        flat_reference_raw=np.asarray(reference_raw.data, dtype=dtype).reshape(
            reference_raw.sizes["time"],
            -1,
        ),
        flat_reference_filtered=np.asarray(
            reference_filtered.data,
            dtype=dtype,
        ).reshape(
            reference_filtered.sizes["time"],
            -1,
        ),
        spatial_shape=study.shape[1:],
    )


def build_bootstrap_prepared_inputs(
    study: DataArray,
    threshold: PercentileThreshold,
    freq: str,
    *,
    dtype: np.dtype = np.float32,
    prefer_file_reopen: bool = False,
) -> BootstrapPreparedInputs:
    """Build the reusable study arrays and indexes for optimized bootstrap."""
    reference_sample = build_bootstrap_reference_sample(
        study,
        threshold,
        prefer_file_reopen=prefer_file_reopen,
    )
    temporal_indexing = build_bootstrap_temporal_indexing(
        reference_sample.study,
        reference_sample.reference_sample,
        freq,
        doy_window_width=threshold.doy_window_width,
    )
    array_inputs = build_bootstrap_array_inputs(reference_sample, dtype=dtype)
    return BootstrapPreparedInputs(
        reference_sample=reference_sample,
        temporal_indexing=temporal_indexing,
        array_inputs=array_inputs,
    )


def build_bootstrap_temporal_indexing(
    study: DataArray,
    reference_sample: DataArray,
    freq: str,
    *,
    doy_window_width: int,
) -> BootstrapTemporalIndexing:
    """Build bootstrap-epoch and output-group indexes shared by kernels."""
    study_time = study.indexes["time"]
    reference_time = reference_sample.indexes["time"]
    bootstrap_freq = bootstrap_resample_frequency(freq)
    if bootstrap_freq in {"YS", "YE"}:
        reference_year_indices = indices_by_resample_group(
            reference_sample,
            bootstrap_freq,
        )
        study_year_indices = indices_by_resample_group(study, bootstrap_freq)
    else:
        reference_year_indices = indices_by_year(reference_time)
        study_year_indices = indices_by_year(study_time)
    reference_labels = list(reference_year_indices)
    study_labels = list(study_year_indices)
    grouped_output_indices = indices_by_resample_group(study, freq)
    output_group_labels = list(grouped_output_indices)
    output_group_indices = list(grouped_output_indices.values())
    time_epoch_indices = np.empty(len(study_time), dtype=np.int64)
    for epoch_i, indices in enumerate(study_year_indices.values()):
        time_epoch_indices[indices] = epoch_i
    output_epoch_indices = np.asarray(
        [time_epoch_indices[indices[0]] for indices in output_group_indices],
        dtype=np.int64,
    )
    output_groups_cross_bootstrap_epochs = any(
        np.unique(time_epoch_indices[indices]).size > 1
        for indices in output_group_indices
    )
    output_years = np.asarray(
        [int(study_time[indices[0]].year) for indices in output_group_indices],
        dtype=np.int64,
    )
    bootstrap_years = np.asarray(
        [int(study_time[indices[0]].year) for indices in study_year_indices.values()],
        dtype=np.int64,
    )
    study_year_starts = np.asarray(
        [indices[0] for indices in study_year_indices.values()],
        dtype=np.int64,
    )
    study_year_lengths = np.asarray(
        [len(indices) for indices in study_year_indices.values()],
        dtype=np.int64,
    )
    output_starts = np.asarray(
        [indices[0] for indices in output_group_indices],
        dtype=np.int64,
    )
    output_lengths = np.asarray(
        [len(indices) for indices in output_group_indices],
        dtype=np.int64,
    )
    source_max_day_of_year = int(_day_of_year(reference_time).max())
    study_year_max_day_of_year = [
        source_max_day_of_year
        if source_max_day_of_year == LEAP_YEAR_DAY_COUNT
        else max_day_of_year_for_times(study_time[indices])
        for indices in study_year_indices.values()
    ]
    year_group_starts, year_group_stops = group_bounds_by_year(
        output_epoch_indices,
        np.arange(len(study_year_indices), dtype=np.int64),
    )
    year_max_day_of_years = np.asarray(
        study_year_max_day_of_year,
        dtype=np.int64,
    )
    overlap_years = {int(year) for year in np.unique(reference_time.year)}
    year_to_reference_index = np.asarray(
        [
            reference_labels.index(label)
            if label in reference_year_indices
            and resample_label_year(label) in overlap_years
            else -1
            for label in study_labels
        ],
        dtype=np.int64,
    )
    sample_indices_by_day_of_year = rolling_sample_index_matrix(
        reference_time,
        window=doy_window_width,
    )
    reference_index_year, reference_index_position = ref_index_year_and_position(
        reference_year_indices,
        len(reference_time),
    )
    substitute_alignment = substitute_alignment_matrix(
        reference_time,
        reference_year_indices,
    )
    return BootstrapTemporalIndexing(
        reference_year_indices=reference_year_indices,
        study_year_indices=study_year_indices,
        output_group_indices=output_group_indices,
        output_group_labels=output_group_labels,
        output_groups_cross_bootstrap_epochs=output_groups_cross_bootstrap_epochs,
        study_year_starts=study_year_starts,
        study_year_lengths=study_year_lengths,
        output_starts=output_starts,
        output_lengths=output_lengths,
        output_years=output_years,
        bootstrap_years=bootstrap_years,
        year_group_starts=year_group_starts,
        year_group_stops=year_group_stops,
        year_max_day_of_years=year_max_day_of_years,
        year_to_reference_index=year_to_reference_index,
        study_day_of_years=np.asarray(_day_of_year(study_time), dtype=np.int64),
        sample_indices_by_day_of_year=sample_indices_by_day_of_year,
        reference_index_year=reference_index_year,
        reference_index_position=reference_index_position,
        substitute_alignment=substitute_alignment,
    )


def indices_by_year(time: BootstrapTimeAxis) -> dict[int, np.ndarray]:
    return {int(year): np.where(time.year == year)[0] for year in np.unique(time.year)}


def bootstrap_resample_frequency(freq: str) -> str:
    """Return the anchored annual grouping used by percentile bootstrap."""
    from xclim.core.calendar import parse_offset  # noqa: PLC0415

    _, base, start_anchor, anchor = parse_offset(freq)
    bootstrap_freq = "YS" if start_anchor else "YE"
    if base in {"A", "Y", "Q"} and anchor is not None:
        bootstrap_freq = f"{bootstrap_freq}-{anchor}"
    return bootstrap_freq


def resample_label_year(label: object) -> int:
    """Extract the reference year used by xclim for a resample label."""
    if hasattr(label, "year"):
        return int(label.year)
    if isinstance(label, np.datetime64):
        return int(np.datetime_as_string(label, unit="Y"))
    return int(str(label)[:4])


def max_day_of_year_for_times(time: BootstrapTimeAxis) -> int:
    """Return the complete calendar-year length for a time subset."""
    import calendar  # noqa: PLC0415

    calendar_name = getattr(time, "calendar", None)
    if calendar_name == "360_day":
        return 360
    if calendar_name in {"365_day", "noleap"}:
        return 365
    if calendar_name in {"366_day", "all_leap"}:
        return LEAP_YEAR_DAY_COUNT
    return (
        LEAP_YEAR_DAY_COUNT
        if any(calendar.isleap(int(year)) for year in np.unique(time.year))
        else 365
    )


def indices_by_resample_group(
    da: DataArray,
    freq: str,
) -> dict[object, np.ndarray]:
    groups = da.resample(time=freq).groups
    out: dict[object, np.ndarray] = {}
    for label, indexer in groups.items():
        if isinstance(indexer, slice):
            start = 0 if indexer.start is None else indexer.start
            stop = da.sizes["time"] if indexer.stop is None else indexer.stop
            step = 1 if indexer.step is None else indexer.step
            indices = np.arange(start, stop, step, dtype=np.int64)
        else:
            indices = np.asarray(indexer, dtype=np.int64)
        out[label] = indices
    return out


def indices_by_epoch_resample_group(
    da: DataArray,
    epoch_indices: dict[object, np.ndarray],
    freq: str,
) -> tuple[list[object], list[np.ndarray], np.ndarray]:
    """Build output groups independently inside each bootstrap epoch."""
    labels: list[object] = []
    groups: list[np.ndarray] = []
    group_epochs: list[int] = []
    for epoch_i, indices in enumerate(epoch_indices.values()):
        epoch = da.isel(time=indices)
        for label, local_indices in indices_by_resample_group(epoch, freq).items():
            labels.append(label)
            groups.append(indices[local_indices])
            group_epochs.append(epoch_i)
    return labels, groups, np.asarray(group_epochs, dtype=np.int64)


def group_bounds_by_year(
    output_years: np.ndarray,
    bootstrap_years: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    starts = np.empty(len(bootstrap_years), dtype=np.int64)
    stops = np.empty(len(bootstrap_years), dtype=np.int64)
    for i, year in enumerate(bootstrap_years):
        group_indices = np.where(output_years == year)[0]
        if group_indices.size == 0:
            starts[i] = 0
            stops[i] = 0
            continue
        starts[i] = int(group_indices[0])
        stops[i] = int(group_indices[-1]) + 1
    return starts, stops


def rolling_sample_index_matrix(
    time: BootstrapTimeAxis,
    *,
    window: int,
) -> np.ndarray:
    half_window = window // 2
    calendar = getattr(time, "calendar", None)
    # xclim computes 366-day percentile climatologies from days 1--365, then
    # interpolates that series onto 366 days. Keep the same source-day basis.
    day_count = 360 if calendar == "360_day" else 365
    sample_indices: dict[int, list[int]] = {doy: [] for doy in range(1, day_count + 1)}
    day_of_years = np.asarray(_day_of_year(time), dtype=np.int64)
    for center, day_of_year in enumerate(day_of_years):
        if day_of_year > day_count:
            continue
        window_indices = np.arange(
            center - half_window,
            center + half_window + 1,
        ) % len(time)
        sample_indices[int(day_of_year)].extend(window_indices.tolist())
    max_samples = max(len(indices) for indices in sample_indices.values())
    matrix = np.full((day_count, max_samples), -1, dtype=np.int64)
    for day_of_year, indices in sample_indices.items():
        matrix[day_of_year - 1, : len(indices)] = indices
    return matrix


def ref_index_year_and_position(
    reference_year_indices: dict[object, np.ndarray],
    n_reference_time: int,
) -> tuple[np.ndarray, np.ndarray]:
    index_year = np.full(n_reference_time, -1, dtype=np.int64)
    index_position = np.full(n_reference_time, -1, dtype=np.int64)
    for year_index, indices in enumerate(reference_year_indices.values()):
        index_year[indices] = year_index
        index_position[indices] = np.arange(len(indices), dtype=np.int64)
    return index_year, index_position


def substitute_alignment_matrix(
    reference_time: BootstrapTimeAxis,
    reference_year_indices: dict[object, np.ndarray],
) -> np.ndarray:
    max_year_length = max(len(indices) for indices in reference_year_indices.values())
    n_years = len(reference_year_indices)
    aligned = np.full((n_years, n_years, max_year_length), -1, dtype=np.int64)
    years = list(reference_year_indices)
    for target_index, target_year in enumerate(years):
        target_indices = reference_year_indices[target_year]
        target_time = reference_time[target_indices]
        for substitute_index, substitute_year in enumerate(years):
            substitute_indices = reference_year_indices[substitute_year]
            aligned[target_index, substitute_index, : len(target_indices)] = (
                substitute_indices_aligned_to_target(
                    target_time,
                    reference_time[substitute_indices],
                    substitute_indices,
                    target_indices=target_indices,
                )
            )
    return aligned


def substitute_indices_aligned_to_target(
    target_time: BootstrapTimeAxis,
    substitute_time: BootstrapTimeAxis,
    substitute_indices: np.ndarray,
    *,
    target_indices: np.ndarray | None = None,
) -> np.ndarray:
    if (
        target_indices is not None
        and len(substitute_time) < MIN_COMPLETE_BOOTSTRAP_EPOCH
        and len(substitute_time) < len(target_time)
    ):
        return target_indices
    if len(target_time) == len(substitute_time):
        return substitute_indices
    if target_indices is not None and len(target_time) < NON_LEAP_YEAR_DAY_COUNT:
        return substitute_indices[: len(target_time)]
    substitute_by_month_day = {
        (int(month), int(day)): int(index)
        for month, day, index in zip(
            substitute_time.month,
            substitute_time.day,
            substitute_indices,
            strict=True,
        )
    }
    return np.asarray(
        [
            substitute_by_month_day.get((int(month), int(day)), -1)
            for month, day in zip(target_time.month, target_time.day, strict=True)
        ],
        dtype=np.int64,
    )


def _threshold_min_value_in_reference_units(
    threshold: PercentileThreshold,
    reference_sample: DataArray,
) -> float | None:
    if threshold.threshold_min_value is None:
        return None
    from xclim.core.units import convert_units_to  # noqa: PLC0415

    converted = convert_units_to(
        threshold.threshold_min_value,
        reference_sample,
        context="hydro",
    )
    if hasattr(converted, "magnitude"):
        return float(converted.magnitude)
    return float(converted)
