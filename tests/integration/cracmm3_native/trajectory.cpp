#include <Kokkos_Core.hpp>
#include <array>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <string>
#include <utility>
#include <vector>

#include "mkpp.h"

int main(int argc, char** argv) {
    Kokkos::ScopeGuard kokkos(argc, argv);
    if (argc != 2) return 1;
    std::ifstream fixture(argv[1]);
    double temperature, pressure, density;
    std::size_t slots, fixed_count, species_count, steps;
    if (!(fixture >> temperature >> pressure >> density >> slots >> fixed_count >> species_count >> steps) ||
        slots != MKPP_NUM_RATE_PARAMETERS || fixed_count + species_count != MKPP_NUM_SPECIES || steps == 0) return 2;

    std::array<double, MKPP_NUM_RATE_PARAMETERS> rates{};
    for (double& rate : rates) {
        if (!(fixture >> rate) || !std::isfinite(rate) || rate < 0) return 3;
    }
    mkpp_handle_t handle{};
    if (mkpp_create_handle(&handle, 1) != MKPP_SUCCESS) return 4;
    std::array<double, MKPP_NUM_SPECIES> state{};
    std::array<bool, MKPP_NUM_SPECIES> used{};
    std::vector<std::pair<std::string, int>> species;
    for (std::size_t i = 0; i < fixed_count + species_count; ++i) {
        std::string name;
        double concentration;
        int index = -1;
        if (!(fixture >> name >> concentration) ||
            mkpp_get_species_index(handle, name.c_str(), &index) != MKPP_SUCCESS ||
            used[index] || !std::isfinite(concentration) || concentration < 0) return 5;
        used[index] = true;
        state[index] = concentration;
        if (i >= fixed_count) species.emplace_back(name, index);
    }
    if (mkpp_set_state_ptrs(handle, state.data(), &temperature, &pressure, &density) != MKPP_SUCCESS ||
        mkpp_set_rate_parameter_ptrs(handle, rates.data(), rates.size()) != MKPP_SUCCESS ||
        mkpp_initialize(handle) != MKPP_SUCCESS) return 6;

    constexpr double relative_tolerance = 5e-3;
    constexpr double absolute_tolerance = 1e3;
    double previous_time = 0;
    double max_normalized_error = 0;
    for (std::size_t step = 0; step < steps; ++step) {
        double time;
        if (!(fixture >> time) || time <= previous_time || mkpp_integrate(handle, time - previous_time) != MKPP_SUCCESS)
            return 7;
        previous_time = time;
        for (const auto& [name, index] : species) {
            double expected;
            if (!(fixture >> expected) || !std::isfinite(expected)) return 8;
            const double actual = state[index];
            const double scale = absolute_tolerance + relative_tolerance * std::abs(expected);
            const double error = std::abs(actual - expected) / scale;
            if (!std::isfinite(error) || error > 1.0) {
                std::fprintf(stderr, "%s at %.1f s: MKPP %.9g, CMAQ reference %.9g, normalized error %.6g\n",
                             name.c_str(), time, actual, expected, error);
                return 9;
            }
            if (error > max_normalized_error) max_normalized_error = error;
        }
    }
    std::printf("%zu species, %zu checkpoints, maximum normalized error %.6g\n",
                species.size(), steps, max_normalized_error);
    return mkpp_destroy_handle(handle) != MKPP_SUCCESS;
}
