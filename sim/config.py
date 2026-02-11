from dataclasses import dataclass
from enum import Enum


class SwarmMode(str, Enum):
    ANTS = "Ant"
    WOLVES = "Wolf"
    ORCAS = "Orca"
    BOIDS = "Boids"
    DRAGONFLY = "Dragonfly"


@dataclass
class SimConfig:
    # Window
    W: int = 1100
    H: int = 700
    FPS: int = 60
    DT: float = 1.0 / 60.0

    # Agents
    N_START: int = 200
    MAX_SPEED: float = 180.0
    MAX_FORCE: float = 380.0

    NEIGHBOR_R: float = 55.0
    SEPARATION_R: float = 22.0

    # Weights (baseline boids)
    W_SEP: float = 1.25
    W_ALIGN: float = 0.75
    W_COH: float = 0.65

    # Target / prey steering
    W_TARGET: float = 0.35

    # Obstacles
    OBSTACLE_R: int = 24
    OBSTACLE_AVOID_R: float = 60.0
    WALL_MARGIN: float = 12.0
    W_OBS: float = 2.20

    # Pheromone (Ant mode)
    CELL: int = 6
    PHER_DECAY: float = 0.985
    PHER_DIFFUSE: float = 0.18
    PHER_DEPOSIT: float = 0.9
    W_PHER: float = 1.10

    # Prey dynamics
    PREY_MAX_SPEED: float = 220.0
    PREY_WANDER: float = 0.55      # random jitter
    PREY_EVADE: float = 1.20       # away from swarm pressure

     # Hunting metrics
    LOCK_RADIUS: float = 160.0
    ATTACK_DISTANCE: float = 35.0
    CAPTURE_TIME_REQUIRED: float = 0.6  # seconds sustained contact

