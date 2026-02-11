import math
from typing import Tuple

from sim.agent import Agent, clamp_mag
from sim.config import SimConfig


def orca_role_force(a: Agent, prey_xy, prey_vxy, ring_radius: float, cfg: SimConfig) -> Tuple[float, float]:
    """
    Orcas: encirclement + pressure roles.
    - ring: maintain a moving ring position (angle based on agent index/position)
    - chaser: direct pressure to prey
    - blocker: hold in front/escape direction
    """
    px, py = prey_xy
    pvx, pvy = prey_vxy
    speed = math.hypot(pvx, pvy)

    if speed < 1e-6:
        dirx, diry = 1.0, 0.0
    else:
        dirx, diry = clamp_mag(pvx, pvy, 1.0)

    # escape direction = prey velocity direction; blockers go ahead
    ahead = (px + dirx * 110.0, py + diry * 110.0)

    if a.role == "chaser":
        return clamp_mag(px - a.x, py - a.y, 1.0)

    if a.role == "blocker":
        return clamp_mag(ahead[0] - a.x, ahead[1] - a.y, 1.0)

    # ring role: occupy ring around prey; angle based on agent's bearing
    ang = math.atan2(a.y - py, a.x - px)
    rx = px + math.cos(ang) * ring_radius
    ry = py + math.sin(ang) * ring_radius
    return clamp_mag(rx - a.x, ry - a.y, 1.0)
