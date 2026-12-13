"""``only_leap_years`` with the percentile bootstrap (issue #755).

The sample of the percentiles, and so of the replicates of the bootstrap, is made of the
leap years of the base period. The years of the base period that are not in this sample
(the other years) are treated like the years outside of the base period: nominal
thresholds and no replicate. The bounds of the base period are not narrowed to the leap
years.

Tolerances: the compiled path and the reference path are compared with a relative
tolerance of 1e-12 (the average of the replicates is summed in another order), the
reference and the exact paths exactly, and the independent calculation with 1e-12.
"""

from __future__ import annotations

import calendar

import numpy as np
import pandas as pd
import pytest
import xarray as xr

import icclim
from icclim._core.generic import functions as generic_functions
from icclim.exception import InvalidIcclimArgumentError

pytestmark = pytest.mark.filterwarnings("ignore")

MODES = ("compiled", "default", "safe")


def _set_mode(monkeypatch, mode: str) -> None:
    if mode == "compiled":
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE", raising=False)
    else:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", mode)


def _constant_per_year(first: int, last: int, values: dict[int, float]) -> xr.Dataset:
    time = pd.date_range(f"{first}-01-01", f"{last}-12-31", freq="D")
    data = np.array([values.get(year, 100.0) for year in time.year])
    return (
        xr.DataArray(
            data,
            dims="time",
            coords={"time": time},
            attrs={"units": "degC"},
            name="tasmax",
        )
        .to_dataset()
        .chunk({"time": 730})
    )


def _count(ds, base, monkeypatch, mode, *, window=1, slice_mode="year") -> np.ndarray:
    _set_mode(monkeypatch, mode)
    threshold = icclim.build_threshold(
        "> 90 doy_per",
        reference_period=list(base),
        doy_window_width=window,
        only_leap_years=True,
    )
    result = icclim.count_occurrences(
        in_files=ds,
        var_name="tasmax",
        threshold=threshold,
        slice_mode=slice_mode,
        out_file=None,
        logs_verbosity="SILENT",
    ).compute()
    return result.count_occurrences.transpose("time", ...).values.reshape(
        result.sizes["time"], -1
    )


ISSUE_VALUES = {1992: 10.0, 1996: 20.0, 2000: 30.0, 2004: 40.0, 2008: 50.0}


@pytest.mark.parametrize("mode", MODES)
def test_issue_755_counts_of_the_in_base_years(monkeypatch, mode) -> None:
    ds = _constant_per_year(1990, 1999, ISSUE_VALUES)
    got = _count(ds, ("1990-01-01", "1999-12-31"), monkeypatch, mode)
    # 1992 and 1996 are replaced by each other, the other years use the nominal
    # thresholds of the sample made of the two leap years
    expected = [365, 365, 0, 365, 365, 365, 366, 365, 365, 365]
    np.testing.assert_allclose(got[:, 0], expected, rtol=1e-12, atol=0)


@pytest.mark.parametrize("mode", MODES)
def test_base_period_with_one_leap_year_has_no_replicate(monkeypatch, mode) -> None:
    ds = _constant_per_year(1990, 2003, ISSUE_VALUES)
    got = _count(ds, ("1996-01-01", "1999-12-31"), monkeypatch, mode)
    # nominal threshold of the single leap year (20): 1996 itself does not exceed it
    expected = [365, 365, 0, 365, 365, 365, 0, 365, 365, 365, 366, 365, 365, 365]
    np.testing.assert_allclose(got[:, 0], expected, rtol=1e-12, atol=0)


@pytest.mark.parametrize("mode", MODES)
def test_base_period_without_leap_year_is_an_error(monkeypatch, mode) -> None:
    ds = _constant_per_year(1990, 2003, ISSUE_VALUES)
    with pytest.raises(InvalidIcclimArgumentError, match="No leap year"):
        _count(ds, ("1993-01-01", "1995-12-31"), monkeypatch, mode)


def _expected_from_leap_sample(first, last, base, values) -> np.ndarray:
    """Independent calculation for one constant value per year and a window of 1 day."""
    leap_years = [y for y in range(base[0], base[1] + 1) if calendar.isleap(y)]

    def percentile(sample):
        return np.percentile(sample, 90, method="median_unbiased")

    expected = []
    for year in range(first, last + 1):
        days = 366 if calendar.isleap(year) else 365
        value = values[year]
        if year in leap_years and len(leap_years) > 1:
            others = [j for j in leap_years if j != year]
            hits = [
                value
                > percentile(
                    [values[j] if y == year else values[y] for y in leap_years]
                )
                for j in others
            ]
            expected.append(days * np.mean(hits))
        else:
            expected.append(
                days * float(value > percentile([values[y] for y in leap_years]))
            )
    return np.array(expected)


@pytest.mark.parametrize("mode", MODES)
@pytest.mark.parametrize("base", [(1990, 1999), (1980, 1999), (1968, 1999)])
def test_counts_match_an_independent_calculation(monkeypatch, mode, base) -> None:
    rng = np.random.default_rng(base[0])
    first, last = base[0] - 4, base[1] + 4
    values = {year: float(rng.normal(20, 5)) for year in range(first, last + 1)}
    ds = _constant_per_year(first, last, values)
    got = _count(ds, (f"{base[0]}-01-01", f"{base[1]}-12-31"), monkeypatch, mode)
    expected = _expected_from_leap_sample(first, last, base, values)
    np.testing.assert_allclose(got[:, 0], expected, rtol=1e-12, atol=1e-9)


def _random_study(first: int, last: int) -> xr.Dataset:
    time = pd.date_range(f"{first}-01-01", f"{last}-12-31", freq="D")
    rng = np.random.default_rng(3)
    doy = np.asarray(time.dayofyear)[:, None]
    values = 285 + 8 * np.sin(2 * np.pi * (doy - 100) / 365.25)
    values = values + rng.normal(0, 3, (len(time), 2))
    return (
        xr.DataArray(
            values.astype("float32"),
            dims=("time", "x"),
            coords={"time": time},
            attrs={"units": "K"},
            name="tasmax",
        )
        .to_dataset()
        .chunk({"time": 730})
    )


@pytest.mark.parametrize(
    "base", [(1990, 1999), (1980, 1999), (1968, 1999)], ids=["2", "5", "8"]
)
@pytest.mark.parametrize("window", [1, 5])
@pytest.mark.parametrize("slice_mode", ["year", "month"])
def test_paths_agree_on_random_data(monkeypatch, base, window, slice_mode) -> None:
    ds = _random_study(base[0] - 2, base[1] + 3)
    period = (f"{base[0]}-01-01", f"{base[1]}-12-31")
    results = {
        mode: _count(
            ds, period, monkeypatch, mode, window=window, slice_mode=slice_mode
        )
        for mode in MODES
    }
    np.testing.assert_array_equal(results["default"], results["safe"])
    np.testing.assert_allclose(
        results["compiled"], results["default"], rtol=1e-12, atol=0
    )
    if slice_mode == "year":
        years = np.arange(base[0] - 2, base[1] + 4)
        leap_in_base = [
            y for y in years if calendar.isleap(y) and base[0] <= y <= base[1]
        ]
        non_leap_in_base = [
            y for y in years if not calendar.isleap(y) and base[0] <= y <= base[1]
        ]
        counts = dict(zip(years, results["compiled"][:, 0], strict=True))
        # the non-leap years of the base period get counts (they were 0 before)
        assert all(counts[y] > 0 for y in non_leap_in_base)
        if window > 1 and len(leap_in_base) > 2:
            # the leap years of the base period are averaged over their replicates
            assert any(counts[y] % 1 != 0 for y in leap_in_base)


@pytest.mark.parametrize("mode", MODES)
def test_paths_agree_on_constant_data_with_spikes(monkeypatch, mode) -> None:
    time = pd.date_range("1984-01-01", "2007-12-31", freq="D")
    data = np.full(len(time), 285.0)
    data[(time.month == 7) & (time.day == 1) & (time.year % 3 == 0)] = 295.0
    ds = (
        xr.DataArray(
            data,
            dims="time",
            coords={"time": time},
            attrs={"units": "K"},
            name="tasmax",
        )
        .to_dataset()
        .chunk({"time": 730})
    )
    period = ("1992-01-01", "2003-12-31")
    reference = _count(ds, period, monkeypatch, "default", window=5)
    got = _count(ds, period, monkeypatch, mode, window=5)
    np.testing.assert_allclose(got, reference, rtol=1e-12, atol=0)


def test_compiled_path_handles_only_leap_years(monkeypatch) -> None:
    ds = _constant_per_year(1990, 1999, ISSUE_VALUES)
    generic_functions.reset_bootstrap_profile()
    _count(ds, ("1990-01-01", "1999-12-31"), monkeypatch, "compiled")
    profile = generic_functions.get_bootstrap_profile()
    assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
