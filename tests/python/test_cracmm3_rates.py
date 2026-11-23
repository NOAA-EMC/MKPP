"""Reference checks for CRACMM3 fine-mode uptake provider coefficients."""

import math

import pytest
from mkpp.cracmm3_rates import fine_mode_uptake_rates


def test_cmaq_fine_mode_uptake_at_reference_conditions():
    rates = fine_mode_uptake_rates(
        273.15,
        101325.0,
        aitken_wet_second_moment=2e-6,
        aitken_wet_diameter=5e-8,
        accumulation_wet_second_moment=3e-5,
        accumulation_wet_diameter=3e-7,
    )

    def expected(molecular_weight, gamma, moment, diameter):
        speed = math.sqrt(8 * 8.31446261815324 * 273.15 / (math.pi * molecular_weight))
        return gamma * moment * speed * math.pi / (4 + 0.5 * diameter * gamma * speed / 8.55e-6)

    assert rates == pytest.approx(
        {
            "HETERO_NO2": 1e-4 * math.pi * (2e-6 + 3e-5),
            "HETERO_GLY": expected(0.058, 0.0029, 3e-5, 3e-7),
            "HETERO_MGLY": expected(0.072, 0.0029 * 0.09, 3e-5, 3e-7),
            "HETERO_HO2": expected(0.033, 0.2, 3e-5, 3e-7),
            "HETERO_NO3": expected(0.062, 0.001, 3e-5, 3e-7) + expected(0.062, 0.001, 2e-6, 5e-8),
        },
        rel=1e-12,
    )


def test_absent_accumulation_mode_disables_its_providers():
    rates = fine_mode_uptake_rates(
        298.0,
        85000.0,
        aitken_wet_second_moment=2e-6,
        aitken_wet_diameter=5e-8,
        accumulation_wet_second_moment=0.0,
        accumulation_wet_diameter=0.0,
    )
    assert rates["HETERO_NO3"] > 0
    assert all(rates[name] == 0 for name in ("HETERO_GLY", "HETERO_MGLY", "HETERO_HO2"))


def test_diffusion_resistance_increases_with_pressure():
    mode = {
        "aitken_wet_second_moment": 2e-6,
        "aitken_wet_diameter": 5e-8,
        "accumulation_wet_second_moment": 3e-5,
        "accumulation_wet_diameter": 3e-7,
    }
    low_pressure = fine_mode_uptake_rates(297.0, 75000.0, **mode)
    high_pressure = fine_mode_uptake_rates(297.0, 101325.0, **mode)
    assert high_pressure["HETERO_NO2"] == low_pressure["HETERO_NO2"]
    assert all(high_pressure[name] < low_pressure[name] for name in low_pressure if name != "HETERO_NO2")
    with pytest.raises(ValueError, match="pressure must be finite and positive"):
        fine_mode_uptake_rates(297.0, 0.0, **mode)


@pytest.mark.parametrize(
    ("sunlight", "nitrate", "sea_salt", "expected"),
    [
        (False, 1.0, 3.0, 0.0),
        (True, 1.0, 3.0, 7.5e-4),
        (True, 100.0, 1.0, 1e-4),
        (True, 1.0, 0.0, 1e-4),
        (True, 0.0, 0.0, 0.0),
    ],
)
def test_particulate_nitrate_provider(sunlight, nitrate, sea_salt, expected):
    from mkpp.cracmm3_rates import particulate_nitrate_photolysis_rate

    assert particulate_nitrate_photolysis_rate(
        1e-5,
        sunlight=sunlight,
        fine_nitrate=nitrate,
        accumulation_sea_salt=sea_salt,
    ) == pytest.approx(expected, rel=1e-12, abs=0)


def test_chloride_branching_preserves_fine_and_coarse_total_rates():
    from mkpp.cracmm3_rates import nitryl_chloride_branch_rates

    result = nitryl_chloride_branch_rates(
        fine_water_mass=2.0,
        fine_chloride_mass=0.5,
        coarse_water_mass=1.0,
        coarse_chloride_mass=0.1,
    )
    for water, chloride, suffix in ((2.0, 0.5, "IJ"), (1.0, 0.1, "K")):
        branch = 1 / (1 + (water / 18.0) / (chloride / 35.5) / 483)
        chloride_density = chloride / 35.5 * 6.02214076e11
        acid = result["HETERO_H2NO3PA" + suffix]
        chlorine = result["HETERO_H2NO3PB" + suffix] * chloride_density
        assert acid == pytest.approx(1e9 * (1 - branch))
        assert chlorine == pytest.approx(1e9 * branch)
        assert acid + chlorine == pytest.approx(1e9)


@pytest.mark.parametrize(
    ("water", "chloride"),
    [(0.5, 1.0), (1.0, 0.0), (1.0, 1e-4), (100.0, 1e-3)],
)
def test_chloride_branching_turns_off_at_cmaq_cutoffs(water, chloride):
    from mkpp.cracmm3_rates import nitryl_chloride_branch_rates

    result = nitryl_chloride_branch_rates(
        fine_water_mass=water,
        fine_chloride_mass=chloride,
        coarse_water_mass=water,
        coarse_chloride_mass=chloride,
    )
    assert result == {
        "HETERO_H2NO3PAIJ": 1e9,
        "HETERO_H2NO3PBIJ": 0.0,
        "HETERO_H2NO3PAK": 1e9,
        "HETERO_H2NO3PBK": 0.0,
    }


def test_n2o5_reference_frozen_fine_and_liquid_coarse_modes():
    from mkpp.cracmm3_rates import WetAerosolMode, n2o5_uptake_rates

    modes = (WetAerosolMode(2e-6, 5e-8), WetAerosolMode(3e-5, 3e-7), WetAerosolMode(4e-5, 2e-6))
    rates = n2o5_uptake_rates(
        273.15,
        101325.0,
        0.7,
        aitken=modes[0],
        accumulation=modes[1],
        coarse=modes[2],
        fine_sulfate_mass=2.0,
        fine_nitrate_mass=1.0,
        fine_ammonium_mass=1.0,
        fine_crystalline=False,
        fine_frozen=True,
        coarse_third_moment=2e-11,
        coarse_water_mass=2.0,
        coarse_nitrate_mass=0.4,
        coarse_chloride_mass=0.2,
    )

    # At standard T and pressure, D is the reference diffusivity.
    speed = math.sqrt(8 * 8.31446261815324 * 273.15 / (math.pi * 0.10802))

    def expected(mode, gamma):
        return gamma * mode.second_moment * speed * math.pi / (4 + mode.diameter * gamma * speed / (2 * 8.55e-6))

    inverse_volume = 1e-9 * 6 / (math.pi * 2e-11)
    water = 2.0 / 18 * inverse_volume
    nitrate = 0.4 / 62 * inverse_volume
    chloride = 0.2 / 35.5 * inverse_volume
    gamma_coarse = (
        3.2e-8 * 1.15e6 * (1 - math.exp(-0.13 * water)) * (1 - 1 / (1 + 0.06 * water / nitrate + 29 * chloride / nitrate))
    )
    assert rates["HETERO_N2O5IJ"] == pytest.approx(sum(expected(mode, 0.02) for mode in modes[:2]))
    assert rates["HETERO_N2O5K"] == pytest.approx(expected(modes[2], gamma_coarse))


@pytest.mark.parametrize("crystalline", [False, True])
def test_n2o5_fine_nitrate_phase_switch(crystalline):
    from mkpp.cracmm3_rates import WetAerosolMode, n2o5_uptake_rates

    temperature = 305.0
    pressure = 85000.0
    humidity = 0.80
    mode = WetAerosolMode(1e-4, 1e-6)
    empty = WetAerosolMode(0.0, 0.0)
    actual = n2o5_uptake_rates(
        temperature,
        pressure,
        humidity,
        aitken=empty,
        accumulation=mode,
        coarse=empty,
        fine_sulfate_mass=0.0,
        fine_nitrate_mass=10.0,
        fine_ammonium_mass=2.9,
        fine_crystalline=crystalline,
        fine_frozen=False,
        coarse_third_moment=0.0,
        coarse_water_mass=0.0,
        coarse_nitrate_mass=0.0,
        coarse_chloride_mass=0.0,
    )
    nitrate_gamma = min(1 / (1 + math.exp(8.10774 - 4.902 * humidity)), 0.0154)
    dry_gamma = min(1 / (1 + math.exp(6.13376 - 3.592 * humidity + 0.19688 * (temperature - 293))), 0.0124)
    gamma = min(nitrate_gamma, dry_gamma) if crystalline else nitrate_gamma
    speed = math.sqrt(8 * 8.31446261815324 * temperature / (math.pi * 0.10802))
    diffusivity = 8.55e-6 * (temperature / 273.15) ** 1.75 * 101325 / pressure
    expected = gamma * math.pi * mode.second_moment * speed / (4 + mode.diameter * gamma * speed / (2 * diffusivity))
    assert actual == pytest.approx({"HETERO_N2O5IJ": expected, "HETERO_N2O5K": 0.0}, rel=1e-12)


def test_chlorine_nitrate_hydrolysis_and_chloride_rates():
    from mkpp.cracmm3_rates import WetAerosolMode, chlorine_nitrate_uptake_rates

    aitken = WetAerosolMode(2e-6, 5e-8)
    accumulation = WetAerosolMode(3e-5, 3e-7)
    sea_salt_area = 1.5e-5
    chloride = 6.0e9
    density = 2.5e19
    actual = chlorine_nitrate_uptake_rates(
        273.15,
        101325.0,
        density,
        aitken=aitken,
        accumulation=accumulation,
        accumulation_sea_salt_area=sea_salt_area,
        accumulation_chloride=chloride,
    )

    speed = math.sqrt(8000 * 8.31446261815324 * 273.15 / math.pi) * 0.101273936

    def resistance(diameter, gamma):
        return diameter / (2 * 9.297e-6) + 4 / (speed * gamma)

    assert actual == pytest.approx(
        {
            "HETERO_CLN3_WAI": math.pi * aitken.second_moment / resistance(aitken.diameter, 0.024),
            "HETERO_CLN3_WAJ": math.pi * accumulation.second_moment / resistance(accumulation.diameter, 0.024),
            "HETERO_CLN3_ACLJ": math.pi * sea_salt_area / (resistance(accumulation.diameter, 0.0244) * chloride),
        },
        rel=1e-12,
    )


@pytest.mark.parametrize(("area", "chloride"), [(0.0, 1e9), (1e-5, 0.0), (1e-5, 1.0)])
def test_chlorine_nitrate_chloride_path_requires_surface_and_chloride(area, chloride):
    from mkpp.cracmm3_rates import WetAerosolMode, chlorine_nitrate_uptake_rates

    wet_mode = WetAerosolMode(2e-6, 5e-8)
    rates = chlorine_nitrate_uptake_rates(
        273.15,
        101325.0,
        2.5e19,
        aitken=wet_mode,
        accumulation=wet_mode,
        accumulation_sea_salt_area=area,
        accumulation_chloride=chloride,
    )
    assert rates["HETERO_CLN3_WAI"] > 0
    assert rates["HETERO_CLN3_ACLJ"] == 0


def test_iepox_uptake_and_cracmm3_branching():
    from mkpp.cracmm3_rates import WetAerosolMode, iepox_uptake_rates

    mode = WetAerosolMode(3e-5, 4e-7)
    temperature, pressure, henry, volume = 273.15, 101325.0, 2e7, 1e-9
    water, proton, bisulfate, sulfate, nitrate = 45.0, 0.2, 0.5, 2.0, 1.0
    rates = iepox_uptake_rates(
        temperature,
        pressure,
        accumulation=mode,
        henry_coefficient=henry,
        particle_volume=volume,
        water_molarity=water,
        proton_molarity=proton,
        bisulfate_molarity=bisulfate,
        sulfate_molarity=sulfate,
        nitrate_molarity=nitrate,
    )
    tetrol = water * (9e-4 * proton + 1.31e-5 * bisulfate) + nitrate * (2e-4 * proton + 2.92e-6 * bisulfate)
    organosulfate = (sulfate - bisulfate) * (8.83e-3 * proton + 2.92e-6 * bisulfate)
    particle_rate = tetrol + organosulfate
    speed = math.sqrt(8 * 8.31446261815324 * temperature / (math.pi * 0.1181))
    radius = mode.diameter / 2
    q = radius * math.sqrt(particle_rate / 1e-9)
    gamma = 1 / (50 + speed * radius / (4 * henry * 0.08206 * temperature * 1e-9 * (q / math.tanh(q) - 1)))
    uptake = math.pi * mode.second_moment / (radius / 8.55e-6 + 4 / (speed * gamma))
    assert rates == pytest.approx(
        {
            "HETERO_IEPOX": uptake,
            "HETERO_ISO3NOSJ": 1e9 * tetrol / particle_rate,
            "HETERO_ISO3OSJ": 1e9 * organosulfate / particle_rate / (sulfate * volume * 6.02214076e17),
        },
        rel=1e-10,
    )


def test_iepox_chemistry_off_without_acidity():
    from mkpp.cracmm3_rates import WetAerosolMode, iepox_uptake_rates

    rates = iepox_uptake_rates(
        298.0,
        101325.0,
        accumulation=WetAerosolMode(3e-5, 4e-7),
        henry_coefficient=2e7,
        particle_volume=1e-9,
        water_molarity=45.0,
        proton_molarity=0.0,
        bisulfate_molarity=0.0,
        sulfate_molarity=2.0,
        nitrate_molarity=1.0,
    )
    assert set(rates) == {"HETERO_IEPOX", "HETERO_ISO3NOSJ", "HETERO_ISO3OSJ"}
    assert all(rate == 0 for rate in rates.values())


def test_iepox_sulfate_branch_requires_available_sulfate():
    from mkpp.cracmm3_rates import WetAerosolMode, iepox_uptake_rates

    rates = iepox_uptake_rates(
        298.0,
        101325.0,
        accumulation=WetAerosolMode(3e-5, 4e-7),
        henry_coefficient=2e7,
        particle_volume=1e-9,
        water_molarity=45.0,
        proton_molarity=0.2,
        bisulfate_molarity=0.5,
        sulfate_molarity=0.5,
        nitrate_molarity=1.0,
    )
    assert rates["HETERO_IEPOX"] > 0
    assert rates["HETERO_ISO3NOSJ"] == pytest.approx(1e9)
    assert rates["HETERO_ISO3OSJ"] == 0


def test_sulfur_rates_use_cmaq_transfer_limiter_and_state_normalization():
    from mkpp.cracmm3_rates import WetAerosolMode, sulfur_uptake_rates

    mode = WetAerosolMode(3e-5, 4e-7)
    concentrations = dict.fromkeys(("SO2", "NO2", "H2O2", "O3", "OP1", "PAA", "HCHO", "HNO4", "AFEJ", "AMNJ", "AHMSJ"), 2e8)
    concentrations.update(SO2=3e8, NO2=4e8, AFEJ=2e7, AMNJ=5e7)
    providers = ("SO2N", "SO2H", "SO2O", "SO2M", "SO2P", "SO2T", "HMSP", "HNO4", "HMSL1")
    uptake = {"HETERO_" + provider: 0.01 for provider in providers}
    rates = sulfur_uptake_rates(
        273.15,
        101325.0,
        0.5,
        accumulation=mode,
        aerosol_water_mass=0.1,
        concentrations=concentrations,
        uptake_probabilities=uptake,
        mass_transfer_frequencies={
            "SO2": 1.0,
            "PAA": 2.0,
            "NO2": 0.5,
            "H2O2": 0.5,
            "O3": 0.5,
            "OP1": 0.5,
            "HCHO": 0.5,
            "HNO4": 0.5,
        },
    )
    speed_factor = math.sqrt(8000 * 8.31446261815324 * 273.15 / math.pi)
    radius = mode.diameter / 2

    def transfer(diffusivity, inverse_sqrt_weight):
        return math.pi * mode.second_moment / (radius / diffusivity + 4 / (speed_factor * inverse_sqrt_weight * 0.01))

    assert rates["HETERO_SO2N"] == pytest.approx(transfer(1.920e-5, 0.147425932467825) / concentrations["SO2"])
    assert rates["HETERO_SO2P"] == pytest.approx(transfer(1.280e-5, 0.125) / concentrations["PAA"])
    assert rates["HETERO_SO2T"] == pytest.approx(transfer(1.280e-5, 0.125) / (concentrations["AFEJ"] * concentrations["AMNJ"]))
    assert rates["HETERO_HMSL1"] == pytest.approx(transfer(2.4818e-5, 0.242535625) / concentrations["AHMSJ"])
    assert rates["HETERO_HMSL2"] == 0
    assert len(rates) == 10


@pytest.mark.parametrize(("humidity", "water"), [(0.49, 0.1), (0.5, 0.099)])
def test_sulfur_rates_are_zero_below_water_or_humidity_gate(humidity, water):
    from mkpp.cracmm3_rates import WetAerosolMode, sulfur_uptake_rates

    rates = sulfur_uptake_rates(
        273.15,
        101325.0,
        humidity,
        accumulation=WetAerosolMode(3e-5, 4e-7),
        aerosol_water_mass=water,
        concentrations={},
        uptake_probabilities={},
        mass_transfer_frequencies={},
    )
    assert len(rates) == 10
    assert all(rate == 0 for rate in rates.values())


def test_sulfur_mass_transfer_uses_cmaq_dissolved_concentration_and_accommodation():
    from mkpp.cracmm3_rates import sulfur_mass_transfer_frequencies

    temperature, pressure, diameter = 273.15, 101325.0, 4e-7
    dissolved = dict.fromkeys(("SO2", "NO2", "H2O2", "O3", "OP1", "PAA", "HCHO", "HNO4"), 1e-5)
    dissolved.update(SO2=2e-7, NO2=3e-6)
    frequencies = sulfur_mass_transfer_frequencies(temperature, pressure, diameter, dissolved)
    radius = diameter / 2
    speed_factor = math.sqrt(8000 * 8.31446261815324 * temperature / math.pi)
    for species, diffusivity, alpha, inverse_sqrt_weight in (
        ("SO2", 1.28e-5, 0.11, 0.125),
        ("NO2", 1.92e-5, 0.0015, 0.147425932467825),
    ):
        speed = speed_factor * inverse_sqrt_weight
        expected = dissolved[species] / (radius**2 / (3 * diffusivity) + 4 * radius / (3 * alpha * speed))
        assert frequencies[species] == pytest.approx(expected)
    assert frequencies["SO2"] != frequencies["NO2"]


def test_sulfur_kinetic_gamma_uses_same_limiting_species():
    from mkpp.cracmm3_rates import sulfur_kinetic_probabilities

    temp = 298.0
    diameter = 4e-7
    providers = ("SO2N", "SO2H", "SO2O", "SO2M", "SO2P", "SO2T", "HMSP", "HNO4", "HMSL1")
    chemistry = {"HETERO_" + provider: 0.0 for provider in providers}
    chemistry["HETERO_SO2N"] = 5.0
    henry = {"SO2": 12.0, "NO2": 0.02}
    for so2_transfer, limiter, alpha, inverse_weight in (
        (1.0, "SO2", 0.11, 0.125),
        (3.0, "NO2", 0.0015, 0.147425932467825),
    ):
        rates = sulfur_kinetic_probabilities(
            temp,
            diameter,
            chemical_rates=chemistry,
            effective_henry_coefficients=henry,
            mass_transfer_frequencies={"SO2": so2_transfer, "NO2": 2.0},
        )
        q = diameter / 2 * math.sqrt(5.0 / 1e-9)
        radius_factor = 1 / math.tanh(q) - 1 / q
        speed = math.sqrt(8000 * 8.31446261815324 * temp / math.pi) * inverse_weight
        expected = 1 / (1 / alpha + speed / (4 * henry[limiter] * 0.08206 * temp * math.sqrt(1e-9 * 5.0) * radius_factor))
        assert rates["HETERO_SO2N"] == pytest.approx(expected, rel=1e-12)
        assert rates["HETERO_SO2H"] == 1e-30


def test_sulfur_aqueous_chemistry_respects_reactant_limiter():
    from mkpp.cracmm3_rates import sulfur_aqueous_chemical_rates

    dissolved = dict.fromkeys(("NO2", "H2O2", "O3", "OP1", "PAA", "HCHO", "HNO4"), 2e-5)
    dissolved.update(H2SO3=2e-6, HSO3=3e-6, SO3=5e-6)
    frequencies = dict.fromkeys(("SO2", "NO2", "H2O2", "O3", "OP1", "PAA", "HCHO", "HNO4"), 2.0)
    frequencies.update(O3=3.0, H2O2=1.0)
    rates = sulfur_aqueous_chemical_rates(
        298.0,
        proton_molarity=0.01,
        ph=2.0,
        ionic_strength=0.0,
        dissolved_molarities=dissolved,
        mass_transfer_frequencies=frequencies,
        reactive_iron=0.0,
        reactive_manganese=0.0,
        sulfate_molarity=0.0,
        hms_molarity=2e-6,
    )
    assert rates["HETERO_SO2H"] == pytest.approx(7.45e7 * 3e-6 * 0.01 / (1 + 13 * 0.01))
    assert rates["HETERO_SO2O"] == pytest.approx(2e-5 * (2.4e4 * 0.2 + 3.7e5 * 0.3 + 1.5e9 * 0.5))
    assert rates["HETERO_SO2T"] == 0
    assert rates["HETERO_HMSL1"] == pytest.approx(600.0)
    assert len(rates) == 9


def test_sulfur_dissolved_state_matches_henry_and_speciation():
    from mkpp.cracmm3_rates import sulfur_dissolved_state

    species = ("SO2", "NO2", "H2O2", "O3", "OP1", "PAA", "HCHO", "HNO4", "HO")
    henry = dict.fromkeys(species, 10.0)
    gas = dict.fromkeys(species, 2e10)
    dissolved, effective_henry = sulfur_dissolved_state(
        298.0,
        101325.0,
        2e19,
        proton_molarity=1e-3,
        water_molarity=55.5,
        ionic_strength=0.0,
        gas_concentrations=gas,
        henry_coefficients=henry,
    )
    dissolved_so2 = 10.0 * 1e-9
    assert dissolved["H2SO3"] == pytest.approx(dissolved_so2)
    assert dissolved["HSO3"] == pytest.approx(dissolved_so2 * 1.3e-2 / 1e-3)
    assert dissolved["SO3"] == pytest.approx(dissolved_so2 * 1.3e-2 * 6.6e-8 / 1e-6)
    assert dissolved["SO2"] == pytest.approx(sum(dissolved[name] for name in ("H2SO3", "HSO3", "SO3")))
    assert effective_henry["SO2"] * 1e-9 == pytest.approx(dissolved["SO2"])
    assert dissolved["HCHO"] == pytest.approx(10.0 / (1 + 0.18 / 0.0051 * 55.5) * 1e-9)
    assert dissolved["O3"] == pytest.approx(1e-8)


def test_sulfur_rate_chain_from_host_thermodynamic_inputs():
    from mkpp.cracmm3_rates import (
        WetAerosolMode,
        sulfur_aqueous_chemical_rates,
        sulfur_dissolved_state,
        sulfur_kinetic_probabilities,
        sulfur_mass_transfer_frequencies,
        sulfur_uptake_rates,
    )

    temperature, pressure, density = 298.0, 101325.0, 2.5e19
    geometry = WetAerosolMode(2e-5, 3e-7)
    gas = dict.fromkeys(("SO2", "NO2", "H2O2", "O3", "OP1", "PAA", "HCHO", "HNO4", "HO"), 2e8)
    henry = dict.fromkeys(gas, 1e3)
    aqueous, effective_henry = sulfur_dissolved_state(
        temperature,
        pressure,
        density,
        proton_molarity=1e-3,
        water_molarity=55.5,
        ionic_strength=0.3,
        gas_concentrations=gas,
        henry_coefficients=henry,
    )
    frequencies = sulfur_mass_transfer_frequencies(temperature, pressure, geometry.diameter, aqueous)
    chemistry = sulfur_aqueous_chemical_rates(
        temperature,
        proton_molarity=1e-3,
        ph=3.0,
        ionic_strength=0.3,
        dissolved_molarities=aqueous,
        mass_transfer_frequencies=frequencies,
        reactive_iron=1e-6,
        reactive_manganese=1e-6,
        sulfate_molarity=0.1,
        hms_molarity=1e-5,
    )
    probabilities = sulfur_kinetic_probabilities(
        temperature,
        geometry.diameter,
        chemical_rates=chemistry,
        effective_henry_coefficients=effective_henry,
        mass_transfer_frequencies=frequencies,
    )
    rates = sulfur_uptake_rates(
        temperature,
        pressure,
        0.75,
        accumulation=geometry,
        aerosol_water_mass=1.0,
        concentrations={**gas, "AFEJ": 1e7, "AMNJ": 1e7, "AHMSJ": 1e7},
        uptake_probabilities=probabilities,
        mass_transfer_frequencies=frequencies,
    )
    assert len(rates) == 10
    assert all(math.isfinite(rates[name]) and rates[name] > 0 for name in probabilities)
    assert rates["HETERO_HMSL2"] == 0.0


def test_sulfur_aerosol_state_distinguishes_proton_molarity_from_molality():
    from mkpp.cracmm3_rates import sulfur_aerosol_state

    masses = dict.fromkeys(
        ("AH2OJ", "AORGH2OJ", "AH3OPJ", "AFEJ", "AMNJ", "ASO4J", "AHMSJ", "ANAJ", "AKJ", "AMGJ", "ANH4J", "ANO3J", "ACLJ", "ACAJ"),
        0.0,
    )
    masses.update(AH2OJ=1.0, AORGH2OJ=1.0, AH3OPJ=0.038, AFEJ=0.0558, AMNJ=0.1098, ASO4J=0.096)
    day = sulfur_aerosol_state(298.0, 1e-6, masses, sunlight=True)
    night = sulfur_aerosol_state(298.0, 1e-6, masses, sunlight=False)
    assert day.proton_molarity == pytest.approx(0.002)
    assert day.ph == pytest.approx(0.0)
    assert day.water_molarity == pytest.approx(2 / 18)
    assert day.reactive_iron == pytest.approx(1e-5)
    assert night.reactive_iron == pytest.approx(9e-5)
    assert day.reactive_manganese == pytest.approx(1e-3)
    free_sulfate = 1e-3 / (1 + 0.002 / 0.0102)
    hydroxide = 1.8e-16 * (2 / 18) / 0.002
    assert day.ionic_strength == pytest.approx(0.5 * (0.002 + hydroxide + 9e-5 + 4e-3 + 4 * free_sulfate + (1e-3 - free_sulfate)))


def test_sulfur_provider_rates_start_from_aerosol_masses():
    from mkpp.cracmm3_rates import WetAerosolMode, sulfur_provider_rates

    gas = dict.fromkeys(("SO2", "NO2", "H2O2", "O3", "OP1", "PAA", "HCHO", "HNO4", "HO"), 2e8)
    masses = dict.fromkeys(
        ("AH2OJ", "AORGH2OJ", "AH3OPJ", "AFEJ", "AMNJ", "ASO4J", "AHMSJ", "ANAJ", "AKJ", "AMGJ", "ANH4J", "ANO3J", "ACLJ", "ACAJ"),
        0.0,
    )
    masses.update(AH2OJ=1.0, AORGH2OJ=1.0, AH3OPJ=0.038, AFEJ=0.0558, AMNJ=0.1098, ASO4J=0.096, AHMSJ=0.01)
    rates = sulfur_provider_rates(
        298.0,
        101325.0,
        2.5e19,
        0.75,
        accumulation=WetAerosolMode(2e-5, 3e-7),
        particle_volume=1e-6,
        sunlight=True,
        aerosol_masses=masses,
        gas_concentrations=gas,
        henry_coefficients=dict.fromkeys(gas, 1e3),
    )
    assert len(rates) == 10
    assert rates["HETERO_HMSL2"] == 0.0
    assert all(math.isfinite(value) and value > 0 for name, value in rates.items() if name != "HETERO_HMSL2")


def test_sulfur_provider_dry_cell_needs_no_thermodynamic_inputs():
    from mkpp.cracmm3_rates import WetAerosolMode, sulfur_provider_rates

    rates = sulfur_provider_rates(
        298.0,
        101325.0,
        2.5e19,
        0.75,
        accumulation=WetAerosolMode(2e-5, 3e-7),
        particle_volume=0.0,
        sunlight=True,
        aerosol_masses={"AH2OJ": 0.0},
        gas_concentrations={},
        henry_coefficients={},
    )
    assert len(rates) == 10
    assert all(value == 0 for value in rates.values())


def test_runtime_rate_packing_preserves_column_major_layout_and_reserved_alias_slots():
    from mkpp.cracmm3_rates import pack_runtime_rates

    coverage = {
        "J1": {"required_provider": "base", "runtime_slot": 0, "photolysis_slot": 0},
        "J2": {"required_provider": "base", "runtime_slot": 0, "photolysis_slot": 1},
        "H1": {"required_provider": "uptake", "runtime_slot": 4, "reaction_order": 1},
        "H2": {"required_provider": "uptake", "runtime_slot": 5, "reaction_order": 2},
    }
    cell_a = {"base": 1.0, ("uptake", 1): 4.0, ("uptake", 2): 5.0}
    cell_b = {"base": 2.0, ("uptake", 1): 6.0, ("uptake", 2): 7.0}
    assert pack_runtime_rates(coverage, [cell_a, cell_b]) == [
        1.0,
        2.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        0.0,
        4.0,
        6.0,
        5.0,
        7.0,
    ]
    with pytest.raises(ValueError, match=r"cell 0.*uptake"):
        pack_runtime_rates(coverage, [{"base": 1.0, "uptake": 2.0}])
    with pytest.raises(ValueError, match=r"cell 0.*base"):
        pack_runtime_rates(coverage, [{**cell_a, "base": math.nan}])
    assert pack_runtime_rates({key: coverage[key] for key in ("J1", "J2")}, [{"base": 1.0}]) == [1.0, 0.0]
