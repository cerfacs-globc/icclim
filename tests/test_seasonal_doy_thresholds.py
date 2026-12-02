"""The thresholds of the days of the year of the data of a season (issue #756).

With a percentile of the days of the year computed from a base period without a leap
day (365 days of the year), the thresholds were stretched onto the first and last days
of year found in the data when the data only had a season (``select_time(...,
drop=True)``): the first day of MAM got the threshold of day 1 and the last one the
threshold of day 365.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
import xarray as xr

import icclim
from icclim import build_threshold
from icclim._core.generic.threshold.percentile import _resample_doy_exact

pytestmark = pytest.mark.filterwarnings("ignore")

SEASONS = {
    "MAM": [3, 4, 5],
    "JJA": [6, 7, 8],
    "SON": [9, 10, 11],
    "DJF": [12, 1, 2],
}


def _per_equal_to_its_day_of_year() -> xr.DataArray:
    days = np.arange(1, 366)
    return xr.DataArray(
        days.astype("float64"),
        dims="dayofyear",
        coords={"dayofyear": days},
        attrs={"units": "K"},
    )


@pytest.mark.parametrize("season", SEASONS)
def test_resample_doy_gives_each_day_of_a_season_its_own_threshold(season) -> None:
    time = pd.date_range("1994-01-01", "1994-12-31", freq="D")  # not a leap year
    data = xr.DataArray(
        np.zeros(len(time)), dims="time", coords={"time": time}, attrs={"units": "K"}
    )
    data = data.where(data.time.dt.month.isin(SEASONS[season]), drop=True)
    given = _resample_doy_exact(_per_equal_to_its_day_of_year(), data)
    # the threshold of a day is the one of its day of the year
    np.testing.assert_array_equal(given.values, data.time.dt.dayofyear.values)


@pytest.mark.parametrize("season", ["MAM", "JJA", "SON"])
def test_resample_doy_with_leap_years_shifts_by_at_most_two_days(season) -> None:
    # 365 days thresholds are stretched to 366 days when the data has a leap year
    time = pd.date_range("1996-01-01", "1998-12-31", freq="D")
    data = xr.DataArray(
        np.zeros(len(time)), dims="time", coords={"time": time}, attrs={"units": "K"}
    )
    data = data.where(data.time.dt.month.isin(SEASONS[season]), drop=True)
    given = _resample_doy_exact(_per_equal_to_its_day_of_year(), data)
    shift = np.abs(given.values - data.time.dt.dayofyear.values)
    assert shift.max() <= 2


def _ramp_study(first: int, last: int, offset: float) -> xr.Dataset:
    """Daily data equal to ``day of the year + offset``."""
    time = pd.date_range(f"{first}-01-01", f"{last}-12-31", freq="D")
    values = np.asarray(time.dayofyear, dtype="float64") + offset
    return (
        xr.DataArray(
            np.stack([values, values], axis=1),
            dims=("time", "x"),
            coords={"time": time},
            attrs={"units": "degC"},
            name="tasmax",
        )
        .to_dataset()
        .chunk({"time": 365})
    )


def _count(study, slice_mode):
    # the base period, 1990 and 1991, has no leap day and is not in the study period
    ref_a = _ramp_study(1990, 1990, 0.0)
    ref_b = _ramp_study(1991, 1991, 10.0)
    ds = xr.concat([ref_a, ref_b, study], dim="time").chunk({"time": 365})
    threshold = build_threshold(
        "> 90 doy_per",
        reference_period=["1990-01-01", "1991-12-31"],
        doy_window_width=1,
    )
    return (
        icclim.count_occurrences(
            in_files=ds,
            var_name="tasmax",
            threshold=threshold,
            slice_mode=slice_mode,
            time_range=["1997-01-01", "2009-12-31"],
            out_file=None,
            logs_verbosity="SILENT",
        )
        .compute()
        .count_occurrences.transpose("time", ...)
    )


SLICE_MODES = [
    ("MAM", SEASONS["MAM"]),
    ("JJA", SEASONS["JJA"]),
    ("SON", SEASONS["SON"]),
    ("DJF", SEASONS["DJF"]),
]


@pytest.mark.parametrize(("slice_mode", "months"), SLICE_MODES, ids=str)
@pytest.mark.parametrize(("offset", "exceeds"), [(5.0, False), (15.0, True)])
def test_counts_of_a_season_use_the_threshold_of_each_day(
    slice_mode, months, offset, exceeds
) -> None:
    """The thresholds are day + 10 (the 90th percentile of the offsets 0 and 10)."""
    study = _ramp_study(1997, 2009, offset)
    result = _count(study, slice_mode)
    season_days = (
        study.tasmax.isel(x=0)
        .compute()
        .where(study.tasmax.time.dt.month.isin(months), drop=True)
    )
    expected_days = season_days.resample(time=_group_freq(slice_mode)).count()
    expected_days = expected_days.compute()
    expected_days = expected_days.where(expected_days > 0, drop=True)
    values = result.values[:, 0]
    complete = ~np.isnan(values)
    expected = expected_days.values if exceeds else np.zeros(len(expected_days))
    np.testing.assert_array_equal(
        values[complete], expected[complete][: complete.sum()]
    )


def _group_freq(slice_mode: str) -> str:
    return {"MAM": "YS-MAR", "JJA": "YS-JUN", "SON": "YS-SEP", "DJF": "YS-DEC"}[
        slice_mode
    ]
