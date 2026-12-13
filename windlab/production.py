"""Reproducible resource demonstration and wind farm production accounting."""

import math
import numpy as np
import pandas as pd

from .physics import Turbine, air_density_kg_m3, power_mw


def synthetic_wind_series(seed: int = 17, hours: int = 8760) -> pd.DataFrame:
    """Synthetic hourly demonstration data. Never interpret as measured site data."""
    if hours < 1:
        raise ValueError("hours must be at least one.")
    rng = np.random.default_rng(seed)
    time = pd.date_range("2025-01-01", periods=hours, freq="h", tz="UTC")
    day = np.arange(hours) / 24.0
    seasonal = 0.7 * np.cos(2 * np.pi * (day - 20) / 365.25)
    daily = 0.25 * np.sin(2 * np.pi * day)
    speed = np.clip(rng.weibull(2.1, hours) * 7.2 + seasonal + daily, 0, 30)
    direction = (rng.vonmises(np.deg2rad(340), 1.1, hours) * 180 / np.pi) % 360
    return pd.DataFrame({"wind_speed_ms": speed, "direction_deg": direction}, index=time)


def simulate_production(data: pd.DataFrame, turbine: Turbine = Turbine(),
                        turbine_count: int = 100, availability: float = 1.0,
                        electrical_efficiency: float = 0.97,
                        temperature_c: float = 15.0, pressure_pa: float = 101325.0) -> pd.DataFrame:
    """Convert hourly wind inputs into turbine and net farm power/energy."""
    turbine.validate()
    if "wind_speed_ms" not in data:
        raise ValueError("Data must contain a wind_speed_ms column.")
    if isinstance(turbine_count, bool) or not math.isfinite(float(turbine_count)) or int(turbine_count) != turbine_count or turbine_count < 0:
        raise ValueError("turbine_count must be a non-negative integer.")
    if not math.isfinite(availability) or not math.isfinite(electrical_efficiency) or not 0 <= availability <= 1 or not 0 <= electrical_efficiency <= 1:
        raise ValueError("Availability and electrical efficiency must be between 0 and 1.")
    density = air_density_kg_m3(temperature_c, pressure_pa)
    result = data.copy()
    per_turbine = power_mw(result["wind_speed_ms"].to_numpy(), turbine, density)
    result["turbine_power_mw"] = per_turbine
    result["gross_farm_power_mw"] = per_turbine * int(turbine_count)
    result["available_power_mw"] = result["gross_farm_power_mw"] * availability
    result["net_farm_power_mw"] = result["available_power_mw"] * electrical_efficiency
    # Hourly input cadence is the model assumption; energy is therefore MWh.
    result["net_energy_mwh"] = result["net_farm_power_mw"]
    return result


def production_summary(simulated: pd.DataFrame, turbine: Turbine = Turbine(),
                       turbine_count: int = 100) -> dict[str, float]:
    """Summary metrics with installed capacity as capacity-factor denominator."""
    if simulated.empty:
        raise ValueError("Cannot summarize an empty production series.")
    installed = turbine.rated_power_mw * turbine_count
    energy = float(simulated["net_energy_mwh"].sum())
    hours = len(simulated)
    speeds = simulated["wind_speed_ms"]
    return {
        "installed_capacity_mw": installed,
        "annual_energy_gwh": energy / 1000,
        "capacity_factor_pct": energy / (installed * hours) * 100 if installed > 0 else 0.0,
        "average_wind_speed_ms": float(speeds.mean()),
        "hours": float(hours),
    }

