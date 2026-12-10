"""Check EP2 against the SAPRC99 and CRACMM2 inputs from pinned WRF and CMAQ definitions."""

import json
import math
from pathlib import Path

import pytest
from mkpp.lowering import _build_f_total
from mkpp.parser import load_mechanism

SAPRC = Path(__file__).resolve().parents[2] / "mechanisms/openatmos/saprc99/mechanism.json"


@pytest.mark.parametrize("density_species", ["AIR", "M", None])
@pytest.mark.parametrize("reference", ["SAPRC99", "CRACMM2"])
def test_ep2_reference_rates(tmp_path, density_species, reference):
    source = json.loads(SAPRC.read_text())
    (reaction,) = (entry for entry in source["reactions"] if entry["type"] == "EP2")
    if reference == "SAPRC99":
        factors = ((7.20e-15, 785), (4.10e-16, 1440), (1.90e-33, 725))
    else:
        # CMAQv6.0 CRACMM2 R057, in the source's molecule/cm³ basis.
        factors = ((2.40e-14, 460), (2.70e-17, 2199), (6.50e-34, 1335))
        for index, (a, c) in zip((0, 2, 3), factors, strict=True):
            reaction[f"A{index}"] = a
            reaction[f"C{index}"] = c

    species = ["OH", "HNO3", "NO3"]
    if density_species:
        species.append(density_species)
    path = tmp_path / "ep2.json"
    path.write_text(json.dumps({"species": [{"name": name} for name in species], "reactions": [reaction]}))
    (flux,) = _build_f_total(load_mechanism(path))["reaction_fluxes"]
    density_symbol = f"C_{density_species}" if density_species else "M_density"
    assert density_symbol in {symbol.name for symbol in flux.free_symbols}

    for temperature in (240.0, 298.0, 320.0):
        k0, k2, k3 = (a * math.exp(c / temperature) for a, c in factors)
        for density in (1e17, 1e18, 2.5e19):
            pressure_term = k3 * density
            expected = k0 + pressure_term / (1 + pressure_term / k2)
            values = {"Temp": temperature, density_symbol: density}
            actual = float(flux.subs({symbol: values.get(symbol.name, 1.0) for symbol in flux.free_symbols}))
            assert actual == pytest.approx(expected, rel=1e-10, abs=0)
