import math
import random
from dataclasses import dataclass
from typing import List, Tuple

from sim.agent import Agent, clamp_mag
from sim.config import SimConfig, SwarmMode
from sim.pheromone import PheromoneField
from sim.behaviors.boids import boids_force
from sim.behaviors.obstacle_avoid import obstacle_avoid_force
from sim.behaviors.target_seek import target_force
from sim.behaviors.pheromone_follow import pheromone_follow_force
from sim.behaviors.ant import ant_deposit
from sim.behaviors.wolf import wolf_role_force
from sim.behaviors.orca import orca_role_force
from sim.behaviors.dragonfly import dragonfly_intercept_force


@dataclass
class Prey:
    x: float
    y: float
    vx: float = 0.0
    vy: float = 0.0


class World:
    def __init__(self, cfg: SimConfig):
        self.cfg = cfg
        self.mode: SwarmMode = SwarmMode.ANTS
        self.prey_mode: bool = False

        self.agents: List[Agent] = []
        self.obstacles: List[Tuple[float, float]] = []

        self.target = [cfg.W * 0.78, cfg.H * 0.5]
        self.prey = Prey(cfg.W * 0.78, cfg.H * 0.5)

        self.pher = PheromoneField(cfg)

        # --- Pack metrics ---
        self.pack_phase = "SEARCH"
        self.containment_score = 0.0
        self.min_distance = 9999.0
        self.capture_timer = 0.0
        self.captured = False

        self.show_pher = True

        self.set_agent_count(cfg.N_START)

    # ---------------------------------------------------
    # MODE + ROLE MANAGEMENT
    # ---------------------------------------------------

    def set_mode(self, mode: SwarmMode):
        self.mode = mode
        self.show_pher = (mode == SwarmMode.ANTS)
        self._assign_roles()

        if mode != SwarmMode.ANTS:
            self.pher.clear()

    def set_agent_count(self, n: int):
        n = max(1, int(n))
        cur = len(self.agents)

        if n > cur:
            for _ in range(n - cur):
                self.agents.append(self._spawn_agent())
        elif n < cur:
            self.agents = self.agents[:n]

        self._assign_roles()

    def _spawn_agent(self) -> Agent:
        x = random.uniform(80, self.cfg.W - 80)
        y = random.uniform(80, self.cfg.H - 80)
        ang = random.uniform(-math.pi, math.pi)
        vx = math.cos(ang) * random.uniform(40, 120)
        vy = math.sin(ang) * random.uniform(40, 120)
        return Agent(x=x, y=y, vx=vx, vy=vy)

    def _assign_roles(self):
        n = len(self.agents)
        if n == 0:
            return

        if self.mode == SwarmMode.ANTS:
            k = max(1, int(0.15 * n))
            for i, a in enumerate(self.agents):
                if i < k:
                    a.role = "scout"
                    a.color = (120, 200, 255)
                else:
                    a.role = "worker"
                    a.color = (235, 235, 235)

        elif self.mode == SwarmMode.WOLVES:
            flank = int(0.20 * n)
            block = int(0.15 * n)
            for i, a in enumerate(self.agents):
                if i < flank:
                    a.role = "flanker"
                    a.color = (90, 160, 255)
                elif i < flank + block:
                    a.role = "blocker"
                    a.color = (200, 120, 255)
                else:
                    a.role = "driver"
                    a.color = (255, 170, 90)

        elif self.mode == SwarmMode.ORCAS:
            ring = int(0.50 * n)
            chase = int(0.25 * n)
            for i, a in enumerate(self.agents):
                if i < ring:
                    a.role = "ring"
                    a.color = (120, 255, 240)
                elif i < ring + chase:
                    a.role = "chaser"
                    a.color = (235, 235, 235)
                else:
                    a.role = "blocker"
                    a.color = (255, 120, 200)

        elif self.mode == SwarmMode.DRAGONFLY:
            for a in self.agents:
                a.role = "interceptor"
                a.color = (255, 80, 80)

        else:
            for a in self.agents:
                a.role = "boid"
                a.color = (235, 235, 235)

    # ---------------------------------------------------
    # CONTAINMENT METRIC
    # ---------------------------------------------------

    def _compute_containment(self):
        if not self.prey_mode:
            return 0.0

        px, py = self.prey.x, self.prey.y
        angles = []

        for a in self.agents:
            dx = a.x - px
            dy = a.y - py
            dist = math.hypot(dx, dy)
            if dist < self.cfg.LOCK_RADIUS:
                angles.append(math.atan2(dy, dx))

        if len(angles) < 3:
            return 0.0

        angles.sort()
        gaps = []

        for i in range(len(angles)):
            j = (i + 1) % len(angles)
            gap = angles[j] - angles[i]
            if gap < 0:
                gap += 2 * math.pi
            gaps.append(gap)

        max_gap = max(gaps)
        containment = 1.0 - (max_gap / (2 * math.pi))
        return max(0.0, min(1.0, containment))

    # ---------------------------------------------------
    # OBSTACLES
    # ---------------------------------------------------

    def clear_obstacles_and_pher(self):
        self.obstacles.clear()
        self.pher.clear()

    def add_obstacle(self, x: float, y: float):
        self.obstacles.append((x, y))

    def remove_nearest_obstacle(self, x: float, y: float):
        if not self.obstacles:
            return
        best_k = None
        best_d2 = 1e18
        for k, (ox, oy) in enumerate(self.obstacles):
            d2 = (x - ox) ** 2 + (y - oy) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_k = k
        if best_k is not None and best_d2 < (self.cfg.OBSTACLE_R * 2.2) ** 2:
            self.obstacles.pop(best_k)

    # ---------------------------------------------------
    # PREY DYNAMICS
    # ---------------------------------------------------

    def _pressure_center(self):
        if not self.agents:
            return (self.prey.x, self.prey.y)
        cx = sum(a.x for a in self.agents) / len(self.agents)
        cy = sum(a.y for a in self.agents) / len(self.agents)
        return cx, cy

    def _step_prey(self):
        cfg = self.cfg

        cx, cy = self._pressure_center()
        away_x = self.prey.x - cx
        away_y = self.prey.y - cy
        away_x, away_y = clamp_mag(away_x, away_y, 1.0)

        jitter_x = random.uniform(-1, 1)
        jitter_y = random.uniform(-1, 1)
        jitter_x, jitter_y = clamp_mag(jitter_x, jitter_y, 1.0)

        steer_x = cfg.PREY_EVADE * away_x + cfg.PREY_WANDER * jitter_x
        steer_y = cfg.PREY_EVADE * away_y + cfg.PREY_WANDER * jitter_y
        steer_x, steer_y = clamp_mag(steer_x, steer_y, 1.0)

        self.prey.vx += steer_x * cfg.MAX_FORCE * cfg.DT
        self.prey.vy += steer_y * cfg.MAX_FORCE * cfg.DT
        self.prey.vx, self.prey.vy = clamp_mag(self.prey.vx, self.prey.vy, cfg.PREY_MAX_SPEED)

        self.prey.x += self.prey.vx * cfg.DT
        self.prey.y += self.prey.vy * cfg.DT

        # keep prey in bounds
        if self.prey.x < cfg.WALL_MARGIN:
            self.prey.x = cfg.WALL_MARGIN
            self.prey.vx = abs(self.prey.vx)
        elif self.prey.x > cfg.W - cfg.WALL_MARGIN:
            self.prey.x = cfg.W - cfg.WALL_MARGIN
            self.prey.vx = -abs(self.prey.vx)

        if self.prey.y < cfg.WALL_MARGIN:
            self.prey.y = cfg.WALL_MARGIN
            self.prey.vy = abs(self.prey.vy)
        elif self.prey.y > cfg.H - cfg.WALL_MARGIN:
            self.prey.y = cfg.H - cfg.WALL_MARGIN
            self.prey.vy = -abs(self.prey.vy)

    # ---------------------------------------------------
    # MAIN STEP
    # ---------------------------------------------------

    def step(self):
        cfg = self.cfg

        if self.prey_mode and not self.captured:
            self._step_prey()

        self.pher.diffuse_and_decay()

        tgt = (self.prey.x, self.prey.y) if self.prey_mode else (self.target[0], self.target[1])

        # --- Compute metrics ---
        if self.prey_mode:
            self.containment_score = self._compute_containment()

            px, py = self.prey.x, self.prey.y
            self.min_distance = min(
                math.hypot(a.x - px, a.y - py) for a in self.agents
            )

            # --- Pack FSM ---
            if self.pack_phase == "SEARCH" and self.min_distance < 220:
                self.pack_phase = "PURSUIT"

            elif self.pack_phase == "PURSUIT" and self.containment_score > 0.55:
                self.pack_phase = "ENCIRCLE"

            elif self.pack_phase == "ENCIRCLE" and self.containment_score > 0.75:
                self.pack_phase = "CONTAIN"

            elif self.pack_phase == "CONTAIN" and self.min_distance < cfg.ATTACK_DISTANCE:
                self.pack_phase = "ATTACK"

            # --- Capture logic ---
            if self.min_distance < cfg.ATTACK_DISTANCE:
                self.capture_timer += cfg.DT
                if self.capture_timer > cfg.CAPTURE_TIME_REQUIRED:
                    self.captured = True
            else:
                self.capture_timer = 0.0

        # --- Agent updates ---
        for i, a in enumerate(self.agents):
            ax, ay = self._agent_accel(i, tgt)
            a.step(ax, ay, cfg)

            if self.mode == SwarmMode.ANTS:
                ant_deposit(self.pher, a, tgt, cfg)

    # ---------------------------------------------------
    # AGENT ACCELERATION
    # ---------------------------------------------------

    def _agent_accel(self, i: int, tgt):
        cfg = self.cfg
        a = self.agents[i]

        bx, by = boids_force(i, self.agents, cfg)
        ox, oy = obstacle_avoid_force(a, self.obstacles, cfg)

        fx = bx + cfg.W_OBS * ox
        fy = by + cfg.W_OBS * oy

        if self.mode == SwarmMode.ANTS:
            px, py = pheromone_follow_force(self.pher, a)
            tx, ty = target_force(a, tgt)
            fx += cfg.W_PHER * px + cfg.W_TARGET * tx
            fy += cfg.W_PHER * py + cfg.W_TARGET * ty

        elif self.mode == SwarmMode.WOLVES:
            prey_vxy = (self.prey.vx, self.prey.vy) if self.prey_mode else (0.0, 0.0)
            wx, wy = wolf_role_force(a, tgt, prey_vxy, cfg)
            fx += 1.25 * wx
            fy += 1.25 * wy

        elif self.mode == SwarmMode.ORCAS:
            prey_vxy = (self.prey.vx, self.prey.vy) if self.prey_mode else (0.0, 0.0)
            ring_r = 170.0 if self.prey_mode else 140.0
            ox2, oy2 = orca_role_force(a, tgt, prey_vxy, ring_r, cfg)
            fx += 1.10 * ox2
            fy += 1.10 * oy2

        elif self.mode == SwarmMode.DRAGONFLY:
            prey_vxy = (self.prey.vx, self.prey.vy) if self.prey_mode else (0.0, 0.0)
            dx, dy = dragonfly_intercept_force(a, tgt, prey_vxy, cfg)
            fx += 1.6 * dx
            fy += 1.6 * dy

        else:
            tx, ty = target_force(a, tgt)
            fx += cfg.W_TARGET * tx
            fy += cfg.W_TARGET * ty

        fx, fy = clamp_mag(fx, fy, 1.0)
        return fx * cfg.MAX_FORCE, fy * cfg.MAX_FORCE
