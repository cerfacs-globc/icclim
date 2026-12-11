"""The list of indices guarded against sub-daily input matches the registries."""

from __future__ import annotations

import pytest

from icclim._core.model.subdaily_guard import (
    NOT_YET_SUBDAILY_CAPABLE_DCSC,
    NOT_YET_SUBDAILY_CAPABLE_ECAD,
    is_not_yet_subdaily_capable,
)
from icclim.dcsc.registry import DcscIndexRegistry
from icclim.ecad.registry import EcadIndexRegistry


@pytest.mark.parametrize(
    ("registry", "names"),
    [
        (EcadIndexRegistry, NOT_YET_SUBDAILY_CAPABLE_ECAD),
        (DcscIndexRegistry, NOT_YET_SUBDAILY_CAPABLE_DCSC),
    ],
)
def test_every_marked_name_is_a_registered_index(registry, names) -> None:
    for name, definition in names.items():
        standard_index = registry.lookup_no_error(name)
        assert standard_index is not None, name
        assert is_not_yet_subdaily_capable(standard_index)
        assert definition


def test_only_the_listed_indices_are_marked() -> None:
    marked = {
        i.short_name
        for registry in (EcadIndexRegistry, DcscIndexRegistry)
        for i in registry.values()
        if is_not_yet_subdaily_capable(i)
    }

    assert marked == set(NOT_YET_SUBDAILY_CAPABLE_ECAD) | set(
        NOT_YET_SUBDAILY_CAPABLE_DCSC
    )
    assert len(marked) == 22


def test_a_dcsc_name_does_not_mark_the_ecad_index_of_the_same_name() -> None:
    assert not is_not_yet_subdaily_capable(DcscIndexRegistry.lookup("CDD"))
    assert not is_not_yet_subdaily_capable(EcadIndexRegistry.lookup("CDD"))
