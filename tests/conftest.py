"""Opt-in, strict baseline for defects in the preserved upstream tests."""
from __future__ import annotations

import pytest

MISSING_FIXTURE_TESTS = [
    "tests/test_cosmors.py::test_cosmors_refstate_conversion",
    "tests/test_cosmors.py::test_pm_vs_aim",
    "tests/test_cosmors.py::test_pm_gibbs_helmholtz",
    "tests/test_cosmors_integration.py::test_cosmors_lng_1",
    "tests/test_cosmors_integration.py::test_cosmors_refstate_conversion",
    "tests/test_cosmors_integration.py::test_pm_vs_aim",
    "tests/test_cosmors_integration.py::test_pm_gibbs_helmholtz",
]
KNOWN_FAILURES = {
    node: (FileNotFoundError, "Pinned upstream tests refer to missing/renamed COSMO fixture paths")
    for node in MISSING_FIXTURE_TESTS
}
KNOWN_FAILURES.update({
    "tests/test_input_parsers_orca.py::TestOrca::test_energy_dielectric":
        (TypeError, "Pinned fixture leaves the parser's dielectric-energy field unset"),
    "tests/test_input_parsers_orca.py::TestOrca::test_atm_nr":
        (NameError, "Pinned upstream test uses undefined variable info"),
    "tests/test_input_parsers_orca.py::TestOrca::test_seg_charge":
        (AssertionError, "Pinned fixture lacks the surface-charge values expected by this assertion"),
    "tests/test_input_parsers_orca.py::TestOrca::test_seg_sigma_raw":
        (AssertionError, "Pinned fixture lacks the raw sigma values expected by this assertion"),
})


def pytest_addoption(parser: pytest.Parser) -> None:
    """Keep upstream defects visible unless the documented CI profile is requested."""
    parser.addoption("--upstream-baseline", action="store_true", default=False,
                     help="Expect only the documented pinned-upstream test defects; XPASS fails")


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Unexpected exception types, new failures, and fixed defects fail CI."""
    if not config.getoption("--upstream-baseline"):
        return
    for item in items:
        if item.nodeid in KNOWN_FAILURES:
            exception, reason = KNOWN_FAILURES[item.nodeid]
            item.add_marker(pytest.mark.xfail(reason=reason, raises=exception, strict=True))
