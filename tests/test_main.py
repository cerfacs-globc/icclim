from __future__ import annotations

import contextlib
import datetime as dt
import json
import warnings
from pathlib import Path
from unittest.mock import MagicMock, patch

import cftime
import numpy as np
import pandas as pd
import pytest
import xarray as xr
from xclim.core.units import convert_units_to

import icclim
from icclim import __version__ as icclim_version
from icclim._core.constants import PART_OF_A_WHOLE_UNIT, REFERENCE_PERIOD_ID, UNITS_KEY
from icclim._core.generic import functions as generic_functions
from icclim._core.model.index_group import IndexGroupRegistry
from icclim.ecad.registry import EcadIndexRegistry
from icclim.exception import InvalidIcclimArgumentError
from icclim.frequency import FrequencyRegistry
from icclim.threshold.factory import build_threshold
from tests.testing_utils import K2C, normalize_unit, stub_pr, stub_tas


@patch("icclim.main.index")
@patch("icclim.logger.IcclimLogger")
def test_deprecated_indice(log_mock: MagicMock, index_mock: MagicMock) -> None:
    icclim.main.log = log_mock
    icclim.indice()
    log_mock.deprecation_warning.assert_called_once_with(
        old="icclim.indice",
        new="icclim.index",
    )
    index_mock.assert_called_once()


@patch("icclim.main.index")
def test_indices_drops_conflicting_number_of_notnull(index_mock: MagicMock) -> None:
    def _fake_index(**kwargs: object) -> xr.Dataset:
        index_name = str(kwargs["index_name"])
        return xr.Dataset(
            {
                index_name: ("time", [1]),
                "number_of_notnull": ("time", [len(index_name)]),
            },
            coords={"time": [np.datetime64("2042-01-01")]},
        )

    index_mock.side_effect = _fake_index

    res = icclim.indices(index_group=["SU", "TR"], in_files=object())

    assert "SU" in res
    assert "TR" in res
    assert "number_of_notnull" not in res


HEAT_INDICES = ["SU", "TR", "WSDI", "TG90p", "TN90p", "TX90p", "TXx", "TNx", "CSU"]


def diagnose_time_frequency(time: xr.DataArray) -> None:
    """Print diagnostic info about the time coordinate frequency."""
    # Check differences
    try:
        diff = np.diff(time.values.astype("datetime64[s]"))
        if not np.all(diff == diff[0]):
            pass
    except (TypeError, ValueError):
        pass

    # Check dask chunks
    if hasattr(time.data, "chunks"):
        _ = time.chunks


# The percentile indices need a base period (here, the whole stub data).
BASE_PERIOD = ("2042-01-01", "2046-12-31")


class TestIntegration:
    """
    Integration tests.
    We are not testing here the actual indices results, they are already tested in
    `test_ecad_indices.py` as well as in xclim directly.
    The goal is to make sure the whole app can run smoothly.

    These tests have side effect:
    - writing and removing of "out.nc" file

    """

    OUTPUT_FILE = Path("out.nc")
    PROVENANCE_FILE = Path("out.prov.json")
    TIME_RANGE = pd.date_range(start="2042-01-01", end="2045-12-31", freq="D")
    CF_TIME_RANGE = xr.date_range(
        start="2042-01-01",
        end="2045-12-31",
        freq="D",
        calendar="gregorian",
        use_cftime=True,
    )
    data = xr.DataArray(
        data=(np.full(len(TIME_RANGE), 20).reshape((len(TIME_RANGE), 1, 1))),
        dims=["time", "lat", "lon"],
        coords={"lat": [42], "lon": [42], "time": TIME_RANGE},
        attrs={UNITS_KEY: "degC"},
    )
    full_data = data.to_dataset(name="tas")
    full_data["tasmax"] = data
    full_data["tasmin"] = data
    full_data["pr"] = data.copy(deep=True)
    full_data["pr"].attrs[UNITS_KEY] = "kg m-2 d-1"
    full_data["snd"] = data.copy(deep=True)
    full_data["snd"].attrs[UNITS_KEY] = "cm"
    full_data["DD"] = data.copy(deep=True)
    full_data["DD"].attrs[UNITS_KEY] = "degree"
    full_data["wsgs_max"] = data.copy(deep=True)
    full_data["wsgs_max"].attrs[UNITS_KEY] = "m/s"
    full_data["sfcWind"] = data.copy(deep=True)
    full_data["sfcWind"].attrs[UNITS_KEY] = "m/s"
    full_data["psl"] = data.copy(deep=True)
    full_data["psl"].attrs[UNITS_KEY] = "Pa"
    full_data["sund"] = data.copy(deep=True)
    full_data["sund"].attrs[UNITS_KEY] = "hours"
    full_data["hurs"] = data.copy(deep=True)
    full_data["hurs"].attrs[UNITS_KEY] = "%"

    data_cf_time = xr.DataArray(
        data=(np.full(len(CF_TIME_RANGE), 20).reshape((len(CF_TIME_RANGE), 1, 1))),
        dims=["time", "lat", "lon"],
        coords={"lat": [42], "lon": [42], "time": CF_TIME_RANGE},
        attrs={UNITS_KEY: "degC"},
    )

    # usually, time_bounds is not properly decoded an keep a object dtype
    time_bounds = xr.DataArray(
        data=[[t, t + np.timedelta64(1, "h")] for t in data.time.values],
        dims=["time", "bounds"],
        coords={"bounds": [0, 1], "time": TIME_RANGE},
    ).astype("object")

    dataset_with_time_bounds = xr.Dataset(
        {"data": data, "time_bounds": time_bounds},
    )

    not_spi_indices = tuple(
        filter(lambda x: "spi" not in x.short_name.lower(), EcadIndexRegistry.values()),
    )

    @pytest.fixture(autouse=True)
    def _cleanup(self):
        # setup
        # ...
        yield
        # teardown
        with contextlib.suppress(FileNotFoundError):
            self.OUTPUT_FILE.unlink()
        with contextlib.suppress(FileNotFoundError):
            self.PROVENANCE_FILE.unlink()

    def test_index_su(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)
        tas[:5] = 0
        res = icclim.index(
            index_name="SU",
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert f"icclim version: {icclim_version}" in res.attrs["history"]
        assert res.SU.isel(time=0) == 26  # January

    def test_out_file_writes_provenance_sidecar(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)

        icclim.index(
            index_name="SU",
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="year",
        )

        assert self.PROVENANCE_FILE.exists()
        payload = json.loads(self.PROVENANCE_FILE.read_text())
        assert payload["schema_version"] == 1
        assert payload["software"]["icclim"] == icclim_version
        assert payload["resolved_parameters"]["indicator_name"] == "SU"
        assert (
            payload["resolved_parameters"]["bootstrap"]["execution_kind"]
            == "not_required"
        )
        assert payload["user_parameters"]["slice_mode"] == "year"
        assert payload["outputs"]["netcdf_file"]["exists"] is True
        assert payload["outputs"]["netcdf_file"]["size_bytes"] > 0
        assert "sha256" in payload["outputs"]["netcdf_file"]
        assert payload["outputs"]["provenance_path"].endswith("out.prov.json")

        written = xr.open_dataset(self.OUTPUT_FILE)
        try:
            assert written.attrs["icclim_version"] == icclim_version
            assert written.attrs["provenance_file"] == str(self.PROVENANCE_FILE)
            assert "command" in written.attrs
        finally:
            written.close()

    def test_indices_out_file_writes_provenance_sidecar(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)
        ds = tas.to_dataset(name="tas")
        ds["tasmax"] = tas.rename("tasmax")
        ds["tasmin"] = tas.rename("tasmin")

        icclim.indices(
            index_group=["SU", "TR"],
            in_files=ds,
            out_file=self.OUTPUT_FILE,
        )

        payload = json.loads(self.PROVENANCE_FILE.read_text())
        assert payload["run_context"]["entrypoint"] == "icclim.indices"
        assert payload["user_parameters"]["index_group"] == ["SU", "TR"]
        assert payload["resolved_parameters"]["requested_indices"] == ["SU", "TR"]

    def test_provenance_captures_typed_warnings(self) -> None:
        icclim.index(
            index_name="SU",
            in_files=self.data,
            out_file=self.OUTPUT_FILE,
            out_unit="days",
        )

        payload = json.loads(self.PROVENANCE_FILE.read_text())
        assert isinstance(payload["warnings"], list)

    def test_provenance_captures_bootstrap_threshold_details(self) -> None:
        tas = stub_tas(tas_value=26 + K2C).chunk({"time": 365, "lat": 1, "lon": 1})

        icclim.sum(
            in_files=tas,
            var_name="tas",
            out_file=self.OUTPUT_FILE,
            threshold=build_threshold(
                "> 90 doy_per",
                reference_period=("2042-01-01", "2044-12-31"),
            ),
            time_range=("2042-01-01", "2045-12-31"),
            slice_mode="year",
        )

        payload = json.loads(self.PROVENANCE_FILE.read_text())
        threshold = payload["inputs"][0]["threshold"]
        bootstrap = payload["resolved_parameters"]["bootstrap"]
        assert threshold["threshold_kind"] == "day_of_year_percentile_threshold"
        assert threshold["is_day_of_year_percentile"] is True
        assert bootstrap["threshold_requires_bootstrap"] is True

    def test_index_su__on_dataset(self) -> None:
        res = icclim.index(
            index_name="SU",
            var_name="data",
            in_files=self.dataset_with_time_bounds,
            out_file=self.OUTPUT_FILE,
        )
        assert f"icclim version: {icclim_version}" in res.attrs["history"]
        np.testing.assert_array_equal(0, res.SU)

    def test_index_dtr(self) -> None:
        ds = self.data.to_dataset(name="toto")
        ds["tutu"] = self.data + 10
        res = icclim.index(
            index_name="DTR",
            in_files=ds,
            out_file=self.OUTPUT_FILE,
            var_name=["toto", "tutu"],
        )
        assert f"icclim version: {icclim_version}" in res.attrs["history"]
        np.testing.assert_array_equal(-10, res.DTR)

    def test_index_dtr__with_unit_conversion(self) -> None:
        ds = self.data.to_dataset(name="toto")
        ds["tutu"] = self.data + 10
        ds["toto"].attrs["units"] = "K"
        ds["tutu"].attrs["units"] = "K"
        res = icclim.dtr(
            in_files=ds,
            out_file=self.OUTPUT_FILE,
            var_name=["toto", "tutu"],
        )
        assert f"icclim version: {icclim_version}" in res.attrs["history"]
        np.testing.assert_array_equal(-10, res.DTR)
        assert normalize_unit(res.DTR.attrs["units"]) == normalize_unit("degC")

    def test_index_cd(self) -> None:
        ds = self.data.to_dataset(name="tas")
        ds["tas"].attrs["cell_methods"] = "time: mean"
        ds["tas"].attrs["standard_name"] = "air_temperature"
        ds["pr"] = self.data.copy(deep=True)
        ds["pr"].attrs[UNITS_KEY] = "kg m-2 d-1"
        ds["pr"].attrs["cell_methods"] = "time: mean"
        ds["pr"].attrs["standard_name"] = "precipitation_flux"
        res = icclim.index(
            index_name="CD",
            in_files=ds,
            out_file=self.OUTPUT_FILE,
            base_period_time_range=BASE_PERIOD,
        )
        assert f"icclim version: {icclim_version}" in res.attrs["history"]
        np.testing.assert_array_equal(0, res.CD)

    def test_index_cd_with_chunked_inputs(self) -> None:
        ds = self.data.to_dataset(name="tas")
        ds["tas"].attrs["cell_methods"] = "time: mean"
        ds["tas"].attrs["standard_name"] = "air_temperature"
        ds["pr"] = self.data.copy(deep=True)
        ds["pr"].attrs[UNITS_KEY] = "kg m-2 d-1"
        ds["pr"].attrs["cell_methods"] = "time: mean"
        ds["pr"].attrs["standard_name"] = "precipitation_flux"
        ds = ds.chunk({"time": 365, "lat": 1, "lon": 1})

        res = icclim.index(
            index_name="CD",
            in_files=ds,
            out_file=self.OUTPUT_FILE,
            base_period_time_range=BASE_PERIOD,
        )

        assert f"icclim version: {icclim_version}" in res.attrs["history"]
        np.testing.assert_array_equal(0, res.CD.load())

    def test__preserve_initial_history(self) -> None:
        self.data.attrs["history"] = "pouet pouet cacahuête"
        res = icclim.su(in_files=self.data)
        assert "pouet pouet cacahuête" in res.attrs["history"]

    def test_index_su__time_selection(self) -> None:
        # WHEN
        res_string_dates = icclim.index(
            index_name="SU",
            in_files=self.data,
            out_file=self.OUTPUT_FILE,
            time_range=("19 july 2042", "14 august 2044"),
        )
        res_datetime_dates = icclim.index(
            index_name="SU",
            in_files=self.data,
            out_file=self.OUTPUT_FILE,
            time_range=[
                dt.datetime(2042, 7, 19, tzinfo=dt.UTC),
                dt.datetime(2044, 8, 14, tzinfo=dt.UTC),
            ],
        )
        # THEN
        tb = res_string_dates.time_bounds.astype("datetime64[ns]")
        assert tb[0, 0] == np.datetime64("2042-01-01")
        assert tb[0, 1] == np.datetime64("2042-12-31")
        np.testing.assert_array_equal(res_string_dates.SU, res_datetime_dates.SU)
        np.testing.assert_array_equal(
            res_string_dates.time_bounds,
            res_datetime_dates.time_bounds,
        )

    def test_index_su__pandas_time_slice_mode(self) -> None:
        # WHEN
        res = icclim.index(
            index_name="SU",
            in_files=self.data,
            out_file=self.OUTPUT_FILE,
            slice_mode="2W-WED",
        )
        # THEN
        # Cast time_bounds to datetime64[ns] to avoid timezone warnings
        tb = res.time_bounds.astype("datetime64[ns]")

        # Compare with naive datetime64 (UTC info is lost in np.datetime64)
        assert tb[0, 0] == np.datetime64(dt.datetime(2042, 1, 1, tzinfo=dt.UTC))
        assert tb[0, 1] == np.datetime64(dt.datetime(2042, 1, 14, tzinfo=dt.UTC))

        assert (
            res.SU.attrs["standard_name"]
            == "number_of_days_when_maximum_air_temperature_is_greater_than_threshold"
        )
        assert (
            res.SU.attrs["long_name"]
            == "Number of days when maximum air temperature is greater than 25"
            " degC for each 2 wednesday starting week(s)."
        )

    def test_index_su__monthy_sampled(self) -> None:
        res = icclim.index(
            index_name="SU",
            in_files=self.data,
            out_file=self.OUTPUT_FILE,
            slice_mode=FrequencyRegistry.MONTH,
        )
        np.testing.assert_array_equal(0, res.SU)
        np.testing.assert_array_equal(
            len(np.unique(self.TIME_RANGE.year)) * 12,
            len(res.time),
        )

    def test_index_su__monthy_sampled_cf_time(self) -> None:
        res = icclim.index(
            index_name="SU",
            in_files=self.data_cf_time,
            out_file=self.OUTPUT_FILE,
            slice_mode=FrequencyRegistry.MONTH,
        )
        np.testing.assert_array_equal(0, res.SU)
        np.testing.assert_array_equal(
            len(np.unique(self.TIME_RANGE.year)) * 12,
            len(res.time),
        )
        assert res.time_bounds.sel(time=res.time[0])[0] == cftime.DatetimeGregorian(
            2042,
            1,
            1,
            0,
            0,
            0,
            0,
        )
        assert res.time_bounds.sel(time=res.time[0])[1] == cftime.DatetimeGregorian(
            2042,
            1,
            31,
            0,
            0,
            0,
            0,
        )

    def test_index_su__djf_cf_time(self) -> None:
        res = icclim.index(
            index_name="SU",
            in_files=self.data_cf_time,
            out_file=self.OUTPUT_FILE,
            slice_mode=FrequencyRegistry.DJF,
        )
        np.testing.assert_array_equal(res.SU.isel(time=0), np.nan)
        np.testing.assert_array_equal(res.SU.isel(time=1), 0)
        # "+ 1" because DJF sampling create a december month with nans before first year
        np.testing.assert_array_equal(
            len(np.unique(self.TIME_RANGE.year)) + 1,
            len(res.time),
        )
        assert res.time_bounds.sel(time=res.time[0])[0] == cftime.DatetimeGregorian(
            2041,
            12,
            1,
            0,
            0,
            0,
            0,
        )
        assert res.time_bounds.sel(time=res.time[0])[1] == cftime.DatetimeGregorian(
            2042,
            2,
            28,
            0,
            0,
            0,
            0,
        )

    def test_indices__from_dataarray(self) -> None:
        res = icclim.indices(
            index_group=IndexGroupRegistry.HEAT,
            in_files=self.data,
            var_name="tasmax",
            out_file=self.OUTPUT_FILE,
            base_period_time_range=BASE_PERIOD,
        )
        for i in HEAT_INDICES:
            assert res[i] is not None

    def test_indices__on_var_name(self) -> None:
        res = icclim.indices(
            index_group="tasmax",
            in_files=self.data,
            var_name="tasmax",
            out_file=self.OUTPUT_FILE,
            base_period_time_range=BASE_PERIOD,
        )
        for i in ["SU", "WSDI", "TX90p", "TXx", "CSU", "ID", "TX10p", "TXn"]:
            assert res[i] is not None

    def test_indices__on_index_name(self) -> None:
        res = icclim.indices(
            index_group="tx90p",
            in_files=self.data,
            var_name="tasmax",
            out_file=self.OUTPUT_FILE,
            base_period_time_range=BASE_PERIOD,
        )
        for i in ["TX90p"]:
            assert res[i] is not None

    def test_indices__on_var_names(self) -> None:
        ds = self.data.to_dataset(name="tas")
        ds["pr"] = self.data.copy(deep=True)
        ds["pr"].attrs[UNITS_KEY] = "kg m-2 d-1"

        res = icclim.indices(
            index_group=["tas", "pr"],
            in_files=ds,
            out_file=self.OUTPUT_FILE,
            base_period_time_range=("2042-01-01", "2042-12-31"),
        )
        for i in [
            "TG90p",
            "GD4",
            "HD17",
            "TG10p",
            "CDD",
            "PRCPTOT",
            "RR1",
            "SDII",
            "CWD",
            "RR",
            "R10mm",
            "R20mm",
            "RX1day",
            "RX5day",
            "R75p",
            "R75pTOT",
            "R95p",
            "R95pTOT",
            "R99p",
            "R99pTOT",
            "CD",
            "CW",
            "WD",
            "WW",
        ]:
            assert res[i] is not None

    def test_indices__on_group_union(self) -> None:
        ds = self.data.to_dataset(name="tx")
        ds["tn"] = self.data.copy(deep=True)
        ds["tg"] = self.data.copy(deep=True)
        ds["snd"] = self.data.copy(deep=True)
        ds["snd"].attrs[UNITS_KEY] = "mm"
        res = icclim.indices(
            index_group=IndexGroupRegistry.HEAT | IndexGroupRegistry.SNOW,
            in_files=ds,
            out_file=self.OUTPUT_FILE,
            base_period_time_range=BASE_PERIOD,
        )
        for i in [
            "SU",
            "TR",
            "WSDI",
            "TG90p",
            "TN90p",
            "TX90p",
            "TXx",
            "TNx",
            "CSU",
            "SD",
            "SD1",
            "SD5cm",
            "SD50cm",
        ]:
            assert res[i] is not None

    def test_indices__error(self) -> None:
        ds = self.data.to_dataset(name="tx")
        with pytest.raises(InvalidIcclimArgumentError):
            icclim.indices(
                index_group="wubaluba dub dub",
                in_files=ds,
                out_file=self.OUTPUT_FILE,
            )

    def test_indices__snow_indices(self) -> None:
        ds = self.data.to_dataset(name="tas")
        ds["snd"] = self.data.copy(deep=True)
        ds["snd"].attrs[UNITS_KEY] = "cm"
        res = icclim.indices(
            index_group=IndexGroupRegistry.SNOW,
            in_files=ds,
            out_file=self.OUTPUT_FILE,
        )
        for i in filter(
            lambda i: i.group == IndexGroupRegistry.SNOW,
            EcadIndexRegistry.values(),
        ):
            assert res[i.short_name] is not None

    def test_indices_all_from_dataset(self) -> None:
        res = icclim.indices(
            index_group="all",
            in_files=self.full_data,
            out_file=self.OUTPUT_FILE,
            base_period_time_range=("2042-01-01", "2042-12-31"),
        )
        for i in EcadIndexRegistry.values():
            assert res[i.short_name] is not None

    def test_indices_all_from_dataset__seasonal_spi_error(self) -> None:
        with pytest.raises(InvalidIcclimArgumentError):
            icclim.indices(
                index_group="SPI3",
                in_files=self.full_data,
                out_file=self.OUTPUT_FILE,
                slice_mode=["season", [1, 2, 3]],
                base_period_time_range=("2042-01-01", "2042-12-31"),
            )

    def test_spi6__no_time_bounds(self) -> None:
        dataset = icclim.index(
            index_name="spi6",
            in_files=self.full_data,
            var_name="pr",
            base_period_time_range=["2042-01-01", "2042-06-01"],
        ).load()
        assert "time_bounds" not in dataset.coords

    def test_indices_all_from_dataset__seasonal(self) -> None:
        res = icclim.indices(
            index_group="all",
            in_files=self.full_data,
            out_file=self.OUTPUT_FILE,
            slice_mode=["season", [1, 2, 3]],
            ignore_error=True,
            base_period_time_range=BASE_PERIOD,
        )
        for i in self.not_spi_indices:
            assert res[i.short_name] is not None

    def test_indices_all_from_dataset__between_dates_seasonal(self) -> None:
        res = icclim.indices(
            index_group="all",
            in_files=self.full_data,
            out_file=self.OUTPUT_FILE,
            slice_mode=["season", ["07-19", "08-14"]],
            ignore_error=True,
            base_period_time_range=BASE_PERIOD,
        )
        for i in self.not_spi_indices:
            assert res[i.short_name] is not None

    def test_indices_all_from_dataset__jfm_seasonal(self) -> None:
        res = icclim.indices(
            index_group="all",
            in_files=self.full_data,
            out_file=self.OUTPUT_FILE,
            slice_mode=["season", [1, 2, 3]],
            ignore_error=True,
            base_period_time_range=BASE_PERIOD,
        )
        for i in self.not_spi_indices:
            assert res[i.short_name] is not None

    def test_indices_all_from_dataset__between_year_season(self) -> None:
        res = icclim.indices(
            index_group="all",
            in_files=self.full_data,
            out_file=self.OUTPUT_FILE,
            slice_mode=["season", [12, 1, 2, 3]],
            ignore_error=True,
            base_period_time_range=BASE_PERIOD,
        )
        for i in self.not_spi_indices:
            assert res[i.short_name] is not None

    def test_indices_all_ignore_error(self) -> None:
        no_snow = self.full_data.copy()
        del no_snow["snd"]
        res: xr.Dataset = icclim.indices(
            index_group="all",
            in_files=no_snow,
            out_file=self.OUTPUT_FILE,
            ignore_error=True,
            slice_mode="DJF",
            base_period_time_range=("2042-01-01", "2042-12-31"),
        ).compute()
        for i in EcadIndexRegistry.values():
            # No variable in input to compute snow indices
            if i.group == IndexGroupRegistry.SNOW or "spi" in i.short_name.lower():
                assert res.data_vars.get(i.short_name, None) is None
            else:
                assert res[i.short_name] is not None

    def test_indices_heat_ignore_error__missing_variable(self) -> None:
        # With a single variable icclim would use it for every index: add an unrelated one.
        tasmax_only = self.full_data[["tasmax", "pr"]]
        res = icclim.indices(
            index_group="heat",
            in_files=tasmax_only,
            ignore_error=True,
            base_period_time_range=("2042-01-01", "2042-12-31"),
        )
        assert "SU" in res.data_vars
        for name in ("TR", "TG90p", "TN90p", "TNx"):  # need tasmin or tas
            assert name not in res.data_vars

    def test_indices_ignore_error__warning_names_each_skipped_index(self) -> None:
        # With a single variable icclim would use it for every index: add an unrelated one.
        tasmax_only = self.full_data[["tasmax", "pr"]]
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            res = icclim.indices(
                index_group="heat",
                in_files=tasmax_only,
                ignore_error=True,
                base_period_time_range=("2042-01-01", "2042-12-31"),
            )
        heat = [
            i.short_name
            for i in EcadIndexRegistry.values()
            if i.group == IndexGroupRegistry.HEAT
        ]
        skipped = [name for name in heat if name not in res.data_vars]
        assert sorted(skipped) == ["TG90p", "TN90p", "TNx", "TR"]
        messages = [
            str(w.message) for w in caught if "Could not compute" in str(w.message)
        ]
        assert len(messages) == len(skipped)
        for name in skipped:
            matching = [
                m for m in messages if m.startswith(f"Could not compute {name},")
            ]
            assert len(matching) == 1
            # the reason is given: the exception type and its message
            assert "InvalidIcclimArgumentError: " in matching[0]
            assert "needs the following" in matching[0]

    def test_indices_heat_ignore_error__percentile_indices_need_a_base_period(
        self,
    ) -> None:
        # All the variables are there: only the missing base period makes indices fail.
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            res = icclim.indices(
                index_group="heat",
                in_files=self.full_data[["tas", "tasmax", "tasmin"]],
                ignore_error=True,
            )
        skipped = {"TG90p", "TN90p", "TX90p", "WSDI"}
        for name in skipped:
            assert name not in res.data_vars
        for name in ("SU", "TR", "TXx", "TNx", "CSU"):
            assert name in res.data_vars
        messages = [
            str(w.message) for w in caught if "Could not compute" in str(w.message)
        ]
        assert len(messages) == len(skipped)
        for name in skipped:
            matching = [
                m for m in messages if m.startswith(f"Could not compute {name},")
            ]
            assert len(matching) == 1
            assert "InvalidIcclimArgumentError: " in matching[0]
            assert "needs a base period" in matching[0]
        assert all(
            w.category is UserWarning for w in caught if "Could not" in str(w.message)
        )

    def test_indices_no_warning_when_nothing_is_skipped(self) -> None:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            icclim.indices(
                index_group=["SU", "TR"],
                in_files=self.full_data,
                ignore_error=False,
            )
        assert [w for w in caught if "Could not compute" in str(w.message)] == []

    def test_indices_all__error(self) -> None:
        ds = self.data.to_dataset(name="tas")
        ds["tasmax"] = self.data
        ds["tasmin"] = self.data
        ds["pr"] = self.data.copy(deep=True)
        ds["pr"].attrs[UNITS_KEY] = "kg m-2 d-1"
        with pytest.raises(
            InvalidIcclimArgumentError,
            match=r"Index .* needs the following .*",
        ):
            icclim.indices(
                index_group="all",
                in_files=ds,
                out_file=self.OUTPUT_FILE,
                ignore_error=False,
                base_period_time_range=BASE_PERIOD,
            )

    def test_index_tr(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)
        tas[:5] = 0
        res = icclim.index(
            index_name="TR",
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert f"icclim version: {icclim_version}" in res.attrs["history"]
        assert res.TR.isel(time=0) == 26  # January

    def test_index_prcptot(self) -> None:
        pr = stub_pr(value=2)
        pr.attrs[UNITS_KEY] = "mm/day"
        pr[:10] = 0
        res = icclim.prcptot(
            in_files=pr,
            out_file=self.OUTPUT_FILE,
            slice_mode="MS",
        ).load()
        np.testing.assert_array_almost_equal(res.PRCPTOT.isel(time=0), 42)

    def test_index_r75ptot(self) -> None:
        # 2.32e-06 is about 0.2 mm/day
        # they will be ignore in computation because < 1 mm/day
        pr = stub_pr(value=2e-06)
        pr.attrs["units"] = "kg m-2 s-1"
        pr[:10] = 2e-04  # 10 days of ~20 mm/day
        pr[10:110] = 2e-05  # 100 days of ~2 mm/day
        res = icclim.r75ptot(
            in_files=pr,
            out_file=self.OUTPUT_FILE,
            slice_mode="year",
            save_thresholds=True,
            base_period_time_range=BASE_PERIOD,
        ).load()
        # 75th per is 2e-05
        # 50% of precip are due to the precip above the 75th percentile
        np.testing.assert_array_almost_equal(res.R75pTOT.isel(time=0), 50)

    def test_index_csu(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)
        tas[10:40] = 0
        res = icclim.index(
            index_name="csu",
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        ).load()
        # in January there are only 10 days above 25degC
        assert res.CSU.isel(time=0) == 10
        # The final run crosses month boundaries and is attributed where it ends.
        assert res.CSU.isel(time=-1) == 1786
        assert res.CSU.isel(time=1) == 0

    def test_index_gd4(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)
        tas[5:15] = 0
        res = icclim.index(
            index_name="gd4",
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        expected = (26 - 4) * 21
        assert (
            res.GD4.isel(time=0) == expected
        )  # 21 days in January above 4 degC (at 26degC)

    def test_index_cfd(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)
        tas[5:15] = 270  # ~ -3degC
        res = icclim.cfd(
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        ).load()
        # 10 days in January that are below or equal to 0degC
        assert res.CFD.isel(time=0) == 10

    def test_index_fd(self) -> None:
        tas = stub_tas(tas_value=26 + K2C)
        tas[5:15] = 0
        tas[20:25] = 0
        res = icclim.index(
            index_name="fd",
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert res.FD.isel(time=0) == 15

    def test_index_hd17(self) -> None:
        tas = stub_tas(tas_value=27 + K2C)
        tas[5:10] = 0
        res = icclim.index(
            index_name="hd17",
            in_files=tas,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert res.HD17.isel(time=0) == 5 * (17 + K2C)

    def test_index_tx90p__no_bootstrap_because_one_single_year_of_ref(self) -> None:
        tas = stub_tas(tas_value=27 + K2C)
        tas[5:15] = 0
        res = icclim.index(
            index_name="tx90p",
            in_files=tas,
            doy_window_width=5,
            base_period_time_range=("2042-01-01", "2042-12-31"),
            time_range=("2042-01-01", "2045-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert REFERENCE_PERIOD_ID not in res.TX90p.attrs
        # The 90th percentile here is clipped to the maximum of tas window (27 degC)
        # due to the "median_unbiased" interpolation.
        # Thus no value are strictly above it.
        assert res.TX90p.isel(time=0) == 0

    def test_index_tx90p__no_bootstrap_because_no_overlap(self) -> None:
        tas = stub_tas(tas_value=27 + K2C)
        tas[5:10] = 0
        res = icclim.index(
            index_name="tx90p",
            in_files=tas,
            doy_window_width=1,
            time_range=("2043-01-01", "2045-12-31"),
            base_period_time_range=("2042-01-01", "2042-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert REFERENCE_PERIOD_ID not in res.TX90p.attrs
        # resample_doy add a day where 90th per is below tas
        assert res.TX90p.isel(time=0) == 6

    def test_index_tx90p__temperature_percentiles_use_celsius_first_path(
        self,
    ) -> None:
        tas_k = stub_tas(tas_value=27 + K2C)
        tas_k = tas_k.astype("float32")
        tas_k[5:10] = np.float32(0)
        tas_c = convert_units_to(tas_k, "degree_Celsius", context="hydro")

        common_kwargs = {
            "index_name": "tx90p",
            "doy_window_width": 1,
            "time_range": ("2043-01-01", "2045-12-31"),
            "base_period_time_range": ("2042-01-01", "2042-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "ms",
            "save_thresholds": True,
            "bootstrap": False,
        }

        from_kelvin = icclim.index(in_files=tas_k, **common_kwargs).load()
        from_celsius = icclim.index(in_files=tas_c, **common_kwargs).load()
        threshold_name = next(
            name for name in from_kelvin.data_vars if name.endswith("_thresholds")
        )

        xr.testing.assert_identical(from_kelvin.TX90p, from_celsius.TX90p)
        xr.testing.assert_allclose(
            from_kelvin[threshold_name],
            from_celsius[threshold_name],
            rtol=0,
            atol=0,
        )
        assert normalize_unit(from_kelvin[threshold_name].attrs[UNITS_KEY]) == (
            normalize_unit("degree_Celsius")
        )

    def test_index_tx90p__bootstrap_2_years(self) -> None:
        tas = stub_tas(tas_value=27 + K2C)
        tas[5:10] = 0
        res = icclim.index(
            index_name="tx90p",
            in_files=tas,
            doy_window_width=1,
            time_range=("2042-01-01", "2045-12-31"),
            base_period_time_range=("2042-01-01", "2043-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert REFERENCE_PERIOD_ID in res.TX90p.attrs
        # 2042 values are compared to 2043's 90th percentile due to bootstrap
        assert res.TX90p.sel(time="2042-01") == 0
        # 2043 values are compared to 2042's 90th percentile due to bootstrap
        assert res.TX90p.sel(time="2043-01") == 5

    def test_index_tx90p__bootstrap_can_be_disabled(self) -> None:
        tas = stub_tas(tas_value=27 + K2C)
        tas[5:10] = 0
        res = icclim.index(
            index_name="tx90p",
            in_files=tas,
            doy_window_width=1,
            time_range=("2042-01-01", "2045-12-31"),
            base_period_time_range=("2042-01-01", "2043-12-31"),
            bootstrap=False,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert REFERENCE_PERIOD_ID not in res.TX90p.attrs

    def test_index_tx90p__bootstrap_true_keeps_overlap_guard(self) -> None:
        tas = stub_tas(tas_value=27 + K2C).chunk({"time": 365, "lat": 1, "lon": 1})
        res = icclim.index(
            index_name="tx90p",
            in_files=tas,
            doy_window_width=5,
            base_period_time_range=("2042-01-01", "2042-12-31"),
            time_range=("2042-01-01", "2045-12-31"),
            bootstrap=True,
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )

        assert REFERENCE_PERIOD_ID not in res.TX90p.attrs

    def test_index_tx90p__dask_bootstrap_uses_fast_tiled_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "index_name": "tx90p",
            "in_files": tas,
            "doy_window_width": 1,
            "time_range": ("2042-01-01", "2045-12-31"),
            "base_period_time_range": ("2042-01-01", "2043-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
            "allow_missing_periods": True,
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        legacy = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")
        generic_functions.reset_bootstrap_profile()

        default = icclim.index(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert not hasattr(default.TX90p.data, "__dask_graph__")
        assert profile["bootstrap_count_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_count_reason_code"] == "optimized_bootstrap_supported"
        assert profile["bootstrap_optimized_tile_count"] == 4
        xr.testing.assert_allclose(default.TX90p, legacy.TX90p)

    def test_index_tx90p__dask_bootstrap_uses_optimized_tiled_monthly_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "index_name": "tx90p",
            "in_files": tas,
            "doy_window_width": 1,
            "time_range": ("2042-01-01", "2045-12-31"),
            "base_period_time_range": ("2042-01-01", "2043-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "ms",
            "allow_missing_periods": True,
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        legacy = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")
        generic_functions.reset_bootstrap_profile()

        default = icclim.index(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert not hasattr(default.TX90p.data, "__dask_graph__")
        assert profile["bootstrap_count_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_count_reason_code"] == "optimized_bootstrap_supported"
        assert profile["bootstrap_optimized_tile_count"] == 4
        xr.testing.assert_allclose(default.TX90p, legacy.TX90p)

    def test_count_occurrences__dask_wet_day_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        time = pd.date_range("2042-01-01", periods=365 * 5 + 1, freq="D")
        pr = xr.DataArray(
            np.full((len(time), 2, 2), 0.2, dtype=float),
            dims=["time", "lat", "lon"],
            coords={"time": time, "lat": [0, 1], "lon": [0, 1]},
            attrs={UNITS_KEY: "mm/day"},
            name="pr",
        )
        pr[5:10] = 20.0
        pr[370:375] = 2.0
        pr[735:740] = 5.0
        pr[1100:1105] = 8.0
        pr = pr.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": pr,
            "var_name": "pr",
            "threshold": build_threshold(
                "> 90 doy_per",
                threshold_min_value="1 mm/day",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
            "allow_missing_periods": True,
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        legacy = icclim.count_occurrences(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")
        generic_functions.reset_bootstrap_profile()

        default = icclim.count_occurrences(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_count_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_count_reason_code"] == "optimized_bootstrap_supported"
        assert (
            profile["bootstrap_count_family"] == "filtered_day_of_year_percentile_count"
        )
        xr.testing.assert_allclose(default.count_occurrences, legacy.count_occurrences)

    def test_fraction_of_total__filtered_optimized_bootstrap_matches_reference_on_overlap_years(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        time = pd.date_range("2042-01-01", periods=365 * 5 + 1, freq="D")
        pr = xr.DataArray(
            np.full((len(time), 1, 1), 0.2, dtype=float),
            dims=["time", "lat", "lon"],
            coords={"time": time, "lat": [0], "lon": [0]},
            attrs={UNITS_KEY: "mm/day"},
            name="pr",
        )
        pr.loc[{"time": slice("2042-01-01", "2042-12-31")}] = 0.5
        pr.loc[{"time": slice("2043-01-01", "2043-12-31")}] = 3.0
        pr.loc[{"time": "2042-07-15"}] = 6.0
        pr.loc[{"time": "2043-07-15"}] = 6.0
        pr = pr.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": pr,
            "var_name": "pr",
            "index_name": "fraction_of_total",
            "threshold": build_threshold(
                "> 90 doy_per",
                threshold_min_value="1 mm/day",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")
        generic_functions.reset_bootstrap_profile()

        optimized = icclim.index(**common_kwargs).compute()
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_reason_code"] == "optimized_bootstrap_supported"
        assert (
            profile["bootstrap_family"]
            == "filtered_day_of_year_percentile_value_aggregate"
        )
        xr.testing.assert_allclose(
            optimized.fraction_of_total,
            reference.fraction_of_total,
        )

    def test_sum__filtered_optimized_bootstrap_matches_reference_on_overlap_years(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        time = pd.date_range("2042-01-01", periods=365 * 5 + 1, freq="D")
        pr = xr.DataArray(
            np.full((len(time), 1, 1), 0.2, dtype=float),
            dims=["time", "lat", "lon"],
            coords={"time": time, "lat": [0], "lon": [0]},
            attrs={UNITS_KEY: "mm/day"},
            name="pr",
        )
        pr.loc[{"time": slice("2042-01-01", "2042-12-31")}] = 0.5
        pr.loc[{"time": slice("2043-01-01", "2043-12-31")}] = 3.0
        pr.loc[{"time": "2042-07-15"}] = 6.0
        pr.loc[{"time": "2043-07-15"}] = 6.0
        pr = pr.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": pr,
            "var_name": "pr",
            "index_name": "sum",
            "threshold": build_threshold(
                "> 90 doy_per",
                threshold_min_value="1 mm/day",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")

        optimized = icclim.index(**common_kwargs).compute()

        xr.testing.assert_allclose(
            optimized["sum"],
            reference["sum"],
        )

    def test_average__filtered_optimized_bootstrap_matches_reference_on_overlap_years(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        time = pd.date_range("2042-01-01", periods=365 * 5 + 1, freq="D")
        pr = xr.DataArray(
            np.full((len(time), 1, 1), 0.2, dtype=float),
            dims=["time", "lat", "lon"],
            coords={"time": time, "lat": [0], "lon": [0]},
            attrs={UNITS_KEY: "mm/day"},
            name="pr",
        )
        pr.loc[{"time": slice("2042-01-01", "2042-12-31")}] = 0.5
        pr.loc[{"time": slice("2043-01-01", "2043-12-31")}] = 3.0
        pr.loc[{"time": "2042-07-15"}] = 6.0
        pr.loc[{"time": "2043-07-15"}] = 6.0
        pr = pr.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": pr,
            "var_name": "pr",
            "index_name": "average",
            "threshold": build_threshold(
                "> 90 doy_per",
                threshold_min_value="1 mm/day",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")

        generic_functions.reset_bootstrap_profile()
        optimized = icclim.index(**common_kwargs).compute()
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_reason_code"] == "optimized_bootstrap_supported"
        xr.testing.assert_allclose(
            optimized.average,
            reference.average,
        )

    def test_count_occurrences__bounded_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 30 degC"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.count_occurrences(
            **{**common_kwargs, "in_files": tas.compute()}
        ).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.count_occurrences(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            default.count_occurrences.load(), eager.count_occurrences
        )

    def test_count_occurrences__compound_percentile_or_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 95 doy_per", "<= 10 doy_per"],
                logical_link="or",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.count_occurrences(
            **{**common_kwargs, "in_files": tas.compute()}
        ).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.count_occurrences(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"] == "optimized_compound_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            default.count_occurrences.load(), eager.count_occurrences
        )

    def test_average__bounded_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 30 degC"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.average(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.average(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(default.average.load(), eager.average)

    def test_sum__bounded_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 30 degC"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.sum(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.sum(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(default["sum"].load(), eager["sum"])

    def test_fraction_of_total__bounded_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 30 degC"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.fraction_of_total(
            **{**common_kwargs, "in_files": tas.compute()}
        ).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.fraction_of_total(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            default.fraction_of_total.load(),
            eager.fraction_of_total,
        )

    def test_count_occurrences__bounded_or_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 10 degC"],
                logical_link="or",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.count_occurrences(
            **{**common_kwargs, "in_files": tas.compute()}
        ).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.count_occurrences(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            default.count_occurrences.load(), eager.count_occurrences
        )

    def test_average__bounded_or_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 10 degC"],
                logical_link="or",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.average(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.average(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(default.average.load(), eager.average)

    def test_sum__bounded_or_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 10 degC"],
                logical_link="or",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.sum(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.sum(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(default["sum"].load(), eager["sum"])

    def test_fraction_of_total__bounded_or_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 10 degC"],
                logical_link="or",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.fraction_of_total(
            **{**common_kwargs, "in_files": tas.compute()}
        ).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.fraction_of_total(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_scalar_bounded_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            default.fraction_of_total.load(),
            eager.fraction_of_total,
        )

    def test_count_occurrences__compound_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 290.15
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 95 doy_per"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.count_occurrences(
            **{**common_kwargs, "in_files": tas.compute()}
        ).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.count_occurrences(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"] == "optimized_compound_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            default.count_occurrences.load(),
            eager.count_occurrences,
        )

    def test_average__compound_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 290.15
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 95 doy_per"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.average(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.average(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_compound_value_aggregate_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(default.average.load(), eager.average)

    def test_sum__compound_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 290.15
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 95 doy_per"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.sum(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.sum(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_compound_value_aggregate_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(default["sum"].load(), eager["sum"])

    def test_fraction_of_total__compound_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=32 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 290.15
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "threshold": build_threshold(
                thresholds=["> 90 doy_per", "<= 95 doy_per"],
                logical_link="and",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.fraction_of_total(
            **{**common_kwargs, "in_files": tas.compute()}
        ).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.fraction_of_total(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_compound_value_aggregate_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            default.fraction_of_total.load(),
            eager.fraction_of_total,
        )

    def test_count_occurrences__optimized_bootstrap_defers_threshold_materialization(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        threshold = build_threshold(
            "> 90 doy_per",
            doy_window_width=1,
            reference_period=("2042-01-01", "2043-12-31"),
        )

        res = icclim.count_occurrences(
            in_files=tas,
            var_name="tas",
            threshold=threshold,
            time_range=("2042-01-01", "2045-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="year",
            allow_missing_periods=True,
        )

        assert not threshold.is_ready
        assert not hasattr(res.count_occurrences.data, "__dask_graph__")

    @pytest.mark.parametrize("slice_mode", ["JJA", "ONDJFM"])
    def test_index_tx90p__dask_bootstrap_uses_optimized_tiled_seasonal_path(
        self,
        slice_mode,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[160:165] = 0
        tas[340:345] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "index_name": "tx90p",
            "in_files": tas,
            "doy_window_width": 1,
            "time_range": ("2042-01-01", "2045-12-31"),
            "base_period_time_range": ("2042-01-01", "2043-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": slice_mode,
        }

        eager = icclim.index(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.index(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_optimized_tile_count"] == 4
        xr.testing.assert_allclose(default.TX90p.load(), eager.TX90p)

    def test_index_tx90p__cftime_dask_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, use_cftime=True, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "index_name": "tx90p",
            "in_files": tas,
            "doy_window_width": 1,
            "time_range": ("2042-01-01", "2045-12-31"),
            "base_period_time_range": ("2042-01-01", "2043-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.index(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        default = icclim.index(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_count_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_count_reason_code"] == "optimized_bootstrap_supported"
        assert profile["bootstrap_optimized_tile_count"] == 4
        assert "bootstrap_safe_tile_count" not in profile
        xr.testing.assert_allclose(default.TX90p.load(), eager.TX90p)

    def test_index_tx90p__safe_bootstrap_uses_memory_budget(self, monkeypatch) -> None:
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", raising=False)
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "safe")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_MEMORY", "1B")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})

        generic_functions.reset_bootstrap_profile()
        res = icclim.index(
            index_name="tx90p",
            in_files=tas,
            doy_window_width=1,
            time_range=("2042-01-01", "2045-12-31"),
            base_period_time_range=("2042-01-01", "2043-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
            allow_missing_periods=True,
        )
        profile = generic_functions.get_bootstrap_profile()

        assert not hasattr(res.TX90p.data, "__dask_graph__")
        assert profile["bootstrap_safe_max_tile_cells"] == 1
        assert profile["bootstrap_safe_tile_count"] == 4

    def test_index_tx90p__safe_bootstrap_retries_on_memory_error(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "safe")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "4")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2)
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        original_compute_exceedance_mask = generic_functions._compute_exceedance_mask

        def fail_until_single_cell(*args, **kwargs):
            study = args[0]
            spatial_cells = 1
            for dim, size in study.sizes.items():
                if dim != "time":
                    spatial_cells *= size
            if spatial_cells > 1:
                msg = "simulated bootstrap tile memory pressure"
                raise MemoryError(msg)
            return original_compute_exceedance_mask(*args, **kwargs)

        monkeypatch.setattr(
            generic_functions,
            "_compute_exceedance_mask",
            fail_until_single_cell,
        )
        generic_functions.reset_bootstrap_profile()

        res = icclim.index(
            index_name="tx90p",
            in_files=tas,
            doy_window_width=1,
            time_range=("2042-01-01", "2045-12-31"),
            base_period_time_range=("2042-01-01", "2043-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
            allow_missing_periods=True,
        )
        profile = generic_functions.get_bootstrap_profile()

        assert not hasattr(res.TX90p.data, "__dask_graph__")
        assert profile["bootstrap_safe_memory_retry_count"] == 2
        assert profile["bootstrap_safe_max_tile_cells"] == 1
        assert profile["bootstrap_safe_tile_count"] == 4

    def test_index_wsdi__no_bootstrap_because_no_overlap(self) -> None:
        tas = stub_tas(tas_value=27 + K2C)
        tas[0:10] = 0
        res = icclim.index(
            index_name="wsdi",
            in_files=tas,
            doy_window_width=1,
            time_range=("2043-01-01", "2045-12-31"),
            base_period_time_range=("2042-01-01", "2042-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert REFERENCE_PERIOD_ID not in res.WSDI.attrs
        # 1 more day than in tas because of resample_doy that interpolate values
        assert res.WSDI.isel(time=0) == 11

    def test_index_csdi__no_bootstrap_because_no_overlap(self) -> None:
        tas = stub_tas(tas_value=2 + K2C)
        tas[0:10] = 35 + K2C
        res = icclim.index(
            index_name="csdi",
            in_files=tas,
            doy_window_width=1,
            time_range=("2043-01-01", "2045-12-31"),
            base_period_time_range=("2042-01-01", "2042-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="ms",
        )
        assert REFERENCE_PERIOD_ID not in res.CSDI.attrs
        # 1 more day than in tas because of resample_doy that interpolate values
        assert res.CSDI.isel(time=0) == 11

    def test_count_occurrences__date_event(self) -> None:
        tas = stub_tas(tas_value=2 + K2C)
        tas[10] = 35 + K2C
        res = icclim.index(
            tas,
            var_name=["tmin"],
            index_name="count_occurrences",
            threshold=">= 22 degree_Celsius",
            slice_mode="month",
            date_event=True,
        ).compute()
        assert "event_date_start" in res.coords
        assert "event_date_end" in res.coords
        assert res.count_occurrences.isel(time=0).event_date_end == np.datetime64(
            "2042-01-11",
        )
        assert res.count_occurrences.isel(time=0).event_date_start == np.datetime64(
            "2042-01-11",
        )

    def test_count_occurrences__to_percent(self) -> None:
        tas = stub_tas(tas_value=2 + K2C)
        tas[10] = 35 + K2C
        res = icclim.index(
            tas,
            var_name=["tmin"],
            index_name="count_occurrences",
            threshold=">= 22 degree_Celsius",
            slice_mode="month",
            out_unit="%",
        ).compute()
        assert res.count_occurrences.attrs[UNITS_KEY] == "%"
        assert res.count_occurrences.isel(time=0) == 1 / 31 * 100

    def test_count_occurrences__multiple_simple_thresholds(self) -> None:
        tas = stub_tas(tas_value=2 + K2C)
        tas[10] = 35 + K2C
        res = icclim.index(
            tas,
            var_name=["tmin"],
            index_name="count_occurrences",
            threshold=build_threshold(value=[1, 30], operator=">=", unit="degC"),
            slice_mode="month",
            save_thresholds=True,
        ).compute()
        assert res.count_occurrences.attrs[UNITS_KEY] == "d"
        assert res.count_occurrences.isel(time=0).sel(threshold=1) == 31
        # The 5 days rolling turn the 1 day unusual value into a 5 day time lapse
        assert res.count_occurrences.isel(time=0).sel(threshold=30) == 1

    def test_max_consecutive_occurrence__run_index(self) -> None:
        # Create a boolean sequence over 10 days: 3 trues, 2 falses, 4 trues, 1 false
        time = pd.date_range("2000-01-01", periods=10, freq="D")
        data = xr.DataArray(
            [25, 25, 25, 20, 20, 25, 25, 25, 25, 20],
            dims="time",
            coords={"time": time},
            attrs={"units": "degC"},
        )

        # `first` should report the max occurrence (4) and the index of the first True (2000-01-06)
        res_first = icclim.index(
            in_files=data,
            index_name="max_consecutive_occurrence",
            threshold=">= 25 degC",
            slice_mode="month",
            run_index="first",
            date_event=True,
            allow_missing_periods=True,
        ).compute()

        assert res_first.max_consecutive_occurrence.isel(time=0) == 4
        assert "event_date_start" in res_first.coords
        assert "event_date_end" in res_first.coords
        # Runs: Jan 1-3, Jan 6-9
        # Max run is Jan 6-9
        assert res_first.max_consecutive_occurrence.isel(
            time=0
        ).event_date_start == np.datetime64("2000-01-06")
        assert res_first.max_consecutive_occurrence.isel(
            time=0
        ).event_date_end == np.datetime64("2000-01-10")

        # `last` should report the max occurrence (4) but in some cases xclim behavior handles 'last' differently or at least passes it down.
        # we check it doesn't crash
        res_last = icclim.index(
            in_files=data,
            index_name="max_consecutive_occurrence",
            threshold=">= 25 degC",
            slice_mode="month",
            run_index="last",
            date_event=True,
            allow_missing_periods=True,
        ).compute()

        assert res_last.max_consecutive_occurrence.isel(time=0) == 4
        assert res_last.max_consecutive_occurrence.isel(
            time=0
        ).event_date_start == np.datetime64("2000-01-06")
        assert res_last.max_consecutive_occurrence.isel(
            time=0
        ).event_date_end == np.datetime64("2000-01-10")

    def test_sum_of_spell_lengths__multiple_spells(self) -> None:
        # 2 spells: 3 days and 4 days
        time = pd.date_range("2000-01-01", periods=10, freq="D")
        data = xr.DataArray(
            [25, 25, 25, 20, 25, 25, 25, 25, 20, 20],
            dims="time",
            coords={"time": time},
            attrs={"units": "degC"},
        )

        # sum_of_spell_lengths with min_spell_length=2 should be 3 + 4 = 7
        res = icclim.index(
            in_files=data,
            index_name="sum_of_spell_lengths",
            threshold=">= 25 degC",
            slice_mode="month",
            min_spell_length=2,
            allow_missing_periods=True,
        ).compute()

        assert res.sum_of_spell_lengths.isel(time=0) == 7

    def test_count_occurrences__multiple_doy_per_thresholds(self) -> None:
        tas = stub_tas(tas_value=2 + K2C)
        tas[10] = 35 + K2C
        res = icclim.index(
            tas,
            var_name=["tmin"],
            index_name="count_occurrences",
            threshold=build_threshold(value=[10, 99], operator=">=", unit="doy_per"),
            slice_mode="month",
            save_thresholds=True,
            base_period_time_range=BASE_PERIOD,
        ).compute()
        assert res.count_occurrences.attrs[UNITS_KEY] == "d"
        assert res.count_occurrences.isel(time=0).sel(percentiles=10) == 31
        # The 5 days rolling turn the 1 day unusual value into a 5 day time lapse
        assert res.count_occurrences.isel(time=0).sel(percentiles=99) == 26

    def test_count_occurrences__multiple_period_per_thresholds(self) -> None:
        tas = stub_tas(tas_value=-20 + K2C)
        tas[10] = 35 + K2C
        res = icclim.index(
            tas,
            var_name=["tmin"],
            index_name="count_occurrences",
            threshold=build_threshold(
                value=[10, 99.95],
                operator=">=",
                unit="period_per",
            ),
            slice_mode="month",
            save_thresholds=True,
            base_period_time_range=BASE_PERIOD,
        ).compute()
        assert res.count_occurrences.attrs[UNITS_KEY] == "d"
        assert res.count_occurrences.isel(time=0).sel(percentiles=10) == 31
        assert res.count_occurrences.isel(time=0).sel(percentiles=99.95) == 1

    def test_excess__on_doy_percentile(self) -> None:
        tas = stub_tas(tas_value=10 + K2C).rename("tas")
        tas[10] = 5 + K2C
        res = icclim.index(
            tas,
            index_name="excess",
            time_range=["2044-01-01", "2045-12-31"],
            threshold=build_threshold(
                "10 doy_per",
                doy_window_width=1,
                reference_period=["2042-01-01", "2042-12-31"],
            ),
            slice_mode="month",
            save_thresholds=True,
        ).compute()
        # not exactly 5 because of resample_doy interpolation
        np.testing.assert_almost_equal(res.excess.isel(time=0), 5.01369863)
        assert "tas_thresholds" in res.data_vars

    def test_deficit__on_doy_percentile(self) -> None:
        tas = stub_tas(tas_value=5 + K2C).rename("tas")
        tas[10] = 10 + K2C
        res = icclim.index(
            tas,
            index_name="deficit",
            time_range=["2044-01-01", "2045-12-31"],
            threshold=build_threshold(
                "10 doy_per",
                doy_window_width=1,
                reference_period=["2042-01-01", "2042-12-31"],
            ),
            slice_mode="month",
            save_thresholds=True,
        ).compute()
        # not exactly 5 because of resample_doy interpolation
        np.testing.assert_almost_equal(res.deficit.isel(time=0), 5.01369863)
        assert "tas_thresholds" in res.data_vars

    def test_txnd(self) -> None:
        tas = stub_tas(tas_value=2, lat_length=10, lon_length=10)
        normal_tas = stub_tas(tas_value=1, lat_length=10, lon_length=10)
        icclim.dcsc.txnd(in_files=tas, normal=normal_tas)

    def test_fraction_of_total(self) -> None:
        tas = stub_tas(tas_value=25 + K2C).rename("tas")
        tas[tas.time.dt.date == np.datetime64("2042-06-10")] = 10 + K2C
        res = icclim.index(
            tas,
            index_name="fraction_of_total",
            threshold="> 20 degree_Celsius",
            slice_mode="jja",
        ).compute()
        np.testing.assert_almost_equal(res.fraction_of_total.isel(time=0), 0.99562363)
        assert res.fraction_of_total.isel(time=1) == 1
        assert res.fraction_of_total.attrs[UNITS_KEY] == PART_OF_A_WHOLE_UNIT

    def test_fraction_of_total_percent(self) -> None:
        tas = stub_tas(tas_value=25 + K2C).rename("tas")
        tas[tas.time.dt.date == np.datetime64("2042-06-10")] = 10 + K2C
        res = icclim.index(
            tas,
            index_name="fraction_of_total",
            threshold="> 20 degree_Celsius",
            out_unit="%",
            slice_mode="jja",
        ).compute()
        np.testing.assert_almost_equal(res.fraction_of_total.isel(time=0), 99.56236324)
        assert res.fraction_of_total.isel(time=1) == 100
        assert res.fraction_of_total.attrs[UNITS_KEY] == "%"

    def test_fraction_of_total__dask_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2).rename("tas")
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "index_name": "fraction_of_total",
            "threshold": build_threshold(
                "> 90 doy_per",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
            "allow_missing_periods": True,
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")
        generic_functions.reset_bootstrap_profile()

        optimized = icclim.index(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert not hasattr(optimized.fraction_of_total.data, "__dask_graph__")
        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_reason_code"] == "optimized_bootstrap_supported"
        assert profile["bootstrap_family"] == "day_of_year_percentile_value_aggregate"
        assert profile["bootstrap_optimized_tile_count"] == 4
        xr.testing.assert_allclose(
            optimized.fraction_of_total,
            reference.fraction_of_total,
        )

    def test_fraction_of_total__optimized_bootstrap_matches_reference_on_overlap_years(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=1, lon_length=1).rename("tas")
        tas.loc[{"time": slice("2042-01-01", "2042-12-31")}] = 26 + K2C
        tas.loc[{"time": slice("2043-01-01", "2043-12-31")}] = 30 + K2C
        tas.loc[{"time": "2042-07-15"}] = 28 + K2C
        tas.loc[{"time": "2043-07-15"}] = 28 + K2C
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "index_name": "fraction_of_total",
            "threshold": build_threshold(
                "> 90 doy_per",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")

        optimized = icclim.index(**common_kwargs).compute()

        xr.testing.assert_allclose(
            optimized.fraction_of_total,
            reference.fraction_of_total,
        )

    def test_fraction_of_total__compound_percentile_or_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2).rename("tas")
        tas[5:10] = 0
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "index_name": "fraction_of_total",
            "threshold": build_threshold(
                thresholds=["> 95 doy_per", "<= 10 doy_per"],
                logical_link="or",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        eager = icclim.index(**{**common_kwargs, "in_files": tas.compute()}).compute()
        generic_functions.reset_bootstrap_profile()

        optimized = icclim.index(**common_kwargs).compute()
        profile = generic_functions.get_bootstrap_profile()

        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert (
            profile["bootstrap_reason_code"]
            == "optimized_compound_value_aggregate_bootstrap_supported"
        )
        assert profile["bootstrap_family"] == "day_of_year_percentile_compound"
        xr.testing.assert_allclose(
            optimized.fraction_of_total,
            eager.fraction_of_total,
        )

    def test_sum__dask_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C).rename("tas")
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})

        icclim.index(
            in_files=tas,
            var_name="tas",
            index_name="sum",
            threshold=build_threshold(
                "> 90 doy_per",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            time_range=("2042-01-01", "2045-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="year",
        ).compute()

        profile = generic_functions.get_bootstrap_profile()
        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_reason_code"] == "optimized_bootstrap_supported"
        assert profile["bootstrap_family"] == "day_of_year_percentile_value_aggregate"

    def test_sum__optimized_bootstrap_matches_reference_on_overlap_years(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=1, lon_length=1).rename("tas")
        tas.loc[{"time": slice("2042-01-01", "2042-12-31")}] = 26 + K2C
        tas.loc[{"time": slice("2043-01-01", "2043-12-31")}] = 30 + K2C
        tas.loc[{"time": "2042-07-15"}] = 28 + K2C
        tas.loc[{"time": "2043-07-15"}] = 28 + K2C
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "index_name": "sum",
            "threshold": build_threshold(
                "> 90 doy_per",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")

        optimized = icclim.index(**common_kwargs).compute()

        xr.testing.assert_allclose(
            optimized["sum"],
            reference["sum"],
        )

    def test_average__dask_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C).rename("tas")
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})

        icclim.index(
            in_files=tas,
            var_name="tas",
            index_name="average",
            threshold=build_threshold(
                "> 90 doy_per",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            time_range=("2042-01-01", "2045-12-31"),
            out_file=self.OUTPUT_FILE,
            slice_mode="year",
        ).compute()

        profile = generic_functions.get_bootstrap_profile()
        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_reason_code"] == "optimized_bootstrap_supported"
        assert profile["bootstrap_family"] == "day_of_year_percentile_value_aggregate"

    def test_average__optimized_bootstrap_matches_reference_on_overlap_years(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=1, lon_length=1).rename("tas")
        tas.loc[{"time": slice("2042-01-01", "2042-12-31")}] = 26 + K2C
        tas.loc[{"time": slice("2043-01-01", "2043-12-31")}] = 30 + K2C
        tas.loc[{"time": "2042-07-15"}] = 28 + K2C
        tas.loc[{"time": "2043-07-15"}] = 28 + K2C
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "index_name": "average",
            "threshold": build_threshold(
                "> 90 doy_per",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")

        optimized = icclim.index(**common_kwargs).compute()

        xr.testing.assert_allclose(
            optimized.average,
            reference.average,
        )

    def test_sum_of_spell_lengths__dask_percentile_bootstrap_uses_optimized_path(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=2, lon_length=2).rename("tas")
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "index_name": "sum_of_spell_lengths",
            "threshold": build_threshold(
                "> 90 doy_per",
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
            "min_spell_length": 6,
            "allow_missing_periods": True,
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")
        generic_functions.reset_bootstrap_profile()

        optimized = icclim.index(**common_kwargs)
        profile = generic_functions.get_bootstrap_profile()

        assert not hasattr(optimized.sum_of_spell_lengths.data, "__dask_graph__")
        assert profile["bootstrap_execution_kind"] == "optimized_bootstrap"
        assert profile["bootstrap_reason_code"] == "optimized_bootstrap_supported"
        assert profile["bootstrap_family"] == "day_of_year_percentile_spell"
        assert profile["bootstrap_optimized_tile_count"] == 4
        xr.testing.assert_allclose(
            optimized.sum_of_spell_lengths,
            reference.sum_of_spell_lengths,
        )

    def test_sum_of_spell_lengths__optimized_bootstrap_matches_reference_on_overlap_years(
        self,
        monkeypatch,
    ) -> None:
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_SAFE_TILE_CELLS", "1")
        monkeypatch.setenv("ICCLIM_BOOTSTRAP_FAST_TILE_CELLS", "1")
        tas = stub_tas(tas_value=27 + K2C, lat_length=1, lon_length=1).rename("tas")
        tas.loc[{"time": slice("2042-01-01", "2042-12-31")}] = 26 + K2C
        tas.loc[{"time": slice("2043-01-01", "2043-12-31")}] = 30 + K2C
        tas.loc[{"time": slice("2042-07-10", "2042-07-16")}] = 28 + K2C
        tas.loc[{"time": slice("2043-07-10", "2043-07-16")}] = 28 + K2C
        tas = tas.chunk({"time": 365, "lat": 1, "lon": 1})
        common_kwargs = {
            "in_files": tas,
            "var_name": "tas",
            "index_name": "sum_of_spell_lengths",
            "threshold": build_threshold(
                "> 90 doy_per",
                doy_window_width=1,
                reference_period=("2042-01-01", "2043-12-31"),
            ),
            "time_range": ("2042-01-01", "2045-12-31"),
            "out_file": self.OUTPUT_FILE,
            "slice_mode": "year",
            "min_spell_length": 6,
        }

        monkeypatch.setenv("ICCLIM_BOOTSTRAP_MODE", "default")
        reference = icclim.index(**common_kwargs).compute()
        monkeypatch.delenv("ICCLIM_BOOTSTRAP_MODE")

        optimized = icclim.index(**common_kwargs).compute()

        xr.testing.assert_allclose(
            optimized.sum_of_spell_lengths,
            reference.sum_of_spell_lengths,
        )

    def test_std(self) -> None:
        tas = stub_tas(tas_value=25 + K2C).rename("tas")
        res = icclim.index(
            tas,
            index_name="standard_deviation",
        ).compute()
        np.testing.assert_almost_equal(res.standard_deviation.isel(time=0), 0)
        assert (
            res.standard_deviation.attrs["units_metadata"] == "temperature: difference"
        )

    def test_temperature_units_metadata_distinguishes_scale_and_difference(
        self,
    ) -> None:
        tas = stub_tas(tas_value=10 + K2C).rename("tas")
        tasmax = stub_tas(tas_value=30 + K2C).rename("tasmax")
        tasmin = stub_tas(tas_value=10 + K2C).rename("tasmin")

        tg = icclim.index(tas, index_name="TG").TG
        txx = icclim.index(tasmax, index_name="TXx").TXx
        dtr = icclim.index(
            [tasmax, tasmin],
            var_name=["tasmax", "tasmin"],
            index_name="DTR",
        ).DTR

        assert tg.attrs["units_metadata"] == "temperature: on_scale"
        assert txx.attrs["units_metadata"] == "temperature: on_scale"
        assert dtr.attrs["units_metadata"] == "temperature: difference"

    def test_slice_mode__between_date(self) -> None:
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        precipitation = xr.DataArray(
            np.ones(365),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "mm/day"},
        )
        precipitation[0:5] = [0.1, 0.1, 0.1, 2, 3]
        cdd = icclim.cdd(
            in_files=precipitation,
            slice_mode=["season", ["01-02", "01-05"]],
        ).CDD
        # The 01-01 value is ignored because we clip the wanted season before computing
        # the index
        np.testing.assert_almost_equal(cdd.isel(time=0), 2)

    def test_rr_with_slice_mode__week(self) -> None:
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        precipitation = xr.DataArray(
            np.zeros(365),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "mm/day"},
        )
        precipitation[0:5] = [0.1, 0.1, 0.1, 2, 3]
        rr = icclim.rr(
            in_files=precipitation,
            slice_mode="W",
            allow_missing_periods=True,
        ).RR
        # The 01-01 value is ignored because we clip the wanted season before computing
        # the index
        np.testing.assert_almost_equal(rr.isel(time=0), 0.2)
        np.testing.assert_almost_equal(rr.isel(time=1), 5.1)

    def test_rr_with_slice_mode__4_weeks(self) -> None:
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        precipitation = xr.DataArray(
            np.zeros(365),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "mm/day"},
        )
        precipitation[0:5] = [0.1, 0.1, 0.1, 2, 3]
        rr = icclim.rr(
            in_files=precipitation,
            slice_mode="2W-FRI",
            allow_missing_periods=True,
        )
        # The 01-01 value is ignored because we clip the wanted season before computing
        # the index
        np.testing.assert_almost_equal(rr.RR.isel(time=0), 5.3)
        np.testing.assert_almost_equal(rr.RR.isel(time=1), 0)

    def test_mm_to_mmday(self) -> None:
        # GIVEN
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        precip = xr.DataArray(
            np.ones(365),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "mm", "standard_name": "thickness_of_rainfall_amount"},
        )
        precip.loc[{"time": slice("2000-01-01", "2000-01-05")}] = 50
        # WHEN
        r10mm = icclim.r10mm(in_files=precip, slice_mode="month")
        # THEN
        assert r10mm.isel(time=0) == 5

    def test_mm_to_mmday__error_bas_standard_name(self) -> None:
        # GIVEN
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        precip = xr.DataArray(
            np.ones(365),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "mm", "standard_name": "HeHoCacao"},
        )
        precip.loc[{"time": slice("2000-01-01", "2000-01-05")}] = 50
        # THEN
        with pytest.raises(InvalidIcclimArgumentError):
            # WHEN
            icclim.r10mm(in_files=precip)

    def test_ddnorth(self) -> None:
        # GIVEN
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        dd = xr.DataArray(
            np.full(365, 300),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "degree"},
        )
        dd.loc[{"time": slice("2000-01-01", "2000-01-05")}] = 20  # north
        dd.loc[{"time": slice("2000-01-06", "2000-01-10")}] = 320  # north
        dd.loc[{"time": slice("2000-01-11", "2000-01-31")}] = 60  # east
        # WHEN
        ddnorth = icclim.ddnorth(in_files=dd, slice_mode="month").DDnorth.compute()
        # THEN
        np.testing.assert_almost_equal(ddnorth.isel(time=0), 10)

    def test_ddeast(self) -> None:
        # GIVEN
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        dd = xr.DataArray(
            np.full(365, 300),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "degree"},
        )
        dd.loc[{"time": slice("2000-01-01", "2000-01-05")}] = 20  # north
        dd.loc[{"time": slice("2000-01-06", "2000-01-10")}] = 320  # north
        dd.loc[{"time": slice("2000-01-11", "2000-01-31")}] = 60  # east
        # WHEN
        ddeast = icclim.ddeast(in_files=dd, slice_mode="month").DDeast.compute()
        # THEN
        np.testing.assert_almost_equal(ddeast.isel(time=0), 21)

    def test_pp(self) -> None:
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        pressure = xr.DataArray(
            np.full(365, 1),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "hPa"},
        )
        pressure.loc[{"time": slice("2000-01-01", "2000-01-30")}] = 9
        pressure.loc[{"time": "2000-01-31"}] = 40

        # WHEN
        pp = icclim.pp(in_files=pressure, slice_mode="month").PP.compute()
        # THEN
        np.testing.assert_almost_equal(pp.isel(time=0), 10)

    def test_ss(self) -> None:
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        sunshine = xr.DataArray(
            np.full(365, 1),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "hours"},
        )
        # WHEN
        ss = icclim.ss(in_files=sunshine, slice_mode="month").SS.compute()
        # THEN
        np.testing.assert_almost_equal(ss.isel(time=0), 31)

    def test_rh(self) -> None:
        time_range = xr.DataArray(
            pd.date_range("2000", periods=365, freq="D"),
            dims=["time"],
        )
        humidity = xr.DataArray(
            np.full(365, 1),
            coords={"time": time_range, "lat": 1, "lon": 1},
            dims="time",
            attrs={"units": "%"},
        )
        humidity.loc[{"time": slice("2000-01-01", "2000-01-30")}] = 9
        humidity.loc[{"time": "2000-01-31"}] = 40
        # WHEN
        rh = icclim.rh(in_files=humidity, slice_mode="month").RH.compute()
        # THEN
        np.testing.assert_almost_equal(rh.isel(time=0), 10)
        assert rh.attrs["units"] == "%"
        assert "units_metadata" not in rh.attrs
        assert rh.attrs["cell_methods"] == "time: mean over days"

    def test_generic_rh_alias_does_not_emit_false_metadata_for_mm_units(self) -> None:
        humidity = xr.DataArray(
            np.ones(31),
            coords={"time": pd.date_range("2001-01-01", periods=31, freq="D")},
            dims="time",
            name="RH",
            attrs={"units": "mm"},
        )

        with pytest.warns(
            UserWarning,
            match="units 'mm' are not dimensionless",
        ) as caught:
            result = icclim.index(
                humidity,
                index_name="sum",
                slice_mode="month",
                logs_verbosity="SILENT",
            )["sum"]

        assert result.attrs["units"] == "mm"
        assert result.attrs["standard_name"] == "unknown_variable"
        assert len(caught) == 1

    @pytest.mark.parametrize("subdaily_freq", ["1h", "3h", "6h"])
    def test_tg__subdaily_synthetic_matches_daily_input(
        self, subdaily_freq: str
    ) -> None:
        daily = stub_tas(tas_value=300.15).isel(time=slice(0, 4))
        steps_per_day = int(pd.Timedelta("1D") / pd.Timedelta(subdaily_freq))
        subdaily_time = pd.date_range(
            "2042-01-01",
            periods=steps_per_day * daily.sizes["time"],
            freq=subdaily_freq,
        )
        subdaily_values = np.repeat(daily.values, steps_per_day, axis=0)
        subdaily = xr.DataArray(
            subdaily_values,
            coords={"time": subdaily_time, "lat": daily.lat, "lon": daily.lon},
            dims=daily.dims,
            attrs=daily.attrs,
            name=daily.name,
        )

        res = icclim.index(
            index_name="TG",
            in_files=subdaily,
            slice_mode="day",
            out_file=self.OUTPUT_FILE,
        )

        np.testing.assert_allclose(
            res.TG.values.ravel(),
            np.full(daily.sizes["time"], 27.0),
        )
        tb = res.time_bounds.astype("datetime64[ns]")
        assert pd.Timestamp(tb.isel(time=0, bounds=0).item()) == pd.Timestamp(
            "2042-01-01 00:00:00"
        )
        assert pd.Timestamp(tb.isel(time=0, bounds=1).item()) == pd.Timestamp(
            "2042-01-01 00:00:00"
        )

    # TODO (#407): when the aggregation of sub-daily input to daily exists, this test
    # becomes the equality-after-aggregation test (sub-daily result == daily result).
    # The previous version of this test (#685) compared the sub-daily and daily results
    # on data that are constant within each day and with ``doy_window_width=1``, so it
    # passed by construction and did not show equality on real sub-daily data.
    @pytest.mark.parametrize("subdaily_freq", ["1h", "3h", "6h"])
    def test_tx90p__subdaily_input_raises_a_clear_error(
        self, subdaily_freq: str
    ) -> None:
        daily = stub_tas(tas_value=27 + K2C).isel(time=slice(0, 365 * 3))
        steps_per_day = int(pd.Timedelta("1D") / pd.Timedelta(subdaily_freq))
        subdaily_time = pd.date_range(
            "2042-01-01",
            periods=steps_per_day * daily.sizes["time"],
            freq=subdaily_freq,
        )
        subdaily = xr.DataArray(
            np.repeat(daily.values, steps_per_day, axis=0),
            coords={"time": subdaily_time, "lat": daily.lat, "lon": daily.lon},
            dims=daily.dims,
            attrs=daily.attrs,
            name=daily.name,
        )

        with pytest.raises(
            InvalidIcclimArgumentError, match="Aggregate the data to daily first"
        ) as err:
            icclim.index(
                index_name="tx90p",
                in_files=subdaily,
                doy_window_width=1,
                time_range=("2042-01-01", "2044-12-31"),
                base_period_time_range=("2042-01-01", "2043-12-31"),
                out_file=self.OUTPUT_FILE,
                slice_mode="month",
            )

        assert "TX90p" in err.value.args[0]
        assert f"'{subdaily_freq}'" in err.value.args[0]
