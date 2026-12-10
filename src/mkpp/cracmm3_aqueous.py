"""Host-side five-pathway cloud sulfate chemistry from CMAQ AQCHEM."""

import math
from collections.abc import Mapping

_PATHWAYS = ("H2O2", "O3", "TMI", "OP1", "PAA")
_NUMBER_PER_CM3_PER_MOL_PER_M3 = 6.02214076e17


def cloud_sulfate_tendency(
    temperature: float,
    cloud_water_volume: float,
    step_seconds: float,
    dissolved: Mapping[str, float],
    available: Mapping[str, float],
) -> dict[str, float]:
    """Return sulfate production by pathway in molecules/cm³/s.

    Supply temperature in K and cloud liquid volume in L/m³ of air.
    Dissolved concentrations are in mol/L of cloudwater. Available
    S(IV) and oxidants include the gas and liquid reservoirs, expressed
    as mol/L of cloudwater. The host provides the dissolved speciation
    and applies matching sulfur and oxidant losses.
    """
    if not math.isfinite(temperature) or temperature <= 0 or not math.isfinite(step_seconds) or step_seconds <= 0:
        raise ValueError("cloud temperature and step duration must be finite and positive")
    if not math.isfinite(cloud_water_volume) or cloud_water_volume < 0:
        raise ValueError("cloud water volume must be finite and nonnegative")
    if cloud_water_volume == 0:
        return dict.fromkeys(_PATHWAYS, 0.0)

    def concentration(state: Mapping[str, float], name: str, label: str) -> float:
        if name not in state:
            raise ValueError(f"missing {label} concentration {name}")
        value = state[name]
        if not math.isfinite(value) or value < 0:
            raise ValueError(f"{label} concentration {name} must be finite and nonnegative")
        return value

    proton, aqueous_so2, bisulfite, sulfite, peroxide, ozone, op1, paa, iron, manganese, sulfate = (
        concentration(dissolved, name, "dissolved")
        for name in ("H+", "SO2", "HSO3", "SO3", "H2O2", "O3", "OP1", "PAA", "FE3+", "MN2+", "SO4")
    )
    sulfur = concentration(available, "SIV", "available")
    delta = 298.0 / temperature - 1.0
    rates = {
        "H2O2": 7.45e7 * math.exp(-15.96 * delta) * peroxide * bisulfite * proton / (1.0 + 13.0 * proton),
        "O3": ozone
        * (2.4e4 * aqueous_so2 + 3.7e5 * math.exp(-18.56 * delta) * bisulfite + 1.5e9 * math.exp(-17.72 * delta) * sulfite),
        "TMI": (750.0 * manganese + 2600.0 * iron + 1e10 * manganese * iron)
        * (aqueous_so2 + bisulfite + sulfite)
        / (1.0 + 75.0 * sulfate**0.67),
        "OP1": 1.90e7 * math.exp(-12.75 * delta) * proton * op1 * bisulfite,
        "PAA": (3.60e7 * math.exp(-13.42 * delta) * proton + 700.0) * bisulfite * paa,
    }
    for name, rate in rates.items():
        limit = sulfur if name == "TMI" else min(sulfur, concentration(available, name, "available"))
        rates[name] = min(rate, limit / step_seconds)
    total_rate = math.fsum(rates.values())
    scale = min(1.0, sulfur / step_seconds / total_rate) if total_rate else 1.0
    conversion = scale * cloud_water_volume * _NUMBER_PER_CM3_PER_MOL_PER_M3
    return {name: rate * conversion for name, rate in rates.items()}
