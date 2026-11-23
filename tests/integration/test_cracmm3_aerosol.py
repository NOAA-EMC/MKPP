"""Check modal host inputs against independent lognormal moment quadrature."""

import json
import math
from pathlib import Path

import pytest
from mkpp.cracmm3_rates import wet_mode_geometry
from mkpp.model import AerosolRepresentation, WetModalState
from mkpp.parser import load_mechanism
from scipy.integrate import quad

CATALOG = Path(__file__).resolve().parents[2] / "mechanisms/openatmos/cracmm3"


def test_cracmm3_catalog_declares_modal_host_state():
    mechanism = load_mechanism(CATALOG / "mechanism.json")
    config = json.loads((CATALOG / "aerosol.json").read_text())
    assert mechanism.aerosol_representation is AerosolRepresentation.MODAL
    aerosol_names = {species.name for species in mechanism.species if species.phase.value == "aerosol"}
    assert set(config["mechanism_species"]) == aerosol_names
    assert set(config["modes"]) == {"aitken", "accumulation", "coarse"}


@pytest.mark.parametrize(
    ("number", "diameter", "sigma"),
    [(1e9, 5e-8, 1.5), (2e8, 2e-7, 1.7), (1e6, 2e-6, 2.0)],
)
def test_wet_mode_geometry_matches_quadrature(number, diameter, sigma):
    geometry, third_moment = wet_mode_geometry(WetModalState(number, diameter, sigma))

    def moment(power):
        integral, _ = quad(lambda z: math.exp(power * z * math.log(sigma) - z * z / 2), -12, 12)
        return number * diameter**power * integral / math.sqrt(2 * math.pi)

    assert geometry.second_moment == pytest.approx(moment(2), rel=1e-12, abs=0)
    assert third_moment == pytest.approx(moment(3), rel=1e-12, abs=0)
    assert geometry.diameter == pytest.approx(moment(3) / moment(2), rel=1e-12, abs=0)


def test_empty_mode_has_no_surface_or_volume():
    geometry, third = wet_mode_geometry(WetModalState(0, 0, 1.0))
    assert geometry.second_moment == geometry.diameter == third == 0.0


def test_modal_masses_route_by_species_and_convert_to_mkpp_basis():
    from mkpp.cracmm3_rates import modal_species_number_concentrations

    config = json.loads((CATALOG / "aerosol.json").read_text())
    modes = {name: {} for name in config["modes"]}
    for name, metadata in config["mechanism_species"].items():
        modes[metadata["mode"]][name] = 0.0
    modes["aitken"]["ACLI"] = 3.55
    modes["accumulation"]["ACLJ"] = 7.1
    modes["coarse"]["ACLK"] = 10.65
    state = modal_species_number_concentrations(config["mechanism_species"], modes)
    assert state["ACLI"] == pytest.approx(6.02214076e10)
    assert state["ACLJ"] == pytest.approx(1.204428152e11)
    assert state["ACLK"] == pytest.approx(1.806642228e11)
    del modes["aitken"]["ACLI"]
    with pytest.raises(ValueError, match="missing mass for ACLI"):
        modal_species_number_concentrations(config["mechanism_species"], modes)
