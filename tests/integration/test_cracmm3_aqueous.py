"""Validate the host cloud sulfur chemistry bridge."""

import json
import math
from pathlib import Path

import pytest
from mkpp.cracmm3_aqueous import cloud_sulfate_tendency

CATALOG = Path(__file__).resolve().parents[2] / "mechanisms/openatmos/cracmm3"
STATE = {
    "H+": 1e-4,
    "SO2": 2e-7,
    "HSO3": 1e-6,
    "SO3": 1e-9,
    "H2O2": 2e-6,
    "O3": 1e-8,
    "OP1": 2e-7,
    "PAA": 1e-7,
    "FE3+": 1e-8,
    "MN2+": 2e-8,
    "SO4": 1e-5,
}
BUDGET = {"SIV": 1e-3, "H2O2": 1e-3, "O3": 1e-3, "OP1": 1e-3, "PAA": 1e-3}


def test_cloud_sulfate_reference_formulas_without_depletion():
    config = json.loads((CATALOG / "aqueous.json").read_text())
    assert config["source"]["git_blob"] == "64879d8b89bca1b998192f2c29f2876e425c278f"
    result = cloud_sulfate_tendency(298.0, 0.001, 1.0, STATE, BUDGET)
    conversion = 0.001 * 6.02214076e17
    expected = {
        "H2O2": 7.45e7 * 2e-6 * 1e-6 * 1e-4 / (1 + 13e-4),
        "O3": (2.4e4 * 2e-7 + 3.7e5 * 1e-6 + 1.5e9 * 1e-9) * 1e-8,
        "TMI": (750 * 2e-8 + 2600 * 1e-8 + 1e10 * 2e-8 * 1e-8) * 1.201e-6 / (1 + 75 * 1e-5**0.67),
        "OP1": 1.90e7 * 1e-4 * 2e-7 * 1e-6,
        "PAA": (3.60e7 * 1e-4 + 700) * 1e-6 * 1e-7,
    }
    assert result == pytest.approx({name: rate * conversion for name, rate in expected.items()}, rel=1e-12)


def test_cloud_sulfate_limits_oxidants_and_shared_sulfur():
    budget = dict.fromkeys(BUDGET, 1e-12)
    result = cloud_sulfate_tendency(298.0, 0.001, 10.0, STATE, budget)
    assert all(math.isfinite(value) and value > 0 for value in result.values())
    assert sum(result.values()) == pytest.approx(1e-12 / 10 * 0.001 * 6.02214076e17)


def test_cloud_sulfate_dry_cell_needs_no_dissolved_inputs():
    rates = cloud_sulfate_tendency(298.0, 0.0, 10.0, {}, {})
    assert set(rates) == {"H2O2", "O3", "TMI", "OP1", "PAA"}
    assert all(value == 0 for value in rates.values())
    with pytest.raises(ValueError, match=r"missing dissolved concentration.*H\+"):
        cloud_sulfate_tendency(298.0, 0.001, 10.0, {}, BUDGET)


def test_cloud_sulfate_matches_pinned_fortran_statements(tmp_path):
    import hashlib
    import os
    import re
    import subprocess

    source_path = os.environ.get("MKPP_CMAQ_AQUEOUS_SOURCE")
    if not source_path:
        pytest.skip("set MKPP_CMAQ_AQUEOUS_SOURCE to the pinned aqchem.F")
    raw = Path(source_path).read_bytes()
    blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert blob == "64879d8b89bca1b998192f2c29f2876e425c278f"
    lines = raw.decode().splitlines()

    def extract(pattern):
        index = next(i for i, line in enumerate(lines) if re.match(pattern, line))
        statements = [lines[index].split("!", 1)[0].strip()]
        for line in lines[index + 1 :]:
            continued = re.match(r"^ {5}&(.*)", line)
            if not continued:
                break
            statements.append(continued[1].split("!", 1)[0].strip())
        return " ".join(statements)

    coefficients = [extract(rf"^ +{name}\s*=") for name in ("RH2O2", "RMHP", "RPAA")]
    rates = [extract(rf"^ +DSIVDT\( {pathway} \) = -") for pathway in range(1, 6)]
    caps = [extract(rf"^ +DSIVDT\( {pathway} \) = MAX") for pathway in range(1, 6)]
    shared_cap = extract(r"^ +DSIV_SCALE = TSIV /")
    source = tmp_path / "reference.f90"
    source.write_text(f"""program reference
implicit none
real(8) :: TEMP, HPLUS, SO2L, HSO3, SO3, H2O2L, O3L, MHPL, PAAL, FE_OX, MN_OX, TS6
real(8) :: TSIV, TH2O2, TO3, TMHP, TPAA, RH2O2, RMHP, RPAA, SIV, DSIV_SCALE
real(8) :: DSIVDT(0:5), DTW(0:5)
read(*,*) TEMP, HPLUS, SO2L, HSO3, SO3, H2O2L, O3L, MHPL, PAAL, FE_OX, MN_OX, TS6
read(*,*) TSIV, TH2O2, TO3, TMHP, TPAA, DTW(0)
SIV=SO2L+HSO3+SO3
{chr(10).join(coefficients + rates + caps)}
DSIVDT(0)=SUM(DSIVDT(1:5))
IF (-DSIVDT(0)*DTW(0) .GT. TSIV) THEN
  {shared_cap}
  DSIVDT(1:5)=DSIVDT(1:5)*DSIV_SCALE
END IF
write(*,'(5(1X,ES25.16E3))') -DSIVDT(1:5)
end program
""")
    executable = tmp_path / "reference"
    subprocess.run(["gfortran", "-ffree-line-length-none", str(source), "-o", str(executable)], check=True)
    for temperature in (258.0, 278.0, 298.0):
        for budget in (BUDGET, dict.fromkeys(BUDGET, 1e-12)):
            inputs = " ".join(map(str, [temperature, *STATE.values()])) + "\n"
            inputs += " ".join(map(str, [*budget.values(), 10.0])) + "\n"
            reference = subprocess.check_output([str(executable)], input=inputs, text=True)
            expected = [float(value) * 0.001 * 6.02214076e17 for value in reference.split()]
            actual = cloud_sulfate_tendency(temperature, 0.001, 10.0, STATE, budget)
            assert list(actual.values()) == pytest.approx(expected, rel=1e-6, abs=0)
