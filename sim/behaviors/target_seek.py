from sim.agent import Agent, clamp_mag


def target_force(a: Agent, target_xy):
    tx, ty = target_xy
    dx = tx - a.x
    dy = ty - a.y
    return clamp_mag(dx, dy, 1.0)
