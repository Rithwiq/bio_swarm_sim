import math
from typing import Tuple

from sim.agent import Agent, clamp_mag
from sim.config import SimConfig


def dragonfly_intercept_force(a: Agent, prey_xy, prey_vxy, cfg: SimConfig) -> Tuple[float, float]:
    """
    Dragonfly hunting: Proportional Navigation / Constant Bearing Intercept.
    Predator steers toward predicted future position.
    """

    px, py = prey_xy
    pvx, pvy = prey_vxy

    dx = px - a.x
    dy = py - a.y

    dist = math.hypot(dx, dy) + 1e-6
    closing_speed = math.hypot(a.vx - pvx, a.vy - pvy) + 1e-6

    # Estimate intercept time
    t = dist / closing_speed

    future_x = px + pvx * t
    future_y = py + pvy * t

    steer_x = future_x - a.x
    steer_y = future_y - a.y

    return clamp_mag(steer_x, steer_y, 1.0)
