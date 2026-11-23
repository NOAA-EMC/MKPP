#!/usr/bin/env python3
"""Compute CRACMM3 photolysis rates using pinned CMAQ CSQY and supplied actinic flux."""

import argparse
import hashlib
import json
import math
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "mechanisms/openatmos/cracmm3/photolysis.json"

SUPPORT = """
module runtime_vars
  implicit none
  integer, parameter :: logdev = 6
end module
module grid_conf
  implicit none
  integer, parameter :: nlays = 1
end module
subroutine m3exit(name, date, time, message, status)
  character(*) :: name, message
  integer :: date, time, status
  print *, name, message
  stop 1
end subroutine
"""

DRIVER = """
program evaluate_photo
  use csqy_data
  implicit none
  integer :: i, j, band
  real :: temp(1), dens(1), rate
  real, allocatable :: flux(:), cs(:,:,:), qy(:,:,:)

  read(*,*) mechanism_rates, nwl_ref, ireftemps
  allocate(wavelength(nwl_ref), wavenumber(nwl_ref), flux(nwl_ref))
  allocate(photolysis_rate(mechanism_rates), rtemp_s(ireftemps,mechanism_rates))
  allocate(xxcs(ireftemps,nwl_ref,mechanism_rates), xxqy(ireftemps,nwl_ref,mechanism_rates))
  allocate(cs(1,nwl_ref,mechanism_rates), qy(1,nwl_ref,mechanism_rates))
  read(*,*) wavelength
  wavenumber=1.0e7/wavelength
  read(*,*) temp, dens, flux
  lacetone=0
  lhchor_06=0
  lglyh2=0
  lglyf=0
  lacetone_ch3co=0
  acetone_channels=.false.
  do i=1,mechanism_rates
    read(*,*) photolysis_rate(i)
    select case (trim(photolysis_rate(i)))
    case ('HCHO_RAD_JPL19')
      lhchor_06=i
    case ('GLYH2_JPL19')
      lglyh2=i
    case ('GLYF_JPL19')
      lglyf=i
    case ('CH3COCH3A_JPL19')
      lacetone_ch3co=i
      acetone_channels=.true.
    end select
    do j=1,ireftemps
      read(*,*) rtemp_s(j,i), xxcs(j,:,i), xxqy(j,:,i)
    end do
  end do

  call get_csqy(temp, dens, cs, qy)
  do i=1,mechanism_rates
    rate=0.0
    do band=1,nwl_ref
      rate=rate+flux(band)*cs(1,band,i)*qy(1,band,i)
    end do
    write(*,'(A,1X,ES16.8E3)') trim(photolysis_rate(i)), rate
  end do
end program
"""


def pinned_text(path: Path, expected_blob: str) -> str:
    data = path.read_bytes()
    actual = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    if actual != expected_blob:
        raise ValueError(f"{path} does not match pinned Git blob {expected_blob}")
    return data.decode()


def read_table(table: str, providers: list[str], temperatures: list[float], num_bands: int) -> dict:
    declared = re.search(r"^NPHOTAB\s*=\s*(\d+)\s*\n[^\n]*\n", table, re.M)
    if declared is None or int(declared[1]) != len(providers):
        raise ValueError("CMAQ table has an unexpected provider count")
    names = table[declared.end() :].splitlines()[: len(providers)]
    if [name.strip() for name in names] != providers:
        raise ValueError("CMAQ table provider order differs from the pinned configuration")

    rows = {}
    for line in table.splitlines():
        fields = line.split()
        if len(fields) < 3 or fields[0] not in providers or fields[1] not in ("CS", "EQY"):
            continue
        provider, kind, temperature, *entries = fields
        values = [float(value) for value in entries]
        key = (provider, float(temperature), kind)
        if key in rows or len(values) != num_bands or any(not math.isfinite(x) or x < 0 for x in values):
            raise ValueError(f"invalid spectral table row {key}")
        rows[key] = values
    expected = {(provider, temp, kind) for provider in providers for temp in temperatures for kind in ("CS", "EQY")}
    if rows.keys() != expected:
        raise ValueError("CMAQ table is missing expected cross section or quantum yield rows")
    return rows


def evaluate(config, table, source, temperature, density, flux, compiler):
    providers = config["providers"]
    temperatures = config["reference_temperatures_k"]
    wavelengths = [band["effective_wavelength_nm"] for band in config["bands"]]
    if any(not math.isfinite(value) or value <= 0 for value in (temperature, density)):
        raise ValueError("temperature and density must be finite and positive")
    if len(flux) != len(wavelengths) or any(not math.isfinite(value) or value < 0 for value in flux):
        raise ValueError("supply one finite, nonnegative photon flux per CMAQ band")

    rows = read_table(table, providers, temperatures, len(wavelengths))
    lines = [
        f"{len(providers)} {len(wavelengths)} {len(temperatures)}",
        " ".join(map(str, wavelengths)),
        " ".join(map(str, [temperature, density, *flux])),
    ]
    for provider in providers:
        lines.append(provider)
        for temp in temperatures:
            lines.append(" ".join(map(str, [temp, *rows[provider, temp, "CS"], *rows[provider, temp, "EQY"]])))

    load = re.search(r"^\s*SUBROUTINE LOAD_CSQY_DATA\b", source, re.M)
    get = re.search(r"^\s*SUBROUTINE GET_CSQY\b", source, re.M)
    if load is None or get is None:
        raise ValueError("pinned source is missing the CSQY routines")
    standalone = (source[: load.start()] + "\n" + source[get.start() :]).replace(
        "LOAD_CSQY_DATA, LOAD_OPTICS_DATA, GET_CSQY", "GET_CSQY", 1
    )
    with TemporaryDirectory(prefix="mkpp-cracmm3-photo-") as directory:
        work = Path(directory)
        (work / "support.f90").write_text(SUPPORT)
        (work / "csqy.F").write_text(standalone)
        (work / "driver.f90").write_text(DRIVER)
        subprocess.run(
            [compiler, "-O0", "-fcheck=all", "-ffixed-line-length-none", "support.f90", "csqy.F", "driver.f90", "-o", "photolysis"],
            cwd=work,
            check=True,
        )
        output = subprocess.run(
            [str(work / "photolysis")],
            cwd=work,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            input="\n".join(lines) + "\n",
        ).stdout
    rates = {name: float(rate) for name, rate in (line.split() for line in output.splitlines())}
    if rates.keys() != set(providers) or any(not math.isfinite(rate) or rate < 0 for rate in rates.values()):
        raise ValueError("CMAQ evaluator did not return a complete, nonnegative provider set")
    return rates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("fortran_source", type=Path)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--temperature", type=float, required=True)
    parser.add_argument("--density", type=float, required=True)
    flux_source = parser.add_mutually_exclusive_group(required=True)
    flux_source.add_argument("--flux-json", type=Path, help="array of band-integrated actinic fluxes in photons/cm²/s")
    flux_source.add_argument("--top-of-atmosphere", action="store_true", help="use the table's unattenuated solar flux")
    parser.add_argument("--compiler", default="gfortran")
    args = parser.parse_args()
    config = json.loads(args.config.read_text())
    table = pinned_text(args.table, config["table"]["git_blob"])
    source = pinned_text(args.fortran_source, config["evaluator"]["git_blob"])
    flux = json.loads(args.flux_json.read_text()) if args.flux_json else [band["reference_solar_flux"] for band in config["bands"]]
    print(json.dumps(evaluate(config, table, source, args.temperature, args.density, flux, args.compiler), indent=2))


if __name__ == "__main__":
    main()
