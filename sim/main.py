import math
import pygame
import numpy as np
import pygame_gui

from sim.config import SimConfig, SwarmMode
from sim.world import World


# -------------------------------------------------
# RENDER HELPERS
# -------------------------------------------------

def vec_to_angle(vx, vy):
    return math.atan2(vy, vx)


def draw_agent(screen, a):
    ang = vec_to_angle(a.vx, a.vy)
    if math.hypot(a.vx, a.vy) < 5:
        ang = 0.0
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux

    r = 6
    p1 = (a.x + ux * r * 1.6, a.y + uy * r * 1.6)
    p2 = (a.x - ux * r + px * r * 0.9, a.y - uy * r + py * r * 0.9)
    p3 = (a.x - ux * r - px * r * 0.9, a.y - uy * r - py * r * 0.9)
    pygame.draw.polygon(screen, a.color, [p1, p2, p3])


def pheromone_surface(world: World):
    field = world.pher
    cfg = world.cfg
    g = field.grid
    m = float(np.percentile(g, 99.3)) if g.size else 1.0
    if m < 1e-6:
        m = 1.0
    img = np.clip(g / m, 0.0, 1.0)
    arr = (img * 255.0).astype(np.uint8)
    rgb = np.dstack([arr, arr, arr])
    surf = pygame.surfarray.make_surface(np.transpose(rgb, (1, 0, 2)))
    surf = pygame.transform.scale(surf, (field.gw * cfg.CELL, field.gh * cfg.CELL))
    return surf


# -------------------------------------------------
# MAIN
# -------------------------------------------------

def main():
    cfg = SimConfig()
    pygame.init()
    screen = pygame.display.set_mode((cfg.W, cfg.H))
    pygame.display.set_caption("Bio Swarm Hunting Lab")
    clock = pygame.time.Clock()

    world = World(cfg)
    world.set_mode(SwarmMode.ANTS)

    # ---------------- UI ----------------

    manager = pygame_gui.UIManager((cfg.W, cfg.H))

    panel_x = 10
    panel_y = 10

    # Mode dropdown
    mode_dd = pygame_gui.elements.UIDropDownMenu(
        options_list=[m.value for m in SwarmMode],
        starting_option=world.mode.value,
        relative_rect=pygame.Rect(panel_x, panel_y, 200, 30),
        manager=manager,
    )

    # Swarm size
    size_slider = pygame_gui.elements.UIHorizontalSlider(
        relative_rect=pygame.Rect(panel_x, panel_y + 40, 200, 25),
        start_value=len(world.agents),
        value_range=(50, 1000),
        manager=manager,
    )

    apply_btn = pygame_gui.elements.UIButton(
        relative_rect=pygame.Rect(panel_x + 210, panel_y + 40, 80, 25),
        text="Apply",
        manager=manager,
    )

    # Toggle prey/goal
    toggle_btn = pygame_gui.elements.UIButton(
        relative_rect=pygame.Rect(panel_x, panel_y + 75, 200, 30),
        text="Mode: GOAL",
        manager=manager,
    )

    # Pheromone toggle
    pher_btn = pygame_gui.elements.UIButton(
        relative_rect=pygame.Rect(panel_x + 210, panel_y + 75, 120, 30),
        text="Pher: ON",
        manager=manager,
    )

    # Reset capture
    reset_btn = pygame_gui.elements.UIButton(
        relative_rect=pygame.Rect(panel_x, panel_y + 110, 200, 30),
        text="Reset Capture",
        manager=manager,
    )

    # Telemetry labels
    phase_label = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(panel_x, panel_y + 150, 300, 20),
        text="Phase: SEARCH",
        manager=manager,
    )

    contain_label = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(panel_x, panel_y + 170, 300, 20),
        text="Containment: 0.00",
        manager=manager,
    )

    dist_label = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(panel_x, panel_y + 190, 300, 20),
        text="Min Dist: 0",
        manager=manager,
    )

    capture_label = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(panel_x, panel_y + 210, 300, 20),
        text="Captured: False",
        manager=manager,
    )

    legend_label = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(panel_x, panel_y + 240, 350, 120),
        text="Legend:",
        manager=manager,
    )

    # ---------------- Interaction ----------------

    dragging = False
    ui_block = pygame.Rect(0, 0, 380, 380)

    running = True
    while running:
        time_delta = clock.tick(cfg.FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # Mouse interaction 
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if not ui_block.collidepoint(mx, my):
                    if event.button == 1:
                        # drag target or prey
                        tx, ty = (
                            (world.prey.x, world.prey.y)
                            if world.prey_mode
                            else (world.target[0], world.target[1])
                        )
                        if (mx - tx) ** 2 + (my - ty) ** 2 < 20 ** 2:
                            dragging = True
                        else:
                            world.add_obstacle(mx, my)
                    elif event.button == 3:
                        world.remove_nearest_obstacle(mx, my)

            if event.type == pygame.MOUSEBUTTONUP:
                dragging = False

            if event.type == pygame.MOUSEMOTION and dragging:
                mx, my = pygame.mouse.get_pos()
                if world.prey_mode:
                    world.prey.x, world.prey.y = mx, my
                    world.prey.vx = 0
                    world.prey.vy = 0
                else:
                    world.target[0], world.target[1] = mx, my

            manager.process_events(event)

            # Dropdown change
            if event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
                world.set_mode(SwarmMode(event.text))

            # Button presses
            if event.type == pygame_gui.UI_BUTTON_PRESSED:

                if event.ui_element == apply_btn:
                    world.set_agent_count(int(size_slider.get_current_value()))

                if event.ui_element == toggle_btn:
                    world.prey_mode = not world.prey_mode
                    toggle_btn.set_text(
                        "Mode: PREY" if world.prey_mode else "Mode: GOAL"
                    )

                if event.ui_element == pher_btn:
                    world.show_pher = not world.show_pher
                    pher_btn.set_text(
                        "Pher: ON" if world.show_pher else "Pher: OFF"
                    )

                if event.ui_element == reset_btn:
                    world.captured = False
                    world.capture_timer = 0.0
                    world.pack_phase = "SEARCH"

        manager.update(time_delta)

        # --- Simulation Step ---
        world.step()

        # --- Render ---
        screen.fill((18, 18, 22))

        if world.show_pher and world.mode == SwarmMode.ANTS:
            ps = pheromone_surface(world)
            ps.set_alpha(120)
            screen.blit(ps, (0, 0))

        # Obstacles
        for ox, oy in world.obstacles:
            pygame.draw.circle(screen, (70, 70, 80), (int(ox), int(oy)), cfg.OBSTACLE_R)
            pygame.draw.circle(screen, (150, 150, 160), (int(ox), int(oy)), cfg.OBSTACLE_R, 2)

        # Target / Prey
        if world.prey_mode:
            pygame.draw.circle(screen, (255, 100, 100), (int(world.prey.x), int(world.prey.y)), 10)
        else:
            pygame.draw.circle(screen, (255, 210, 90), (int(world.target[0]), int(world.target[1])), 10)

        # Agents
        for a in world.agents:
            draw_agent(screen, a)

        # --- Update Telemetry ---
        phase_label.set_text(f"Phase: {world.pack_phase}")
        contain_label.set_text(f"Containment: {world.containment_score:.2f}")
        dist_label.set_text(f"Min Dist: {world.min_distance:.1f}")
        capture_label.set_text(f"Captured: {world.captured}")

        # Legend auto-update
        legend_text = "Legend:\n"
        role_colors = {}
        for a in world.agents:
            role_colors[a.role] = a.color

        for role, col in role_colors.items():
            legend_text += f"{role}\n"

        legend_label.set_text(legend_text)

        manager.draw_ui(screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
