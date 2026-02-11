import math
from typing import List, Tuple

from sim.agent import Agent, clamp_mag
from sim.config import SimConfig


def boids_force(i: int, agents: List[Agent], cfg: SimConfig) -> Tuple[float, float]:
    a = agents[i]

    sep_x = sep_y = 0.0
    ali_x = ali_y = 0.0
    coh_x = coh_y = 0.0

    count = 0
    sep_count = 0

    for j, b in enumerate(agents):
        if j == i:
            continue
        dx = b.x - a.x
        dy = b.y - a.y
        d2 = dx * dx + dy * dy
        if d2 > cfg.NEIGHBOR_R * cfg.NEIGHBOR_R:
            continue

        d = math.sqrt(d2) + 1e-9
        count += 1

        ali_x += b.vx
        ali_y += b.vy

        coh_x += b.x
        coh_y += b.y

        if d < cfg.SEPARATION_R:
            sep_count += 1
            sep_x += -(dx / d) * (cfg.SEPARATION_R - d)
            sep_y += -(dy / d) * (cfg.SEPARATION_R - d)

    fx = fy = 0.0

    if sep_count > 0:
        sep_x /= sep_count
        sep_y /= sep_count
        sep_x, sep_y = clamp_mag(sep_x, sep_y, 1.0)
        fx += cfg.W_SEP * sep_x
        fy += cfg.W_SEP * sep_y

    if count > 0:
        ali_x /= count
        ali_y /= count
        ali_x, ali_y = clamp_mag(ali_x, ali_y, cfg.MAX_SPEED)
        steer_x = ali_x - a.vx
        steer_y = ali_y - a.vy
        steer_x, steer_y = clamp_mag(steer_x, steer_y, 1.0)
        fx += cfg.W_ALIGN * steer_x
        fy += cfg.W_ALIGN * steer_y

        coh_x /= count
        coh_y /= count
        to_cx = coh_x - a.x
        to_cy = coh_y - a.y
        to_cx, to_cy = clamp_mag(to_cx, to_cy, 1.0)
        fx += cfg.W_COH * to_cx
        fy += cfg.W_COH * to_cy

    return fx, fy
