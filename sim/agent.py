import math
from dataclasses import dataclass
from typing import Tuple

from sim.config import SimConfig


def clamp_mag(vx: float, vy: float, max_mag: float) -> Tuple[float, float]:
    mag = math.hypot(vx, vy)
    if mag <= 1e-9:
        return 0.0, 0.0
    if mag > max_mag:
        s = max_mag / mag
        return vx * s, vy * s
    return vx, vy


@dataclass
class Agent:
    x: float
    y: float
    vx: float
    vy: float
    role: str = "worker"
    color: Tuple[int, int, int] = (235, 235, 235)

    def step(self, ax: float, ay: float, cfg: SimConfig) -> None:
        self.vx += ax * cfg.DT
        self.vy += ay * cfg.DT
        self.vx, self.vy = clamp_mag(self.vx, self.vy, cfg.MAX_SPEED)

        self.x += self.vx * cfg.DT
        self.y += self.vy * cfg.DT

        # wall constraints (bounce)
        if self.x < cfg.WALL_MARGIN:
            self.x = cfg.WALL_MARGIN
            self.vx = abs(self.vx)
        elif self.x > cfg.W - cfg.WALL_MARGIN:
            self.x = cfg.W - cfg.WALL_MARGIN
            self.vx = -abs(self.vx)

        if self.y < cfg.WALL_MARGIN:
            self.y = cfg.WALL_MARGIN
            self.vy = abs(self.vy)
        elif self.y > cfg.H - cfg.WALL_MARGIN:
            self.y = cfg.H - cfg.WALL_MARGIN
            self.vy = -abs(self.vy)
