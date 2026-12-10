"""Check the pinned CMAQ spectral table and CRACMM3 named rate contract."""

import json
import os
from pathlib import Path

import pytest

from scripts.cracmm3_photolysis import evaluate, pinned_text, read_table

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "mechanisms/openatmos/cracmm3"


def test_photolysis_configuration_covers_every_catalog_provider():
    config = json.loads((CATALOG / "photolysis.json").read_text())
    coverage = json.loads((CATALOG / "conversion-coverage.json").read_text())
    providers = {entry["required_provider"] for entry in coverage.values() if entry["rate_type"] == "PHOTOLYSIS"}
    assert len(config["providers"]) == len(providers) == 45
    assert set(config["providers"]) == providers
    assert len(config["bands"]) == 7
    for first, second in zip(config["bands"], config["bands"][1:]):
        assert first["end_nm"] == second["start_nm"]


def test_cmaq_spectral_rates_match_direct_reference_band_sum():
    path = os.environ.get("MKPP_CMAQ_PHOTOLYSIS_DIR")
    if not path:
        pytest.skip("set MKPP_CMAQ_PHOTOLYSIS_DIR to the pinned CSQY data and Fortran module")
    config = json.loads((CATALOG / "photolysis.json").read_text())
    directory = Path(path)
    table = pinned_text(directory / "CSQY_DATA_cracmm3", config["table"]["git_blob"])
    source = pinned_text(directory / "CSQY_DATA.F", config["evaluator"]["git_blob"])
    flux = [band["reference_solar_flux"] for band in config["bands"]]
    rows = read_table(table, config["providers"], config["reference_temperatures_k"], len(flux))
    rates = evaluate(config, table, source, 290.0, 2.5e19, flux, "gfortran")
    for name in ("NO2_RACM2", "O3O3P_NASA06", "O3O1D_NASA06"):
        cross = rows[name, 290.0, "CS"]
        yield_ = rows[name, 290.0, "EQY"]
        expected = sum(f * c * q for f, c, q in zip(flux, cross, yield_, strict=True))
        assert rates[name] == pytest.approx(expected, rel=2e-7)
    assert all(value == 0 for value in evaluate(config, table, source, 290.0, 2.5e19, [0.0] * 7, "gfortran").values())
