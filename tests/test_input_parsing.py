from __future__ import annotations

import contextlib
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import xarray as xr

import icclim
from icclim._core.constants import UNITS_KEY
from icclim._core.input_parsing import (
    PercentileDataArray,
    _drop_february_29_if_requested,
    _reduce_only_leap_years,
    build_reference_da,
    build_studied_data,
    guess_standard_variable,
    guess_var_names,
    read_dataset,
    update_to_standard_coords,
)
from icclim._core.model.standard_variable import StandardVariableRegistry
from icclim.ecad.registry import EcadIndexRegistry
from icclim.exception import InvalidIcclimArgumentError


def test_build_reference_da_filters_leap_years_within_base_period() -> None:
    time = pd.date_range("1999-01-01", "2008-12-31", freq="D")
    source = xr.DataArray(
        np.arange(time.size),
        coords={"time": time},
        dims="time",
    )

    result = build_reference_da(
        source,
        base_period_time_range=("2003-01-01", "2005-12-31"),
        only_leap_years=True,
        percentile_min_value=None,
    )

    assert result.sizes["time"] == 366
    assert set(result.time.dt.year.values) == {2004}


def test_reduce_only_leap_years_keeps_time_and_complete_leap_years() -> None:
    time = pd.date_range("1999-01-01", "2004-12-31", freq="D")
    source = xr.DataArray(np.arange(time.size), coords={"time": time}, dims="time")

    result = _reduce_only_leap_years(source)

    assert result.dims == ("time",)
    assert result.sizes["time"] == 2 * 366
    assert set(result.time.dt.year.values) == {2000, 2004}


@pytest.mark.parametrize(
    ("base_period", "leap_years"),
    [
        (("1999-01-01", "2004-12-31"), {2000, 2004}),
        (("1999-01-01", "2001-12-31"), {2000}),
    ],
)
def test_public_period_percentile_uses_only_leap_year_days(
    base_period: tuple[str, str], leap_years: set[int]
) -> None:
    time = pd.date_range("1999-01-01", "2004-12-31", freq="D")
    values = np.arange(time.size, dtype=float)
    source = xr.DataArray(
        values,
        coords={"time": time},
        dims="time",
        name="tas",
        attrs={"units": "degC"},
    )

    result = icclim.index(
        in_files=source,
        var_name="tas",
        index_name="count_occurrences",
        threshold="> 50 period_per",
        slice_mode="year",
        only_leap_years=True,
        base_period_time_range=base_period,
        save_thresholds=True,
        completeness="none",
    ).compute()

    selected = values[np.isin(time.year, list(leap_years))]
    expected = np.percentile(selected, 50, method="median_unbiased")
    np.testing.assert_allclose(result["tas_thresholds"].sel(percentiles=50), expected)


def test_update_to_standard_coords() -> None:
    # GIVEN
    ds = xr.Dataset(
        {
            "pouet": xr.DataArray(
                data=np.full(10, 42).reshape((10, 1, 1)),
                coords={
                    "latitude": [42],
                    "longitude": [42],
                    "t": pd.date_range("2042-01-01", periods=10, freq="D"),
                },
                dims=["t", "latitude", "longitude"],
                name="pr",
                attrs={UNITS_KEY: "kg m-2 d-1"},
            ),
        },
    )
    # WHEN
    res = update_to_standard_coords(ds)
    # THEN
    assert "time" in res.coords


def test_guess_standard_variable_rejects_humidity_with_length_units() -> None:
    humidity = xr.DataArray([1.0], name="RH", attrs={"units": "mm"})

    with pytest.warns(UserWarning, match="units 'mm' are not dimensionless"):
        result = guess_standard_variable(humidity)

    assert result is None


def test_guess_standard_variable_accepts_humidity_percentage() -> None:
    humidity = xr.DataArray([50.0], name="RH", attrs={"units": "%"})

    result = guess_standard_variable(humidity)

    assert result == StandardVariableRegistry.HURS


class TestReadDataset:
    OUTPUT_NC_FILE = Path("tmp.nc")
    OUTPUT_NC_FILE_2 = Path("tmp-2.nc")
    OUTPUT_ZARR_STORE = Path("tmp.zarr")
    OUTPUT_UNKNOWN_FORMAT = Path("tmp.cacahuete")
    pr_da = None
    tas_da = None

    @pytest.fixture(autouse=True)
    def _cleanup(self):
        # -- setup
        self.pr_da = xr.DataArray(
            data=np.full(10, 42).reshape((10, 1, 1)),
            coords={
                "latitude": [42],
                "longitude": [42],
                "time": pd.date_range("2042-01-01", periods=10, freq="D"),
            },
            dims=["time", "latitude", "longitude"],
            name="pr",
            attrs={UNITS_KEY: "kg m-2 d-1"},
        )
        self.tas_da = xr.DataArray(
            data=np.full(10, 42).reshape((10, 1, 1)),
            coords={
                "latitude": [42],
                "longitude": [42],
                "t": pd.date_range("2042-01-01", periods=10, freq="D"),
            },
            dims=["t", "latitude", "longitude"],
            name="tas",
            attrs={UNITS_KEY: "degC"},
        )
        yield
        # -- teardown
        shutil.rmtree(self.OUTPUT_ZARR_STORE, ignore_errors=True)
        for f in [
            self.OUTPUT_NC_FILE,
            self.OUTPUT_NC_FILE_2,
            self.OUTPUT_UNKNOWN_FORMAT,
        ]:
            with contextlib.suppress(FileNotFoundError):
                f.unlink()

    def test_read_dataset_xr_dataarray__simple(self) -> None:
        # WHEN
        res = read_dataset(self.pr_da)
        # THEN
        assert "pr" in res.data_vars

    def test_read_dataset_xr_da_user_index_success(self) -> None:
        # WHEN
        ds_res = read_dataset(self.pr_da, None)
        # THEN
        xr.testing.assert_equal(ds_res.pr, self.pr_da)

    def test_read_dataset_xr_ds__simple(self) -> None:
        # GIVEN
        ds = xr.Dataset({"pouet": self.pr_da})
        # WHEN
        ds_res = read_dataset(ds)
        # THEN
        xr.testing.assert_equal(ds_res.pouet, ds.pouet)

    def test_read_dataset__netcdf_success(self) -> None:
        # GIVEN
        ds = xr.Dataset({"pouet": self.pr_da})
        ds.to_netcdf(self.OUTPUT_NC_FILE)
        # WHEN
        ds_res = read_dataset(str(self.OUTPUT_NC_FILE))
        # THEN
        xr.testing.assert_equal(ds_res.pouet, ds.pouet)

    def test_read_dataset__multi_netcdf_success(self) -> None:
        # GIVEN
        ds = xr.Dataset({"pouet": self.pr_da})
        ds.to_netcdf(self.OUTPUT_NC_FILE)
        ds.rename({"pouet": "patapouet"}).to_netcdf(self.OUTPUT_NC_FILE_2)
        # WHEN
        ds_res = read_dataset([str(self.OUTPUT_NC_FILE), str(self.OUTPUT_NC_FILE_2)])
        # THEN
        xr.testing.assert_equal(ds_res.pouet, ds.pouet)
        xr.testing.assert_equal(ds_res.patapouet, ds.pouet)

    def test_read_dataset__zarr_store_success(self) -> None:
        # GIVEN
        ds = xr.Dataset({"pouet": self.pr_da})
        ds.to_zarr(self.OUTPUT_ZARR_STORE)
        # WHEN
        ds_res = read_dataset(str(self.OUTPUT_ZARR_STORE))
        # THEN
        xr.testing.assert_equal(ds_res.pouet, ds.pouet)

    def test_read_dataset__not_implemented_error(self) -> None:
        # THEN
        with pytest.raises(NotImplementedError):
            # WHEN
            read_dataset(42)

    def test_read_dataset(self) -> None:
        # GIVEN
        ds = xr.Dataset({"tas": self.tas_da})
        ds.to_netcdf(self.OUTPUT_NC_FILE)
        # WHEN
        res_ds = read_dataset(str(self.OUTPUT_NC_FILE))
        # THEN
        # asserts variable names are the ones in the actual DataArray/Datasets
        assert "tas" in res_ds.data_vars

    def test_read_dataset__with_percentiles(self) -> None:
        # GIVEN
        ds = xr.Dataset({"tas": self.tas_da})
        ds.to_netcdf(self.OUTPUT_NC_FILE)
        per = self.tas_da
        per.coords["percentiles"] = 42
        per = per.rename("tontontonthetatilotetatoux").expand_dims("percentiles")
        per = PercentileDataArray.from_da(
            per,
            climatology_bounds=["1994-12-02", "1999-01-01"],
        )
        ds["tontontonthetatilotetatoux"] = per
        # WHEN
        res_ds = read_dataset(ds)
        # THEN
        assert "tas" in res_ds.data_vars
        assert "tontontonthetatilotetatoux" in res_ds.data_vars

    def test_guess_variables__cant_guess_var_name(self) -> None:
        # GIVEN
        ds = xr.Dataset({"canard": self.tas_da, "bergeronnette": self.tas_da})
        # THEN
        with pytest.raises(InvalidIcclimArgumentError):
            # WHEN
            guess_var_names(ds, standard_index=EcadIndexRegistry.SU, var_names=None)

    def test_guess_variables__simple(self) -> None:
        # GIVEN
        ds = xr.Dataset({"tas": self.tas_da})
        # WHEN
        res = guess_var_names(ds, standard_index=EcadIndexRegistry.TG, var_names=None)
        # THEN
        assert res == ["tas"]

    def test_guess_variables__from_string(self) -> None:
        # GIVEN
        ds = xr.Dataset({"tas": self.tas_da})
        # WHEN
        res = guess_var_names(ds, standard_index=None, var_names="cocoLasticot")
        # THEN
        assert res == ["cocoLasticot"]

    def test_guess_variables__from_list(self) -> None:
        # GIVEN
        ds = xr.Dataset({"tas": self.tas_da})
        # WHEN
        res = guess_var_names(ds, standard_index=None, var_names=["pinçon"])
        # THEN
        assert res == ["pinçon"]

    def test_guess_variables__from_alias(self) -> None:
        # GIVEN
        ds = xr.Dataset({"tasmaxAdjust": self.tas_da, "turlututut": self.tas_da})
        # WHEN
        res = guess_var_names(ds, standard_index=EcadIndexRegistry.SU, var_names=None)
        # THEN
        assert res == ["tasmaxAdjust"]


def _chunked_time_station(chunks: dict[str, int]) -> xr.DataArray:
    return xr.DataArray(
        np.arange(24, dtype="float64").reshape(6, 4),
        dims=("time", "station"),
        coords={"time": pd.date_range("2000-01-01", periods=6)},
        attrs={"units": "1"},
    ).chunk(chunks)


def _prepare(source: xr.DataArray) -> xr.DataArray:
    return build_studied_data(
        source,
        time_range=None,
        ignore_feb29th=False,
        default_units=None,
    )


def test_build_studied_data_preserves_large_existing_chunks() -> None:
    import dask  # noqa: PLC0415

    source = _chunked_time_station({"time": 2, "station": 1})

    # Chunks are 16 bytes; a tiny target makes them "large enough" to keep.
    with dask.config.set({"array.chunk-size": "64B"}):
        result = _prepare(source)

    assert result.chunks == source.chunks


def test_build_studied_data_rechunks_tiny_existing_chunks() -> None:
    source = _chunked_time_station({"time": 1, "station": 1})

    # Default 128MiB target: 8 byte chunks are pathologically small.
    result = _prepare(source)

    assert result.chunks != source.chunks
    assert len(result.chunks[0]) < len(source.chunks[0])


def test_build_studied_data_auto_chunks_eager_input() -> None:
    source = xr.DataArray(
        np.arange(6),
        dims="time",
        coords={"time": pd.date_range("2000-01-01", periods=6)},
        attrs={"units": "1"},
    )

    result = build_studied_data(
        source,
        time_range=None,
        ignore_feb29th=False,
        default_units=None,
    )

    assert result.chunks is not None


@pytest.mark.parametrize("calendar", ["all_leap", "noleap", "standard"])
def test_drop_february_29_converts_to_noleap(calendar: str) -> None:
    time = xr.date_range("1999-12-01", "2004-03-30", freq="D", calendar=calendar)
    data = xr.DataArray(
        np.arange(time.size, dtype=float),
        dims="time",
        coords={"time": time},
        name="tas",
    )

    result = _drop_february_29_if_requested(data, ignore_feb29th=True)

    expected = data.convert_calendar("noleap")
    xr.testing.assert_identical(result, expected)
    assert result.time.dt.calendar == "noleap"
    assert not (result.time.dt.is_leap_year & (result.time.dt.dayofyear == 366)).any()
    unchanged = _drop_february_29_if_requested(data, ignore_feb29th=False)
    xr.testing.assert_identical(unchanged, data)


def test_drop_february_29_with_360_day_calendar_raises() -> None:
    # Behaviour kept as is: xarray cannot convert a 360_day calendar to noleap
    # without ``align_on``, so ``ignore_Feb29th=True`` fails for this calendar.
    time = xr.date_range("1999-12-01", "2001-12-30", freq="D", calendar="360_day")
    data = xr.DataArray(np.ones(time.size), dims="time", coords={"time": time})

    with pytest.raises(ValueError, match="align_on"):
        _drop_february_29_if_requested(data, ignore_feb29th=True)
    xr.testing.assert_identical(
        _drop_february_29_if_requested(data, ignore_feb29th=False), data
    )
