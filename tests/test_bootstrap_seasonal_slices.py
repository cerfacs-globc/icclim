"""The percentile bootstrap with the seasonal slice modes (issue #756).

In-base years get the average over the replicates on the compiled, reference
(``ICCLIM_BOOTSTRAP_MODE=default``) and exact (``safe``) paths, for seasons that cross
the year boundary (DJF, ONDJFM) as well as for the others.

Tolerances: the compiled path and the reference path are compared with a relative
tolerance of 1e-12 (the average of the replicates is summed in another order); the
reference and the exact paths exactly.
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

MODES = ("compiled", "default", "safe")
BASE = ("1993-01-01", "1995-12-31")
SEASONS = ["DJF", "MAM", "JJA", "ONDJFM", ["season", [11, 12, 1, 2, 3]]]
IDS = ["DJF", "MAM", "JJA", "ONDJFM", "custom"]


def _study(dtype: str) -> xr.Dataset:
    time = pd.date_range("1988-01-01", "2007-12-31", freq="D")
    rng = np.random.default_rng(0)
    doy = np.asarray(time.dayofyear)[:, None]
    values = 20 + 8 * np.sin(2 * np.pi * (doy - 100) / 365.25)
    values = values + rng.normal(0, 7, (len(time), 2))
    return (
        xr.DataArray(
            values.astype(dtype),
            dims=("time", "x"),
            coords={"time": time},
            attrs={"units": "degC"},
            name="tasmax",
        )
        .to_dataset()
        .chunk({"time": 365})
    )


def _count(ds, monkeypatch, mode, slice_mode, window, base=BASE) -> xr.DataArray:
    if mode == "compiled":
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE", raising=False)
    else:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", mode)
    threshold = build_threshold(
        "> 90 doy_per", reference_period=list(base), doy_window_width=window
    )
    return (
        icclim.count_occurrences(
            in_files=ds,
            var_name="tasmax",
            threshold=threshold,
            slice_mode=slice_mode,
            out_file=None,
            logs_verbosity="SILENT",
        )
        .compute()
        .count_occurrences.transpose("time", ...)
    )


@pytest.mark.parametrize("dtype", ["float32", "float64"])
@pytest.mark.parametrize("window", [1, 5])
@pytest.mark.parametrize("slice_mode", SEASONS, ids=IDS)
def test_paths_agree_on_seasonal_slices(monkeypatch, slice_mode, window, dtype) -> None:
    ds = _study(dtype)
    results = {
        mode: _count(ds, monkeypatch, mode, slice_mode, window) for mode in MODES
    }
    np.testing.assert_array_equal(results["default"].values, results["safe"].values)
    np.testing.assert_allclose(
        results["compiled"].values, results["default"].values, rtol=1e-12, atol=0
    )
    years = results["compiled"].time.dt.year.values
    in_base = (years >= 1993) & (years <= 1995)
    if window > 1:
        # in-base years are averages over the replicates: some counts are fractional
        # (the compiled path used to count the union of the replicates, in integers)
        assert np.any(np.nan_to_num(results["compiled"].values[in_base]) % 1 != 0)


def test_out_of_base_summer_uses_the_threshold_of_each_day(monkeypatch) -> None:
    ds = _study("float32")
    threshold = build_threshold(
        "> 90 doy_per", reference_period=list(BASE), doy_window_width=5
    )
    study = ds.tasmax.compute()
    threshold.ensure_ready(study)
    per = threshold.value.squeeze("percentiles")
    summer = study.where(study.time.dt.month.isin([6, 7, 8]), drop=True).sel(
        time="1990"
    )
    doys = summer.time.dt.dayofyear.values
    expected = (
        summer.transpose("x", "time").values
        > per.sel(dayofyear=doys).transpose("x", "dayofyear").values
    ).sum(axis=1)
    for mode in MODES:
        got = _count(ds, monkeypatch, mode, "JJA", 5)
        np.testing.assert_array_equal(
            got.sel(time=got.time.dt.year == 1990).values[0], expected
        )


@pytest.mark.parametrize("window", [1, 5])
def test_the_thresholds_of_a_season_are_not_compressed(window) -> None:
    """The nominal percentile is given to the days of a season by the day of the year."""
    ds = _study("float32")
    threshold = build_threshold(
        "> 90 doy_per", reference_period=list(BASE), doy_window_width=window
    )
    study = ds.tasmax.compute()
    threshold.ensure_ready(study)
    per = threshold.value.squeeze("percentiles")
    summer = study.where(study.time.dt.month.isin([6, 7, 8]), drop=True).sel(
        time="1990"
    )
    given = _resample_doy_exact(per, summer)
    expected = per.sel(dayofyear=summer.time.dt.dayofyear.values)
    np.testing.assert_array_equal(
        given.transpose("x", "time").values,
        expected.transpose("x", "dayofyear").values,
    )
