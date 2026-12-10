#ifndef MKPP_HOST_CRACMM3_THERMODYNAMICS_HPP
#define MKPP_HOST_CRACMM3_THERMODYNAMICS_HPP

#include <Isorropia/Isorropia.h>

#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>

namespace mkpp::host {

enum Cracmm3InorganicFamily { Sodium, Sulfate, Ammonium, Nitrate, Chloride, Calcium, Potassium, Magnesium };

struct Cracmm3ThermodynamicsInput {
    // Total gas plus aerosol number concentration of each family, molecules/cm³.
    std::array<double, 8> totals{};
    double temperature = 298.15;
    double relative_humidity = 0.5;
    double organic_mass = 0.0;       // µg/m³ of air
    double organic_hygroscopicity = 0.0;
    double organic_density = 1000.0; // kg/m³ of particles
};

struct Cracmm3ThermodynamicsResult {
    // Gas and bulk aerosol family totals in molecules/cm³. The host owns
    // allocation of condensed material across aerosol modes.
    std::array<double, 8> gas{};
    std::array<double, 8> aerosol{};
    double water_mass = 0;
    double organic_water_mass = 0;
    double hydronium_mass = 0; // All three masses in µg/m³ of air
    int solver_diagnostics = 0;
};

inline Cracmm3ThermodynamicsResult solve_cracmm3_thermodynamics(const Cracmm3ThermodynamicsInput& input) {
    if (!std::isfinite(input.temperature) || input.temperature <= 0 ||
        !std::isfinite(input.relative_humidity) || input.relative_humidity < 0 || input.relative_humidity > 1) {
        throw std::invalid_argument("CRACMM3 thermodynamics requires positive temperature and fractional humidity");
    }
    if (!std::isfinite(input.organic_mass) || input.organic_mass < 0 ||
        !std::isfinite(input.organic_hygroscopicity) || input.organic_hygroscopicity < 0 ||
        !std::isfinite(input.organic_density) || input.organic_density <= 0) {
        throw std::invalid_argument("CRACMM3 organic thermodynamics inputs are invalid");
    }

    constexpr double molecules_per_cm3_per_mol_per_m3 = 6.02214076e17;
    IsorropiaInput raw{};
    for (std::size_t family = 0; family < input.totals.size(); ++family) {
        if (!std::isfinite(input.totals[family]) || input.totals[family] < 0) {
            throw std::invalid_argument("CRACMM3 inorganic family totals must be finite and nonnegative");
        }
        raw.w[family] = input.totals[family] / molecules_per_cm3_per_mol_per_m3;
    }
    raw.temp = input.temperature;
    raw.rh = input.relative_humidity;
    raw.org[0] = input.organic_mass * 1e-9;
    raw.org[1] = input.organic_hygroscopicity;
    raw.org[2] = input.organic_density;
    raw.iprob = 0; // Forward problem on whole-cell family totals
    raw.nadj = 1;

    IsorropiaState state{};
    isorropia_solve_c(&raw, &state);
    Cracmm3ThermodynamicsResult result;
    result.gas[Ammonium] = state.gnh3 * molecules_per_cm3_per_mol_per_m3;
    result.gas[Nitrate] = state.ghno3 * molecules_per_cm3_per_mol_per_m3;
    result.gas[Chloride] = state.ghcl * molecules_per_cm3_per_mol_per_m3;
    for (std::size_t family = 0; family < input.totals.size(); ++family) {
        const double total = input.totals[family];
        const double gas = result.gas[family];
        // ISORROPIA floors absent components at 1e-20 mol/m³.
        const double slack = 0.01 + 1e-8 * total;
        if (!std::isfinite(gas) || gas < -slack || gas > total + slack) {
            throw std::runtime_error("ISORROPIA-Lite returned a gas amount outside the inorganic family total");
        }
        result.gas[family] = std::clamp(gas, 0.0, total);
        result.aerosol[family] = total - result.gas[family];
    }
    result.water_mass = state.water * 1e9;
    result.organic_water_mass = state.watcmp[23] * 1e9;
    result.hydronium_mass = state.molal[1] * 19.0 * 1e6;
    if (!std::isfinite(result.water_mass) || result.water_mass < 0 ||
        !std::isfinite(result.organic_water_mass) || result.organic_water_mass < 0 ||
        !std::isfinite(result.hydronium_mass) || result.hydronium_mass < 0) {
        throw std::runtime_error("ISORROPIA-Lite returned invalid aerosol water or hydronium");
    }
    result.solver_diagnostics = state.num_errors;
    return result;
}

} // namespace mkpp::host

#endif
