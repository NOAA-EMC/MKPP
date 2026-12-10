"""Compare bundled TS1 stoichiometry with the pinned MUSICA TS1 catalog."""

import hashlib
import json
from collections import Counter
from dataclasses import replace
from pathlib import Path

import pytest
from mkpp.lowering import _build_f_total
from mkpp.parser import load_mechanism

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "mechanisms/openatmos/ts1/mechanism.json"
SOURCE = ROOT / "benchmarks/solver_comparison/sources/ts1"


def _species(entries):
    totals = Counter()
    for entry in entries:
        totals[entry["species name"]] += entry["coefficient"]
    return totals


def test_ts1_catalog_stoichiometry_matches_pinned_musica():
    lock = json.loads((SOURCE / "musica-v1.lock.json").read_text())
    reference_entry = next(entry for entry in lock["files"] if entry["package_path"].endswith("/ts1.json"))
    reference_bytes = (ROOT / reference_entry["vendored_path"]).read_bytes()
    assert hashlib.sha256(reference_bytes).hexdigest() == reference_entry["sha256"]
    reference = json.loads(reference_bytes)["reactions"]
    catalog = json.loads(CATALOG.read_text())["reactions"]
    mechanism = load_mechanism(CATALOG)

    for index, (actual, expected, parsed) in enumerate(zip(catalog, reference, mechanism.reactions, strict=True)):
        assert actual["type"] == expected["type"], index
        for side in ("reactants", "products"):
            coefficients = _species(expected.get(side, []))
            assert _species(actual.get(side, [])) == coefficients, (index, side)
            if expected["type"] != "SURFACE":
                assert getattr(parsed, side) == dict(coefficients), (index, side)
        if expected["type"] == "SURFACE":
            assert actual["gas-phase species"] == expected["gas-phase species"], index
            assert parsed.reactants == {expected["gas-phase species"]: 1.0}, index
            products = _species(expected.get("gas-phase products", []))
            assert _species(actual.get("gas-phase products", [])) == products, index
            assert parsed.products == dict(products), index


@pytest.mark.parametrize(
    ("reactants", "products"),
    [
        ({"CH3O2", "TERPO2"}, {"CH2O": 0.95, "CH3OH": 0.25, "CH3COCH3": 0.025}),
        ({"CL2O2"}, {"CLO": 2.0}),
    ],
)
def test_ts1_reported_product_yields_reach_generated_tendencies(reactants, products):
    mechanism = load_mechanism(CATALOG)
    (reaction,) = (
        reaction
        for reaction in mechanism.reactions
        if set(reaction.reactants) == reactants and products.keys() <= reaction.products.keys()
    )
    lowered = _build_f_total(replace(mechanism, reactions=[reaction]))
    (flux,) = lowered["reaction_fluxes"]
    for species, coefficient in products.items():
        index = lowered["ordered_species"].index(species)
        assert float(lowered["f_total"][index] / flux) == pytest.approx(coefficient)
