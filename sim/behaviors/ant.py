import math
from typing import Tuple

from sim.agent import Agent
from sim.config import SimConfig
from sim.pheromone import PheromoneField


def ant_deposit(field: PheromoneField, a: Agent, target_xy, cfg: SimConfig):
    tx, ty = target_xy
    to_tx = tx - a.x
    to_ty = ty - a.y
    to_mag = math.hypot(to_tx, to_ty) + 1e-9
    v_mag = math.hypot(a.vx, a.vy) + 1e-9
    cos = (a.vx * to_tx + a.vy * to_ty) / (v_mag * to_mag)
    good = max(0.0, (cos + 1.0) * 0.5)
    amt = cfg.PHER_DEPOSIT * (0.25 + 1.75 * good)

    # scouts lay stronger trails
    if a.role == "scout":
        amt *= 1.6

    field.deposit(a.x, a.y, amt)
