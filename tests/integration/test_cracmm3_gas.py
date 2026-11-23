"""Check representative gas-rate mappings from the pinned CMAQ CRACMM3 source."""

import json
import math

import pytest
from mkpp.lowering import _build_f_total
from mkpp.parser import load_mechanism

# CMAQv6.0_9Oct2026, CCTM/src/MECHS/cracmm3/mech_cracmm3.def.
# The CM block uses molecule, cm, and second units. CMAQ @C means exp(-C/T).
CASES = [
    ("R034", "ARRHENIUS", ("O3", "HO"), "HO2", {"A": 1.7e-12, "C": -940.0}),
    ("R038", "ARRHENIUS", ("O3P", "O2", "M"), "O3", {"A": 6.10e-34, "B": -2.4}),
    ("R092", "ARRHENIUS", ("ACT", "HO"), "ACTP", {"A": 4.56e-14, "B": 3.65, "C": -427.0}),
    (
        "R057",
        "EP2",
        ("HNO3", "HO"),
        "NO3",
        {"A0": 2.4e-14, "C0": 460.0, "A2": 2.7e-17, "C2": 2199.0, "A3": 6.5e-34, "C3": 1335.0},
    ),
]


@pytest.mark.parametrize(("reaction_id", "kind", "reactants", "product", "parameters"), CASES)
def test_cracmm3_reference_tendency(tmp_path, reaction_id, kind, reactants, product, parameters):
    path = tmp_path / "cracmm3_case.json"
    species = set(reactants) | {product}
    path.write_text(
        json.dumps(
            {
                "species": [{"name": name, **({"role": "fixed"} if name == "M" else {})} for name in sorted(species)],
                "reactions": [
                    {
                        "name": reaction_id,
                        "type": kind,
                        "reactants": dict.fromkeys(reactants, 1.0),
                        "products": {product: 1.0},
                        **parameters,
                    }
                ],
            }
        )
    )
    lowered = _build_f_total(load_mechanism(path))
    tendency = lowered["f_total"][lowered["ordered_species"].index(product)]

    for temperature in (240.0, 298.0, 320.0):
        for density in (1e17, 1e18, 2.5e19):
            expected = {
                "R034": lambda: 1.7e-12 * math.exp(-940 / temperature),
                "R038": lambda: 6.10e-34 * (temperature / 300) ** -2.4 * density,
                "R092": lambda: 4.56e-14 * (temperature / 300) ** 3.65 * math.exp(-427 / temperature),
                "R057": lambda: (
                    2.4e-14 * math.exp(460 / temperature)
                    + pressure_term / (1 + pressure_term / (2.7e-17 * math.exp(2199 / temperature)))
                ),
            }
            pressure_term = 6.5e-34 * math.exp(1335 / temperature) * density
            values = {"Temp": temperature, "M_density": density, "C_M": density}
            actual = float(tendency.subs({symbol: values.get(symbol.name, 1.0) for symbol in tendency.free_symbols}))
            assert actual == pytest.approx(expected[reaction_id](), rel=1e-10, abs=0)


def test_converter_requires_opt_in_for_unmapped_reactions(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(
        "ELIMINATE =\nDELTA_C;\nEND ELIMINATE\n"
        "REACTIONS[CM] =\n"
        "<R034> O3 + HO = 0.5*HO2 + HO2 - 1.0*DELTA_C # 1.7D-12 @ 940.;\n"
        "<R057> HNO3 + HO = NO3 %2 # 2.4E-14 @ -460 & 2.7E-17 @ -2199 & 6.5E-34 @ -1335;\n"
        "<R001> O3 = O3P %H # 1.0;\n"
        "<AERO> HO2 = ASO4J # 1.0E-4;\n"
        "END MECH\n"
    )
    namelist = tmp_path / "gas.nml"
    namelist.write_text("\n".join(f"'{name}'," for name in ("O3", "HO", "HO2", "HNO3", "NO3")))
    output = tmp_path / "output"
    command = [sys.executable, str(converter), str(definition), str(namelist), str(output)]

    strict = subprocess.run(command, check=False, capture_output=True, text=True)
    assert strict.returncode == 1
    assert "2 unmapped reactions" in strict.stderr
    assert sorted(path.name for path in output.iterdir()) == ["conversion-coverage.json"]
    coverage = json.loads((output / "conversion-coverage.json").read_text())
    assert set(coverage) == {"R034", "R057", "R001", "AERO"}
    assert coverage["R001"]["status"] == coverage["AERO"]["status"] == "unresolved"

    subprocess.run([*command, "--allow-partial"], check=True)
    mechanism = load_mechanism(output / "cracmm3_gas_subset.json")
    arrhenius, ep2 = mechanism.reactions
    assert arrhenius.products == {"HO2": 1.5}
    assert arrhenius.parameters["C"] == -940.0
    assert ep2.parameters["C3"] == 1335.0


def test_converter_supports_shared_photolysis_and_two_term_ep3(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(
        "REACTIONS[CM] =\n"
        "<J1> O3 = O # 0.75/<J_O3>;\n"
        "<J2> O3 = O # 0.25/<J_O3>;\n"
        "<R045> HO2 + HO2 = H2O2 %3 # 3.0E-13 @ -460. & 2.1E-33 @ -920.;\n"
        "END MECH\n"
    )
    namelist = tmp_path / "gas.nml"
    namelist.write_text("\n".join(f"'{name}'," for name in ("O3", "O", "HO2", "H2O2")))
    subprocess.run([sys.executable, str(converter), str(definition), str(namelist), str(tmp_path)], check=True)
    mechanism = load_mechanism(tmp_path / "cracmm3_gas.json")
    lowered = _build_f_total(mechanism)
    photo_one, photo_two, ep3 = lowered["reaction_fluxes"]
    assert photo_one.free_symbols == photo_two.free_symbols
    assert float(photo_one / photo_two) == pytest.approx(3.0)
    assert [record["provider_slot"] for record in lowered["photolysis_reactions"]] == [0, 0]

    for temperature in (240.0, 298.0, 320.0):
        for density in (1e17, 1e18, 2.5e19):
            values = {"Temp": temperature, "M_density": density, "C_HO2": 1.0}
            actual = float(ep3.subs({symbol: values[symbol.name] for symbol in ep3.free_symbols}))
            expected = 3.0e-13 * math.exp(460 / temperature) + 2.1e-33 * math.exp(920 / temperature) * density
            assert actual == pytest.approx(expected, rel=1e-10, abs=0)


@pytest.mark.parametrize(
    ("source", "low", "high", "n", "fc"),
    [
        ("9.1E-32 ^ -1.5 & 3.0E-11 ^ 0.0", (9.1e-32, -1.5), (3.0e-11, 0), 1.0, 0.60),
        ("9.7E-29 ^ -5.6 & 9.3E-12 ^ -1.5 & 1.42 & 0.3", (9.7e-29, -5.6), (9.3e-12, -1.5), 0.3, 1.42),
        ("1.8E-31^-3.4@0.0 & 1.5E-11^-1.9@0.0 & 0.6", (1.8e-31, -3.4), (1.5e-11, -1.9), 1.0, 0.6),
    ],
)
def test_converter_troe_matches_cmaq_falloff(tmp_path, source, low, high, n, fc):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(f"REACTIONS[CM] =\n<R> A + B = C # {source};\nEND MECH\n")
    namelist = tmp_path / "gas.nml"
    namelist.write_text("'A',\n'B',\n'C',\n")
    subprocess.run([sys.executable, str(converter), str(definition), str(namelist), str(tmp_path)], check=True)
    mechanism = load_mechanism(tmp_path / "cracmm3_gas.json")
    assert mechanism.reactions[0].parameters["N"] == n
    assert mechanism.reactions[0].parameters["Fc"] == fc
    (flux,) = _build_f_total(mechanism)["reaction_fluxes"]
    for temperature in (240.0, 298.0, 320.0):
        for density in (1e17, 1e18, 2.5e19):
            k0 = low[0] * (temperature / 300) ** low[1] * density
            kinf = high[0] * (temperature / 300) ** high[1]
            ratio = k0 / kinf
            expected = k0 / (1 + ratio) * fc ** (1 / (1 + (math.log10(ratio) / n) ** 2))
            values = {"Temp": temperature, "M_density": density}
            actual = float(flux.subs({symbol: values.get(symbol.name, 1.0) for symbol in flux.free_symbols}))
            assert actual == pytest.approx(expected, rel=1e-10, abs=0)


def test_converter_expanded_ep3_matches_cmaq(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(
        "REACTIONS[CM] =\n"
        "<R051> NO + HO2 = HNO3 %3 # 6.095e-14^-1.0@-270.0"
        " & 6.857e-34^1.0@-270.0 & -5.968e-14@-270.0;\n"
        "END MECH\n"
    )
    namelist = tmp_path / "gas.nml"
    namelist.write_text("'NO',\n'HO2',\n'HNO3',\n")
    subprocess.run([sys.executable, str(converter), str(definition), str(namelist), str(tmp_path)], check=True)
    mechanism = load_mechanism(tmp_path / "cracmm3_gas.json")
    (flux,) = _build_f_total(mechanism)["reaction_fluxes"]

    for temperature in (240.0, 298.0, 320.0):
        for density in (1e17, 1e18, 2.5e19):
            scaled_temp = temperature / 300
            expected = (6.095e-14 / scaled_temp + 6.857e-34 * scaled_temp * density - 5.968e-14) * math.exp(270 / temperature)
            values = {"Temp": temperature, "M_density": density}
            actual = float(flux.subs({symbol: values.get(symbol.name, 1.0) for symbol in flux.free_symbols}))
            assert actual == pytest.approx(expected, rel=1e-10, abs=0)


def test_converter_linked_reverse_rate_matches_cmaq(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(
        "REACTIONS[CM] =\n"
        "<R063> NO3 + NO2 = N2O5 # 2.40E-30 ^ -3.0 & 1.6E-12 ^ +0.1;\n"
        "<R064> N2O5 = NO2 + NO3 # 5.80E-27 @ -10840.0 *E<R063>;\n"
        "END MECH\n"
    )
    namelist = tmp_path / "gas.nml"
    namelist.write_text("'NO3',\n'NO2',\n'N2O5',\n")
    subprocess.run([sys.executable, str(converter), str(definition), str(namelist), str(tmp_path)], check=True)
    mechanism = load_mechanism(tmp_path / "cracmm3_gas.json")
    forward, reverse = _build_f_total(mechanism)["reaction_fluxes"]
    for temperature in (240.0, 298.0, 320.0):
        for density in (1e17, 1e18, 2.5e19):
            values = {"Temp": temperature, "M_density": density}
            k_forward, k_reverse = (
                float(flux.subs({symbol: values.get(symbol.name, 1.0) for symbol in flux.free_symbols}))
                for flux in (forward, reverse)
            )
            expected_ratio = math.exp(-10840 / temperature) / 5.8e-27
            assert k_reverse / k_forward == pytest.approx(expected_ratio, rel=1e-10, abs=0)


def test_converter_halogen_loss_matches_cmaq_gates(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(
        "REACTIONS[CM] =\n" "<HAL_Ozone> O3 = %H # 1.0650E-12@-13.9058 & 1.4422E-08@-3.0844 & 8.4E-7;\n" "END MECH\n"
    )
    namelist = tmp_path / "gas.nml"
    namelist.write_text("'O3',\n")
    subprocess.run([sys.executable, str(converter), str(definition), str(namelist), str(tmp_path)], check=True)
    mechanism = load_mechanism(tmp_path / "cracmm3_gas.json")
    lowered = _build_f_total(mechanism)
    (flux,) = lowered["reaction_fluxes"]
    assert {sp.name for sp in mechanism.species if sp.role == "fixed"} == {
        "CMAQ_PRESSURE_ATM",
        "CMAQ_SEAWATER_FRACTION",
        "CMAQ_SUNLIGHT",
    }
    for pressure in (0.5, 1.0, 1.2):
        for seawater in (0.0, 0.001, 0.3):
            for sunlight in (0.0, 1.0):
                base = min(8.4e-7, 1.065e-12 * math.exp(13.9058 * pressure) + 1.4422e-8 * math.exp(3.0844 * pressure))
                expected = base * seawater if seawater > 0.001 and sunlight else 0.0
                values = {
                    "C_CMAQ_PRESSURE_ATM": pressure,
                    "C_CMAQ_SEAWATER_FRACTION": seawater,
                    "C_CMAQ_SUNLIGHT": sunlight,
                    "C_O3": 1.0,
                }
                actual = float(flux.subs({symbol: values[symbol.name] for symbol in flux.free_symbols}))
                assert actual == pytest.approx(expected, abs=0, rel=1e-10)


def test_converter_maps_accumulation_mode_species_only_with_namelist(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(
        "REACTIONS[CM] =\n"
        "<R> ATRPNJ = AHOMJ + HNO3 # 9.26E-05;\n"
        "<P> AHOMJ = 0.8*AMTN1J + 0.2*HNO3 # 0.01/<NO2_RACM2>;\n"
        "END MECH\n"
    )
    gas = tmp_path / "gas.nml"
    gas.write_text("'HNO3',\n")
    aerosol = tmp_path / "aerosol.nml"
    aerosol.write_text("'ATRPN',215,F,T,F,\n'AHOM',250,F,T,F,\n'AMTN1',262,F,T,F,\n")
    output = tmp_path / "out"
    command = [sys.executable, str(converter), str(definition), str(gas), str(output)]
    assert subprocess.run(command, check=False, capture_output=True).returncode == 1
    subprocess.run([*command, "--aerosol-namelist", str(aerosol)], check=True)
    mechanism = load_mechanism(output / "cracmm3_multiphase.json")
    assert {s.name: s.phase.value for s in mechanism.species} == {
        "AHOMJ": "aerosol",
        "AMTN1J": "aerosol",
        "ATRPNJ": "aerosol",
        "HNO3": "gas",
    }
    assert mechanism.reactions[0].parameters["A"] == 9.26e-5
    assert mechanism.reactions[1].products == {"AMTN1J": 0.8, "HNO3": 0.2}


def test_converter_external_heterogeneous_slots_preserve_photolysis(tmp_path):
    import subprocess
    import sys
    from pathlib import Path

    converter = Path(__file__).resolve().parents[2] / "scripts/convert_cracmm3.py"
    definition = tmp_path / "mech.def"
    definition.write_text(
        "REACTIONS[CM] =\n"
        "<H1> O3 = ASOATJ # 0.5~<HETERO_X>;\n"
        "<J1> O3 = O # 1.0/<J_O3>;\n"
        "<H2> ACLI = ASOATJ + ACLK # 2.0~<HETERO_X>;\n"
        "END MECH\n"
    )
    gas = tmp_path / "gas.nml"
    gas.write_text("'O3',\n'O',\n")
    aerosol = tmp_path / "aerosol.nml"
    aerosol.write_text("'ASOAT',200,F,T,F,\n'ACL',35,T,T,T,\n")
    command = [sys.executable, str(converter), str(definition), str(gas), str(tmp_path), "--aerosol-namelist", str(aerosol)]
    assert subprocess.run(command, check=False, capture_output=True).returncode == 1
    subprocess.run([*command, "--external-heterogeneous-rates"], check=True)
    mechanism = load_mechanism(tmp_path / "cracmm3_multiphase.json")
    coverage = json.loads((tmp_path / "conversion-coverage.json").read_text())
    assert coverage["H1"]["runtime_slot"] == coverage["H2"]["runtime_slot"] == 3
    assert coverage["H1"]["required_provider"] == "HETERO_X"
    assert coverage["J1"]["runtime_slot"] == 0
    from mkpp.cracmm3_rates import pack_runtime_rates

    assert pack_runtime_rates(coverage, [{"HETERO_X": 4.0, "J_O3": 3.0}]) == [3.0, 0.0, 0.0, 4.0]
    lowered = _build_f_total(mechanism)
    assert lowered["photolysis_count"] == 1
    for flux, expected in zip(lowered["reaction_fluxes"], (2.0, 3.0, 8.0), strict=True):
        values = {"Rate_3": 4.0, "J_0": 3.0}
        actual = float(flux.subs({symbol: values.get(symbol.name, 1.0) for symbol in flux.free_symbols}))
        assert actual == pytest.approx(expected)

    mechanism.reactions[0].parameters["external rate slot"] = 0
    with pytest.raises(ValueError, match="must follow all reaction-indexed slots"):
        _build_f_total(mechanism)
