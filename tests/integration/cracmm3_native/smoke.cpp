#include <Kokkos_Core.hpp>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include "mkpp.h"

int main(int argc, char** argv) {
    Kokkos::ScopeGuard kokkos(argc, argv);
    mkpp_handle_t handle{};
    if (mkpp_create_handle(&handle, 1) != MKPP_SUCCESS) return 1;
    int named = -1;
    int legacy = -1;
    if (mkpp_get_photolysis_index(handle, "O3O3P_NASA06", &named) != MKPP_SUCCESS ||
        mkpp_get_photolysis_index(handle, "J_1", &legacy) != MKPP_SUCCESS || named != 0 || named != legacy) return 2;

    double temperature = 298.0;
    double density = 2.5e19;
    const double pressure = 101325.0;
    std::array<double, MKPP_NUM_SPECIES> state{};
    std::array<double, MKPP_NUM_SPECIES> rates{};
    std::array<double, MKPP_NUM_RATE_PARAMETERS> photolysis{};
    if (mkpp_set_state_ptrs(handle, state.data(), &temperature, &pressure, &density) != MKPP_SUCCESS ||
        mkpp_initialize(handle) != MKPP_SUCCESS) return 3;
    if constexpr (MKPP_NUM_RATE_PARAMETERS > MKPP_NUM_PHOTOLYSIS) {
        if (mkpp_evaluate_rates(handle, rates.data()) != MKPP_ERROR_NULL_POINTER) return 15;
    }
    if (mkpp_set_rate_parameter_ptrs(handle, photolysis.data(), photolysis.size()) != MKPP_SUCCESS) return 16;

    const auto index = [&](const char* name) {
        int value = -1;
        if (mkpp_get_species_index(handle, name, &value) != MKPP_SUCCESS) std::abort();
        return value;
    };
    const auto compare = [&](const char* label, const char* product, double expected) {
        if (mkpp_evaluate_rates(handle, rates.data()) != MKPP_SUCCESS) return false;
        const double actual = rates[index(product)];
        if (std::abs(actual - expected) <= std::abs(expected) * 1e-10) return true;
        std::fprintf(stderr, "%s expected %.17g, got %.17g (T=%g, M=%g)\n",
                     label, expected, actual, temperature, density);
        return false;
    };

    for (double t : {240.0, 298.0, 320.0}) {
        for (double m : {1e17, 1e18, 2.5e19}) {
            temperature = t;
            density = m;
            state.fill(0.0);
            state[index("M")] = m;
            state[index("HNO3")] = 1;
            state[index("HO")] = 1;
            const double k2 = 2.7e-17 * std::exp(2199 / t);
            const double k3m = 6.5e-34 * std::exp(1335 / t) * m;
            if (!compare("R057", "NO3", 2.4e-14 * std::exp(460 / t) + k3m / (1 + k3m / k2))) return 4;

            state.fill(0.0);
            state[index("M")] = m;
            state[index("N2O5")] = 1;
            const double low = 2.4e-30 * std::pow(t / 300, -3.0) * m;
            const double high = 1.6e-12 * std::pow(t / 300, 0.1);
            const double ratio = low / high;
            const double forward = low / (1 + ratio) * std::pow(0.6, 1 / (1 + std::pow(std::log10(ratio), 2)));
            if (!compare("R064", "NO3", forward * std::exp(-10840 / t) / 5.8e-27)) return 5;

            state.fill(0.0);
            state[index("M")] = m;
            state[index("O3")] = 2;
            photolysis[named] = 1.25e-4;
            if (!compare("R001", "O3P", 2.5e-4)) return 6;
            photolysis[named] = 0;
        }
    }
    temperature = 298.0;
    density = 2.5e19;
    state.fill(0.0);
    state[index("M")] = density;
    const int ozone = index("O3");
    const int atomic_oxygen = index("O3P");
    constexpr double initial_ozone = 2.0;
    constexpr double photo_rate = 1.25e-4;
    constexpr double step_seconds = 60.0;
    state[ozone] = initial_ozone;
    photolysis[named] = photo_rate;
    // At this dilution the maximum O3 + O3P loss across ten minutes
    // is below 2e-11 molecules/cm³, well below the trajectory tolerance.
    for (int step = 1; step <= 10; ++step) {
        if (mkpp_integrate(handle, step_seconds) != MKPP_SUCCESS) return 7;
        const double expected_ozone = initial_ozone * std::exp(-photo_rate * step * step_seconds);
        const double expected_oxygen = initial_ozone - expected_ozone;
        if (std::abs(state[ozone] - expected_ozone) > 2e-6 ||
            std::abs(state[atomic_oxygen] - expected_oxygen) > 2e-6) {
            std::fprintf(stderr, "R001 trajectory mismatch at step %d: O3=%g O3P=%g\n",
                         step, state[ozone], state[atomic_oxygen]);
            return 8;
        }
    }
    state.fill(0.0);
    state[index("M")] = density;
    state[ozone] = 1.0;
    photolysis[named] = 0.0;
    const int pressure_atm = index("CMAQ_PRESSURE_ATM");
    const int seawater = index("CMAQ_SEAWATER_FRACTION");
    const int sunlight = index("CMAQ_SUNLIGHT");
    for (double p : {0.5, 1.0, 1.2}) {
        state[pressure_atm] = p;
        const double loss = std::min(8.4e-7, 1.065e-12 * std::exp(13.9058 * p)
                                                   + 1.4422e-8 * std::exp(3.0844 * p));
        for (double water : {0.0, 0.001, 0.3}) {
            state[seawater] = water;
            for (double sun : {0.0, 1.0}) {
                state[sunlight] = sun;
                const double expected = water > 0.001 && sun > 0 ? -water * loss : 0.0;
                if (!compare("HAL_Ozone", "O3", expected)) return 9;
            }
        }
    }
    int aerosol = -1;
    const bool has_aerosol = mkpp_get_species_index(handle, "AHOMJ", &aerosol) == MKPP_SUCCESS;
#ifdef MKPP_EXPECT_CRACMM3_AEROSOL
    if (!has_aerosol) return 14;
#endif
    if (has_aerosol) {
        state.fill(0.0);
        state[index("M")] = density;
        state[index("HC3")] = 1;
        state[index("HO")] = 1;
        if (!compare("R073", "ASOATJ", 2.81e-5 * 7.68e-12 * std::exp(-370.0 / temperature))) return 10;

        state.fill(0.0);
        state[index("M")] = density;
        state[index("ATRPNJ")] = 1;
        if (!compare("TRP58", "AHOMJ", 9.26e-5)) return 11;

        int provider = -1;
        int alias = -1;
        if (mkpp_get_photolysis_index(handle, "NO2_RACM2", &provider) != MKPP_SUCCESS ||
            mkpp_get_photolysis_index(handle, "NO2_RACM2:SOAphot01", &alias) != MKPP_SUCCESS ||
            provider != alias) return 12;
        state.fill(0.0);
        state[index("M")] = density;
        state[aerosol] = 1;
        photolysis[provider] = 2.5e-4;
        if (!compare("SOAphot01", "AMTN1J", 0.8 * 0.01 * photolysis[provider])) return 13;
    }
    if constexpr (MKPP_NUM_RATE_PARAMETERS > MKPP_NUM_PHOTOLYSIS) {
        state.fill(0.0);
        photolysis.fill(0.0);
        state[index("M")] = density;
        state[index("GLY")] = 2.0;
        photolysis[MKPP_NUM_REACTIONS] = 0.125;
        if (!compare("HET_GLY", "AGLYOLIGJ", 0.25)) return 17;
        if (argc == 2) {
            std::ifstream packed_rates(argv[1]);
            for (double& coefficient : photolysis) {
                if (!(packed_rates >> coefficient) || !std::isfinite(coefficient) || coefficient < 0) return 18;
            }
            double extra{};
            if (packed_rates >> extra) return 19;
            if (photolysis[MKPP_NUM_REACTIONS] <= 0) return 20;
            if (!compare("packed HET_GLY", "AGLYOLIGJ", 2.0 * photolysis[MKPP_NUM_REACTIONS])) return 21;

            state.fill(0.0);
            state[index("M")] = density;
            state[ozone] = 1.0;
            if (photolysis[named] <= 0 || !compare("packed R001", "O3P", photolysis[named])) return 22;
        }
    }
    return mkpp_destroy_handle(handle) != MKPP_SUCCESS;
}
