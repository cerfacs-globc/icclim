"""Sub-daily input on every calendar: the source frequency is inferred (#407)."""

from __future__ import annotations

import numpy as np
import pytest
import xarray as xr

import icclim

CALENDARS = ["standard", "noleap", "360_day", "all_leap"]
YEAR_DAYS = {
    "noleap": [365, 365, 365],
    "360_day": [360, 360, 360],
    "all_leap": [366, 366, 366],
    "standard": [366, 365, 365],  # 2000, 2001, 2002
}


def _dataset(calendar: str, step: str) -> tuple[xr.Dataset, np.ndarray, int]:
    end = "2002-12-30" if calendar == "360_day" else "2002-12-31"
    time = xr.date_range(
        "2000-01-01",
        f"{end} 23:00",
        freq=step,
        calendar=calendar,
        use_cftime=True,
    )
    rng = np.random.default_rng(7)
    values = (290 + rng.normal(0, 6, time.size)).astype("float32")
    da = xr.DataArray(
        values,
        dims="time",
        coords={"time": time},
        name="tas",
        attrs={"units": "K"},
    )
    steps_per_day = 24 // int(step[:-1])
    return da.to_dataset(), da, steps_per_day


@pytest.mark.parametrize("calendar", CALENDARS)
@pytest.mark.parametrize("step", ["1h", "3h", "6h"])
@pytest.mark.parametrize("out_unit", [None, "%"])
def test_yearly_count_of_subdaily_input(calendar, step, out_unit) -> None:
    ds, da, per_day = _dataset(calendar, step)
    years = da.time.dt.year.values
    counts = np.array(
        [((da.values > 290) & (years == y)).sum() for y in (2000, 2001, 2002)],
    )
    steps = np.array([d * per_day for d in YEAR_DAYS[calendar]])
    assert (np.array([(years == y).sum() for y in (2000, 2001, 2002)]) == steps).all()
    # Without out_unit the count of a sub-daily input is a duration in hours.
    hours_per_step = int(step[:-1])
    expected = counts * hours_per_step if out_unit is None else counts / steps * 100

    result = icclim.count_occurrences(
        in_files=ds,
        var_name="tas",
        threshold="> 290 K",
        slice_mode="year",
        out_unit=out_unit,
        aggregation_frequency="timestep",
        logs_verbosity="SILENT",
    )

    np.testing.assert_allclose(result.count_occurrences.values, expected)


@pytest.mark.parametrize("calendar", CALENDARS)
def test_irregular_subdaily_series_still_raises(calendar) -> None:
    time = xr.date_range(
        "2000-01-01", periods=40, freq="3h", calendar=calendar, use_cftime=True
    )[[0] * 30 + list(range(30, 40))]
    ds = xr.DataArray(
        np.full(time.size, 291.0, dtype="float32"),
        dims="time",
        coords={"time": time},
        name="tas",
        attrs={"units": "K"},
    ).to_dataset()

    with pytest.raises(ValueError, match="Unable to infer frequency"):
        icclim.count_occurrences(
            in_files=ds,
            var_name="tas",
            threshold="> 290 K",
            slice_mode="year",
            logs_verbosity="SILENT",
        )
