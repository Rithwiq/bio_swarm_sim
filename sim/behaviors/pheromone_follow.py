from sim.agent import Agent, clamp_mag
from sim.pheromone import PheromoneField


def pheromone_follow_force(field: PheromoneField, a: Agent):
    gx, gy = field.gradient(a.x, a.y)
    return clamp_mag(gx, gy, 1.0)
