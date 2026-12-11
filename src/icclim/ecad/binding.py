"""Proxy icclim indicators that redirect to xclim indicators."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pandas import to_datetime

from icclim._core.generic.functions import get_single_var
from icclim._core.generic.indicator import Indicator
from icclim._core.model.subdaily_guard import check_subdaily_input_supported
from icclim._core.xclim_compat import (
    as_dataarray,
    get_comparison_kwarg,
    get_xclim_compute,
)
from icclim.exception import InvalidIcclimArgumentError
from icclim.frequency import FrequencyRegistry

if TYPE_CHECKING:
    import xarray

    from icclim._core.model.index_config import IndexConfig


class GrowingSeasonLength(Indicator):
    """
    Proxy for xclim.growing_season_length.

    icclim indicator that redirect to xclim `growing_season_length` indicator.
    """

    name = "growing_season_length"
    long_name = "ECAD Growing Season Length (Tmean > 5 degree_Celsius)"
    cell_methods = ""

    @property
    def standard_name(self) -> str:  # type: ignore[override]
        """Lazily access xclim to avoid triggering numba cache on import."""
        import xclim  # noqa: PLC0415

        return xclim.atmos.growing_season_length.standard_name

    def __call__(self, config: IndexConfig) -> xarray.DataArray:
        """Compute the growing season length."""
        import xclim  # noqa: PLC0415

        # This indicator does not go through ``Indicator.preprocess``.
        check_subdaily_input_supported(
            config.standard_index,
            config.climate_variables[0].source_frequency.pandas_freq,
        )
        study, _ = get_single_var(config.climate_variables)
        kwargs = {
            "tas": study,
            "thresh": "5 degree_Celsius",
            "window": 6,
            "mid_date": "07-01",
            "freq": config.frequency.pandas_freq,
        }
        if config.completeness_policy.is_applied:
            kwargs[get_comparison_kwarg(xclim.atmos.growing_season_length)] = ">"
            return as_dataarray(xclim.atmos.growing_season_length(**kwargs))
        result = get_xclim_compute().growing_season_length(
            tas=study,
            thresh="5 degree_Celsius",
            window=6,
            mid_date="07-01",
            freq=config.frequency.pandas_freq,
            op=">",
        )
        valid_period = study.notnull().resample(time=config.frequency.pandas_freq).any()
        result = result.where(valid_period)
        from xclim.core.formatting import update_history  # noqa: PLC0415

        result.attrs.update(
            units="days",
            long_name=self.long_name,
            standard_name=self.standard_name,
            cell_methods=self.cell_methods,
            history=update_history(
                "growing_season_length with icclim completeness disabled",
                study,
                new_name=self.name,
            ),
        )
        return result

    def preprocess(self, *args, **kwargs) -> list[xarray.DataArray]:
        """Not implemented as xclim indicator already handle pre/post processing."""
        raise NotImplementedError

    def postprocess(self, *args, **kwargs) -> xarray.DataArray:
        """Not implemented as xclim indicator already handle pre/post processing."""
        raise NotImplementedError

    __hash__ = None  # type: ignore[assignment]

    def __eq__(self, other: object) -> bool:
        """Check if the other object is a GrowingSeasonLength instance."""
        return isinstance(other, GrowingSeasonLength)


class StandardizedPrecipitationIndex3(Indicator):
    """
    Proxy for xclim.atmos.standardized_precipitation_index.

    icclim indicator that redirect to xclim `standardized_precipitation_index`
    indicator, with 3 MS frequency preconfigured.
    """

    name = "standardized_precipitation_index_3"
    long_name = "3-Month Standardized Precipitation Index (SPI3)"
    cell_methods = ""

    @property
    def standard_name(self) -> str:  # type: ignore[override]
        """Lazily access xclim to avoid triggering numba cache on import."""
        import xclim  # noqa: PLC0415

        return xclim.atmos.standardized_precipitation_index.standard_name

    def __call__(self, config: IndexConfig) -> xarray.DataArray:
        """Compute the 3-Month Standardized Precipitation Index."""
        import xclim  # noqa: PLC0415

        if config.frequency is not FrequencyRegistry.YEAR:  # year is default freq
            msg = "`slice_mode` cannot be configured when computing SPI3"
            raise InvalidIcclimArgumentError(msg)
        study, _ = get_single_var(config.climate_variables)
        # Parse with correct format
        study_cv = config.climate_variables[0]  # the ClimateVariable
        if study_cv.reference_period is None:
            msg = "reference_period is missing for SPI index"
            raise ValueError(msg)
        start, end = to_datetime(study_cv.reference_period, format="%m-%d-%Y")
        # Convert back to YYYY-MM-DD
        cal_start, cal_end = start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")
        return as_dataarray(
            xclim.atmos.standardized_precipitation_index(
                pr=study,
                freq="MS",
                window=3,
                cal_start=cal_start,
                cal_end=cal_end,
                dist="gamma",
                method="APP",
                fitkwargs={"floc": 0},
            )
        )

    def preprocess(self, *args, **kwargs) -> list[xarray.DataArray]:
        """Not implemented as xclim indicator already handle pre/post processing."""
        raise NotImplementedError

    def postprocess(self, *args, **kwargs) -> xarray.DataArray:
        """Not implemented as xclim indicator already handle pre/post processing."""
        raise NotImplementedError

    __hash__ = None  # type: ignore[assignment]

    def __eq__(self, other: object) -> bool:
        """Check if the other object is a StandardizedPrecipitationIndex3 instance."""
        return isinstance(other, StandardizedPrecipitationIndex3)


class StandardizedPrecipitationIndex6(Indicator):
    """
    Proxy for xclim.atmos.standardized_precipitation_index.

    icclim indicator that redirect to xclim `standardized_precipitation_index`
    indicator, with 6 MS configured.
    """

    name = "standardized_precipitation_index_6"
    long_name = "6-Month Standardized Precipitation Index (SPI6)"
    cell_methods = ""

    @property
    def standard_name(self) -> str:  # type: ignore[override]
        """Lazily access xclim to avoid triggering numba cache on import."""
        import xclim  # noqa: PLC0415

        return xclim.atmos.standardized_precipitation_index.standard_name

    def __call__(self, config: IndexConfig) -> xarray.DataArray:
        """Compute the 6-Month Standardized Precipitation Index."""
        import xclim  # noqa: PLC0415

        if config.frequency is not FrequencyRegistry.YEAR:  # year is default freq
            msg = "`slice_mode` cannot be configured when computing SPI6"
            raise InvalidIcclimArgumentError(msg)
        study, _ = get_single_var(config.climate_variables)
        # Parse with correct format
        study_cv = config.climate_variables[0]  # the ClimateVariable
        if study_cv.reference_period is None:
            msg = "reference_period is missing for SPI index"
            raise ValueError(msg)
        start, end = to_datetime(study_cv.reference_period, format="%m-%d-%Y")
        # Convert back to YYYY-MM-DD
        cal_start, cal_end = start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")
        return as_dataarray(
            xclim.atmos.standardized_precipitation_index(
                pr=study,
                freq="MS",
                window=6,
                cal_start=cal_start,
                cal_end=cal_end,
                dist="gamma",
                method="APP",
                fitkwargs={"floc": 0},
            )
        )

    def preprocess(self, *args, **kwargs) -> list[xarray.DataArray]:
        """Not implemented as xclim indicator already handle pre/post processing."""
        raise NotImplementedError

    def postprocess(self, *args, **kwargs) -> xarray.DataArray:
        """Not implemented as xclim indicator already handle pre/post processing."""
        raise NotImplementedError

    __hash__ = None  # type: ignore[assignment]

    def __eq__(self, other: object) -> bool:
        """Check if the other object is a StandardizedPrecipitationIndex6 instance."""
        return isinstance(other, StandardizedPrecipitationIndex6)
