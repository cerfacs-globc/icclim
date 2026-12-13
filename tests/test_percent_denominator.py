"""Regression tests for the denominator of ``out_unit="%"`` (issues #351 and #407).

The denominator of a count in percent is the number of time steps that the period
really contains for the calendar and the frequency of the input data. The expected
values are computed here from a count of time steps, independently of icclim.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
import xarray as xr

import icclim


def _time(start: str, end: str, freq: str = "D", calendar: str = "standard"):
    return xr.date_range(
        start,
        end,
        freq=freq,
        calendar=calendar,
        use_cftime=calendar != "standard",
        inclusive="left",
    )


def _count_percent(
    time,
    exceeding,
    slice_mode,
    *,
    freq: str | None = None,
) -> xr.DataArray:
    """Count the time steps in ``exceeding`` (a boolean mask) as a percentage."""
    values = np.where(exceeding, 300.0, 280.0)
    da = xr.DataArray(
        values,
        dims="time",
        coords={"time": time},
        name="tas",
        attrs={"units": "K"},
    )
    if freq is not None:
        da.time.attrs["freq"] = freq
    result = icclim.count_occurrences(
        in_files=da.to_dataset(),
        var_name="tas",
        threshold="> 290 K",
        slice_mode=slice_mode,
        out_unit="%",
        allow_missing_periods=True,
        aggregation_frequency="timestep",
        out_file=None,
        logs_verbosity="SILENT",
    )
    return result.count_occurrences.compute()


def _steps(start: str, end: str, freq: str = "D", calendar: str = "standard") -> int:
    return len(_time(start, end, freq, calendar))


@pytest.mark.parametrize(
    ("calendar", "season", "start", "end", "days"),
    [
        # 2000 is a leap year in the standard calendar
        ("standard", [1, 2, 3], "2000-01-01", "2004-01-01", [91, 90, 90, 90]),
        ("noleap", [1, 2, 3], "2000-01-01", "2004-01-01", [90, 90, 90, 90]),
        ("all_leap", [1, 2, 3], "2000-01-01", "2004-01-01", [91, 91, 91, 91]),
        ("360_day", [1, 2, 3], "2000-01-01", "2004-01-01", [90, 90, 90, 90]),
        ("standard", [6, 7, 8], "2000-01-01", "2004-01-01", [92, 92, 92, 92]),
        (
            "standard",
            [11, 12, 1, 2],
            "2000-11-01",
            "2004-03-01",
            [120, 120, 120, 121],
        ),
        ("360_day", [11, 12, 1, 2], "2000-11-01", "2003-03-01", [120, 120, 120]),
    ],
)
def test_custom_season_uses_the_days_of_the_season(
    calendar, season, start, end, days
) -> None:
    time = _time(start, end, calendar=calendar)
    # 10 exceeding days at the start of the season, in every year
    exceeding = np.asarray(time.month == season[0]) & (np.asarray(time.day) <= 10)
    result = _count_percent(time, exceeding, ["season", season])
    assert result.size == len(days)
    np.testing.assert_allclose(result.values, 100 * 10 / np.array(days))


def test_djf_uses_the_leap_day_of_february_on_both_sides_of_a_leap_year() -> None:
    # Seasons: Dec 2000-Feb 2001 (90 days), Dec 2003-Feb 2004 (91 days, leap February)
    time = _time("2000-12-01", "2004-03-01")
    exceeding = (time.month == 12) & (np.asarray(time.day) <= 9)
    result = _count_percent(time, exceeding, "DJF")
    values = result.values[~np.isnan(result.values)]
    expected = [
        100 * 9 / _steps("2000-12-01", "2001-03-01"),
        100 * 9 / _steps("2001-12-01", "2002-03-01"),
        100 * 9 / _steps("2002-12-01", "2003-03-01"),
        100 * 9 / _steps("2003-12-01", "2004-03-01"),
    ]
    assert expected[0] == pytest.approx(10.0)
    assert expected[3] == pytest.approx(100 * 9 / 91)
    np.testing.assert_allclose(values, expected)


@pytest.mark.parametrize("freq", ["h", "3h"])
def test_subdaily_input_counts_the_time_steps_of_the_period(freq) -> None:
    time = _time("2000-01-01", "2002-01-01", freq=freq)
    rng = np.random.default_rng(0)
    exceeding = rng.random(len(time)) > 0.8
    result = _count_percent(time, exceeding, "year", freq=freq)
    years = np.asarray(time.year)
    expected = [
        100 * exceeding[years == y].sum() / _steps(f"{y}-01-01", f"{y + 1}-01-01", freq)
        for y in (2000, 2001)
    ]
    np.testing.assert_allclose(result.values, expected)


@pytest.mark.parametrize(
    ("slice_mode", "months", "first_month"),
    [
        ("month", None, None),
        (["month", [1, 2]], [1, 2], None),
        ("year", None, None),
    ],
)
def test_daily_periods_that_were_right_stay_right(
    slice_mode, months, first_month
) -> None:
    time = _time("2000-01-01", "2002-01-01")
    exceeding = np.asarray(time.day) % 3 == 0
    result = _count_percent(time, exceeding, slice_mode)
    series = pd.Series(
        exceeding,
        index=time.to_datetimeindex() if hasattr(time, "to_datetimeindex") else time,
    )
    freq = "YS" if slice_mode == "year" else "MS"
    if months is not None:
        series = series[series.index.month.isin(months)]
    counts = series.resample(freq).sum()
    sizes = series.resample(freq).size()
    expected = (100 * counts / sizes.where(sizes > 0)).dropna()
    np.testing.assert_allclose(result.values[~np.isnan(result.values)], expected.values)


def test_season_between_two_dates_uses_the_days_of_the_season() -> None:
    time = _time("2000-01-01", "2003-01-01")
    exceeding = (time.month == 6) & (np.asarray(time.day) <= 4)
    result = _count_percent(time, exceeding, ["season", ["06-01", "08-31"]])
    np.testing.assert_allclose(result.values, 100 * 4 / 92)


def test_spatially_varying_season_uses_the_days_of_each_grid_point() -> None:
    time = _time("2000-01-01", "2002-01-01")
    values = np.where(np.ones((len(time), 2), dtype=bool), 300.0, 280.0)
    da = xr.DataArray(
        values,
        dims=("time", "x"),
        coords={"time": time, "x": [0, 1]},
        name="tas",
        attrs={"units": "K"},
    )
    start = xr.DataArray([60, 335], dims="x", coords={"x": [0, 1]})
    end = xr.DataArray([150, 20], dims="x", coords={"x": [0, 1]})
    result = icclim.count_occurrences(
        in_files=da.to_dataset(),
        var_name="tas",
        threshold="> 290 K",
        slice_mode=(start, end),
        out_unit="%",
        allow_missing_periods=True,
        out_file=None,
        logs_verbosity="SILENT",
    ).count_occurrences.compute()
    # every day of the season exceeds: 100 % at each grid point, in each year
    np.testing.assert_allclose(result.values, 100.0)
