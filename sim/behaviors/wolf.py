import math
from typing import Tuple

from sim.agent import Agent, clamp_mag
from sim.config import SimConfig


def wolf_role_force(a: Agent, prey_xy, prey_vxy, cfg: SimConfig) -> Tuple[float, float]:
    """
    Wolves: vision-like steering with role specialization:
    - driver: push from behind prey
    - flanker: aim for ±90° offset relative to prey velocity
    - blocker: aim ahead of prey (cut-off)
    """
    px, py = prey_xy
    pvx, pvy = prey_vxy
    speed = math.hypot(pvx, pvy)

    # Prey direction. If prey is stationary, use agent->prey direction.
    if speed < 1e-6:
        dirx, diry = clamp_mag(px - a.x, py - a.y, 1.0)
    else:
        dirx, diry = clamp_mag(pvx, pvy, 1.0)

    # perpendiculars
    leftx, lefty = -diry, dirx
    rightx, righty = diry, -dirx

    ahead = (px + dirx * 80.0, py + diry * 80.0)
    behind = (px - dirx * 70.0, py - diry * 70.0)

    if a.role == "driver":
        return clamp_mag(behind[0] - a.x, behind[1] - a.y, 1.0)

    if a.role == "flanker":
        # Choose side based on which perpendicular half-plane agent is on
        dot_l = (a.x - px) * leftx + (a.y - py) * lefty
        if dot_l > 0:
            sx, sy = leftx, lefty
        else:
            sx, sy = rightx, righty

        flank = (px + sx * 90.0, py + sy * 90.0)
        return clamp_mag(flank[0] - a.x, flank[1] - a.y, 1.0)

    # blocker
    return clamp_mag(ahead[0] - a.x, ahead[1] - a.y, 1.0)
