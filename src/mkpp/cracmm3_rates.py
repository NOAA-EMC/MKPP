"""Host-side CRACMM3 fine-mode heterogeneous rate calculations."""

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from .model import WetModalState

_GAS_CONSTANT = 8.31446261815324
_REFERENCE_TEMPERATURE = 273.15
_REFERENCE_PRESSURE = 101325.0
_REFERENCE_DIFFUSIVITY = 8.55e-6


def _adjusted_diffusivity(temperature: float, pressure: float, reference: float = _REFERENCE_DIFFUSIVITY) -> float:
    return reference * (temperature / _REFERENCE_TEMPERATURE) ** 1.75 * _REFERENCE_PRESSURE / pressure


def _surface_uptake(temperature, diffusivity, molecular_weight, gamma, moment, diameter):
    speed = math.sqrt(8.0 * _GAS_CONSTANT * temperature / (molecular_weight * math.pi))
    resistance = 4.0 + 0.5 * diameter * gamma * speed / diffusivity
    return gamma * moment * speed * math.pi / resistance


def fine_mode_uptake_rates(
    temperature: float,
    pressure: float,
    *,
    aitken_wet_second_moment: float,
    aitken_wet_diameter: float,
    accumulation_wet_second_moment: float,
    accumulation_wet_diameter: float,
) -> dict[str, float]:
    """Return CMAQ CRACMM3 fine-mode uptake coefficients in s⁻¹.

    Supply temperature in kelvin, pressure in pascals, wet second moments
    in m²/m³, and wet effective diameters in meters. Moments are the
    diameter-squared moments, before multiplication by pi. The mode inputs
    correspond to WET_M2 and DE_WET in CMAQ's aerosol chemistry.
    """
    if not math.isfinite(temperature) or temperature <= 0:
        raise ValueError("temperature must be finite and positive")
    if not math.isfinite(pressure) or pressure <= 0:
        raise ValueError("pressure must be finite and positive")
    for name, value in (
        ("aitken_wet_second_moment", aitken_wet_second_moment),
        ("aitken_wet_diameter", aitken_wet_diameter),
        ("accumulation_wet_second_moment", accumulation_wet_second_moment),
        ("accumulation_wet_diameter", accumulation_wet_diameter),
    ):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")

    diffusivity = _adjusted_diffusivity(temperature, pressure)

    def rate(molecular_weight: float, gamma: float, moment: float, diameter: float) -> float:
        return _surface_uptake(temperature, diffusivity, molecular_weight, gamma, moment, diameter)

    accumulation = (accumulation_wet_second_moment, accumulation_wet_diameter)
    aitken = (aitken_wet_second_moment, aitken_wet_diameter)
    # Molecular weights in kg/mol from the pinned base CRACMM3 gas namelist.
    return {
        "HETERO_NO2": 1e-4 * math.pi * (aitken_wet_second_moment + accumulation_wet_second_moment),
        "HETERO_GLY": rate(0.058, 0.0029, *accumulation),
        "HETERO_MGLY": rate(0.072, 0.09 * 0.0029, *accumulation),
        "HETERO_HO2": rate(0.033, 0.2, *accumulation),
        "HETERO_NO3": rate(0.062, 0.001, *aitken) + rate(0.062, 0.001, *accumulation),
    }


def particulate_nitrate_photolysis_rate(
    nitric_acid_photolysis: float,
    *,
    sunlight: bool,
    fine_nitrate: float,
    accumulation_sea_salt: float,
) -> float:
    """Return the CRACMM3 HETERO_ANO3 coefficient in s⁻¹.

    Use an HNO3 photolysis coefficient in s⁻¹. Supply nitrate summed
    across the Aitken and accumulation modes and sea salt from the
    accumulation mode, on the same molar concentration basis.
    """
    for name, value in (
        ("nitric_acid_photolysis", nitric_acid_photolysis),
        ("fine_nitrate", fine_nitrate),
        ("accumulation_sea_salt", accumulation_sea_salt),
    ):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")

    total = accumulation_sea_salt + fine_nitrate
    if not sunlight or total == 0:
        return 0.0
    enhancement = max(10.0, 100.0 * (accumulation_sea_salt / total))
    return nitric_acid_photolysis * enhancement


def nitryl_chloride_branch_rates(
    *,
    fine_water_mass: float,
    fine_chloride_mass: float,
    coarse_water_mass: float,
    coarse_chloride_mass: float,
) -> dict[str, float]:
    """Return CMAQ nitrate and nitryl chloride branch coefficients.

    Supply wet aerosol water and chloride mass in µg/m³. The fine inputs
    are Aitken plus accumulation. The acid coefficients are in s⁻¹. The
    chloride coefficients are in cm³/(molecule·s) and act on chloride in
    molecules/cm³.
    """
    for name, value in (
        ("fine_water_mass", fine_water_mass),
        ("fine_chloride_mass", fine_chloride_mass),
        ("coarse_water_mass", coarse_water_mass),
        ("coarse_chloride_mass", coarse_chloride_mass),
    ):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")

    water_weight = 18.0
    chloride_weight = 35.5
    aqueous_frequency = 1e9
    result = {}
    for suffix, water, chloride in (
        ("IJ", fine_water_mass, fine_chloride_mass),
        ("K", coarse_water_mass, coarse_chloride_mass),
    ):
        water_moles = water / water_weight
        chloride_moles = chloride / chloride_weight
        yield_clno2 = 0.0
        chloride_rate = 0.0
        if water > 0.5 and chloride > 1e-4 and chloride_moles > 1e-4 * water_moles:
            yield_clno2 = 1.0 / (1.0 + water_moles / (483.0 * chloride_moles))
            chloride_density = chloride_moles * 6.02214076e11
            chloride_rate = aqueous_frequency * yield_clno2 / chloride_density
        result[f"HETERO_H2NO3PA{suffix}"] = aqueous_frequency * (1.0 - yield_clno2)
        result[f"HETERO_H2NO3PB{suffix}"] = chloride_rate
    return result


@dataclass(frozen=True)
class WetAerosolMode:
    """Diameter-squared moment in m²/m³ and effective wet diameter in m."""

    second_moment: float
    diameter: float


def wet_mode_geometry(state: WetModalState) -> tuple[WetAerosolMode, float]:
    """Return surface moment, surface-weighted diameter, and volume moment.

    The second and third moments exclude the geometric pi and pi/6
    multipliers. The effective diameter is the ratio of third to second
    moments. Hosts may supply diagnosed wet moments directly instead.
    """
    number = state.number_density
    diameter = state.wet_geometric_diameter
    sigma = state.geometric_standard_deviation
    if any(not math.isfinite(value) for value in (number, diameter, sigma)) or number < 0 or diameter < 0 or sigma < 1:
        raise ValueError("wet mode needs nonnegative number and diameter and geometric deviation of at least one")
    if number == 0:
        return WetAerosolMode(0.0, 0.0), 0.0
    if diameter == 0:
        raise ValueError("a populated aerosol mode needs a positive wet geometric diameter")
    variance = math.log(sigma) ** 2
    second = number * diameter**2 * math.exp(2.0 * variance)
    third = number * diameter**3 * math.exp(4.5 * variance)
    return WetAerosolMode(second, diameter * math.exp(2.5 * variance)), third


def n2o5_uptake_rates(
    temperature: float,
    pressure: float,
    relative_humidity: float,
    *,
    aitken: WetAerosolMode,
    accumulation: WetAerosolMode,
    coarse: WetAerosolMode,
    fine_sulfate_mass: float,
    fine_nitrate_mass: float,
    fine_ammonium_mass: float,
    fine_crystalline: bool,
    fine_frozen: bool,
    coarse_third_moment: float,
    coarse_water_mass: float,
    coarse_nitrate_mass: float,
    coarse_chloride_mass: float,
) -> dict[str, float]:
    """Evaluate the pinned CMAQ N₂O₅ providers in s⁻¹.

    Supply kelvin, pascals, fractional relative humidity, and aerosol
    masses in µg/m³. Fine aerosol masses sum the Aitken and accumulation
    modes. The host supplies the fine crystallization and freezing flags.
    The coarse diameter-cubed moment is in m³/m³ before the π/6 factor.
    """
    if not math.isfinite(temperature) or temperature <= 0 or not math.isfinite(pressure) or pressure <= 0:
        raise ValueError("temperature and pressure must be finite and positive")
    if not 0 <= relative_humidity <= 1:
        raise ValueError("relative humidity must be between zero and one")
    nonnegative = (
        fine_sulfate_mass,
        fine_nitrate_mass,
        fine_ammonium_mass,
        coarse_third_moment,
        coarse_water_mass,
        coarse_nitrate_mass,
        coarse_chloride_mass,
        aitken.second_moment,
        aitken.diameter,
        accumulation.second_moment,
        accumulation.diameter,
        coarse.second_moment,
        coarse.diameter,
    )
    if any(not math.isfinite(value) or value < 0 for value in nonnegative):
        raise ValueError("aerosol masses, moments, and diameters must be finite and nonnegative")

    fine_gamma = _fine_n2o5_gamma(
        temperature,
        relative_humidity,
        fine_sulfate_mass / 96.0,
        fine_nitrate_mass / 62.0,
        fine_ammonium_mass / 18.0,
        fine_crystalline,
        fine_frozen,
    )
    coarse_gamma = 0.0
    if coarse_third_moment > 0 and coarse_water_mass > 0:
        water = coarse_water_mass / 18.0
        nitrate = coarse_nitrate_mass / 62.0
        chloride = coarse_chloride_mass / 35.5
        water_molarity = water * 6e-9 / (math.pi * coarse_third_moment)
        reactive = 0.06 * water + 29.0 * chloride
        coarse_gamma = 3.2e-8 * 1.15e6 * (-math.expm1(-0.13 * water_molarity)) * reactive / (nitrate + reactive)

    diffusivity = _adjusted_diffusivity(temperature, pressure)

    def uptake(mode: WetAerosolMode, gamma: float) -> float:
        return _surface_uptake(temperature, diffusivity, 0.10802, gamma, mode.second_moment, mode.diameter)

    return {
        "HETERO_N2O5IJ": uptake(aitken, fine_gamma) + uptake(accumulation, fine_gamma),
        "HETERO_N2O5K": uptake(coarse, coarse_gamma),
    }


def _fine_n2o5_gamma(temperature, humidity, sulfate, nitrate, ammonium, crystalline, frozen):
    if frozen:
        return 0.02
    anions = sulfate + nitrate
    if anions == 0:
        return 0.0
    nitrate_fraction = nitrate / anions
    sulfate_fraction = max(0.0, min(1.0 - nitrate_fraction, ammonium / anions - 1.0))
    bisulfate_fraction = 1.0 - nitrate_fraction - sulfate_fraction

    def capped_logistic(logit: float, cap: float) -> float:
        return min(1.0 / (1.0 + math.exp(-logit)), cap)

    nitrate_gamma = capped_logistic(-8.10774 + 4.902 * humidity, 0.0154)
    if crystalline:
        dry_logit = -6.13376 + 3.592 * humidity - 0.19688 * max(0.0, temperature - 293.0)
        dry_gamma = capped_logistic(dry_logit, 0.0124)
        return (1.0 - nitrate_fraction) * dry_gamma + nitrate_fraction * min(dry_gamma, nitrate_gamma)
    sulfate_logit = -3.64849 + 9.553 * min(0.0, humidity - 0.46)
    bisulfate_logit = sulfate_logit + 0.97579 - 0.20427 * max(0.0, temperature - 291.0)
    return (
        bisulfate_fraction * capped_logistic(bisulfate_logit, 0.08585)
        + sulfate_fraction * capped_logistic(sulfate_logit, 0.053)
        + nitrate_fraction * nitrate_gamma
    )


def chlorine_nitrate_uptake_rates(
    temperature: float,
    pressure: float,
    air_density: float,
    *,
    aitken: WetAerosolMode,
    accumulation: WetAerosolMode,
    accumulation_sea_salt_area: float,
    accumulation_chloride: float,
) -> dict[str, float]:
    """Return chlorine nitrate hydrolysis and chloride uptake coefficients.

    Supply kelvin, pascals, and air and chloride in molecules/cm³. The
    sea-salt area is CMAQ SSALT_SURFA in m²/m³, with zero outside its
    marine gate. Hydrolysis outputs are in s⁻¹. The chloride coefficient
    is in cm³/(molecule·s).
    """
    for name, value in (("temperature", temperature), ("pressure", pressure), ("air_density", air_density)):
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be finite and positive")
    for name, value in (
        ("Aitken wet moment", aitken.second_moment),
        ("Aitken wet diameter", aitken.diameter),
        ("accumulation wet moment", accumulation.second_moment),
        ("accumulation wet diameter", accumulation.diameter),
        ("accumulation_sea_salt_area", accumulation_sea_salt_area),
        ("accumulation_chloride", accumulation_chloride),
    ):
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{name} must be finite and nonnegative")

    diffusivity = _adjusted_diffusivity(temperature, pressure, 9.297e-6)
    molecular_weight = 1e-3 / 0.101273936**2
    chloride_rate = 0.0
    if accumulation_chloride / air_density * 1e6 > 1e-9:
        chloride_rate = (
            _surface_uptake(
                temperature,
                diffusivity,
                molecular_weight,
                0.0244,
                accumulation_sea_salt_area,
                accumulation.diameter,
            )
            / accumulation_chloride
        )

    return {
        "HETERO_CLN3_WAI": _surface_uptake(
            temperature,
            diffusivity,
            molecular_weight,
            0.024,
            aitken.second_moment,
            aitken.diameter,
        ),
        "HETERO_CLN3_WAJ": _surface_uptake(
            temperature,
            diffusivity,
            molecular_weight,
            0.024,
            accumulation.second_moment,
            accumulation.diameter,
        ),
        "HETERO_CLN3_ACLJ": chloride_rate,
    }


def iepox_uptake_rates(
    temperature: float,
    pressure: float,
    *,
    accumulation: WetAerosolMode,
    henry_coefficient: float,
    particle_volume: float,
    water_molarity: float,
    proton_molarity: float,
    bisulfate_molarity: float,
    sulfate_molarity: float,
    nitrate_molarity: float,
) -> dict[str, float]:
    """Return CRACMM3 IEPOX uptake and condensed product coefficients.

    Supply kelvin, pascals, Henry's coefficient in mol/(L·atm), particle
    volume in L/m³ of air, and nucleophile and acid concentrations in
    mol/L of particles. Total sulfate includes bisulfate. The uptake and
    non-sulfated branch use s⁻¹. The organosulfate branch uses
    cm³/(molecule·s).
    """
    if not math.isfinite(temperature) or temperature <= 0 or not math.isfinite(pressure) or pressure <= 0:
        raise ValueError("temperature and pressure must be finite and positive")
    nonnegative = (
        accumulation.second_moment,
        accumulation.diameter,
        henry_coefficient,
        particle_volume,
        water_molarity,
        proton_molarity,
        bisulfate_molarity,
        sulfate_molarity,
        nitrate_molarity,
    )
    if any(not math.isfinite(value) or value < 0 for value in nonnegative):
        raise ValueError("IEPOX geometry and composition inputs must be finite and nonnegative")

    tetrol = water_molarity * (9e-4 * proton_molarity + 1.31e-5 * bisulfate_molarity) + nitrate_molarity * (
        2e-4 * proton_molarity + 2.92e-6 * bisulfate_molarity
    )
    free_sulfate = max(sulfate_molarity - bisulfate_molarity, 0.0)
    organosulfate = free_sulfate * (8.83e-3 * proton_molarity + 2.92e-6 * bisulfate_molarity)
    particle_rate = tetrol + organosulfate
    rates = dict.fromkeys(("HETERO_IEPOX", "HETERO_ISO3NOSJ", "HETERO_ISO3OSJ"), 0.0)
    if not (particle_rate and accumulation.diameter and particle_volume and henry_coefficient):
        return rates

    liquid_diffusivity = 1e-9
    radius = accumulation.diameter / 2.0
    q = radius * math.sqrt(particle_rate / liquid_diffusivity)
    diffusion_factor = q / math.tanh(q) - 1.0
    if diffusion_factor <= 0:
        return rates

    molecular_weight = 0.1181
    speed = math.sqrt(8.0 * _GAS_CONSTANT * temperature / (molecular_weight * math.pi))
    gamma = 1.0 / (
        50.0 + speed * radius / (4.0 * henry_coefficient * 0.08206 * temperature * liquid_diffusivity * diffusion_factor)
    )
    if gamma > 1e-72:
        rates["HETERO_IEPOX"] = _surface_uptake(
            temperature,
            _adjusted_diffusivity(temperature, pressure),
            molecular_weight,
            gamma,
            accumulation.second_moment,
            accumulation.diameter,
        )
        if sulfate_molarity > 0:
            sulfate_density = sulfate_molarity * particle_volume * 6.02214076e17
            rates["HETERO_ISO3OSJ"] = 1e9 * (organosulfate / particle_rate) / sulfate_density
    rates["HETERO_ISO3NOSJ"] = 1e9 * tetrol / particle_rate
    return rates


# Standard gas diffusivities and inverse square roots of g/mol weights
# used by the pinned AEROSOL_CHEMISTRY transfer equations.
_SULFUR_TRANSFER = {
    "SO2": (1.280e-5, 0.125),
    "NO2": (1.920e-5, 0.147425932467825),
    "H2O2": (1.460e-5, 0.171498585),
    "O3": (1.480e-5, 0.144337567),
    "OP1": (1.310e-5, 0.144337567),
    "PAA": (1.020e-5, 0.114707866),
    "HCHO": (1.640e-5, 0.182495),
    "HNO4": (1.300e-5, 0.1125),
    "HO": (2.4818e-5, 0.242535625),
}
_SULFUR_OXIDANTS = {
    "HETERO_SO2N": "NO2",
    "HETERO_SO2H": "H2O2",
    "HETERO_SO2O": "O3",
    "HETERO_SO2M": "OP1",
    "HETERO_SO2P": "PAA",
    "HETERO_HMSP": "HCHO",
    "HETERO_HNO4": "HNO4",
}


_SULFUR_ACCOMMODATION = {
    "SO2": 0.11,
    "NO2": 0.0015,
    "H2O2": 0.1532,
    "O3": 0.1,
    "OP1": 0.006758,
    "PAA": 0.019,
    "HCHO": 0.02,
    "HNO4": 0.1,
    "HO": 0.05,
}


def sulfur_mass_transfer_frequencies(
    temperature: float,
    pressure: float,
    wet_diameter: float,
    dissolved_molarities: Mapping[str, float],
) -> dict[str, float]:
    """Return the mol/L/s transfer frequencies from CMAQ CALCSO2GAMMAS.

    Supply kelvin, pascals, meters, and effective dissolved concentrations
    in mol/L. The SO2 entry is total dissolved S(IV), including bisulfite
    and sulfite. These inputs incorporate the host's Henry and ionic
    corrections.
    """
    if not math.isfinite(temperature) or temperature <= 0 or not math.isfinite(pressure) or pressure <= 0:
        raise ValueError("temperature and pressure must be finite and positive")
    if not math.isfinite(wet_diameter) or wet_diameter < 0:
        raise ValueError("wet diameter must be finite and nonnegative")
    species_names = ("SO2", *_SULFUR_OXIDANTS.values())
    frequencies = dict.fromkeys(species_names, 0.0)
    if wet_diameter == 0:
        return frequencies
    radius = wet_diameter / 2.0
    speed_factor = math.sqrt(8000.0 * _GAS_CONSTANT * temperature / math.pi)
    for species in species_names:
        dissolved = dissolved_molarities[species]
        if not math.isfinite(dissolved) or dissolved < 0:
            raise ValueError(f"{species} dissolved molarity must be finite and nonnegative")
        reference_diffusivity, inverse_weight = _SULFUR_TRANSFER[species]
        diffusivity = _adjusted_diffusivity(temperature, pressure, reference_diffusivity)
        speed = speed_factor * inverse_weight
        alpha = _SULFUR_ACCOMMODATION[species]
        resistance = radius**2 / (3.0 * diffusivity) + 4.0 * radius / (3.0 * alpha * speed)
        frequencies[species] = dissolved / resistance
    return frequencies


def _limiting_sulfur_species(oxidant: str, frequencies: Mapping[str, float]) -> str:
    sulfur = frequencies["SO2"]
    other = frequencies[oxidant]
    if any(not math.isfinite(value) or value < 0 for value in (sulfur, other)):
        raise ValueError("mass transfer frequencies must be finite and nonnegative")
    return "SO2" if sulfur < other else oxidant


def sulfur_kinetic_probabilities(
    temperature: float,
    wet_diameter: float,
    *,
    chemical_rates: Mapping[str, float],
    effective_henry_coefficients: Mapping[str, float],
    mass_transfer_frequencies: Mapping[str, float],
) -> dict[str, float]:
    """Evaluate CMAQ SO2_GAMMA for the nine active sulfur providers.

    Supply kelvin, meters, pseudo-first-order aqueous chemical rates in
    s⁻¹ keyed by provider, and corrected Henry coefficients in mol/(L·atm)
    keyed by species. The SO2 Henry entry is the effective S(IV) coefficient.
    """
    if not math.isfinite(temperature) or temperature <= 0:
        raise ValueError("temperature must be finite and positive")
    if not math.isfinite(wet_diameter) or wet_diameter < 0:
        raise ValueError("wet diameter must be finite and nonnegative")
    species_by_provider = {**_SULFUR_OXIDANTS, "HETERO_SO2T": "SO2", "HETERO_HMSL1": "HO"}
    probabilities = dict.fromkeys(species_by_provider, 1e-30)
    if wet_diameter == 0:
        return probabilities

    radius = wet_diameter / 2.0
    speed_factor = math.sqrt(8000.0 * _GAS_CONSTANT * temperature / math.pi)
    liquid_diffusivity = 1e-9
    for provider, species in species_by_provider.items():
        kinetic_rate = chemical_rates[provider]
        if not math.isfinite(kinetic_rate) or kinetic_rate < 0:
            raise ValueError(f"{provider} chemical rate must be finite and nonnegative")
        if kinetic_rate == 0:
            continue
        if provider in _SULFUR_OXIDANTS:
            species = _limiting_sulfur_species(species, mass_transfer_frequencies)
        henry = effective_henry_coefficients[species]
        if not math.isfinite(henry) or henry < 0:
            raise ValueError(f"{species} Henry coefficient must be finite and nonnegative")
        q = radius * math.sqrt(kinetic_rate / liquid_diffusivity)
        correction = 1.0 / math.tanh(q) - 1.0 / q
        if correction > 0 and henry > 0:
            speed = speed_factor * _SULFUR_TRANSFER[species][1]
            resistance = speed / (4.0 * henry * 0.08206 * temperature * math.sqrt(liquid_diffusivity * kinetic_rate) * correction)
            probabilities[provider] = max(1e-30, 1.0 / (1.0 / _SULFUR_ACCOMMODATION[species] + resistance))
    return probabilities


def sulfur_uptake_rates(
    temperature: float,
    pressure: float,
    relative_humidity: float,
    *,
    accumulation: WetAerosolMode,
    aerosol_water_mass: float,
    concentrations: Mapping[str, float],
    uptake_probabilities: Mapping[str, float],
    mass_transfer_frequencies: Mapping[str, float],
) -> dict[str, float]:
    """Apply CMAQ sulfur transfer and normalization to host uptake probabilities.

    Supply kelvin, pascals, fractional humidity, aerosol water in µg/m³,
    and reactants in molecules/cm³. Uptake probabilities are dimensionless,
    keyed by provider name, and come from CMAQ CALCSO2GAMMAS or an equivalent
    host implementation. Supply the revised transfer frequencies returned
    by that calculation or compute them from the dissolved molarities with
    sulfur_mass_transfer_frequencies. Outputs use molecule/cm³ and seconds.
    """
    if not math.isfinite(temperature) or temperature <= 0 or not math.isfinite(pressure) or pressure <= 0:
        raise ValueError("temperature and pressure must be finite and positive")
    if not 0 <= relative_humidity <= 1:
        raise ValueError("relative humidity must be between zero and one")
    if any(
        not math.isfinite(value) or value < 0 for value in (aerosol_water_mass, accumulation.second_moment, accumulation.diameter)
    ):
        raise ValueError("aerosol water and wet geometry must be finite and nonnegative")

    rates = dict.fromkeys((*_SULFUR_OXIDANTS, "HETERO_SO2T", "HETERO_HMSL1", "HETERO_HMSL2"), 0.0)
    if aerosol_water_mass < 0.1 or relative_humidity < 0.5 or accumulation.second_moment == 0:
        return rates

    def concentration(species: str) -> float:
        value = concentrations[species]
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{species} concentration must be finite and nonnegative")
        return value

    def transfer(species: str, provider: str) -> float:
        gamma = uptake_probabilities[provider]
        if not math.isfinite(gamma) or gamma < 0:
            raise ValueError(f"{provider} uptake probability must be finite and nonnegative")
        diffusivity, inverse_sqrt_weight = _SULFUR_TRANSFER[species]
        return _surface_uptake(
            temperature,
            _adjusted_diffusivity(temperature, pressure, diffusivity),
            1e-3 / inverse_sqrt_weight**2,
            gamma,
            accumulation.second_moment,
            accumulation.diameter,
        )

    sulfur = concentration("SO2")
    if sulfur > 0:
        for provider, oxidant in _SULFUR_OXIDANTS.items():
            oxidant_amount = concentration(oxidant)
            if oxidant_amount == 0:
                continue
            if _limiting_sulfur_species(oxidant, mass_transfer_frequencies) == "SO2":
                rates[provider] = transfer("SO2", provider) / oxidant_amount
            else:
                rates[provider] = transfer(oxidant, provider) / sulfur

    iron = concentration("AFEJ")
    manganese = concentration("AMNJ")
    if iron > 0 and manganese > 0:
        rates["HETERO_SO2T"] = transfer("SO2", "HETERO_SO2T") / (iron * manganese)
    hms = concentration("AHMSJ")
    if hms > 0:
        rates["HETERO_HMSL1"] = transfer("HO", "HETERO_HMSL1") / hms
    return rates


def sulfur_aqueous_chemical_rates(
    temperature: float,
    *,
    proton_molarity: float,
    ph: float,
    ionic_strength: float,
    dissolved_molarities: Mapping[str, float],
    mass_transfer_frequencies: Mapping[str, float],
    reactive_iron: float,
    reactive_manganese: float,
    sulfate_molarity: float,
    hms_molarity: float,
) -> dict[str, float]:
    """Return CMAQ's nine pseudo-first-order sulfur chemistry rates in s⁻¹.

    Supply the dissolved S(IV) species H2SO3, HSO3, and SO3 and the seven
    oxidants on a mol/L basis. Proton molarity and pH are separate inputs
    because CMAQ uses molar protons and a molality-based pH. Reactive
    metal molarities already account for speciation and precipitation.
    """
    if not math.isfinite(temperature) or temperature <= 0 or not math.isfinite(proton_molarity) or proton_molarity <= 0:
        raise ValueError("temperature and proton molarity must be finite and positive")
    if not math.isfinite(ph):
        raise ValueError("pH must be finite")
    nonnegative = (ionic_strength, reactive_iron, reactive_manganese, sulfate_molarity, hms_molarity)
    if any(not math.isfinite(value) or value < 0 for value in nonnegative):
        raise ValueError("ionic strength and aerosol molarities must be finite and nonnegative")

    def molarity(species: str) -> float:
        value = dissolved_molarities[species]
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{species} dissolved molarity must be finite and nonnegative")
        return value

    acid, bisulfite, sulfite = (molarity(species) for species in ("H2SO3", "HSO3", "SO3"))
    sulfur = acid + bisulfite + sulfite
    tfac = 1.0 / temperature - 1.0 / 298.0
    proton = proton_molarity
    ion_peroxide = min(ionic_strength, 5.0)
    sqrt_ion = math.sqrt(ion_peroxide)
    peroxide_ionic = 10.0 ** (0.36 * ion_peroxide - 1.018 * sqrt_ion / (1.0 + 0.17 * sqrt_ion))

    peroxide = 7.45e7 * math.exp(-15.96 * 298.0 * tfac) * proton / (1.0 + 13.0 * proton)
    ozone = 2.4e4 * acid + 3.7e5 * math.exp(-18.56 * 298.0 * tfac) * bisulfite + 1.5e9 * math.exp(-17.72 * 298.0 * tfac) * sulfite
    methyl_hydroperoxide = 1.97e7 * math.exp(-12.75 * 298.0 * tfac) * proton * bisulfite
    peroxyacetic_acid = (3.60e7 * math.exp(-13.42 * 298.0 * tfac) * proton + 7e2) * bisulfite
    formaldehyde = 7.90e2 * math.exp(-2900.0 * tfac) * bisulfite + 2.50e7 * math.exp(-2450.0 * tfac) * sulfite
    nitrate = 3.3e5 * bisulfite

    low_ph = min(max((ph - 5.0) / 0.8, 0.0), 1.0)
    high_ph = min(max((ph - 5.3) / 3.4, 0.0), 1.0)
    ion_no2 = min(ionic_strength, 1.14)
    no2 = (
        1.4e5 + (2.0e6 - 1.4e5) * low_ph + 1.24e7 + (1.67e7 - 1.24e7) * high_ph + 10.0 ** (3.1 * ion_no2 / (ion_no2 + 0.2) + 6.1)
    ) / 3.0

    rates = {
        "HETERO_SO2H": peroxide * bisulfite * peroxide_ionic,
        "HETERO_SO2O": ozone * (1.0 + 1.94 * min(ionic_strength, 1.2)),
        "HETERO_SO2M": methyl_hydroperoxide,
        "HETERO_SO2P": peroxyacetic_acid,
        "HETERO_HMSP": formaldehyde,
        "HETERO_HNO4": nitrate,
        "HETERO_SO2N": no2 * sulfur,
    }
    for provider, oxidant in _SULFUR_OXIDANTS.items():
        if _limiting_sulfur_species(oxidant, mass_transfer_frequencies) != "SO2":
            continue
        oxidant_molarity = molarity(oxidant)
        if provider == "HETERO_SO2N":
            rates[provider] = no2 * oxidant_molarity
        else:
            rates[provider] *= oxidant_molarity / sulfur if sulfur else 0.0

    sqrt_ion_metal = math.sqrt(min(ionic_strength, 2.0))
    inhibition = 10.0 ** (-4.07 * sqrt_ion_metal / (1.0 + sqrt_ion_metal))
    metal_product = reactive_iron * reactive_manganese
    metal_rate = (750.0 * reactive_manganese + 2600.0 * reactive_iron + 1e10 * metal_product) / (
        1.0 + 75.0 * sulfate_molarity**0.67
    )
    metal_ph = 3.72e7 * proton**-0.74 if ph <= 4.2 else 2.51e13 * proton**0.67
    metal_alternate = metal_ph * math.exp(-8431.6 * (1.0 / temperature - 1.0 / 297.0)) * metal_product
    rates["HETERO_SO2T"] = 0.5 * (metal_rate + metal_alternate) * inhibition
    rates["HETERO_HMSL1"] = 3e8 * hms_molarity
    return rates


def sulfur_dissolved_state(
    temperature: float,
    pressure: float,
    air_density: float,
    *,
    proton_molarity: float,
    water_molarity: float,
    ionic_strength: float,
    gas_concentrations: Mapping[str, float],
    henry_coefficients: Mapping[str, float],
) -> tuple[dict[str, float], dict[str, float]]:
    """Return dissolved sulfur chemistry inputs and effective Henry coefficients.

    Supply kelvin, pascals, gas and air in molecules/cm³, liquid inputs
    in mol/L, and temperature-adjusted Henry coefficients in mol/(L·atm).
    The returned SO2 entries include all three dissolved S(IV) forms.
    """
    positive = (temperature, pressure, air_density, proton_molarity)
    if any(not math.isfinite(value) or value <= 0 for value in positive):
        raise ValueError("temperature, pressure, air density, and proton molarity must be finite and positive")
    if any(not math.isfinite(value) or value < 0 for value in (water_molarity, ionic_strength)):
        raise ValueError("water molarity and ionic strength must be finite and nonnegative")

    henry = {}
    partial_pressures = {}
    for species in _SULFUR_TRANSFER:
        coefficient = henry_coefficients[species]
        concentration = gas_concentrations[species]
        if any(not math.isfinite(value) or value < 0 for value in (coefficient, concentration)):
            raise ValueError(f"{species} concentration and Henry coefficient must be finite and nonnegative")
        henry[species] = coefficient
        partial_pressures[species] = concentration / air_density * (pressure / _REFERENCE_PRESSURE)

    tfac = 1.0 / temperature - 1.0 / 298.0
    ion_sulfur = min(ionic_strength, 6.0)
    ion_peroxide = min(ionic_strength, 5.0)
    sqrt_ion = math.sqrt(ion_sulfur)
    henry["SO2"] *= 10.0 ** ((22.3 / temperature - 0.0997) * ion_sulfur)
    henry["H2O2"] *= 1.0 - 1.414e-3 * ion_peroxide**2 + 0.121 * ion_peroxide
    hydration = 0.18 * math.exp(4030.0 * tfac) * water_molarity / 0.0051
    henry["HCHO"] /= 1.0 + hydration

    equilibrium_1 = 0.013 * math.exp(1960.0 * tfac) * water_molarity / 55.5 * 10.0 ** (0.50 * sqrt_ion - 0.31 * ion_sulfur)
    equilibrium_2 = 6.6e-8 * math.exp(1500.0 * tfac) * 10.0 ** (1.052 * sqrt_ion - 0.36 * ion_sulfur)
    bisulfite_ratio = equilibrium_1 / proton_molarity
    sulfite_ratio = bisulfite_ratio * equilibrium_2 / proton_molarity
    acid = henry["SO2"] * partial_pressures["SO2"]
    henry["SO2"] *= 1.0 + bisulfite_ratio + sulfite_ratio
    dissolved = {species: coefficient * partial_pressures[species] for species, coefficient in henry.items()}
    dissolved.update(H2SO3=acid, HSO3=acid * bisulfite_ratio, SO3=acid * sulfite_ratio)
    return dissolved, henry


@dataclass(frozen=True)
class SulfurAerosolState:
    """Accumulation-mode aerosol inputs to the CMAQ sulfur reactions."""

    proton_molarity: float
    ph: float
    water_molarity: float
    ionic_strength: float
    reactive_iron: float
    reactive_manganese: float
    sulfate_molarity: float
    hms_molarity: float


_SULFUR_AEROSOL_WEIGHTS = {
    "AH2OJ": 18.0,
    "AORGH2OJ": 18.0,
    "AH3OPJ": 19.0,
    "AFEJ": 55.8,
    "AMNJ": 54.9,
    "ASO4J": 96.0,
    "AHMSJ": 111.1,
    "ANAJ": 23.0,
    "AKJ": 39.1,
    "AMGJ": 24.3,
    "ANH4J": 18.0,
    "ANO3J": 62.0,
    "ACLJ": 35.5,
    "ACAJ": 40.1,
}


def sulfur_aerosol_state(
    temperature: float,
    particle_volume: float,
    aerosol_masses: Mapping[str, float],
    *,
    sunlight: bool,
) -> SulfurAerosolState:
    """Derive the pinned sulfur liquid state from µg/m³ and L/m³ of air.

    Supply the non-tracer accumulation particle volume used by CMAQ's
    total-volume option, in L/m³ of air. The masses use the accumulation
    species names from the base CRACMM3 aerosol namelist.
    """
    if any(not math.isfinite(value) or value <= 0 for value in (temperature, particle_volume)):
        raise ValueError("temperature and particle volume must be finite and positive")
    molarities = {}
    for name, molecular_weight in _SULFUR_AEROSOL_WEIGHTS.items():
        mass = aerosol_masses[name]
        if not math.isfinite(mass) or mass < 0:
            raise ValueError(f"{name} mass must be finite and nonnegative")
        molarities[name] = (mass / molecular_weight) * (1e-6 / particle_volume)

    proton = molarities["AH3OPJ"]
    total_water_mass = aerosol_masses["AH2OJ"] + aerosol_masses["AORGH2OJ"]
    if proton <= 0 or total_water_mass <= 0:
        raise ValueError("sulfur chemistry requires positive hydronium and aerosol water")
    water = molarities["AH2OJ"] + molarities["AORGH2OJ"]
    proton_molality = 1000.0 * (aerosol_masses["AH3OPJ"] / 19.0) / total_water_mass
    tfac = 1.0 / temperature - 1.0 / 298.0
    hydroxide = (1.8e-16 * math.exp(-6800.0 * tfac) / proton) * water

    iron = molarities["AFEJ"] * (0.1 if sunlight else 0.9) * 0.1
    manganese = molarities["AMNJ"] * 0.5
    if hydroxide > 0:
        iron = min(iron, 6e-38 / hydroxide**3)
        manganese = min(manganese, 1.6e-13 / hydroxide**2)
    sulfate = molarities["ASO4J"]
    free_sulfate = sulfate / (1.0 + proton / (0.0102 * math.exp(2720.0 * tfac)))
    bisulfate = sulfate - free_sulfate
    singly_charged = sum(molarities[name] for name in ("ANAJ", "AKJ", "ANH4J", "ANO3J", "ACLJ"))
    doubly_charged = molarities["AMGJ"] + molarities["ACAJ"] + manganese + free_sulfate
    ionic_strength = 0.5 * (proton + hydroxide + singly_charged + bisulfate + 4.0 * doubly_charged + 9.0 * iron)
    return SulfurAerosolState(
        proton,
        -math.log10(proton_molality),
        water,
        ionic_strength,
        iron,
        manganese,
        sulfate,
        molarities["AHMSJ"],
    )


def sulfur_provider_rates(
    temperature: float,
    pressure: float,
    air_density: float,
    relative_humidity: float,
    *,
    accumulation: WetAerosolMode,
    particle_volume: float,
    sunlight: bool,
    aerosol_masses: Mapping[str, float],
    gas_concentrations: Mapping[str, float],
    henry_coefficients: Mapping[str, float],
) -> dict[str, float]:
    """Return the ten sulfur providers from the host's raw accumulation state.

    Supply the same aerosol masses and volume as sulfur_aerosol_state,
    gas and air in molecules/cm³, and temperature-adjusted Henry constants
    in mol/(L·atm). The output can be bound to the MKPP rate slots directly.
    """
    water_mass = aerosol_masses["AH2OJ"]
    frequencies: dict[str, float] = {}
    probabilities: dict[str, float] = {}
    concentrations: dict[str, float] = {}
    if water_mass >= 0.1 and relative_humidity >= 0.5 and accumulation.second_moment > 0:
        concentrations.update(gas_concentrations)
        for species in ("AFEJ", "AMNJ", "AHMSJ"):
            concentrations[species] = aerosol_masses[species] * 6.02214076e11 / _SULFUR_AEROSOL_WEIGHTS[species]
        if gas_concentrations["SO2"] > 0:
            aerosol = sulfur_aerosol_state(temperature, particle_volume, aerosol_masses, sunlight=sunlight)
            aqueous, effective_henry = sulfur_dissolved_state(
                temperature,
                pressure,
                air_density,
                proton_molarity=aerosol.proton_molarity,
                water_molarity=aerosol.water_molarity,
                ionic_strength=aerosol.ionic_strength,
                gas_concentrations=gas_concentrations,
                henry_coefficients=henry_coefficients,
            )
            frequencies = sulfur_mass_transfer_frequencies(temperature, pressure, accumulation.diameter, aqueous)
            chemistry = sulfur_aqueous_chemical_rates(
                temperature,
                proton_molarity=aerosol.proton_molarity,
                ph=aerosol.ph,
                ionic_strength=aerosol.ionic_strength,
                dissolved_molarities=aqueous,
                mass_transfer_frequencies=frequencies,
                reactive_iron=aerosol.reactive_iron,
                reactive_manganese=aerosol.reactive_manganese,
                sulfate_molarity=aerosol.sulfate_molarity,
                hms_molarity=aerosol.hms_molarity,
            )
            probabilities = sulfur_kinetic_probabilities(
                temperature,
                accumulation.diameter,
                chemical_rates=chemistry,
                effective_henry_coefficients=effective_henry,
                mass_transfer_frequencies=frequencies,
            )
        else:
            probabilities = {"HETERO_SO2T": 1e-30, "HETERO_HMSL1": 1e-30}

    return sulfur_uptake_rates(
        temperature,
        pressure,
        relative_humidity,
        accumulation=accumulation,
        aerosol_water_mass=water_mass,
        concentrations=concentrations,
        uptake_probabilities=probabilities,
        mass_transfer_frequencies=frequencies,
    )


def pack_runtime_rates(
    coverage: Mapping[str, Mapping[str, object]],
    cell_rates: Sequence[Mapping[str | tuple[str, int], float]],
) -> list[float]:
    """Pack base rates from the conversion report in C ABI LayoutLeft order.

    Each cell supplies unscaled photolysis in s⁻¹ and heterogeneous rates
    in the MKPP concentration basis. A provider used at more than one
    reaction order requires separate (name, order) keys. Reserved alias
    positions and padding slots remain zero.
    """
    if not cell_rates:
        raise ValueError("at least one cell is required")
    slots: dict[int, tuple[str, int | None]] = {}
    provider_orders: dict[str, set[int | None]] = {}
    extent = 0
    for reaction, entry in coverage.items():
        if "required_provider" not in entry:
            continue
        provider = entry["required_provider"]
        slot = entry.get("runtime_slot")
        position = entry.get("photolysis_slot", slot)
        order = entry.get("reaction_order")
        if not isinstance(provider, str) or type(slot) is not int or type(position) is not int:
            raise ValueError(f"missing or invalid runtime slot for {reaction}; regenerate conversion coverage")
        invalid_order = order is not None and (
            not isinstance(order, (int, float)) or not math.isfinite(order) or order < 1 or order % 1 != 0
        )
        if slot < 0 or position < 0 or invalid_order:
            raise ValueError(f"invalid runtime slot or reaction order for {reaction}")
        order = None if order is None else int(order)
        identity = (provider, order)
        if slots.setdefault(slot, identity) != identity:
            raise ValueError(f"conflicting providers at runtime slot {slot}")
        provider_orders.setdefault(provider, set()).add(order)
        extent = max(extent, slot + 1, position + 1)

    packed = [0.0] * (extent * len(cell_rates))
    for slot, (provider, order) in slots.items():
        for cell, values in enumerate(cell_rates):
            key = (provider, order) if order is not None and len(provider_orders[provider]) > 1 else provider
            if key not in values:
                raise ValueError(f"cell {cell} is missing provider {key!r}")
            rate = values[key]
            if not math.isfinite(rate) or rate < 0:
                raise ValueError(f"cell {cell} provider {key!r} must be finite and nonnegative")
            packed[cell + len(cell_rates) * slot] = float(rate)
    return packed


def modal_species_number_concentrations(
    modal_species: Mapping[str, Mapping[str, object]],
    aerosol_masses: Mapping[str, Mapping[str, float]],
) -> dict[str, float]:
    """Convert CMAQ modal µg/m³ to named MKPP state in molecules/cm³.

    The species descriptions come from aerosol.json. Each mode supplies
    a mapping keyed by the suffixed species name. Explicit zeros are
    accepted for absent species.
    """
    result = {}
    for name, metadata in modal_species.items():
        mode = metadata["mode"]
        weight = metadata["molecular_weight_g_mol"]
        if not isinstance(mode, str) or not isinstance(weight, (int, float)) or not math.isfinite(weight) or weight <= 0:
            raise ValueError(f"invalid mode or molecular weight for {name}")
        if mode not in aerosol_masses or name not in aerosol_masses[mode]:
            raise ValueError(f"missing mass for {name} in {mode} mode")
        mass = aerosol_masses[mode][name]
        if not math.isfinite(mass) or mass < 0:
            raise ValueError(f"{name} mass must be finite and nonnegative")
        result[name] = mass * 6.02214076e11 / weight
    return result
