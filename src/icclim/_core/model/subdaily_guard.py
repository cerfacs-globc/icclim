"""
Temporary guard for the indices that cannot handle sub-daily input yet (#407).

The indices listed here are defined on daily values. Fed with a sub-daily series they
do not fail: they silently return numbers based on time steps instead of days. Until
each of them adapts to the source frequency (by aggregating to daily first, with an
aggregation chosen by the variable, or by a clear error where that is not sound),
``check_subdaily_input_supported`` raises a clear error.

To lift the guard for an index, delete its line below.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from icclim.exception import InvalidIcclimArgumentError
from icclim.frequency import is_subdaily_frequency

if TYPE_CHECKING:
    from icclim._core.model.standard_index import StandardIndex

# The value is the text of the registry definition (``StandardIndex.definition``) that
# makes the index daily by definition. Every index listed here was measured to give a
# different result on sub-daily input (#407 audit). For the percentile indices (R75p,
# R95p, R99p, their TOT variants, PQ90, PQ99, R99, PFL90) the percentile of a raw
# sub-daily series is computed over the steps, not over the daily values.
NOT_YET_SUBDAILY_CAPABLE_ECAD: dict[str, str] = {
    "TG90p": "Days when Tmean > 90th percentile.",
    "TN90p": "Days when Tmin > 90th percentile.",
    "TX90p": "Days when Tmax > 90th daily percentile.",
    "TG10p": "Days when Tmean < 10th percentile.",
    "TN10p": "Days when Tmin < 10th percentile.",
    "TX10p": "Days when Tmax < 10th percentile.",
    "WSDI": "Warm-spell duration index (days).",
    "CSDI": "Cold-spell duration index (days).",
    "CD": "Days with TG < 25th percentile of daily mean temperature and RR < 25th percentile of wet-day precipitation (RR >= 1 mm) (cold/dry days).",
    "CW": "Days with TG < 25th percentile of daily mean temperature and RR > 75th percentile of wet-day precipitation (RR >= 1 mm) (cold/wet days).",
    "WD": "Days with TG > 75th percentile of daily mean temperature and RR < 25th percentile of wet-day precipitation (RR >= 1 mm) (warm/dry days).",
    "WW": "Days with TG > 75th percentile of daily mean temperature and RR > 75th percentile of wet-day precipitation (RR >= 1 mm) (warm/wet days).",
    "RX5day": "Maximum 5-day total precipitation.",
    "PRCPTOT": "Total precipitation during Wet Days.",
    "HI": "Huglin Index: sum from 1 April to 30 September of ((TG - 10) + (TX - 10)) / 2 * K (daily TG and TX).",
    "BEDD": "Biologically Effective Degree Days: sum from 1 April to 30 September of min(max((TX + TN) / 2 - 10, 0), 9).",
    "R75p": "Days with RR > 75th percentile of daily amounts (moderate wet days).",
    "R95p": "Days with RR > 95th percentile of daily amounts (very wet days).",
    "R99p": "Days with RR > 99th percentile of daily amounts (extremely wet days).",
    "R75pTOT": "Precipitation fraction due to moderate wet days (> 75th percentile).",
    "R95pTOT": "Precipitation fraction due to very wet days (> 95th percentile).",
    "R99pTOT": "Precipitation fraction due to extremely wet days (> 99th percentile).",
    "vDTR": "Mean day-to-day variation in Diurnal Temperature Range.",
    "GSL": "Growing season length (6 consecutive days, no sub-daily input in xclim).",
}
NOT_YET_SUBDAILY_CAPABLE_DCSC: dict[str, str] = {
    "TX10": "Extrême froid de la température maximale journalière (10e centile de la température maximale).",
    "TX90": "Extrême chaud de la température maximale journalière (90e centile de la température maximale).",
    "TN10": "Extrême froid de la température minimale  journalière (10e centile de la température minimale).",
    "TN90": "Extrême chaud de la température minimale journalière (90e centile de la température minimale).",
    "PQ90": "Précipitation quotidienne intense (90e centile des précipitations).",
    "PQ99": "Précipitation quotidienne extrême (99e centile des précipitations).",
    "R99": "Nombre de jours de précipitations extrêmes.",
    "PFL90": "Fraction des précipitations journalières intenses.",
}


def is_not_yet_subdaily_capable(standard_index: StandardIndex | None) -> bool:
    """Tell if an index is daily by definition and not yet sub-daily capable."""
    from icclim.dcsc.registry import DcscIndexRegistry  # noqa: PLC0415
    from icclim.ecad.registry import EcadIndexRegistry  # noqa: PLC0415

    if standard_index is None:
        return False
    name = standard_index.short_name
    return (
        name in NOT_YET_SUBDAILY_CAPABLE_ECAD
        and standard_index == EcadIndexRegistry.lookup_no_error(name)
    ) or (
        name in NOT_YET_SUBDAILY_CAPABLE_DCSC
        and standard_index == DcscIndexRegistry.lookup_no_error(name)
    )


def check_subdaily_input_supported(
    standard_index: StandardIndex | None,
    source_freq: str | None,
) -> None:
    """
    Raise when a not yet sub-daily capable index is fed with sub-daily data.

    Parameters
    ----------
    standard_index : StandardIndex | None
        The index being computed. Generic indicators (None) are never guarded.
    source_freq : str | None
        The pandas frequency of the input data, for example ``"3h"``.

    Raises
    ------
    InvalidIcclimArgumentError
        If the input is sub-daily and the index is in the guard lists.
    """
    if source_freq is None or not is_not_yet_subdaily_capable(standard_index):
        return
    if not is_subdaily_frequency(source_freq):
        return
    name = standard_index.short_name  # type: ignore[union-attr]
    step = source_freq if source_freq[0].isdigit() else f"1{source_freq}"
    msg = (
        f"[icclim] {name} is defined on daily values and does not support sub-daily"
        f" input yet (detected time step: '{step}'). Aggregate the data to daily"
        " first, for example with `da.resample(time='1D').mean()` (or `.max()`,"
        " `.min()` or `.sum()`, as appropriate for the variable), and compute"
        f" {name} on the daily data."
    )
    raise InvalidIcclimArgumentError(msg)
