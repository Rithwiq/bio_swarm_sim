import math
from typing import List, Tuple

from sim.agent import Agent, clamp_mag
from sim.config import SimConfig


def obstacle_avoid_force(a: Agent, obstacles: List[Tuple[float, float]], cfg: SimConfig):
    fx = fy = 0.0
    for ox, oy in obstacles:
        dx = a.x - ox
        dy = a.y - oy
        d2 = dx * dx + dy * dy
        if d2 > cfg.OBSTACLE_AVOID_R * cfg.OBSTACLE_AVOID_R:
            continue
        d = math.sqrt(d2) + 1e-9
        strength = (cfg.OBSTACLE_AVOID_R - d) / cfg.OBSTACLE_AVOID_R
        fx += (dx / d) * strength
        fy += (dy / d) * strength
    fx, fy = clamp_mag(fx, fy, 1.0)
    return fx, fy
