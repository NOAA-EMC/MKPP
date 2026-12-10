"""Validate the optional native ISORROPIA-Lite host bridge."""

import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def test_thermodynamics_config_uses_pinned_forward_solver():
    config = json.loads((ROOT / "mechanisms/openatmos/cracmm3/thermodynamics.json").read_text())
    gitmodules = (ROOT / ".gitmodules").read_text()
    assert config["repository"] in gitmodules
    assert config["revision"] == "90ba0d40f8c8eb2aaa208d741c8a9f70a32d67e0"
    assert config["formulation"] == "forward"
    assert config["family_order"] == [
        "sodium",
        "sulfate",
        "ammonium",
        "nitrate",
        "chloride",
        "calcium",
        "potassium",
        "magnesium",
    ]
    assert set(config["gas_products"].values()) == {"NH3", "HNO3", "HCL"}


def test_optional_native_isorropia_bridge():
    build = os.environ.get("MKPP_CRACMM3_THERMODYNAMICS_BUILD")
    if not build:
        pytest.skip("set MKPP_CRACMM3_THERMODYNAMICS_BUILD to the built native CTest directory")
    subprocess.run(
        ["ctest", "--test-dir", build, "--output-on-failure", "--no-tests=error", "-R", "^cracmm3_thermodynamics_smoke$"],
        check=True,
    )
