#!/usr/bin/env python3
"""Convert supported gas reactions from the base CMAQ CRACMM3 definition."""

import argparse
import json
import re
from pathlib import Path

NUMBER = r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[EeDd][+-]?\d+)?"
UNSIGNED_NUMBER = NUMBER.removeprefix("[+-]?")
TERM = re.compile(rf"([+-]?)\s*(?:({UNSIGNED_NUMBER})\s*\*\s*)?([A-Za-z][A-Za-z0-9_]*)")
ARRHENIUS = re.compile(rf"({NUMBER})(?:\s*\^\s*({NUMBER}))?(?:\s*@\s*({NUMBER}))?")
LINKED_REVERSE = re.compile(rf"({NUMBER})\s*@\s*({NUMBER})\s*\*E<([^>]+)>", re.I)
HETEROGENEOUS = re.compile(rf"({NUMBER})\s*~\s*<([A-Za-z0-9_]+)>")
PHOTOLYSIS = re.compile(rf"({NUMBER})\s*/\s*<([A-Za-z0-9_.:+-]+)>")
EXPONENTIAL_TERM = re.compile(rf"({NUMBER})\s*@\s*({NUMBER})")
HALOGEN_INPUTS = {"CMAQ_PRESSURE_ATM", "CMAQ_SEAWATER_FRACTION", "CMAQ_SUNLIGHT"}
FIXED_SPECIES = {"M", "H2", "N2", "O2", "CH4", "H2O"}


def number(value):
    return float(value.replace("D", "E").replace("d", "e"))


def species_coefficients(text, eliminated):
    result = {}
    position = 0
    while position < len(text):
        term = TERM.match(text, position)
        if term is None or (position and not term[1]):
            raise ValueError(f"unsupported stoichiometry near {text[position:]!r}")
        sign, coefficient, species = term.groups()
        position = term.end()
        while position < len(text) and text[position].isspace():
            position += 1
        if species in eliminated:
            continue
        if sign == "-":
            raise ValueError(f"negative coefficient for {species}")
        result[species] = result.get(species, 0.0) + (number(coefficient) if coefficient else 1.0)
    return result


def rate_parameters(rate, modifier):
    if modifier == "2":
        terms = [EXPONENTIAL_TERM.fullmatch(term.strip()) for term in rate.split("&")]
        if len(terms) == 3 and all(terms):
            parameters = {}
            for index, term in zip((0, 2, 3), terms, strict=True):
                parameters[f"A{index}"] = number(term[1])
                parameters[f"C{index}"] = -number(term[2])
            return "EP2", parameters
    if modifier == "3":
        terms = rate.split("&")
        if len(terms) in (2, 3):
            limits = [ARRHENIUS.fullmatch(term.strip()) for term in terms]
            if all(limits) and (len(limits) == 2 or limits[2][2] is None):
                parameters = {}
                for index, limit in enumerate(limits, 1):
                    a, b, c = limit.groups()
                    parameters[f"A{index}"] = number(a)
                    parameters[f"C{index}"] = -number(c or "0")
                    if b is not None:
                        parameters[f"B{index}"] = number(b)
                return "EP3", parameters
    if modifier is None:
        terms = [term.strip() for term in rate.split("&")]
        if 2 <= len(terms) <= 4:
            low, high = (ARRHENIUS.fullmatch(term) for term in terms[:2])
            if low and high and all(re.fullmatch(NUMBER, term) for term in terms[2:]):
                parameters = {"Fc": number(terms[2]) if len(terms) >= 3 else 0.6, "N": number(terms[3]) if len(terms) == 4 else 1.0}
                for prefix, limit in (("k0", low), ("kinf", high)):
                    a, b, c = limit.groups()
                    parameters.update(
                        {
                            f"{prefix}_A": number(a),
                            f"{prefix}_B": number(b or "0"),
                            f"{prefix}_C": -number(c or "0"),
                        }
                    )
                return "TROE", parameters
        photolysis = PHOTOLYSIS.fullmatch(rate)
        if photolysis and number(photolysis[1]) >= 0:
            return "PHOTOLYSIS", {"provider": photolysis[2], "scaling factor": number(photolysis[1])}
        match = ARRHENIUS.fullmatch(rate)
        if match:
            a, b, c = match.groups()
            return "ARRHENIUS", {"A": number(a), "B": number(b or "0"), "C": -number(c or "0")}
    if re.search(r"\*[EK]<", rate, re.I):
        raise ValueError("linked rate requires a validated reference reaction and conversion")
    if "~<" in rate:
        raise ValueError("heterogeneous rate requires a CMAQ process provider")
    if modifier == "H":
        terms = [term.strip() for term in rate.split("&")]
        if len(terms) == 3:
            first, second = (EXPONENTIAL_TERM.fullmatch(term) for term in terms[:2])
            if first and second and re.fullmatch(NUMBER, terms[2]):
                return "HALOGEN_FALLOFF", {
                    "A1": number(first[1]),
                    "B1": -number(first[2]),
                    "A2": number(second[1]),
                    "B2": -number(second[2]),
                    "A3": number(terms[2]),
                }
        raise ValueError("unsupported CMAQ halogen rate expression")
    raise ValueError("rate law requires a separate mapping")


def convert(definition, gas_species, aerosol_species=frozenset(), *, external_heterogeneous_rates=False):
    """Return a supported chemistry subset and a status for each CMAQ reaction."""
    clean = re.sub(r"![^\n]*", "", definition)
    block = re.search(r"^REACTIONS\[CM\]\s*=\s*(.*?)^END MECH\b", clean, re.M | re.S)
    if not block:
        raise ValueError("expected a molecule/cm³/second REACTIONS[CM] block")
    eliminate = re.search(r"^ELIMINATE\s*=\s*(.*?)^END ELIMINATE\b", clean, re.M | re.S)
    eliminated = {term.strip() for term in eliminate[1].split(";")} if eliminate else set()
    body = block[1]
    starts = list(re.finditer(r"^[ \t]*<([^>\n]+)>", body, re.M))
    if not starts or body[: starts[0].start()].strip():
        raise ValueError("could not locate the beginning of the reaction records")
    reactions = []
    forward_rates = {}
    coverage = {}
    photolysis_providers = {}
    photolysis_count = 0
    heterogeneous_reactions = []
    for index, start in enumerate(starts):
        stop = starts[index + 1].start() if index + 1 < len(starts) else len(body)
        label = start[1].strip()
        record = body[start.end() : stop].strip()
        if label in coverage or not record.endswith(";") or record.count("#") != 1 or record.count(";") != 1:
            raise ValueError(f"malformed or duplicate reaction record: {label}")
        sides, rate = record[:-1].split("#")
        lhs, rhs = sides.split("=", 1)
        rhs, marker, modifier = rhs.partition("%")
        try:
            rate = rate.strip()
            linked = LINKED_REVERSE.fullmatch(rate) if not marker else None
            heterogeneous = HETEROGENEOUS.fullmatch(rate) if external_heterogeneous_rates and not marker else None
            if heterogeneous:
                kind, parameters = "USER_DEFINED", {"scaling factor": number(heterogeneous[1])}
            elif linked is None:
                kind, parameters = rate_parameters(rate, modifier.strip() if marker else None)
            reactants = species_coefficients(lhs.strip(), set())
            products = species_coefficients(rhs.strip(), eliminated)
            unknown = (reactants.keys() | products.keys()) - gas_species - FIXED_SPECIES - aerosol_species
            if unknown:
                raise ValueError(f"non-gas or unclassified species: {', '.join(sorted(unknown))}")
            if not reactants or any(not value.is_integer() for value in reactants.values()):
                raise ValueError("reactant order requires reference verification")
            if linked is not None:
                equilibrium_factor, signed_exponent, reference = linked.groups()
                forward = forward_rates.get(reference)
                if (
                    forward is None
                    or forward["products"] != reactants
                    or forward["reactants"] != products
                    or sum(reactants.values()) != 1
                    or sum(products.values()) != 2
                    or number(equilibrium_factor) <= 0
                ):
                    raise ValueError(f"linked reverse rate has no compatible earlier TROE reaction: {reference}")
                kind = "TROE"
                parameters = {key: forward[key] for key in ("k0_A", "k0_B", "k0_C", "kinf_A", "kinf_B", "kinf_C", "Fc", "N")}
                parameters["reverse equilibrium"] = {"A": number(equilibrium_factor), "C": number(signed_exponent)}
        except ValueError as error:
            coverage[label] = {"status": "unresolved", "reason": str(error)}
            continue
        name = label
        coverage[label] = {"status": "represented", "rate_type": kind}
        if kind == "HALOGEN_FALLOFF":
            coverage[label]["required_fixed_inputs"] = sorted(HALOGEN_INPUTS)
        if kind == "PHOTOLYSIS":
            provider = parameters.pop("provider")
            coverage[label].update(
                {
                    "required_provider": provider,
                    "photolysis_slot": photolysis_count,
                    "runtime_slot": photolysis_providers.setdefault(provider, photolysis_count),
                }
            )
            parameters["source reaction id"] = label
            if photolysis_providers[provider] == photolysis_count:
                name = provider
            else:
                name = f"{provider}:{label}"
                parameters["rate alias"] = provider
            photolysis_count += 1
        reaction = {"name": name, "type": kind, "reactants": reactants, "products": products, **parameters}
        reactions.append(reaction)
        if heterogeneous:
            provider = heterogeneous[2]
            heterogeneous_reactions.append((reaction, provider))
            coverage[label]["required_provider"] = provider
            coverage[label]["reaction_order"] = sum(reactants.values())
        if linked is not None:
            coverage[label]["linked_reaction"] = linked[3]
        elif kind == "TROE":
            forward_rates[label] = reaction

    provider_slots = {}
    for reaction, provider in heterogeneous_reactions:
        entry = coverage[reaction["name"]]
        key = provider, entry["reaction_order"]
        slot = provider_slots.setdefault(key, len(reactions) + len(provider_slots))
        reaction["external rate slot"] = slot
        entry["runtime_slot"] = slot

    names = {name for reaction in reactions for side in ("reactants", "products") for name in reaction[side]}
    if any(reaction["type"] == "HALOGEN_FALLOFF" for reaction in reactions):
        names.update(HALOGEN_INPUTS)
    species = [
        {
            "name": name,
            "role": "fixed" if name in FIXED_SPECIES | HALOGEN_INPUTS else "variable",
            "phase": "aerosol" if name in aerosol_species else "gas",
        }
        for name in sorted(names)
    ]
    unresolved = any(item["status"] == "unresolved" for item in coverage.values())
    name = "cracmm3_multiphase" if aerosol_species else "cracmm3_gas"
    if unresolved:
        name += "_subset"
    mechanism = {"name": name, "species": species, "reactions": reactions}
    if aerosol_species:
        mechanism["aerosol_representation"] = "modal"
    return mechanism, coverage


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("definition", type=Path)
    parser.add_argument("gas_namelist", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--aerosol-namelist", type=Path, help="enable declared accumulation-mode aerosol species")
    parser.add_argument(
        "--external-heterogeneous-rates",
        action="store_true",
        help="map CMAQ heterogeneous coefficients to explicit host rate slots",
    )
    parser.add_argument("--allow-partial", action="store_true", help="write an explicitly named diagnostic subset")
    args = parser.parse_args()
    gas_species = set(re.findall(r"^\s*'([^']+)'\s*,", args.gas_namelist.read_text(), re.M))
    if not gas_species:
        parser.error("no gas species found in the supplied CMAQ namelist")
    aerosol_species = set()
    if args.aerosol_namelist:
        entries = re.findall(
            r"^\s*'([^']+)'\s*,[^,]+,\s*([TF])\s*,\s*([TF])\s*,\s*([TF])\s*,",
            args.aerosol_namelist.read_text(),
            re.M | re.I,
        )
        if not entries:
            parser.error("no modal species found in the supplied CMAQ aerosol namelist")
        enabled_modes = ("I", "J", "K") if args.external_heterogeneous_rates else ("J",)
        aerosol_species = {
            name + mode
            for name, *flags in entries
            for mode, flag in zip(("I", "J", "K"), flags, strict=True)
            if mode in enabled_modes and flag.upper() == "T"
        }
        if gas_species & aerosol_species:
            parser.error("gas and accumulation-mode aerosol names overlap")
    if args.external_heterogeneous_rates and not aerosol_species:
        parser.error("--external-heterogeneous-rates requires --aerosol-namelist")
    mechanism, coverage = convert(
        args.definition.read_text(),
        gas_species,
        aerosol_species,
        external_heterogeneous_rates=args.external_heterogeneous_rates,
    )
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "conversion-coverage.json").write_text(json.dumps(coverage, indent=2) + "\n")
    unresolved = sum(item["status"] == "unresolved" for item in coverage.values())
    if unresolved and not args.allow_partial:
        parser.exit(1, f"{unresolved} unmapped reactions. See conversion-coverage.json.\n")
    path = args.output / f'{mechanism["name"]}.json'
    path.write_text(json.dumps(mechanism, indent=2) + "\n")


if __name__ == "__main__":
    main()
