"""Wind turbine reference physics, kept independent of the Streamlit UI."""

from dataclasses import dataclass
import math

import numpy as np

R_DRY_AIR = 287.05  # J kg-1 K-1
REFERENCE_DENSITY = 1.225  # kg m-3


@dataclass(frozen=True)
class Turbine:
    """Editable reference turbine specification; values are not Tarfaya facts."""

    rated_power_mw: float = 3.0
    cut_in_ms: float = 3.0
    rated_speed_ms: float = 12.0
    cut_out_ms: float = 25.0
    hub_height_m: float = 90.0

    def validate(self) -> None:
        values = (self.rated_power_mw, self.cut_in_ms, self.rated_speed_ms,
                  self.cut_out_ms, self.hub_height_m)
        if not all(math.isfinite(v) for v in values):
            raise ValueError("Turbine parameters must be finite.")
        if self.rated_power_mw <= 0 or self.hub_height_m <= 0:
            raise ValueError("Rated power and hub height must be positive.")
        if not 0 <= self.cut_in_ms < self.rated_speed_ms < self.cut_out_ms:
            raise ValueError("Require 0 <= cut-in < rated speed < cut-out.")


def air_density_kg_m3(temperature_c: float, pressure_pa: float = 101_325.0) -> float:
    """Ideal-gas dry-air density for temperature and absolute pressure."""
    if not math.isfinite(temperature_c) or not math.isfinite(pressure_pa):
        raise ValueError("Temperature and pressure must be finite.")
    temperature_k = temperature_c + 273.15
    if temperature_k <= 0 or pressure_pa <= 0:
        raise ValueError("Temperature must be above absolute zero and pressure positive.")
    return pressure_pa / (R_DRY_AIR * temperature_k)


def power_mw(wind_speed_ms, turbine: Turbine = Turbine(), density_kg_m3: float = REFERENCE_DENSITY):
    """Piecewise reference curve with below-rated air-density correction.

    Cubic ramp from cut-in to rated speed, rated plateau to cut-out, zero outside.
    Scalar inputs return float; array-like inputs return a NumPy array.
    """
    turbine.validate()
    if not math.isfinite(density_kg_m3) or density_kg_m3 <= 0:
        raise ValueError("Air density must be finite and positive.")
    speed = np.asarray(wind_speed_ms, dtype=float)
    if np.any(~np.isfinite(speed)) or np.any(speed < 0):
        raise ValueError("Wind speeds must be finite and non-negative.")
    ramp = np.clip((speed**3 - turbine.cut_in_ms**3) /
                   (turbine.rated_speed_ms**3 - turbine.cut_in_ms**3), 0.0, 1.0)
    output = turbine.rated_power_mw * ramp * (density_kg_m3 / REFERENCE_DENSITY)
    output = np.minimum(output, turbine.rated_power_mw)
    output = np.where((speed < turbine.cut_in_ms) | (speed >= turbine.cut_out_ms), 0.0, output)
    return float(output) if output.ndim == 0 else output

