"""
Reduce sub-daily input data to daily values.

The ECA&D and DCSC indices are defined on daily values. When the input has a time step
finer than one day, the data are reduced to daily values (one value per UTC calendar
day) before anything else is computed, so that the daily code runs unchanged.
"""

from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING

import numpy as np
import pandas as pd

from icclim.exception import InvalidIcclimArgumentError

if TYPE_CHECKING:
    from xarray import DataArray

DAILY_AGGREGATIONS = ("max", "min", "mean", "sum")
TIMESTEP = "timestep"
_ONE_DAY = pd.Timedelta("1D")
_MIN_STEPS_FOR_A_STEP = 2
_TOLERANCE = 1e-9


def validate_aggregation_method(how: str | None) -> str | None:
    """Return the normalized aggregation name or raise if it is unknown."""
    if how is None:
        return None
    normalized = str(how).lower()
    if normalized not in DAILY_AGGREGATIONS:
        msg = (
            f"[icclim] Unknown aggregation_method '{how}'. Expected one of"
            f" {', '.join(repr(x) for x in DAILY_AGGREGATIONS)}."
        )
        raise InvalidIcclimArgumentError(msg)
    return normalized


def validate_min_valid_fraction(fraction: float) -> float:
    """Return the fraction or raise if it is not in ]0, 1]."""
    if not 0 < fraction <= 1:
        msg = (
            "[icclim] aggregation_min_valid_fraction must be in ]0, 1], got"
            f" {fraction!r}."
        )
        raise InvalidIcclimArgumentError(msg)
    return float(fraction)


def source_step(da: DataArray) -> pd.Timedelta | None:
    """Median time step of the data, or None if it cannot be computed."""
    if "time" not in da.coords or da.sizes.get("time", 0) < _MIN_STEPS_FOR_A_STEP:
        return None
    times = da["time"].to_numpy()
    try:
        step = pd.Timedelta(np.median(pd.to_timedelta(np.diff(times))))
    except (TypeError, ValueError):
        return None
    return step if step > pd.Timedelta(0) else None


def is_subdaily_data(da: DataArray) -> bool:
    """Whether the median time step of the data is shorter than one day."""
    step = source_step(da)
    return step is not None and step < _ONE_DAY


def steps_per_day(da: DataArray) -> int:
    """
    Number of time steps in one day, derived from the time step of the data.

    Raises
    ------
    InvalidIcclimArgumentError
        If the step does not divide one day evenly.
    """
    step = source_step(da)
    if step is None:
        msg = "[icclim] Cannot derive the time step of the input data."
        raise InvalidIcclimArgumentError(msg)
    ratio = _ONE_DAY / step
    if abs(ratio - round(ratio)) > _TOLERANCE:
        msg = (
            f"[icclim] The time step of the input data ({step}) does not divide one"
            " day evenly, it cannot be reduced to daily values."
        )
        raise InvalidIcclimArgumentError(msg)
    return round(ratio)


@dataclasses.dataclass(frozen=True)
class AggregationPlan:
    """How the sub-daily data of one variable are reduced before the computation."""

    how: str
    target_frequency: str
    min_valid_fraction: float
    source_step: str
    variable: str = ""

    def describe(self) -> str:
        """One line for the warning, the history and the provenance."""
        return (
            f"{self.variable or 'variable'}: {self.source_step} steps aggregated to"
            f" {self.target_frequency} with method '{self.how}'"
            f" (minimum valid fraction {self.min_valid_fraction:g})"
        )

    def to_dict(self) -> dict[str, str | float]:
        """Structured form for the provenance."""
        return {
            "variable": self.variable,
            "method": self.how,
            "source_time_step": self.source_step,
            "frequency": self.target_frequency,
            "min_valid_fraction": self.min_valid_fraction,
        }


def is_daily_target(freq: str | None) -> bool:
    """Whether ``freq`` is the daily frequency (``daily``, ``day``, ``D``, ``24h``...)."""
    if freq is None:
        return False
    from icclim.frequency import FrequencyRegistry  # noqa: PLC0415

    if freq.strip().lower() in FrequencyRegistry.DAY.accepted_values:
        return True
    try:
        return pd.Timedelta(freq if freq[0].isdigit() else f"1{freq}") == _ONE_DAY
    except ValueError:
        return False


def _target_timedelta(freq: str) -> pd.Timedelta:
    if is_daily_target(freq):
        return _ONE_DAY
    try:
        step = pd.Timedelta(freq if freq[0].isdigit() else f"1{freq}")
    except ValueError as err:
        msg = (
            f"[icclim] Unknown aggregation_frequency '{freq}'. Expected 'daily',"
            " 'timestep' or (generic indices only) a multiple of the time step such as"
            " '6h'."
        )
        raise InvalidIcclimArgumentError(msg) from err
    return step


def aggregate_to_frequency(
    da: DataArray,
    how: str,
    target_frequency: str = "daily",
    min_valid_fraction: float = 1.0,
) -> DataArray:
    """
    Reduce data to one value per period of ``target_frequency``, lazily.

    Parameters
    ----------
    da : DataArray
        Sub-daily data.
    how : str
        ``"max"``, ``"min"``, ``"mean"`` or ``"sum"``.
    target_frequency : str
        A fixed frequency that is a multiple of the time step, ``"daily"`` for the UTC
        calendar day.
    min_valid_fraction : float
        A period with fewer than ``ceil(min_valid_fraction * steps_per_period)`` valid
        steps is NaN. A time step absent from the time axis is not valid. The default,
        1, requires every step.

    Returns
    -------
    DataArray
        Data labelled at the start of each period, same attributes as the input.
    """
    step = source_step(da)
    target = _target_timedelta(target_frequency)
    if step is None or target < step:
        msg = (
            f"[icclim] Cannot reduce data with a time step of {step} to"
            f" '{target_frequency}'."
        )
        raise InvalidIcclimArgumentError(msg)
    ratio = target / step
    if abs(ratio - round(ratio)) > _TOLERANCE:
        msg = (
            f"[icclim] The time step of the input data ({step}) does not divide"
            f" '{target_frequency}' evenly, it cannot be reduced to it."
        )
        raise InvalidIcclimArgumentError(msg)
    n_steps = round(ratio)
    min_count = int(np.ceil(min_valid_fraction * n_steps - 1e-9))
    resample_freq = "1D" if target == _ONE_DAY else target_frequency
    resampled = da.resample(time=resample_freq)
    reduced = getattr(resampled, how)(skipna=True, keep_attrs=True)
    valid = da.notnull().resample(time=resample_freq).sum()
    reduced = reduced.where(valid >= min_count)
    reduced.attrs = dict(da.attrs)
    reduced["time"].attrs = {k: v for k, v in da["time"].attrs.items() if k != "freq"}
    reduced["time"].encoding = dict(da["time"].encoding)
    return reduced


def aggregate_to_daily(
    da: DataArray, how: str, min_valid_fraction: float = 1.0
) -> DataArray:
    """Reduce sub-daily data to one value per UTC calendar day, lazily."""
    return aggregate_to_frequency(da, how, "daily", min_valid_fraction)


def aggregate_with_plan(da: DataArray, plan: AggregationPlan | None) -> DataArray:
    """Apply an aggregation plan, or return the data when there is none."""
    if plan is None:
        return da
    return aggregate_to_frequency(
        da, plan.how, plan.target_frequency, plan.min_valid_fraction
    )


def format_step(step: pd.Timedelta) -> str:
    """Compact text for a time step, for example ``3h``."""
    text = str(pd.tseries.frequencies.to_offset(step).freqstr)
    return text if text[0].isdigit() else f"1{text}"


__all__ = [
    "AggregationPlan",
    "aggregate_to_daily",
    "aggregate_to_frequency",
    "aggregate_with_plan",
    "format_step",
    "is_daily_target",
    "is_subdaily_data",
    "steps_per_day",
    "validate_aggregation_method",
    "validate_min_valid_fraction",
]
