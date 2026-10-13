"""Independent numerical references for CADDForge's COSMO-RS calculation path."""
from pathlib import Path
import sys

import numpy as np
import opencosmorspy
from opencosmorspy import COSMORS, Parameterization

FIXTURES = Path(__file__).parent / "COSMO_ORCA"


def model() -> COSMORS:
    """Use public upstream water/ethanol inputs without invoking ORCA."""
    result = COSMORS(Parameterization("default_orca"))
    for name in ("water.orcacosmo", "ethanol.orcacosmo"):
        result.add_molecule([str(FIXTURES / name)])
    return result


def test_import_uses_installed_distribution() -> None:
    assert Path(opencosmorspy.__file__).resolve().is_relative_to(Path(sys.prefix).resolve())
    assert not Path(opencosmorspy.__file__).resolve().is_relative_to(Path(__file__).parents[1])


def test_water_ethanol_activity_coefficients_match_pinned_source() -> None:
    """References were evaluated with the unchanged pinned upstream source."""
    crs = model()
    crs.add_job(np.array([0.5, 0.5]), 298.15, refst="pure_component")
    actual = crs.calculate()
    reference = {
        "comb": [[-0.08708106569466452, -0.05363798918866396]],
        "enth": [[0.5297228165272347, 0.20585048438786058]],
        "tot": [[0.4426417508325702, 0.15221249519919655]],
    }
    for component, expected in reference.items():
        values = actual[component]["lng"]
        assert np.isfinite(values).all()
        np.testing.assert_allclose(values, expected, rtol=1e-8, atol=1e-10)


def test_pure_water_reference_state_has_zero_activity_coefficient() -> None:
    crs = model()
    crs.add_job(np.array([1.0, 0.0]), 298.15, refst="pure_component")
    actual = crs.calculate()
    for component in ("comb", "enth", "tot"):
        assert abs(float(actual[component]["lng"][0, 0])) < 1e-12
