#!/usr/bin/env python3
"""Compare MKPP CRACMM3 rate expressions with the pinned CMAQ Fortran evaluator."""

import argparse
import hashlib
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import sympy as sp
from mkpp.cracmm3_rates import pack_runtime_rates
from mkpp.lowering import _build_f_total
from mkpp.parser import load_mechanism
from scipy.integrate import solve_ivp

DATA_BLOB = "09301c08e7fcfbaad29fe07020a62c2c303f8bc3"
FUNCTION_BLOB = "8a9566af64de43b4edfde3a04d14b3c3ab519aa0"
RELATIVE_TOLERANCE = 1e-4
ABSOLUTE_TOLERANCE = 1e-38
FORTRAN_DRIVER = """
program reference
  use RXNS_DATA, only: NRXNS, NPHOTAB, NHETERO, RXLABEL, NREACT, NPRDCT, IRR, SC, CHEMISTRY_SPC
  use RXNS_FUNCTION, only: CALC_RCONST
  implicit none
  real(8), parameter :: temps(3) = [240d0, 298d0, 320d0], densities(3) = [1d17, 1d18, 2.5d19]
  real(8) :: temp(1), press(1), h2o(1), sea(1), rki(1,NRXNS), phot(1,NPHOTAB), het(1,NHETERO)
  integer :: i, j, k, day, table
  open(newunit=table, file='stoichiometry.txt', status='replace')
  do k = 1, NRXNS
    do j = 1, NREACT(k)
      write(table,*) trim(RXLABEL(k)), ' R ', trim(CHEMISTRY_SPC(IRR(k,j))), 1.0d0
    end do
    do j = 1, NPRDCT(k)
      write(table,*) trim(RXLABEL(k)), ' P ', trim(CHEMISTRY_SPC(IRR(k,j+3))), SC(k,j)
    end do
  end do
  close(table)
  h2o = 0d0
  sea = 0.3d0
  read(*,*) phot
  do k = 1, NHETERO
    het(1,k) = 0.123d0 * k
  end do
  do day = 0, 1
    do i = 1, size(temps)
      temp = temps(i)
      do j = 1, size(densities)
        press = densities(j) * temp / 7.33981d21
        call CALC_RCONST(temp, press, h2o, phot, het, day == 1, sea, rki, 1)
        do k = 1, NRXNS
          write(*,'(I1,1X,3(ES25.16E3,1X),A,1X,ES25.16E3)') day, temp, densities(j), press, trim(RXLABEL(k)), rki(1,k)
        end do
      end do
    end do
  end do
end program reference
"""


def read_pinned_blob(path: Path, expected: str) -> str:
    content = path.read_bytes()
    actual = hashlib.sha1(f"blob {len(content)}\0".encode() + content).hexdigest()
    if actual != expected:
        raise ValueError(f"{path} does not match CMAQ v6.0 Git blob {expected}")
    return content.decode()


def run_reference(
    data_path: Path, function_path: Path, compiler: str, photolysis: dict[str, float] | None
) -> tuple[str, str, dict[str, int], dict[str, float]]:
    data = read_pinned_blob(data_path, DATA_BLOB)
    functions = read_pinned_blob(function_path, FUNCTION_BLOB)
    references = re.findall(r"PARAMETER\s*::\s*I([JK])_([A-Za-z0-9_]+)\s*=\s*(\d+)", data)
    providers = {name: int(index) for _, name, index in references}
    photo_names = sorted((name for kind, name, _ in references if kind == "J"), key=providers.__getitem__)
    if photolysis is None:
        photolysis = {name: 1e-5 * providers[name] for name in photo_names}
    if photolysis.keys() != set(photo_names) or any(not math.isfinite(x) or x < 0 for x in photolysis.values()):
        raise ValueError("photolysis input must provide every CMAQ name with a finite nonnegative s⁻¹ value")
    # Species mapping routines after CALC_RCONST require the rest of CCTM.
    # Keep the evaluator and its dependencies verbatim.
    end = re.search(r"^\s*END SUBROUTINE CALC_RCONST\b[^\n]*", functions, re.M)
    if end is None:
        raise ValueError("CALC_RCONST is missing from the pinned evaluator")
    standalone = functions[: end.end()].replace(", MAP_CHEMISTRY_SPECIES", "", 1)
    with TemporaryDirectory(prefix="mkpp-cracmm3-reference-") as directory:
        work = Path(directory)
        (work / "data.f90").write_text(data)
        (work / "functions.f90").write_text(standalone + "\nEND MODULE RXNS_FUNCTION\n")
        (work / "reference.f90").write_text(FORTRAN_DRIVER)
        subprocess.run(
            [compiler, "-O0", "data.f90", "functions.f90", "reference.f90", "-o", "reference"],
            cwd=work,
            check=True,
        )
        output = subprocess.check_output(
            [str(work / "reference")],
            cwd=work,
            text=True,
            input=" ".join(str(60 * photolysis[name]) for name in photo_names) + "\n",
        )
        stoich = (work / "stoichiometry.txt").read_text()
    return output, stoich, providers, photolysis


def compare(
    mechanism_path: Path,
    coverage_path: Path,
    reference_output: str,
    stoich_output: str,
    providers: dict[str, int],
    photolysis: dict[str, float],
    trajectory_output: Path | None = None,
) -> int:
    mechanism = load_mechanism(mechanism_path)
    coverage = json.loads(coverage_path.read_text())
    labels = [r.parameters.get("source reaction id", r.parameters["name"]) for r in mechanism.reactions]
    if len(labels) != 614 or len(set(labels)) != 614 or set(labels) != coverage.keys():
        raise ValueError("comparison requires the complete 614-record external-rate conversion")
    fluxes = _build_f_total(mechanism)["reaction_fluxes"]
    symbols = sorted(set().union(*(flux.free_symbols for flux in fluxes)), key=str)
    evaluate = sp.lambdify(symbols, fluxes, "math", cse=True)

    reference = defaultdict(dict)
    for line in reference_output.splitlines():
        day, temp, density, pressure, label, coefficient = line.split()
        reference[int(day), float(temp), float(density), float(pressure)][label] = float(coefficient)
    if len(reference) != 18 or any(set(case) != coverage.keys() for case in reference.values()):
        raise ValueError("CMAQ evaluator did not return the complete reference grid")

    failures = []
    max_relative_error = 0.0
    for (day, temperature, density, pressure), expected in reference.items():
        fixed = {
            "M": density,
            "O2": 0.2095 * density,
            "N2": 0.7808 * density,
            "H2": 0.56e-6 * density,
            "CH4": 1.85e-6 * density,
            "H2O": 0.0,
        }
        values = {
            "Temp": temperature,
            "M_density": density,
            "C_CMAQ_PRESSURE_ATM": pressure,
            "C_CMAQ_SEAWATER_FRACTION": 0.3,
            "C_CMAQ_SUNLIGHT": day,
            **{f"C_{name}": value for name, value in fixed.items()},
        }
        for entry in coverage.values():
            if entry["rate_type"] == "PHOTOLYSIS":
                values[f"J_{entry['runtime_slot']}"] = day * photolysis[entry["required_provider"]]
            elif entry["rate_type"] == "USER_DEFINED":
                order = entry["reaction_order"]
                index = providers[entry["required_provider"]]
                values[f"Rate_{entry['runtime_slot']}"] = 0.123 * index / (60 * (density / 1e6) ** (order - 1))
        actual = evaluate(*(values.get(str(symbol), 1.0) for symbol in symbols))
        for label, reaction, rate in zip(labels, mechanism.reactions, actual, strict=True):
            # CMAQ has already absorbed the fixed-species concentrations into RKI.
            order = sum(count for species, count in reaction.reactants.items() if species not in fixed)
            target = expected[label] / (60 * (density / 1e6) ** (order - 1))
            if target != 0:
                max_relative_error = max(max_relative_error, abs(rate / target - 1))
            if not math.isclose(rate, target, rel_tol=RELATIVE_TOLERANCE, abs_tol=ABSOLUTE_TOLERANCE):
                failures.append((label, day, temperature, density, rate, target))

    stoichiometry = defaultdict(Counter)
    for line in stoich_output.splitlines():
        label, side, species, coefficient = line.split()
        stoichiometry[label, side][species] += float(coefficient)
    fixed_species = {species.name for species in mechanism.species if species.role == "fixed"}
    for label, reaction in zip(labels, mechanism.reactions, strict=True):
        for side, coefficients in (("R", reaction.reactants), ("P", reaction.products)):
            actual_stoich = {name: value for name, value in coefficients.items() if name not in fixed_species and value}
            expected_stoich = {name: value for name, value in stoichiometry[label, side].items() if value}
            if actual_stoich.keys() != expected_stoich.keys() or any(
                not math.isclose(value, expected_stoich[name], rel_tol=RELATIVE_TOLERANCE) for name, value in actual_stoich.items()
            ):
                raise ValueError(f"stoichiometry mismatch in {label} ({side})")
    print(f"{len(labels)} reaction stoichiometries matched the CMAQ tables")
    if trajectory_output is not None and not failures:
        case = next(case for case in reference if case[:3] == (1, 298.0, 2.5e19))
        write_trajectory(trajectory_output, case, reference[case], stoichiometry, coverage, providers, photolysis)

    count = len(reference) * len(labels)
    print(f"{count - len(failures)}/{count} rate points passed; maximum relative error {max_relative_error:.6g}")
    for failure in failures[:10]:
        print(*failure)
    return int(bool(failures))


def write_trajectory(path, case, coefficients, stoichiometry, coverage, providers, photolysis):
    """Integrate the compiled CMAQ rates and stoichiometry independently in ppm/min."""
    _, temperature, density, pressure = case
    labels = list(coefficients)
    names = sorted({species for terms in stoichiometry.values() for species in terms})
    indices = {name: index for index, name in enumerate(names)}
    rate_constants = np.array([coefficients[label] for label in labels])
    tendency = np.zeros((len(names), len(labels)))
    reactants = np.full((len(labels), 3), len(names), dtype=int)
    for index, label in enumerate(labels):
        active_reactants = []
        for species, coefficient in stoichiometry[label, "R"].items():
            tendency[indices[species], index] -= coefficient
            active_reactants.extend([indices[species]] * int(coefficient))
        reactants[index, : len(active_reactants)] = active_reactants
        for species, coefficient in stoichiometry[label, "P"].items():
            tendency[indices[species], index] += coefficient

    initial = np.full(len(names), 1e-10)
    for species, ppm in {
        "O3": 0.04,
        "NO2": 0.002,
        "CO": 0.12,
        "HO": 1e-8,
        "HO2": 1e-7,
        "HNO3": 0.001,
        "N2O5": 1e-6,
        "SO2": 0.001,
        "GLY": 1e-5,
        "H2O2": 5e-5,
    }.items():
        initial[indices[species]] = ppm

    def rhs(_time, state):
        with_identity = np.append(state, 1.0)
        flux = rate_constants * np.prod(with_identity[reactants], axis=1)
        return tendency @ flux

    elapsed_seconds = np.arange(1, 11, dtype=float) * 10
    solution = solve_ivp(
        rhs,
        (0.0, elapsed_seconds[-1] / 60),
        initial,
        method="BDF",
        t_eval=elapsed_seconds / 60,
        rtol=1e-10,
        atol=1e-16,
    )
    if not solution.success or not np.all(np.isfinite(solution.y)):
        raise ValueError(f"CMAQ reference integration failed: {solution.message}")

    number_scale = density / 1e6
    inputs = {}
    for entry in coverage.values():
        if "required_provider" not in entry:
            continue
        name = entry["required_provider"]
        if entry["rate_type"] == "PHOTOLYSIS":
            inputs[name] = photolysis[name]
        else:
            inputs[name] = 0.123 * providers[name] / (60 * number_scale ** (entry["reaction_order"] - 1))
    packed = pack_runtime_rates(coverage, [inputs])
    fixed = {
        "M": density,
        "O2": 0.2095 * density,
        "N2": 0.7808 * density,
        "H2": 0.56e-6 * density,
        "CH4": 1.85e-6 * density,
        "H2O": 0.0,
        "CMAQ_PRESSURE_ATM": pressure,
        "CMAQ_SEAWATER_FRACTION": 0.3,
        "CMAQ_SUNLIGHT": 1.0,
    }
    with path.open("w") as output:
        print(temperature, pressure * 101325, density, len(packed), len(fixed), len(names), len(elapsed_seconds), file=output)
        print(*packed, file=output)
        for species, value in fixed.items():
            print(species, value, file=output)
        for species, value in zip(names, initial, strict=True):
            print(species, value * number_scale, file=output)
        for time, values in zip(elapsed_seconds, solution.y.T, strict=True):
            print(time, *(values * number_scale), file=output)
    print(f"wrote independent trajectory for {len(names)} species to {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mechanism", type=Path)
    parser.add_argument("coverage", type=Path)
    parser.add_argument("cmaq_data_module", type=Path)
    parser.add_argument("cmaq_function_module", type=Path)
    parser.add_argument("--compiler", default="gfortran")
    parser.add_argument("--trajectory-output", type=Path)
    parser.add_argument("--photolysis-rates-json", type=Path)
    args = parser.parse_args()
    photolysis = json.loads(args.photolysis_rates_json.read_text()) if args.photolysis_rates_json else None
    reference, stoich, providers, photolysis = run_reference(
        args.cmaq_data_module,
        args.cmaq_function_module,
        args.compiler,
        photolysis,
    )
    return compare(args.mechanism, args.coverage, reference, stoich, providers, photolysis, args.trajectory_output)


if __name__ == "__main__":
    raise SystemExit(main())
