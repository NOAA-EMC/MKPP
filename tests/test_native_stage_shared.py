"""Exercise state-dependent shared expressions and both LU backends."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest
from mkpp.codegen import generate_headers
from mkpp.parser import load_mechanism

ROOT = Path(__file__).resolve().parents[1]

# Slow equilibrium and a strong NH3 source move the totals ratio used by the
# shared table within a Rosenbrock substep. The harness uses this species order.
STAGEEQ_MECHANISM = {
    "description": "Stage-shared probe: slow NH4_NO3_SO4 equilibrium + EMIT->NH3 source",
    "metadata": {"mkpp_mechanism_id": "stageeq"},
    "name": "stageeq",
    "phases": [{"name": "gas"}],
    "reactions": [
        {
            "A": 0.2,
            "C": 0.0,
            "gas phase": "gas",
            "products": [{"coefficient": 1.0, "species name": "NH3"}],
            "reactants": [{"coefficient": 1.0, "species name": "EMIT"}],
            "type": "ARRHENIUS",
        },
        {
            "type": "EQUILIBRIUM",
            "system": "NH4_NO3_SO4",
            "total_species": {
                "sulfate": {"gas": "SO2", "aerosol": ["SO4"]},
                "reduced_nitrogen": {"gas": "NH3", "aerosol": ["NH4a"]},
                "oxidized_nitrogen": {"gas": "HNO3", "aerosol": ["NO3an1"]},
            },
            "equilibrium_constants": {
                "Kp_NH42SO4": {"A": 1.817e-25, "Tref": 298.15, "dH": -160000.0},
                "Kp_NH4HSO4": {"A": 0.01086, "Tref": 298.15, "dH": -40000.0},
                "Kp_NH4NO3": {"A": 4.39e-17, "Tref": 298.15, "dH": -74735.0},
            },
            "regime_blending": "sigmoid",
            "transition_width": 0.05,
            "relaxation_timescale_inv": 0.05,
        },
    ],
    "species": [
        {"name": "EMIT"},
        {"name": "SO2"},
        {"name": "SO4"},
        {"name": "NH3"},
        {"name": "NH4a"},
        {"name": "HNO3"},
        {"name": "NO3an1"},
    ],
}


def _generate(tmp_path: Path) -> Path:
    source = tmp_path / "mechanism.json"
    source.write_text(json.dumps(STAGEEQ_MECHANISM))
    mechanism = load_mechanism(str(source))
    generated = tmp_path / "generated"
    generate_headers(mechanism, out_dir=generated, emit_reference_backend=True)
    return generated


def test_stageeq_shared_shapes_depend_on_variable_species(tmp_path):
    """Premise check (no Kokkos needed): shared shapes must read NH3/NH4a state.

    If code generation ever stops routing these equilibrium shapes through
    the shared table over variable species, the native assertions below would
    pass vacuously; fail here instead with the reason named.
    """
    generated = _generate(tmp_path)
    shared = (generated / "stageeq" / "shared.hpp").read_text()
    # Physical indices 3/4 are NH3/NH4a; 1/2 are SO2/SO4.  All four are
    # variable species whose stage values depart from the substep start.
    for index in (1, 2, 3, 4):
        assert f"state[{index}]" in shared, f"shared table lost its state[{index}] dependence: {shared}"


def test_stage_shared_and_dense_reference_integrate(tmp_path):
    kokkos = os.environ.get("MKPP_TEST_KOKKOS_ROOT")
    if not kokkos:
        pytest.skip("set MKPP_TEST_KOKKOS_ROOT to run the native Kokkos integration gate")
    generated = _generate(tmp_path)
    harness = ROOT / "tests/native/stage_shared_integrate.cpp"
    cmake = tmp_path / "CMakeLists.txt"
    cmake.write_text(f"""cmake_minimum_required(VERSION 3.24)
project(stage_shared LANGUAGES CXX)
find_package(Kokkos 5.1.1 REQUIRED)
foreach(backend IN ITEMS compact reference)
  add_executable(${{backend}} "{harness}")
  target_compile_features(${{backend}} PRIVATE cxx_std_23)
  target_include_directories(${{backend}} PRIVATE "{generated}")
  target_link_libraries(${{backend}} PRIVATE Kokkos::kokkos)
endforeach()
target_compile_definitions(reference PRIVATE MKPP_USE_UNROLLED_REFERENCE)
""")
    executable_dir = Path(sys.executable).parent
    cmake_bin = shutil.which("cmake") or str(executable_dir / "cmake")
    ninja = shutil.which("ninja") or str(executable_dir / "ninja")
    build = tmp_path / "build"
    subprocess.run(
        [
            cmake_bin,
            "-S",
            str(tmp_path),
            "-B",
            str(build),
            "-G",
            "Ninja",
            f"-DCMAKE_MAKE_PROGRAM={ninja}",
            f"-DKokkos_ROOT={kokkos}",
            "-DCMAKE_BUILD_TYPE=Release",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run([cmake_bin, "--build", str(build), "--parallel", "2"], check=True, capture_output=True, text=True, timeout=600)

    def run(backend: str, dt: float, splits: int, seed: float) -> np.ndarray:
        output = subprocess.check_output([str(build / backend), str(dt), str(splits), str(seed)], text=True, timeout=120)
        return np.asarray(json.loads(output), dtype=float)

    # Seed the first substep at the full interval so the stage states can
    # depart substantially from the substep's initial state.
    big_compact = run("compact", dt=10.0, splits=1, seed=1.0)
    big_dense = run("reference", dt=10.0, splits=1, seed=1.0)
    # Refined trajectory through the same normal integrate() entry point.
    refined = run("compact", dt=10.0, splits=400, seed=1.0e-6)

    # Dense reference must reproduce the compact plan (bitwise on the fixed
    # templates; pre-fix it differed by ~2.6e-4 relative).
    np.testing.assert_allclose(big_dense, big_compact, rtol=1e-9, atol=1e-3, equal_nan=False)
    # Stage rates must use the shared table at the stage state: the single
    # big substep tracks the refined trajectory to ~2e-6 relative (pre-fix
    # ~5e-4), well inside Rosenbrock truncation at this dt.
    np.testing.assert_allclose(big_compact, refined, rtol=5e-5, atol=1e-3, equal_nan=False)
