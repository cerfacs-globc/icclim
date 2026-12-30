"""
Tests for the dask scheduler used by icclim to write its own output file.

Workaround for xarray issue GH11622 (lock ordering deadlock in xarray before
2026.12.0): the write that icclim does itself runs with dask's synchronous
scheduler, unless the user chose a scheduler.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

import dask
import numpy as np
import pytest
import xarray as xr

import icclim
from icclim import main as icclim_main
from icclim._core.model.netcdf_version import NetcdfVersionRegistry
from tests.testing_utils import stub_tas

if TYPE_CHECKING:
    from pathlib import Path

OLD_XARRAY = "2026.9.0"
FIXED_XARRAY = "2026.12.0"


def _dask_tas() -> xr.DataArray:
    tas = stub_tas(tas_value=0.0, lat_length=3, lon_length=3)
    rng = np.random.default_rng(42)
    values = 280 + 20 * rng.random(tas.shape)
    tas = tas.copy(data=values)
    tas.attrs["units"] = "K"
    tas.name = "tas"
    return tas.chunk({"time": 100})


@pytest.fixture
def seen_schedulers(monkeypatch: pytest.MonkeyPatch) -> list:
    """Record the dask scheduler configuration seen inside Dataset.to_netcdf."""
    seen: list = []
    original = xr.Dataset.to_netcdf

    def _spy(self: xr.Dataset, *args: object, **kwargs: object) -> object:
        seen.append(dask.config.get("scheduler", None))
        return original(self, *args, **kwargs)

    monkeypatch.setattr(xr.Dataset, "to_netcdf", _spy)
    return seen


def _write(out_file: Path, tas: xr.DataArray | None = None) -> xr.Dataset:
    return icclim.index(
        index_name="SU",
        in_files=_dask_tas() if tas is None else tas,
        out_file=out_file,
        slice_mode="month",
        var_name="tas",
    )


def _set_xarray_version(monkeypatch: pytest.MonkeyPatch, version: str) -> None:
    monkeypatch.setattr(xr, "__version__", version)


def test_old_xarray_writes_with_synchronous_scheduler(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, seen_schedulers: list
) -> None:
    _set_xarray_version(monkeypatch, OLD_XARRAY)
    _write(tmp_path / "old.nc")
    assert seen_schedulers == ["synchronous"]


def test_old_xarray_output_equals_unchanged_path(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    with monkeypatch.context() as m:
        _set_xarray_version(m, FIXED_XARRAY)
        _write(tmp_path / "fixed.nc")
    with monkeypatch.context() as m:
        _set_xarray_version(m, OLD_XARRAY)
        _write(tmp_path / "old.nc")
    with (
        xr.open_dataset(tmp_path / "fixed.nc") as fixed,
        xr.open_dataset(tmp_path / "old.nc") as old,
    ):
        assert list(fixed.data_vars) == list(old.data_vars)
        n_differing = 0
        for name in fixed.data_vars:
            a, b = fixed[name].values, old[name].values
            n_differing += int((~((a == b) | (np.isnan(a) & np.isnan(b)))).sum())
        assert n_differing == 0
        xr.testing.assert_equal(fixed, old)


def test_fixed_xarray_leaves_scheduler_alone(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, seen_schedulers: list
) -> None:
    _set_xarray_version(monkeypatch, FIXED_XARRAY)
    _write(tmp_path / "fixed.nc")
    assert seen_schedulers == [None]


def test_user_scheduler_is_left_alone(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, seen_schedulers: list
) -> None:
    _set_xarray_version(monkeypatch, OLD_XARRAY)
    with dask.config.set(scheduler="threads"):
        _write(tmp_path / "threads.nc")
        assert dask.config.get("scheduler") == "threads"
    assert seen_schedulers == ["threads"]


def test_user_pool_is_left_alone(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, seen_schedulers: list
) -> None:
    from multiprocessing.pool import ThreadPool  # noqa: PLC0415

    _set_xarray_version(monkeypatch, OLD_XARRAY)
    pool = ThreadPool(2)
    try:
        with dask.config.set(pool=pool):
            _write(tmp_path / "pool.nc")
    finally:
        pool.close()
    assert seen_schedulers == [None]


def test_distributed_client_is_left_alone(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, seen_schedulers: list
) -> None:
    distributed = pytest.importorskip("distributed")
    _set_xarray_version(monkeypatch, OLD_XARRAY)
    with distributed.Client(
        processes=False, n_workers=1, threads_per_worker=1, dashboard_address=":0"
    ):
        assert icclim_main._user_chose_dask_scheduler()
        _write(tmp_path / "client.nc")
    assert seen_schedulers != ["synchronous"]
    assert not icclim_main._user_chose_dask_scheduler()


def test_configuration_restored_after_write(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _set_xarray_version(monkeypatch, OLD_XARRAY)
    assert dask.config.get("scheduler", None) is None
    _write(tmp_path / "restore.nc")
    assert dask.config.get("scheduler", None) is None


def test_configuration_restored_after_exception(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    _set_xarray_version(monkeypatch, OLD_XARRAY)

    def _boom(self: xr.Dataset, *args: object, **kwargs: object) -> None:
        assert dask.config.get("scheduler", None) == "synchronous"
        msg = "write failed"
        raise OSError(msg)

    monkeypatch.setattr(xr.Dataset, "to_netcdf", _boom)
    with pytest.raises(OSError, match="write failed"):
        _write(tmp_path / "boom.nc")
    assert dask.config.get("scheduler", None) is None


def test_info_line_emitted_once(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    _set_xarray_version(monkeypatch, OLD_XARRAY)
    with caplog.at_level(logging.INFO):
        _write(tmp_path / "log.nc")
    lines = [r for r in caplog.records if "synchronous scheduler" in r.getMessage()]
    assert len(lines) == 1
    assert lines[0].levelno == logging.INFO
    message = lines[0].getMessage()
    assert OLD_XARRAY in message
    assert FIXED_XARRAY in message
    assert "GH11622" in message


def test_no_info_line_with_fixed_xarray(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    caplog: pytest.LogCaptureFixture,
) -> None:
    _set_xarray_version(monkeypatch, FIXED_XARRAY)
    with caplog.at_level(logging.INFO):
        _write(tmp_path / "log.nc")
    assert not [r for r in caplog.records if "synchronous scheduler" in r.getMessage()]


def test_numpy_backed_result_is_unaffected(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    seen_schedulers: list,
    caplog: pytest.LogCaptureFixture,
) -> None:
    _set_xarray_version(monkeypatch, OLD_XARRAY)
    result = _dask_tas().compute().to_dataset(name="tas")
    assert all(v.chunks is None for v in result.variables.values())
    with caplog.at_level(logging.INFO):
        icclim_main._write_output_file(
            result, None, NetcdfVersionRegistry.NETCDF4, str(tmp_path / "numpy.nc")
        )
    assert seen_schedulers == [None]
    assert not [r for r in caplog.records if "synchronous scheduler" in r.getMessage()]
