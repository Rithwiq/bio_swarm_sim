import numpy as np
from sim.config import SimConfig


class PheromoneField:
    def __init__(self, cfg: SimConfig):
        self.cfg = cfg
        self.gw = cfg.W // cfg.CELL
        self.gh = cfg.H // cfg.CELL
        self.grid = np.zeros((self.gh, self.gw), dtype=np.float32)

    def world_to_cell(self, x: float, y: float):
        cx = int(x // self.cfg.CELL)
        cy = int(y // self.cfg.CELL)
        cx = max(0, min(self.gw - 1, cx))
        cy = max(0, min(self.gh - 1, cy))
        return cx, cy

    def deposit(self, x: float, y: float, amount: float):
        cx, cy = self.world_to_cell(x, y)
        self.grid[cy, cx] += amount

    def gradient(self, x: float, y: float):
        cx, cy = self.world_to_cell(x, y)
        x0 = max(0, cx - 1); x1 = min(self.gw - 1, cx + 1)
        y0 = max(0, cy - 1); y1 = min(self.gh - 1, cy + 1)
        gx = float(self.grid[cy, x1] - self.grid[cy, x0])
        gy = float(self.grid[y1, cx] - self.grid[y0, cx])
        return gx, gy

    def diffuse_and_decay(self):
        g = self.grid
        up = np.roll(g, -1, axis=0)
        dn = np.roll(g,  1, axis=0)
        lf = np.roll(g,  1, axis=1)
        rt = np.roll(g, -1, axis=1)
        lap = (up + dn + lf + rt - 4.0 * g)
        g += self.cfg.PHER_DIFFUSE * lap
        g *= self.cfg.PHER_DECAY
        np.maximum(g, 0.0, out=g)

    def clear(self):
        self.grid[:] = 0.0
