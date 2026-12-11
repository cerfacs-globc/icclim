"""Sub-daily input to the indices that are daily by definition raises (#407)."""

from __future__ import annotations

import numpy as np
import pytest
import xarray as xr

import icclim
from icclim.dcsc.registry import DcscIndexRegistry
from icclim.ecad.registry import EcadIndexRegistry
from icclim.exception import InvalidIcclimArgumentError

MARKED_ECAD = [
    "TG90p", "TN90p", "TX90p", "TG10p", "TN10p", "TX10p", "WSDI", "CSDI",
    "CD", "CW", "WD", "WW", "RX5day", "PRCPTOT", "HI", "BEDD", "vDTR", "GSL",
    "R75p", "R95p", "R99p", "R75pTOT", "R95pTOT", "R99pTOT",
]  # fmt: skip
MARKED_DCSC = ["TX10", "TX90", "TN10", "TN90", "PQ90", "PQ99", "R99", "PFL90"]
UNMARKED = ["RR", "RX1day", "SDII", "SU", "FD", "CDD"]
DAYS = 731  # 2000-2001


def _dataset(standard_index, step: str) -> xr.Dataset:
    steps_per_day = 1 if step == "D" else 24 // int(step[:-1])
    time = xr.date_range(
        "2000-01-01",
        "2001-12-31 23:00",
        freq="D" if step == "D" else step,
    )
    variables = {}
    for variable in standard_index.input_variables:
        rng = np.random.default_rng(abs(hash(variable.aliases[0])) % 1000)
        daily = rng.normal(size=DAYS)
        standard_name = variable.standard_name
        if "precipitation" in standard_name:
            daily = np.clip(daily * 3, 0, None)
        elif "temperature" in standard_name:
            daily = 10 + 12 * daily
        values = np.repeat(daily, steps_per_day)
        assert values.size == time.size
        variables[variable.aliases[0]] = xr.DataArray(
            values.astype("float32"),
            dims="time",
            coords={"time": time},
            attrs={"units": variable.default_units},
        )
    return xr.Dataset(variables).assign_coords(lat=45.0)


def _compute(standard_index, step: str) -> np.ndarray:
    kwargs = {}
    if "per" in str(standard_index.threshold) or standard_index.short_name in {
        "TX10",
        "TX90",
        "TN10",
        "TN90",
        "PQ90",
        "PQ99",
        "R99",
        "PFL90",
    }:
        kwargs["base_period_time_range"] = ["2000-01-01", "2001-12-31"]
    result = icclim.index(
        index_name=standard_index,
        in_files=_dataset(standard_index, step),
        slice_mode="year",
        out_file=None,
        logs_verbosity="SILENT",
        **kwargs,
    )
    name = next(v for v in result.data_vars if "bounds" not in v)
    return np.asarray(result[name].values, dtype=float)


MARKED = [(EcadIndexRegistry, n) for n in MARKED_ECAD] + [
    (DcscIndexRegistry, n) for n in MARKED_DCSC
]


@pytest.mark.parametrize(("registry", "name"), MARKED)
def test_marked_index_rejects_subdaily_input(registry, name) -> None:
    standard_index = registry.lookup(name)

    with pytest.raises(InvalidIcclimArgumentError, match="Aggregate the data") as err:
        _compute(standard_index, "3h")

    message = err.value.args[0]
    assert name in message
    assert "'3h'" in message
    assert "daily" in message


@pytest.mark.parametrize(("registry", "name"), MARKED)
def test_marked_index_still_runs_on_daily_input(registry, name) -> None:
    result = _compute(registry.lookup(name), "D")

    assert result.size >= 1


@pytest.mark.parametrize("name", UNMARKED)
def test_unmarked_index_gives_the_daily_value_on_subdaily_input(name) -> None:
    standard_index = EcadIndexRegistry.lookup(name)

    daily = _compute(standard_index, "D")
    subdaily = _compute(standard_index, "3h")

    np.testing.assert_allclose(subdaily, daily, rtol=1e-3)


def test_error_message_names_index_step_and_the_way_out() -> None:
    with pytest.raises(InvalidIcclimArgumentError) as err:
        _compute(EcadIndexRegistry.lookup("RX5day"), "6h")

    assert err.value.args[0].startswith("[icclim] RX5day is defined on daily values")
    assert "detected time step: '6h'" in err.value.args[0]
    assert "Aggregate the data to daily first" in err.value.args[0]
