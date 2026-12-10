# CRACMM3 Reaction Coverage

[Base CRACMM3 definition from CMAQv6.0](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/mech_cracmm3.def). Release tag `CMAQv6.0_9Oct2026`. Git blob `011c041fe136016185fe7a52506cd5b7cbd79b06`.

[Reaction inventory](coverage.csv) records all 614 reaction records in the reference definition, including entries that require photolysis or heterogeneous providers. Source lines are one-based. Candidate mappings classify the source syntax and require confirmation against CMAQ's rate evaluator, reaction-order conventions, and concentration units. The inventory excludes the five atmospheric constant declarations.

| Candidate | Entries |
|---|---:|
| `photolysis_external` | 54 |
| `arrhenius_candidate` | 501 |
| `custom_rate_review` | 9 |
| `troe_candidate` | 11 |
| `ep2_candidate` | 2 |
| `linked_rate_review` | 5 |
| `heterogeneous_external` | 32 |

Every row starts at `inventoried`. Update rows to `represented` once a mechanism or an explicit external rate requirement is defined, and to `validated` after a reference comparison passes. Linked and custom rates require separate evaluator review. Confirm EP2 reaction order and units for R057 and TRP57 before transferring parameters.

## Initial rate comparisons

The pinned [CHEMMECH format reference](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/UTIL/chemmech/README.md) defines the `CM` block in molecule, centimeter, and second units. For the Arrhenius forms, CMAQ's `@C` enters as `exp(-C/T)`. Negate it once for MKPP's signed exponent and preserve the temperature-power coefficient.

The isolated tendency checks in `tests/integration/test_cracmm3_gas.py` cover R034, R038, R092, and R057. R038 retains explicit M in reactants. R057 is an EP2 rate with density in the pressure term. Its CMAQ coefficients are on a different concentration basis from the numbers quoted in MKPP #43. Use each reference on its declared basis. The integrated catalog and full gas comparison remain pending.

## Diagnostic gas subset

Download the pinned mechanism definition and [gas species namelist](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/GC_cracmm3.nml). The namelist Git blob is `8c119697bd5f710f3a6588c7eaa25f5415e4ae69`. Run from the MKPP repository root.

```bash
python3 scripts/convert_cracmm3.py /path/to/mech_cracmm3.def /path/to/GC_cracmm3.nml /tmp/cracmm3
```

The current release produces a coverage report and exits with 46 unresolved records. Use `--allow-partial` to generate `cracmm3_gas_subset.json` for diagnostic comparisons. This subset contains 488 Arrhenius, two EP2, four EP3, 15 forward TROE, five linked reverse TROE, one halogen loss, and 53 photolysis reactions. Supply unscaled photolysis inputs for the 45 named provider slots. The coverage report identifies the provider required by each mapped photolysis reaction. Supply concentrations for fixed species on the molecule/cm³ basis when evaluating the subset. The converter excludes gas reactions involving unclassified or non-gas species and strips only product diagnostics listed in CMAQ's `ELIMINATE` block. The subset omits unresolved chemistry and is suitable for targeted rate checks.

TROE conversion follows the pinned [CMAQ mechanism report](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/mechanism_information/cracmm3/mech_cracmm3.md) and [generated rate evaluator](https://github.com/USEPA/CMAQ/blob/CMAQv6.0_9Oct2026/CCTM/src/MECHS/cracmm3/RXNS_FUNC_MODULE.F90). The optional source values are Fc then N. The defaults are Fc = 0.6 and N = 1.0. The regression checks the default form, explicit non-default Fc and N, and the Fc-only form.

The expanded EP3 comparison follows CMAQ’s generated `FALLOFF_T11` evaluator for R051. The 46 unresolved records comprise 32 heterogeneous rates and 14 records with non-gas species.

The converter maps five linked reverse rates to their preceding, stoichiometrically reversed TROE reactions. For CMAQ `A @ C *E<forward>` in the molecule-based input block, the reverse rate is the forward coefficient multiplied by `exp(C/T)/A`. The concentration conversion in CMAQ’s generated ppm/min evaluator cancels when both coefficients are expressed on the original molecule/cm³ and second basis. The coverage report preserves each forward reaction ID.

The HAL_Ozone mapping reads three fixed host inputs. Supply `CMAQ_PRESSURE_ATM` in atmospheres, `CMAQ_SEAWATER_FRACTION` on a 0–1 basis, and `CMAQ_SUNLIGHT` as 0 or 1. The host must refresh these fixed slots when meteorology changes. CMAQ’s internal seconds-to-minutes factor is excluded because the MKPP rate is in s⁻¹.

## Accumulation-mode chemistry

Pass the pinned aerosol namelist as `--aerosol-namelist /path/to/AE_cracmm3.nml` alongside `--allow-partial`. This opt-in produces `cracmm3_multiphase_subset.json` with 582 mapped records. The five additional aerosol species are AHOMJ, AHONITJ, AMTN1J, ASOATJ, and ATRPNJ. They retain their accumulation-mode suffix and aerosol phase in the MKPP model. The 32 heterogeneous provider records remain unresolved.

For this diagnostic chemistry subset, hosts supply gas and aerosol species on the same molecule/cm³ basis. Convert each aerosol mass concentration using the molecular weight in the pinned CMAQ aerosol namelist before passing state to MKPP. This option represents the named accumulation-mode chemical species and their reaction tendencies. The host still supplies the aerosol mode state and its physical evolution.

## Host-supplied heterogeneous rates

For a diagnostic mechanism with all 614 source records represented, enable the heterogeneous bindings explicitly.

```bash
python3 scripts/convert_cracmm3.py mech_cracmm3.def GC_cracmm3.nml /tmp/cracmm3-external \
  --aerosol-namelist AE_cracmm3.nml --external-heterogeneous-rates
```

The converter writes `cracmm3_multiphase.json`. It retains Aitken, accumulation, and coarse aerosol species that are enabled in the namelist and referenced by mapped reactions. The 32 heterogeneous reactions share 28 host provider slots, numbered 614 through 641 in this conversion. Read the provider name, zero-based slot, and reactant order from `conversion-coverage.json`. Bind the complete runtime array with `mkpp_set_rate_parameter_ptrs`. Photolysis keeps its existing slot numbering. The generated host API rejects evaluations with unbound external rates.

Supply each heterogeneous coefficient in the MKPP concentration and time basis. For order `n`, the rate coefficient uses units of `(molecule/cm³)^(1−n) s⁻¹`. Apply any CMAQ-to-MKPP unit conversion in the provider adapter. MKPP multiplies by the source scaling factor and the mapped reactant concentrations. The diagnostic mechanism accepts host rate values and leaves production of those values to the host. The CMAQ process implementations and coupled validation cases remain separate work.

The checked-in [diagnostic mechanism](mechanism.json) and [conversion coverage report](conversion-coverage.json) are the outputs of the full external-rate conversion. Regeneration with the pinned CMAQ inputs reproduces both files byte for byte. The mechanism name remains `cracmm3_multiphase` when loaded from the catalog.
