"""Sub-daily temperature input gives the same result as the daily input (#407)."""

from __future__ import annotations

import warnings

import dask
import numpy as np
import pandas as pd
import pytest
import xarray as xr

import icclim
from icclim._core.model.standard_variable import StandardVariableRegistry as Vars
from icclim._core.subdaily_aggregation import (
    aggregate_to_daily,
    steps_per_day,
    validate_aggregation_method,
    validate_min_valid_fraction,
)
from icclim.dcsc.registry import DcscIndexRegistry
from icclim.ecad.registry import EcadIndexRegistry
from icclim.exception import InvalidIcclimArgumentError

TEMPERATURE = {Vars.TAS.short_name, Vars.TAS_MIN.short_name, Vars.TAS_MAX.short_name}
TEMPERATURE_INDICES = [
    (registry, i.short_name)
    for registry in (EcadIndexRegistry, DcscIndexRegistry)
    for i in registry.values()
    if i.input_variables and all(v.short_name in TEMPERATURE for v in i.input_variables)
]
# Indices that were guarded against sub-daily input before the temperature variables
# were reduced to daily values.
FORMERLY_GUARDED = [
    "TG90p", "TN90p", "TX90p", "TG10p", "TN10p", "TX10p", "WSDI", "CSDI", "HI",
    "BEDD", "vDTR", "GSL", "TX10", "TX90", "TN10", "TN90",
]  # fmt: skip
CALENDARS = ["standard", "noleap"]
END_OF_DAILY = {"standard": "2001-12-31", "noleap": "2001-12-30"}
PERCENTILE_INDICES = {"TX10", "TX90", "TN10", "TN90"}


def _daily_time(calendar: str):
    kwargs = {"use_cftime": calendar != "standard", "calendar": calendar}
    return xr.date_range("2000-01-01", END_OF_DAILY[calendar], freq="1D", **kwargs)


def _subdaily_time(calendar: str, step: str):
    kwargs = {"use_cftime": calendar != "standard", "calendar": calendar}
    return xr.date_range(
        "2000-01-01",
        f"{END_OF_DAILY[calendar]} 23:30",
        freq=step,
        **kwargs,
    )


def _daily_values(variable, n: int) -> np.ndarray:
    rng = np.random.default_rng(sum(map(ord, variable.short_name)))
    return 10 + 12 * rng.normal(size=n)


def _datasets(
    standard_index, calendar: str, step: str
) -> tuple[xr.Dataset, xr.Dataset]:
    """
    Build a daily dataset and a sub-daily dataset that reduces to it exactly.

    tasmax is the daily value at the first step of the day and lower elsewhere, tasmin
    is the daily value at the first step and higher elsewhere, tas is the daily value
    plus a zero-mean profile.
    """
    daily_time = _daily_time(calendar)
    sub_time = _subdaily_time(calendar, step)
    n_steps = len(sub_time) // len(daily_time)
    assert n_steps * len(daily_time) == len(sub_time)
    rng = np.random.default_rng(5)
    shape_offset = rng.uniform(0.5, 4.0, size=len(sub_time))
    first_step = (np.arange(len(sub_time)) % n_steps) == 0
    k = np.arange(len(sub_time)) % n_steps
    profile = 3 * np.sin(2 * np.pi * k / n_steps)
    daily_vars, sub_vars = {}, {}
    for variable in standard_index.input_variables:
        name = variable.aliases[0]
        daily = _daily_values(variable, len(daily_time))
        repeated = np.repeat(daily, n_steps)
        if variable.short_name == Vars.TAS_MAX.short_name:
            values = np.where(first_step, repeated, repeated - shape_offset)
        elif variable.short_name == Vars.TAS_MIN.short_name:
            values = np.where(first_step, repeated, repeated + shape_offset)
        else:
            values = repeated + profile
        attrs = {"units": variable.default_units}
        daily_vars[name] = xr.DataArray(
            daily, dims="time", coords={"time": daily_time}, attrs=attrs
        )
        sub_vars[name] = xr.DataArray(
            values, dims="time", coords={"time": sub_time}, attrs=attrs
        )
    return (
        xr.Dataset(daily_vars).assign_coords(lat=45.0),
        xr.Dataset(sub_vars).assign_coords(lat=45.0),
    )


def _index_kwargs(registry, name: str) -> dict:
    standard_index = registry.lookup(name)
    kwargs = {}
    if "per" in str(standard_index.threshold) or name in PERCENTILE_INDICES:
        kwargs["base_period_time_range"] = ["2000-01-01", "2001-12-30"]
    return kwargs


def _compute(registry, name: str, dataset: xr.Dataset, **extra) -> xr.Dataset:
    return icclim.index(
        index_name=registry.lookup(name),
        in_files=dataset,
        slice_mode="month",
        out_file=None,
        logs_verbosity="SILENT",
        **_index_kwargs(registry, name),
        **extra,
    )


def _main_variable(result: xr.Dataset) -> str:
    return next(v for v in result.data_vars if "bounds" not in v)


def _assert_same_result(registry, name, calendar, step, *, chunked=False) -> None:
    daily_ds, sub_ds = _datasets(registry.lookup(name), calendar, step)
    try:
        expected = _compute(registry, name, daily_ds)
    except Exception as err:  # noqa: BLE001
        pytest.skip(f"{name} cannot be computed on the synthetic daily input: {err}")
    if chunked:
        sub_ds = sub_ds.chunk({"time": 777})
    actual = _compute(registry, name, sub_ds)
    var = _main_variable(expected)
    np.testing.assert_allclose(
        actual[var].values, expected[var].values, rtol=1e-6, atol=1e-9
    )
    assert actual[var].dims == expected[var].dims
    np.testing.assert_array_equal(actual.time.values, expected.time.values)
    np.testing.assert_array_equal(
        actual.time_bounds.values, expected.time_bounds.values
    )
    assert actual[var].attrs.get("units") == expected[var].attrs.get("units")


@pytest.mark.parametrize("calendar", CALENDARS)
@pytest.mark.parametrize("step", ["1h", "3h"])
@pytest.mark.parametrize(
    ("registry", "name"),
    TEMPERATURE_INDICES,
    ids=[f"{r.__name__[:4]}-{n}" for r, n in TEMPERATURE_INDICES],
)
def test_subdaily_temperature_index_equals_daily_index(
    registry, name, step, calendar
) -> None:
    _assert_same_result(registry, name, calendar, step)


@pytest.mark.parametrize("calendar", CALENDARS)
@pytest.mark.parametrize(
    ("registry", "name"),
    TEMPERATURE_INDICES,
    ids=[f"{r.__name__[:4]}-{n}" for r, n in TEMPERATURE_INDICES],
)
def test_subdaily_temperature_index_equals_daily_index_with_dask(
    registry, name, calendar
) -> None:
    _assert_same_result(registry, name, calendar, "3h", chunked=True)


@pytest.mark.parametrize("step", ["1h", "3h"])
def test_percentile_base_period_inside_the_study_period(step) -> None:
    daily_ds, sub_ds = _datasets(EcadIndexRegistry.lookup("TX90p"), "standard", step)
    kwargs = {
        "index_name": "TX90p",
        "slice_mode": "year",
        "base_period_time_range": ["2000-01-01", "2000-12-31"],
        "out_file": None,
        "logs_verbosity": "SILENT",
    }
    expected = icclim.index(in_files=daily_ds, **kwargs)
    actual = icclim.index(in_files=sub_ds.chunk({"time": 500}), **kwargs)

    np.testing.assert_allclose(actual.TX90p.values, expected.TX90p.values, rtol=1e-6)


def test_the_formerly_guarded_indices_are_all_tested() -> None:
    tested = {name for _, name in TEMPERATURE_INDICES}

    assert set(FORMERLY_GUARDED) <= tested


def _tas_dataset(step: str = "3h") -> xr.Dataset:
    n_steps = int(pd.Timedelta("1D") / pd.Timedelta(step))
    time = pd.date_range("2000-01-01", periods=31 * n_steps, freq=step)
    values = np.tile(np.arange(n_steps, dtype=float), 31)
    return xr.Dataset(
        {
            "tas": xr.DataArray(
                values,
                dims="time",
                coords={"time": time},
                attrs={"units": "degree_Celsius"},
            )
        }
    ).assign_coords(lat=45.0)


def test_a_day_with_a_missing_step_is_nan_by_default() -> None:
    ds = _tas_dataset()
    ds["tas"][3 * 8 + 2] = np.nan  # the 4th day loses one of its 8 steps

    result = icclim.index(
        index_name="TG", in_files=ds, slice_mode="day", logs_verbosity="SILENT"
    )

    assert np.isnan(result.TG.values.ravel()[3])
    assert np.isfinite(result.TG.values.ravel()[[0, 2, 4]]).all()


def test_a_day_with_a_missing_step_has_a_value_with_the_minimum_fraction() -> None:
    ds = _tas_dataset()
    ds["tas"][3 * 8 + 2] = np.nan

    result = icclim.index(
        index_name="TG",
        in_files=ds,
        slice_mode="day",
        aggregation_min_valid_fraction=7 / 8,
        logs_verbosity="SILENT",
    )

    expected = np.mean([0, 1, 3, 4, 5, 6, 7])
    np.testing.assert_allclose(result.TG.values.ravel()[3], expected)


def test_a_day_below_the_minimum_fraction_is_nan() -> None:
    ds = _tas_dataset()
    ds["tas"][3 * 8 + 2 : 3 * 8 + 4] = np.nan

    result = icclim.index(
        index_name="TG",
        in_files=ds,
        slice_mode="day",
        aggregation_min_valid_fraction=7 / 8,
        logs_verbosity="SILENT",
    )

    assert np.isnan(result.TG.values.ravel()[3])


def test_a_time_step_absent_from_the_axis_counts_as_missing() -> None:
    ds = _tas_dataset()
    ds = ds.isel(time=[i for i in range(ds.sizes["time"]) if i != 3 * 8 + 2])

    daily = aggregate_to_daily(ds["tas"], "mean")

    assert np.isnan(daily.sel(time="2000-01-04").item())
    assert np.isfinite(daily.sel(time="2000-01-05").item())


@pytest.mark.parametrize(
    ("how", "expected"),
    [("max", 7.0), ("min", 0.0), ("mean", 3.5), ("sum", 28.0)],
)
def test_aggregate_to_daily_reductions(how, expected) -> None:
    daily = aggregate_to_daily(_tas_dataset()["tas"], how)

    assert daily.sizes["time"] == 31
    np.testing.assert_allclose(daily.values, expected)
    assert daily.attrs["units"] == "degree_Celsius"


def test_aggregate_to_daily_is_lazy() -> None:
    da = _tas_dataset()["tas"].chunk({"time": 40})

    with dask.config.set(scheduler="single-threaded"):
        daily = aggregate_to_daily(da, "max")

        assert daily.chunks is not None


def test_steps_per_day_comes_from_the_time_step() -> None:
    assert steps_per_day(_tas_dataset("3h")["tas"]) == 8
    assert steps_per_day(_tas_dataset("1h")["tas"]) == 24
    assert steps_per_day(_tas_dataset("30min")["tas"]) == 48


def test_a_time_step_that_does_not_divide_the_day_raises() -> None:
    time = pd.date_range("2000-01-01", periods=60, freq="7h")
    da = xr.DataArray(np.arange(60.0), dims="time", coords={"time": time})

    with pytest.raises(InvalidIcclimArgumentError, match="does not divide one day"):
        steps_per_day(da)


def _generic(ds, **kwargs):
    return icclim.index(
        index_name="count_occurrences",
        in_files=ds,
        var_name="tas",
        threshold=">= 3 degree_Celsius",
        slice_mode="month",
        logs_verbosity="SILENT",
        **kwargs,
    )


def test_generic_index_is_daily_by_default_with_exactly_one_warning() -> None:
    ds = _tas_dataset()
    daily = ds.resample(time="1D").mean(keep_attrs=True)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        actual = _generic(ds)
    expected = _generic(daily)

    np.testing.assert_array_equal(
        actual.count_occurrences.values, expected.count_occurrences.values
    )
    ours = [w for w in caught if "Sub-daily input was aggregated" in str(w.message)]
    assert len(ours) == 1
    message = str(ours[0].message)
    assert "3h" in message
    assert "'mean'" in message
    assert "aggregation_frequency='timestep'" in message
    assert "daily" in message
    assert "aggregation_frequency" in message
    assert "aggregation_method" in message


def test_standard_index_gives_exactly_one_warning() -> None:
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        icclim.index(
            index_name="TG",
            in_files=_tas_dataset(),
            slice_mode="month",
            logs_verbosity="SILENT",
        )

    ours = [w for w in caught if "Sub-daily input was aggregated" in str(w.message)]
    assert len(ours) == 1


def test_daily_input_gives_no_warning() -> None:
    daily = _tas_dataset().resample(time="1D").mean(keep_attrs=True)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _generic(daily)

    assert not [w for w in caught if "Sub-daily" in str(w.message)]


def test_generic_index_with_an_explicit_function() -> None:
    ds = _tas_dataset()
    daily = ds.resample(time="1D").max(keep_attrs=True)

    actual = _generic(ds, aggregation_method="max")

    np.testing.assert_array_equal(
        actual.count_occurrences.values, _generic(daily).count_occurrences.values
    )


def test_generic_index_can_keep_the_timestep() -> None:
    result = _generic(_tas_dataset(), aggregation_frequency="timestep")

    # 5 steps of 3 hours per day: counted in hours, as before (not days)
    assert result.count_occurrences.values.item() == 31 * 5 * 3
    assert result.count_occurrences.attrs["units"] == "h"


def test_generic_index_with_a_target_frequency() -> None:
    ds = _tas_dataset()  # 3-hourly values 0..7 repeated
    six_hourly = ds.resample(time="6h").max(keep_attrs=True)

    actual = _generic(ds, aggregation_frequency="6h", aggregation_method="max")

    np.testing.assert_array_equal(
        actual.count_occurrences.values,
        _generic(six_hourly, aggregation_frequency="timestep").count_occurrences.values,
    )


def test_generic_index_on_a_variable_without_aggregation_is_unchanged() -> None:
    time = pd.date_range("2000-01-01", periods=48, freq="1h")
    ds = xr.Dataset(
        {
            "foo": xr.DataArray(
                np.arange(48.0),
                dims="time",
                coords={"time": time},
                attrs={"units": "m"},
            )
        }
    )

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        result = icclim.index(
            index_name="count_occurrences",
            in_files=ds,
            var_name="foo",
            threshold=">= 10 m",
            slice_mode="day",
            logs_verbosity="SILENT",
        )

    assert np.nansum(result.count_occurrences.values) == 38
    assert not [w for w in caught if "Sub-daily input was aggregated" in str(w.message)]


def test_a_target_frequency_without_function_for_an_unknown_variable_raises() -> None:
    time = pd.date_range("2000-01-01", periods=48, freq="1h")
    ds = xr.Dataset(
        {
            "foo": xr.DataArray(
                np.arange(48.0),
                dims="time",
                coords={"time": time},
                attrs={"units": "m"},
            )
        }
    )

    with pytest.raises(InvalidIcclimArgumentError, match="needs aggregation_method"):
        icclim.index(
            index_name="count_occurrences",
            in_files=ds,
            var_name="foo",
            threshold=">= 10 m",
            aggregation_frequency="6h",
            logs_verbosity="SILENT",
        )


def test_standard_index_rejects_another_target_frequency() -> None:
    with pytest.raises(InvalidIcclimArgumentError, match="only for generic"):
        icclim.index(
            index_name="TG",
            in_files=_tas_dataset(),
            aggregation_frequency="6h",
            logs_verbosity="SILENT",
        )


def test_standard_index_rejects_a_different_aggregation() -> None:
    with pytest.raises(InvalidIcclimArgumentError, match="only for generic"):
        icclim.index(
            index_name="TG",
            in_files=_tas_dataset(),
            aggregation_method="max",
            logs_verbosity="SILENT",
        )


def test_aggregation_is_recorded_in_the_history() -> None:
    result = icclim.index(
        index_name="TG",
        in_files=_tas_dataset(),
        slice_mode="month",
        logs_verbosity="SILENT",
    )

    assert "sub-daily input aggregated" in result.attrs["history"]
    assert "3h steps aggregated to daily with method 'mean'" in result.attrs["history"]


def test_invalid_arguments() -> None:
    with pytest.raises(InvalidIcclimArgumentError, match="Unknown aggregation_method"):
        validate_aggregation_method("median")
    with pytest.raises(
        InvalidIcclimArgumentError, match="aggregation_min_valid_fraction"
    ):
        validate_min_valid_fraction(0)
    with pytest.raises(
        InvalidIcclimArgumentError, match="aggregation_min_valid_fraction"
    ):
        validate_min_valid_fraction(1.5)


def test_daily_input_ignores_the_arguments() -> None:
    daily = _tas_dataset().resample(time="1D").mean(keep_attrs=True)

    result = icclim.index(
        index_name="TG",
        in_files=daily,
        slice_mode="month",
        aggregation_min_valid_fraction=0.5,
        logs_verbosity="SILENT",
    )

    np.testing.assert_allclose(result.TG.values.item(), 3.5)


def test_standard_variables_define_the_daily_aggregation() -> None:
    assert Vars.TAS_MAX.daily_aggregation == "max"
    assert Vars.TAS_MIN.daily_aggregation == "min"
    assert Vars.TAS.daily_aggregation == "mean"
    assert Vars.PR.daily_aggregation is None


@pytest.mark.parametrize("alias", ["daily", "day", "days", "d", "D", "Daily"])
def test_daily_aliases_of_the_aggregation_frequency(alias) -> None:
    ds = _tas_dataset()
    expected = icclim.index(
        index_name="TG", in_files=ds, slice_mode="month", logs_verbosity="SILENT"
    )

    actual = icclim.index(
        index_name="TG",
        in_files=ds,
        slice_mode="month",
        aggregation_frequency=alias,
        logs_verbosity="SILENT",
    )

    np.testing.assert_array_equal(actual.TG.values, expected.TG.values)


@pytest.mark.parametrize("value", ["native", "6h", "hourly"])
def test_a_standard_index_names_the_accepted_frequencies(value) -> None:
    with pytest.raises(InvalidIcclimArgumentError) as err:
        icclim.index(
            index_name="TG",
            in_files=_tas_dataset(),
            aggregation_frequency=value,
            logs_verbosity="SILENT",
        )

    assert "'daily'" in err.value.args[0]
    assert "'timestep'" in err.value.args[0]


def test_timestep_keeps_the_guard_of_an_index_that_is_not_capable() -> None:
    time = pd.date_range("2000-01-01", periods=8 * 40, freq="3h")
    ds = xr.Dataset(
        {
            "pr": xr.DataArray(
                np.ones(len(time)),
                dims="time",
                coords={"time": time},
                attrs={"units": "mm/day"},
            )
        }
    )

    with pytest.raises(InvalidIcclimArgumentError, match="Aggregate the data"):
        icclim.index(
            index_name="PRCPTOT",
            in_files=ds,
            aggregation_frequency="timestep",
            logs_verbosity="SILENT",
        )


def test_timestep_for_an_unguarded_standard_index_keeps_the_time_steps() -> None:
    result = icclim.index(
        index_name="TG",
        in_files=_tas_dataset(),
        slice_mode="month",
        aggregation_frequency="timestep",
        logs_verbosity="SILENT",
    )

    np.testing.assert_allclose(result.TG.values.item(), 3.5)  # mean of the steps
