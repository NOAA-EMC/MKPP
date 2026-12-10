#include "mkpp_host/cracmm3_thermodynamics.hpp"

#include <array>
#include <cmath>
#include <cstdio>

int main() {
    using namespace mkpp::host;
    constexpr double conversion = 6.02214076e17;
    for (double temperature : {278.0, 298.0, 313.0}) {
        for (double humidity : {0.70, 0.85, 0.95}) {
            const std::array<double, 8> inorganic = {1e-10, 4e-8, 9e-8, 3e-8, 1e-10, 0.0, 0.0, 0.0};
            Cracmm3ThermodynamicsInput input;
            input.temperature = temperature;
            input.relative_humidity = humidity;
            input.organic_mass = 2.0;
            input.organic_hygroscopicity = 0.1;
            input.organic_density = 1400.0;
            for (std::size_t i = 0; i < inorganic.size(); ++i) input.totals[i] = conversion * inorganic[i];

            IsorropiaInput reference_input{};
            std::copy(inorganic.begin(), inorganic.end(), reference_input.w);
            reference_input.temp = temperature;
            reference_input.rh = humidity;
            reference_input.nadj = 1;
            reference_input.org[0] = 2e-9;
            reference_input.org[1] = 0.1;
            reference_input.org[2] = 1400;
            IsorropiaState reference{};
            isorropia_solve_c(&reference_input, &reference);

            const auto actual = solve_cracmm3_thermodynamics(input);
            const auto near = [](double a, double b) {
                return std::abs(a - b) <= 1e-10 + 1e-8 * std::abs(b);
            };
            if (!near(actual.gas[Ammonium], reference.gnh3 * conversion) ||
                !near(actual.gas[Nitrate], reference.ghno3 * conversion) ||
                !near(actual.gas[Chloride], reference.ghcl * conversion) ||
                !near(actual.water_mass, reference.water * 1e9) ||
                !near(actual.organic_water_mass, reference.watcmp[23] * 1e9) ||
                !near(actual.hydronium_mass, reference.molal[1] * 19e6)) return 1;
            for (std::size_t i = 0; i < inorganic.size(); ++i) {
                if (!near(actual.aerosol[i] + actual.gas[i], input.totals[i])) return 2;
            }
            if (!(actual.water_mass > 0) || actual.solver_diagnostics != reference.num_errors) return 3;
        }
    }
    Cracmm3ThermodynamicsInput invalid;
    invalid.totals[Sulfate] = -1.0;
    try {
        solve_cracmm3_thermodynamics(invalid);
        return 4;
    } catch (const std::invalid_argument&) {
        std::puts("ISORROPIA-Lite parity and family conservation passed at nine wet points");
    }
    return 0;
}
