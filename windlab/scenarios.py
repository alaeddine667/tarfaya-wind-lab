"""Counterfactual scenario comparisons, separate from observed resource data."""

import pandas as pd

from .physics import Turbine
from .production import production_summary, simulate_production


def compare_scenarios(data: pd.DataFrame, turbine: Turbine, turbine_count: int,
                      baseline_availability: float, scenario_availability: float,
                      temperature_c: float, wind_adjustment_ms: float = 0.0,
                      operating_turbines: int | None = None,
                      electrical_efficiency: float = 0.97,
                      pressure_pa: float = 101325.0) -> tuple[pd.DataFrame, dict[str, float]]:
    """Apply explicit hypothetical changes to the provided baseline series."""
    changed = data.copy()
    changed["wind_speed_ms"] = (changed["wind_speed_ms"] + wind_adjustment_ms).clip(lower=0)
    count = turbine_count if operating_turbines is None else operating_turbines
    base = simulate_production(data, turbine, turbine_count, baseline_availability,
                               electrical_efficiency, temperature_c, pressure_pa)
    scenario = simulate_production(changed, turbine, count, scenario_availability,
                                   electrical_efficiency, temperature_c, pressure_pa)
    metrics_base = production_summary(base, turbine, turbine_count)
    metrics_scenario = production_summary(scenario, turbine, count)
    delta = metrics_scenario["annual_energy_gwh"] - metrics_base["annual_energy_gwh"]
    pct = delta / metrics_base["annual_energy_gwh"] * 100 if metrics_base["annual_energy_gwh"] else 0.0
    combined = pd.DataFrame({"Baseline (synthetic demonstration)": base["net_farm_power_mw"],
                             "Hypothetical scenario": scenario["net_farm_power_mw"]})
    return combined, {"baseline_energy_gwh": metrics_base["annual_energy_gwh"],
                      "scenario_energy_gwh": metrics_scenario["annual_energy_gwh"],
                      "delta_energy_mwh": delta * 1000, "delta_pct": pct}
