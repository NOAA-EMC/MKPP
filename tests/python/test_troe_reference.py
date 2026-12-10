"""Verify the TS1 TROE activation terms against the pinned MICM inputs."""

import json
import math
from dataclasses import replace
from pathlib import Path

import pytest
from mkpp.lowering import _build_f_total
from mkpp.parser import load_mechanism

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "benchmarks/solver_comparison/sources/ts1/musica-config/ts1.json"
CATALOG = ROOT / "mechanisms/openatmos/ts1/mechanism.json"


def test_catalog_troe_rates_match_micm_reference():
    mechanism = load_mechanism(CATALOG)
    reference = json.loads(REFERENCE.read_text())["reactions"]
    # Convert mol/m³ in the MICM reference to molecule/cm³ in MKPP.
    kinetic_per_si = 6.02214076e17
    for reaction, expected in zip(mechanism.reactions, reference, strict=True):
        if expected["type"] != "TROE":
            continue
        order = sum(reactant.get("coefficient", 1.0) for reactant in expected["reactants"])
        (flux,) = _build_f_total(replace(mechanism, reactions=[reaction]))["reaction_fluxes"]
        for temperature in (240.0, 298.0, 320.0):
            for density in (1e17, 1e18, 2.5e19):
                low = expected["k0_A"] * (temperature / 300) ** expected["k0_B"]
                low *= (density / kinetic_per_si) * math.exp(expected["k0_C"] / temperature)
                high = expected["kinf_A"] * (temperature / 300) ** expected["kinf_B"]
                high *= math.exp(expected["kinf_C"] / temperature)
                ratio = low / high
                rate = low / (1 + ratio) * expected["Fc"] ** (1 / (1 + math.log10(ratio) ** 2))
                rate *= kinetic_per_si ** (1 - order)
                values = {"Temp": temperature, "C_M": density, "C_AIR": density, "M_density": density}
                actual = float(flux.subs({symbol: values.get(symbol.name, 1.0) for symbol in flux.free_symbols}))
                assert actual == pytest.approx(rate, rel=1e-10, abs=0)


@pytest.mark.parametrize("nested", [False, True])
@pytest.mark.parametrize("unsigned_activation_input", [False, True])
@pytest.mark.parametrize("signed_terms", [(0.0, 0.0), (-400.0, 200.0)])
def test_troe_input_formats_preserve_rate_conventions(nested, unsigned_activation_input, signed_terms):
    from mkpp.parser import parse_mechanism_micm

    c0, cinf = signed_terms
    sign = -1 if unsigned_activation_input else 1
    parameters = (
        {"k0": {"A": 2e-30, "C": sign * c0}, "kinf": {"A": 3e-12, "C": sign * cinf}}
        if nested
        else {"k0_A": 2e-30, "k0_C": sign * c0, "kinf_A": 3e-12, "kinf_C": sign * cinf}
    )
    data = {
        "species": [{"name": "X"}, {"name": "Y"}],
        "reactions": [{"type": "TROE", "reactants": {"X": 1}, "products": {"Y": 1}, **parameters}],
    }
    mechanism = parse_mechanism_micm("troe", data, convert_openatmos_activation_energy=unsigned_activation_input)
    (flux,) = _build_f_total(mechanism)["reaction_fluxes"]
    for temperature in (240.0, 298.0, 320.0):
        for density in (1e17, 1e18, 2.5e19):
            low = density * 2e-30 * math.exp(c0 / temperature)
            high = 3e-12 * math.exp(cinf / temperature)
            ratio = low / high
            expected = low / (1 + ratio) * 0.6 ** (1 / (1 + math.log10(ratio) ** 2))
            values = {"Temp": temperature, "M_density": density, "C_X": 1.0}
            actual = float(flux.subs({symbol: values[symbol.name] for symbol in flux.free_symbols}))
            assert actual == pytest.approx(expected, rel=1e-10, abs=0)
