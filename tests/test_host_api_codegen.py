"""Unit test suite for MKPP host model API Jinja2 codegen pipeline."""

import pytest
from mkpp.codegen import generate_headers, generate_host_api_headers
from mkpp.model import (
    AerosolRepresentation,
    MechanismDefinition,
    PhaseMode,
    ReactionDefinition,
    SpeciesDefinition,
)


@pytest.fixture
def dummy_mechanism():
    species = [
        SpeciesDefinition(name="O3", phase=PhaseMode.GAS),
        SpeciesDefinition(name="NO", phase=PhaseMode.GAS),
        SpeciesDefinition(name="NO2", phase=PhaseMode.GAS),
    ]
    reactions = [
        ReactionDefinition(
            reaction_type="ARRHENIUS",
            reactants={"NO": 1.0, "O3": 1.0},
            products={"NO2": 1.0},
            rate_expression="1.0e-12",
            parameters={"A": 1.0e-12, "B": 0.0, "C": 0.0},
        )
    ]
    return MechanismDefinition(
        name="test_chapman",
        description="Test Chapman Mechanism",
        aerosol_representation=AerosolRepresentation.BULK,
        species=species,
        phases=[],
        reactions=reactions,
    )


def test_generate_host_api_headers_standalone(dummy_mechanism, tmp_path):
    out_dir = str(tmp_path)
    results = generate_host_api_headers(dummy_mechanism, out_dir=out_dir)

    assert "c_header" in results
    assert "fortran_module" in results
    assert "cpp_header" in results
    assert "c_api_source" in results

    c_header_content = open(results["c_header"]).read()
    assert "mkpp_create_handle" in c_header_content
    assert "MKPP_NUM_SPECIES   3" in c_header_content

    fortran_content = open(results["fortran_module"]).read()
    assert "module mkpp_mod" in fortran_content
    assert "use, intrinsic :: iso_c_binding" in fortran_content

    cpp_header_content = open(results["cpp_header"]).read()
    assert "class MechanismContext" in cpp_header_content
    assert "getSpeciesIndex" in cpp_header_content

    c_api_content = open(results["c_api_source"]).read()
    assert "mkpp_set_state_ptrs" in c_api_content
    assert '"O3"' in c_api_content


def test_host_api_validates_fixed_layout_view_extents(dummy_mechanism, tmp_path):
    results = generate_host_api_headers(dummy_mechanism, out_dir=str(tmp_path))

    c_api_content = open(results["c_api_source"]).read()
    assert "Kokkos::LayoutLeft" in c_api_content
    assert "species_conc.extent(0)" in c_api_content
    assert "species_conc.extent(1)" in c_api_content
    assert "FATAL ERROR:" in c_api_content


def test_generate_headers_with_host_api_flag(dummy_mechanism, tmp_path):
    out_dir = str(tmp_path)
    results = generate_headers(dummy_mechanism, out_dir=out_dir, generate_host_api=True)

    assert "header" in results
    assert "manifest" in results
    assert "c_header" in results
    assert "fortran_module" in results
    assert "cpp_header" in results
    assert "c_api_source" in results


def test_named_photolysis_keeps_legacy_slots_and_applies_scale(dummy_mechanism, tmp_path):
    from pathlib import Path

    from mkpp.lowering import _build_f_total

    dummy_mechanism.reactions = [
        ReactionDefinition(
            reaction_type="PHOTOLYSIS",
            reactants={"NO2": 1.0},
            products={"NO": 1.0},
            rate_expression="",
            parameters=parameters,
        )
        for parameters in ({"name": "jno2", "scaling factor": 0.25}, {"A": "old_placeholder"})
    ]
    result = generate_host_api_headers(dummy_mechanism, out_dir=str(tmp_path))
    source = Path(result["c_api_source"]).read_text()
    assert '{"jno2", 0}' in source
    assert '{"J_1", 0}' in source
    assert '{"J_2", 1}' in source

    fluxes = _build_f_total(dummy_mechanism)["reaction_fluxes"]
    rates = {"C_NO2": 2.0, "J_0": 4.0, "J_1": 4.0}
    assert [float(flux.subs({symbol: rates[symbol.name] for symbol in flux.free_symbols})) for flux in fluxes] == [
        2.0,
        8.0,
    ]


@pytest.mark.parametrize(
    ("names", "diagnostic"),
    [
        (("jno2", "jno2"), "conflicting rate name"),
        (("J_2", None), "conflicting rate name"),
        (('invalid"name', None), "invalid rate name"),
    ],
)
def test_photolysis_rejects_invalid_slot_names(dummy_mechanism, tmp_path, names, diagnostic):
    dummy_mechanism.reactions = [
        ReactionDefinition(
            reaction_type="PHOTOLYSIS",
            reactants={"NO2": 1.0},
            products={"NO": 1.0},
            rate_expression="",
            parameters={"name": name},
        )
        for name in names
    ]
    with pytest.raises(ValueError, match=rf"Photolysis reaction \d+ has an? {diagnostic}"):
        generate_host_api_headers(dummy_mechanism, out_dir=str(tmp_path))


@pytest.mark.parametrize(
    ("aliases", "diagnostic"),
    [
        (("jbase", "jmiddle", None), None),
        (("unknown", "jmiddle", None), "unknown rate alias"),
        (("jlast", "jmiddle", None), "rate alias cycle"),
    ],
)
def test_photolysis_aliases_share_the_base_slot(tmp_path, aliases, diagnostic):
    import json
    from pathlib import Path

    from mkpp.lowering import _build_f_total
    from mkpp.parser import load_mechanism

    path = tmp_path / "photolysis.json"
    path.write_text(
        json.dumps(
            {
                "species": [{"name": name} for name in ("NO", "NO2")],
                "reactions": [
                    {
                        "type": "PHOTOLYSIS",
                        "reactants": {"NO2": 1.0},
                        "products": {"NO": 1.0},
                        "name": name,
                        "rate alias": alias,
                        "scaling factor": scale,
                    }
                    for name, alias, scale in zip(("jmiddle", "jlast", "jbase"), aliases, (0.25, 0.5, 2.0), strict=True)
                ],
            }
        )
    )
    mechanism = load_mechanism(path)
    if diagnostic:
        with pytest.raises(ValueError, match=rf"Photolysis reaction \d+ .*{diagnostic}"):
            generate_host_api_headers(mechanism, out_dir=str(tmp_path))
        return

    result = generate_host_api_headers(mechanism, out_dir=str(tmp_path))
    source = Path(result["c_api_source"]).read_text()
    for name in ("jmiddle", "jlast", "jbase"):
        assert f'{{"{name}", 2}}' in source
    assert '{"J_1", 0}' in source
    fluxes = _build_f_total(mechanism)["reaction_fluxes"]
    rates = {"C_NO2": 2.0, "J_2": 4.0}
    assert [float(flux.subs({symbol: rates[symbol.name] for symbol in flux.free_symbols})) for flux in fluxes] == [
        2.0,
        4.0,
        16.0,
    ]
