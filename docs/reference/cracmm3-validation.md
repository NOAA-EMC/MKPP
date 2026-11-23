# CRACMM3 Validation

Use the base CRACMM3 mechanism from the CMAQ release tag `CMAQv6.0_9Oct2026`. The [conversion coverage record](../../mechanisms/openatmos/cracmm3/coverage.md) pins the gas inputs and distinguishes represented reactions from unresolved records.

## Gas checkpoint

Run the converter against the pinned mechanism and gas species namelist. Strict mode must report every unresolved reaction and must not emit a mechanism file for that run. Diagnostic mode emits the supported subset with molecule/cm³ concentrations and second-based rates. Supply the fixed-species concentrations explicitly and use the same air density for any separate runtime density input.

```bash
python -m pytest -q tests/integration/test_cracmm3_gas.py
```

The isolated cases use 240, 298, and 320 K crossed with air densities of 10¹⁷, 10¹⁸, and 2.5 × 10¹⁹ molecules/cm³. They compare the evaluated tendency or rate with a documented equation at a relative tolerance of 10⁻¹⁰. These cases cover individual rate forms. A complete gas checkpoint also requires an independent trajectory and rate inventory for the integrated mechanism.

## Process cases

| Process | Reference case and required inputs | Comparison |
|---|---|---|
| Photolysis | Use the CMAQ CRACMM3 photolysis inputs for identical temperature, solar geometry, and radiative conditions. | Compare unscaled rates by provider name, then compare each scaled reaction rate. Include particulate nitrate photolysis when aerosol state is available. |
| Modal aerosol | Use prescribed mode population, size distribution, and mass for one cell. Include an accumulation-mode case with nonzero organic aerosol. | Compare per-mode species mass and number and verify the 14 aerosol-involving records use the intended phase and mode. |
| Thermodynamics | Use a prescribed temperature, relative humidity, and inorganic totals with the selected solver. | Compare gas/particle partitioning and conserved totals. |
| Heterogeneous chemistry | Use prescribed gas concentrations, mode-resolved aerosol state, and provider rate inputs from the matching CMAQ case. Include both secondary organic aerosol and reactive uptake cases. | Compare all 32 heterogeneous rate assignments and the resulting gas and aerosol tendencies. |
| Aqueous chemistry | Use a prescribed cloud liquid water content and dissolved reactants. Include a zero-cloud-water case. | Compare cloud chemistry tendencies and verify that the inactive case gives zero aqueous tendency. |
| Dry deposition | Use the same atmospheric and surface state and include a condensable species. | Compare deposition velocities and fluxes with the selected reference scheme. |

Choose input dataset revisions and numerical tolerances for each process before running comparisons. Scheme selection and reference datasets remain open for cases without a pinned executable reference.

## Remaining source dependencies

The [CMAQ aerosol namelist](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/AE_cracmm3.nml) identifies ASOAT, AHOM, ATRPN, AHONIT, and AMTN1 as accumulation-mode species. All 14 phase-dependent records involve at least one of these species with a `J` suffix. Preserve the mode and phase when integrating them.

The [generated CMAQ evaluator](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/RXNS_FUNC_MODULE.F90) gates `HAL_Ozone` on sunlight and a seawater fraction above 0.001. Its comparison case needs atmospheric pressure and seawater fraction. Check zero tendency at night and at or below the threshold, and compare the daytime tendency above the threshold against CMAQ.

## Native smoke result

Generated Kokkos kernels and C, C++, and Fortran host artifacts for the 567-record diagnostic subset using the MKPP CLI. Built all five kernel translation units and the C ABI wrapper with AppleClang and the Kokkos OpenMP backend. A CTest smoke executable created a host handle and verified that the CMAQ provider name `O3O3P_NASA06` and legacy lookup name `J_1` both select slot zero. The smoke test verifies compilation and binding. It does not establish trajectory parity.

The checked-in native test also evaluates the R057 EP2, R064 linked reverse falloff, and R001 photolysis product tendencies through the generated C ABI. It compares each with the reference equation at all nine temperature-density points. The accepted relative error is 10⁻¹⁰.

From the repository root, generate the diagnostic subset into a directory under the current workspace. Pass that JSON file to the MKPP CLI with `--host-api` and a test environment such as `example_env.yaml`. Then point CMake at the resulting artifacts.

```bash
cmake -S tests/integration/cracmm3_native -B /tmp/mkpp-cracmm3-native \
  -DMKPP_CRACMM3_GENERATED_DIR=/absolute/path/to/generated
cmake --build /tmp/mkpp-cracmm3-native
ctest --test-dir /tmp/mkpp-cracmm3-native --output-on-failure
```

The native test also integrates the R001 photolysis case for ten 60-second steps and compares ozone and atomic oxygen with the analytic first-order trajectory at every checkpoint. The case starts at 2 molecules/cm³ ozone with an unscaled photolysis rate of 0.000125 s⁻¹. The R039 competing loss is bounded below the test tolerance at this dilution. The comparison passed with an absolute tolerance of 2 × 10⁻⁶ molecules/cm³.

The native test now also checks HAL_Ozone at 18 combinations of pressure, seawater fraction, and sunlight. It covers the pressure cap, the exact seawater threshold, and both day and night. The host supplies these three inputs in the fixed slots documented in the coverage record. Host pressure remains in pascals for the C ABI, while the separate CMAQ pressure slot is in atmospheres.

For the accumulation-mode diagnostic subset, run the converter with the pinned aerosol namelist and generate host artifacts from `cracmm3_multiphase_subset.json`. Pass `-DMKPP_CRACMM3_MECHANISM=cracmm3_multiphase_subset` when configuring the native test. The additional comparisons cover gas-to-particle production (R073), an accumulation-mode conversion (TRP58), and an aerosol photolysis reaction sharing the NO2 provider rate (SOAphot01).

For diagnostic validation with host-supplied heterogeneous rates, use `--external-heterogeneous-rates` during conversion and configure CMake with `-DMKPP_CRACMM3_MECHANISM=cracmm3_multiphase`. The native test checks that the C ABI requires a bound runtime array and that a supplied HET_GLY coefficient drives the expected accumulation-mode product tendency. This checks binding and stoichiometry with a prescribed coefficient. An independent comparison still needs rates from the full CMAQ heterogeneous provider.

## Fine-mode heterogeneous providers

The function `mkpp.cracmm3_rates.fine_mode_uptake_rates` evaluates the CMAQ resistance equations for glyoxal, methylglyoxal, HO2, and NO3. It takes temperature in kelvin, pressure in pascals, and the wet diameter-squared moments and effective diameters for the Aitken and accumulation modes. The moments are in m²/m³ before multiplication by π. Diameters are in meters.

Use the returned provider names to populate the slots in the conversion coverage report for each cell. Values are in s⁻¹ and need no additional seconds-to-minutes conversion. GLY, MGLY, and HO2 use the accumulation mode. NO3 sums the Aitken and accumulation modes. The helper uses the base CRACMM3 molecular weights and the standard SI gas constant with double-precision arithmetic.

Reference tests compare the four rates with the [pinned CMAQ aerosol chemistry equations](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/aero/aero6/AEROSOL_CHEMISTRY.F) at standard conditions. They also exercise absent accumulation-mode aerosol and pressure-dependent diffusion. The reference Fortran module has yet to run against a shared coupled aerosol case.

The fine-mode helper also returns `HETERO_NO2` from the combined Aitken and accumulation wet surface area, using the executable CMAQ coefficient. The `particulate_nitrate_photolysis_rate` helper returns `HETERO_ANO3` for the shared Aitken and accumulation nitrate slot. Supply HNO3 photolysis in s⁻¹, a daylight flag, nitrate summed over both fine modes, and accumulation sea salt on the same molar basis. The enhancement has a floor of 10. The diagnostic helper returns zero at night and when both aerosol amounts are zero, avoiding division by zero in the empty aerosol case.

The pinned CMAQ release sets `HETERO_HMSL2` to zero. A host reproducing this release can bind zero explicitly for that slot.

The `nitryl_chloride_branch_rates` helper supplies four provider slots for the fate of the fine and coarse particulate nitryl intermediates. Supply aerosol water and chloride mass in µg/m³. Sum Aitken and accumulation inputs for the fine branch. The acid-forming coefficients are first order in s⁻¹. The chloride-forming coefficients are second order in cm³/(molecule·s). They use the pinned aerosol chloride molecular weight and the same chloride concentration basis as the MKPP state. Tests check branch conservation and the CMAQ water and chloride cutoffs. The helper takes the particulate intermediate as an existing reactant. Production through N₂O₅ uptake needs its own uptake coefficients.

The `n2o5_uptake_rates` helper supplies `HETERO_N2O5IJ` and `HETERO_N2O5K` in s⁻¹. It applies the pinned CMAQ fine-mode Davis parameterization and the coarse-mode Bertram–Thornton parameterization, then applies the wet surface and diffusion resistance for each mode. Supply fine sulfate, nitrate, and ammonium masses summed across Aitken and accumulation, the host's fine aerosol crystallization and freezing flags, and the coarse wet third moment and composition. The helper uses the standard SI gas constant and double-precision calculations. For empty non-frozen fine aerosol or absent coarse liquid water or volume it returns zero. Tests cover frozen, crystalline, and liquid fine cases, coarse uptake, and empty coarse aerosol. Computing the phase flags from the evolving aerosol state and comparing coupled trajectories remain integration work.

The `chlorine_nitrate_uptake_rates` helper supplies `HETERO_CLN3_WAI`, `HETERO_CLN3_WAJ`, and `HETERO_CLN3_ACLJ`. The hydrolysis branches use each fine mode's wet geometry and return s⁻¹. The chloride branch uses the host's accumulation-mode marine sea-salt area following the CMAQ gate, and returns cm³/(molecule·s). Chloride is supplied in molecules/cm³. The helper applies the CMAQ minimum of 10⁻⁹ ppm before calculating that branch. Reference checks cover both mode-specific hydrolysis equations, chloride normalization, and zero-area or low-chloride cases.

The `iepox_uptake_rates` helper supplies `HETERO_IEPOX`, `HETERO_ISO3NOSJ`, and `HETERO_ISO3OSJ` for the CRACMM3 acid–nucleophile block. Supply the host's accumulation-mode particle volume, wet geometry, temperature-adjusted Henry coefficient, and acid and nucleophile molarities. The helper subtracts bisulfate from sulfate for the nucleophile channels and normalizes the organosulfate branch by total sulfate in the MKPP concentration basis. It returns uptake and non-sulfated rates in s⁻¹ and the organosulfate coefficient in cm³/(molecule·s). Tests exercise the active branches, zero acid, and unavailable free sulfate. Deriving these inputs from the evolving thermodynamic state remains integration work.

The `sulfur_uptake_rates` helper maps the remaining ten provider slots. It applies CMAQ's wet-water and humidity gates, selects the mass-transfer limiter for each oxidant, and normalizes the coefficients using the reactant concentrations in the MKPP state. The transition-metal branch uses accumulation-mode iron and manganese. HMSL1 uses accumulation-mode HMS. HMSL2 returns zero as in the pinned release.

Pass CMAQ's updated mass-transfer frequencies into the sulfur binding. `sulfur_mass_transfer_frequencies` computes them from dissolved molarities, gas diffusion, and accommodation. The SO2 input is total dissolved S(IV). `sulfur_kinetic_probabilities` computes the nine active uptake probabilities from the same limiter, pseudo-first-order aqueous reaction rates, and effective Henry coefficients. The SO2 Henry input includes S(IV) speciation. The binding stage requires no probabilities or transfer frequencies when aerosol water is below 0.1 µg/m³, relative humidity is below 0.5, or wet surface area is zero.

The earlier diagnostic selected transfer branches using diffusion alone. CMAQ updates the transfer frequencies using dissolved concentrations and accommodation before selecting branches. The new tests cover this update, kinetic uptake for both limiting species, the probability floor, and the wet-water and humidity gates. The `sulfur_dissolved_state` helper applies ionic corrections, formaldehyde hydration, and S(IV) speciation to temperature-adjusted Henry coefficients and gas concentrations. The `sulfur_aqueous_chemical_rates` helper supplies the nine pseudo-first-order rates used by the uptake probability equations. It uses the pinned release's high-HMS production coefficients, ionic-strength caps, pH-dependent NO₂ terms, transition-metal oxidation, and HMS loss. The combined test exercises all ten outputs from prescribed host thermodynamic inputs. The host supplies proton molarity, molality-based pH, ionic strength, reactive metal molarities after precipitation, particle composition, and the base Henry coefficients. Coupled CMAQ validation remains open.

The `sulfur_aerosol_state` helper derives proton molarity, molality-based pH, sulfate speciation, ionic strength, and reactive metal concentrations from the pinned accumulation-mode masses. It applies the day/night iron fractions, metal solubilities, and precipitation limits. Supply the total non-tracer accumulation particle volume in L/m³ of air.

`sulfur_provider_rates` combines these calculations with dissolution, aqueous kinetics, and transport. Call it with the host aerosol masses, particle volume and geometry, gas concentrations, meteorology, daylight flag, and temperature-adjusted Henry coefficients. Bind the returned coefficients by provider name. Tests cover pH versus proton molarity, day/night iron, the ionic-strength calculation, the full wet rate chain, and early exit for a dry cell. This helper still relies on the host for aerosol water and hydronium and has yet to be compared with a running CMAQ process case.

## Bind named provider rates

The conversion report records `runtime_slot` for each named photolysis and heterogeneous provider. Photolysis aliases keep their own positional index in `photolysis_slot` but share the base provider's runtime slot.

Call `pack_runtime_rates(coverage, cell_rates)` from `mkpp.cracmm3_rates` with one provider mapping per cell. Use the exact provider names in the report. Supply unscaled photolysis in s⁻¹ and heterogeneous coefficients on the concentration basis stated above. The helper returns a flat LayoutLeft sequence, with index `cell + num_cells * slot`. It checks for missing and invalid inputs and leaves unused slots at zero. Bind a contiguous double buffer with `mkpp_set_rate_parameter_ptrs`, passing the generated rate count per cell.

The complete mechanism uses 642 slots per cell, with 45 distinct photolysis providers and 28 heterogeneous provider slots. To run the optional native binding check, write one packed coefficient per line and pass its path to CMake as `-DMKPP_CRACMM3_PACKED_RATES=/path/to/packed-rates.txt` with the full external-rate mechanism selected. A prescribed-input check populated the 28 heterogeneous coefficients using the Python helpers and used the resulting array to verify HET_GLY and R001 tendencies through the generated C ABI. The photolysis values in this check were prescribed, and an independent CMAQ coupled comparison remains open.

## Independent CMAQ rate-grid check

Download both generated modules from CMAQ release tag `CMAQv6.0_9Oct2026`. The validation script checks their Git blob hashes and compiles the standalone `CALC_RCONST` evaluator with GNU Fortran. [Reaction data](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/RXNS_DATA_MODULE.F90) · [Fortran evaluator](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/RXNS_FUNC_MODULE.F90)

Generate the full diagnostic mechanism and coverage report with `--external-heterogeneous-rates`, then run from the MKPP repository root.

```bash
PYTHONPATH=src python3 scripts/validate_cracmm3_rates.py \
  /tmp/cracmm3-external/cracmm3_multiphase.json \
  /tmp/cracmm3-external/conversion-coverage.json \
  /path/to/RXNS_DATA_MODULE.F90 /path/to/RXNS_FUNC_MODULE.F90
```

The driver evaluates all 614 reactions at three temperatures, three positive air densities, and day and night. It supplies a distinct prescribed value for every photolysis and heterogeneous provider and normalizes CMAQ's ppm/min outputs to the molecule/cm³ and second basis. CMAQ folds fixed-species concentrations into its rates. The MKPP comparison uses equivalent fixed concentrations in the lowered fluxes. All 11,052 comparisons passed at a relative tolerance of 10⁻⁴ and an absolute tolerance of 10⁻³⁸. The maximum relative difference was 5.54 × 10⁻⁵. This check covers rate equations and provider assignment. It leaves photolysis data, provider generation, coupled processes, and full trajectories for separate comparisons.

## Independent trajectory with prescribed forcing

Add `--trajectory-output /tmp/cmaq-trajectory.txt` to the rate-grid command. You can use the checked-in `mechanism.json` and `conversion-coverage.json` in `mechanisms/openatmos/cracmm3/` as inputs. The driver checks all 614 reaction stoichiometries against the CMAQ tables, then integrates the CMAQ coefficients and stoichiometry with SciPy BDF in ppm and minutes. The test case has constant meteorology and prescribed photolysis and heterogeneous rates.

Generate MKPP artifacts from the same diagnostic mechanism, then add `-DMKPP_CRACMM3_TRAJECTORY=/tmp/cmaq-trajectory.txt` to the native CMake configuration. The native test maps species by name and checks all 213 evolving species at ten checkpoints over 100 seconds. Every point passed with a tolerance of 0.5% plus 1,000 molecules/cm³. The largest error was 0.001325 times the allowed tolerance. This compares the reaction mechanism and solvers under common forcing. Coupled CMAQ process evolution remains a separate validation case.

## Pinned CMAQ spectral photolysis

The [photolysis configuration](../../mechanisms/openatmos/cracmm3/photolysis.json) pins the CMAQ v6.0 cross-section and effective quantum-yield table, seven spectral bands, six reference temperatures, and all 45 provider names. Download both source files and run the driver with GNU Fortran available. [CMAQ spectral table](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/CSQY_DATA_cracmm3) · [CMAQ CSQY evaluator](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/phot/inline/CSQY_DATA.F)

```bash
python3 scripts/cracmm3_photolysis.py /path/to/CSQY_DATA_cracmm3 /path/to/CSQY_DATA.F \
  --temperature 298 --density 2.5e19 --top-of-atmosphere > /tmp/cracmm3-photolysis.json
```

Use `--flux-json` for a JSON array of seven band-integrated actinic photon fluxes in photons/cm²/s, in table order. The driver uses CMAQ's temperature interpolation and density-dependent yield corrections, then sums the band contributions. Use the resulting s⁻¹ rates as the photolysis values for `pack_runtime_rates`. Top-of-atmosphere flux is an unattenuated test case. Actual cells require actinic flux from a radiative transfer calculation. The tool does not convert CMAQ diagnostic flux expressed in watts/m².

Pass the rate file to `validate_cracmm3_rates.py` with `--photolysis-rates-json /tmp/cracmm3-photolysis.json`. The unattenuated case passed all 11,052 rate comparisons and the 213-species native trajectory check. The spectral integration test also checks selected rates against an explicit sum and verifies zero rates with zero flux. Set `MKPP_CMAQ_PHOTOLYSIS_DIR` to the two downloaded files' directory when running `tests/integration/test_cracmm3_photolysis.py`. Column optical evolution and coupled aerosol validation remain open.

## Host modal aerosol state

The [modal configuration](../../mechanisms/openatmos/cracmm3/aerosol.json) uses CMAQ's Aitken, accumulation, and coarse modes and pins the aerosol namelist. It records the mode and molecular weight for each of the 19 aerosol chemistry species. The mechanism declares the modal representation. Use `modal_species_number_concentrations` to route the host's mode-resolved µg/m³ masses into named MKPP molecule/cm³ state slots. Supply explicit zero for an absent species.

For each populated wet lognormal mode, `wet_mode_geometry(WetModalState(...))` computes the second and third diameter moments and the surface-weighted effective diameter from number density, wet geometric diameter, and geometric standard deviation. Hosts that diagnose their own moments and effective diameters can pass those directly to the rate helpers. The regression compares all three modes with independent quadrature and verifies empty-mode geometry and mode-specific chloride mass conversion.

The local EX-Aero checkout has a modal backend, but the revision pinned as the MKPP submodule does not contain that backend. This change adopts the CMAQ three-mode chemistry interface and leaves the aerosol dynamics host-owned. Selecting and integrating a compatible modal evolution scheme, including any mapping from MAM4 primary carbon, remains open.

## Optional ISORROPIA-Lite thermodynamics

The [thermodynamics configuration](../../mechanisms/openatmos/cracmm3/thermodynamics.json) selects the ISORROPIA-Lite revision pinned by MKPP. Link the library into the host application and include `mkpp_host/cracmm3_thermodynamics.hpp`. Pass whole-cell family totals across gas and all aerosol modes, in molecules/cm³, plus temperature, fractional relative humidity, and organic properties. The bridge calls the forward equilibrium solver and returns gas NH₃, HNO₃, and HCl, bulk condensed family totals, total and organic water, hydronium mass, and the solver diagnostic count. The host allocates condensed totals and water across modes, then supplies those mode fields to the heterogeneous chemistry helpers. Apply the solve once per cell to avoid counting the same gas in multiple modes.

Build the pinned library before configuring the optional check.

```bash
cmake -S tests/integration/cracmm3_thermodynamics -B /tmp/cracmm3-thermodynamics \
  -DMKPP_ISORROPIA_INCLUDE_DIR=/path/to/isorropialite/include \
  -DMKPP_ISORROPIA_LIBRARY=/path/to/libisorropia.a
cmake --build /tmp/cracmm3-thermodynamics
ctest --test-dir /tmp/cracmm3-thermodynamics --output-on-failure
```

At nine temperature and humidity points, the native bridge matched direct calls to the pinned solver for gas partition, aerosol water, and hydronium. The check also verifies that gas and aerosol add to the supplied family totals. Set `MKPP_CRACMM3_THERMODYNAMICS_BUILD` to the test build to include it in the Python integration run. Mode allocation and evolution remain host-owned. A coupled thermodynamic trajectory has yet to be compared.

## Cloud sulfate chemistry

The [aqueous configuration](../../mechanisms/openatmos/cracmm3/aqueous.json) defines the cloud sulfur subset. `mkpp.cracmm3_aqueous.cloud_sulfate_tendency` computes sulfate production from the five pinned CMAQ pathways using H₂O₂, ozone, transition metals, methyl hydroperoxide, and peroxyacetic acid. Supply temperature, cloud liquid volume in L/m³, and the host substep in seconds. Dissolved inputs and available reservoir amounts use mol/L of cloudwater. The available amounts include any gas available to the host's gas–liquid exchange step. The helper limits each pathway by its oxidant and caps total production by the available S(IV). It returns one sulfate tendency per pathway in molecules/cm³/s.

The dry case returns zero without dissolved inputs. Wet cases require the fields in the configuration. The host applies the corresponding S(IV) and oxidant losses and allocates sulfate. Gas–liquid exchange, cloud pH, precipitation, and the other CMAQ aqueous reactions remain host responsibilities.

Set `MKPP_CMAQ_AQUEOUS_SOURCE` to the pinned source to run the GNU Fortran reference check in `tests/integration/test_cracmm3_aqueous.py`. The test compiles the exact source expressions and compares all five pathways at three temperatures with ample and limited reservoirs. All comparisons passed within 10⁻⁶ relative error. [CMAQ aqueous evaluator](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/cloud/acm_ae6/aqchem.F)
