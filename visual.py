import pygame, sys
from config import CELL_SIZE, FPS, WINDOW_TITLE, COLORS, TERRAIN

EDITOR_TOOLS = [
    (".", "Road",     COLORS["road"]),
    ("~", "Grass",    COLORS["grass"]),
    ("^", "Mud",      COLORS["mud"]),
    ("#", "Obstacle", COLORS["obstacle"]),
    ("S", "Start",    COLORS["start"]),
    ("C", "Charger",  COLORS["charger"]),
    ("D", "Delivery", COLORS["destination"]),
]


def _cell_color(symbol):
    info = TERRAIN.get(symbol)
    if info is None:
        return COLORS["destination"] if symbol.startswith("D") else COLORS["road"]
    return COLORS[info["color"]]


# ═══════════════════════════════════════════════════
#  MENU
# ═══════════════════════════════════════════════════

def show_menu():
    pygame.init()
    width, height = 500, 400
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Autonomous Delivery Robot Simulator")
    clock = pygame.time.Clock()

    font_title = pygame.font.SysFont("Consolas", 30, bold=True)
    font_btn = pygame.font.SysFont("Consolas", 18, bold=True)
    font_hint = pygame.font.SysFont("Consolas", 13)

    btn_default = pygame.Rect(width // 2 - 180, 180, 360, 55)
    btn_editor = pygame.Rect(width // 2 - 180, 260, 360, 55)
    hover = [None]

    while True:
        clock.tick(30)
        mx, my = pygame.mouse.get_pos()
        if btn_default.collidepoint(mx, my):
            hover[0] = "default"
        elif btn_editor.collidepoint(mx, my):
            hover[0] = "editor"
        else:
            hover[0] = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                pygame.quit()
                return None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if btn_default.collidepoint(event.pos):
                    pygame.quit()
                    return "default"
                elif btn_editor.collidepoint(event.pos):
                    pygame.quit()
                    return "editor"

        screen.fill((20, 20, 30))
        title = font_title.render(" Delivery Robot Simulator", True, COLORS["hud_accent"])
        screen.blit(title, (width // 2 - title.get_width() // 2, 60))
        subtitle = font_hint.render("Choose how to start your simulation", True, COLORS["gray"])
        screen.blit(subtitle, (width // 2 - subtitle.get_width() // 2, 110))

        c1 = (60, 180, 75) if hover[0] == "default" else (46, 140, 60)
        pygame.draw.rect(screen, c1, btn_default, border_radius=10)
        pygame.draw.rect(screen, COLORS["battery_high"], btn_default, 2, border_radius=10)
        t1 = font_btn.render(" Use Default Grid", True, COLORS["white"])
        screen.blit(t1, (btn_default.centerx - t1.get_width() // 2, btn_default.centery - t1.get_height() // 2))

        c2 = (50, 100, 180) if hover[0] == "editor" else (35, 75, 140)
        pygame.draw.rect(screen, c2, btn_editor, border_radius=10)
        pygame.draw.rect(screen, COLORS["hud_accent"], btn_editor, 2, border_radius=10)
        t2 = font_btn.render(" Create Your Own Grid", True, COLORS["white"])
        screen.blit(t2, (btn_editor.centerx - t2.get_width() // 2, btn_editor.centery - t2.get_height() // 2))

        foot = font_hint.render("Press ESC to quit", True, COLORS["dark_gray"])
        screen.blit(foot, (width // 2 - foot.get_width() // 2, height - 40))
        pygame.display.flip()


# ═══════════════════════════════════════════════════
#  GRID EDITOR
# ═══════════════════════════════════════════════════

def run_editor(rows=8, cols=8):
    pygame.init()
    grid = [["." for _ in range(cols)] for _ in range(rows)]
    toolbar_h = 100
    grid_w = cols * CELL_SIZE
    grid_h = rows * CELL_SIZE
    width = max(grid_w, 600)
    height = grid_h + toolbar_h

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Grid Editor — Build Your Map")
    clock = pygame.time.Clock()
    font_sm = pygame.font.SysFont("Consolas", 14)
    font_md = pygame.font.SysFont("Consolas", 16, bold=True)

    selected = [3]
    msg = ["Click toolbar buttons OR press 1-7 to pick a tool, then click grid"]
    mouse_held = [False]
    toolbar_rects = []

    def renumber_deliveries():
        positions = []
        for r in range(rows):
            for c in range(cols):
                if grid[r][c].startswith("D"):
                    positions.append((r, c))
                    grid[r][c] = "."
        for i, (r, c) in enumerate(positions):
            grid[r][c] = f"D{i+1}" if len(positions) > 1 else "D"

    def count_deliveries():
        return sum(1 for r in range(rows) for c in range(cols) if grid[r][c].startswith("D"))

    def has_start():
        return any(grid[r][c] == "S" for r in range(rows) for c in range(cols))

    def place(r, c):
        sym = EDITOR_TOOLS[selected[0]][0]
        if sym == "S":
            for rr in range(rows):
                for cc in range(cols):
                    if grid[rr][cc] == "S":
                        grid[rr][cc] = "."
            grid[r][c] = "S"
        elif sym == "D":
            if grid[r][c].startswith("D"):
                grid[r][c] = "."
                renumber_deliveries()
            else:
                grid[r][c] = "D"
                renumber_deliveries()
        else:
            grid[r][c] = sym
        nd = count_deliveries()
        hs = has_start()
        msg[0] = f"Placed {EDITOR_TOOLS[selected[0]][1]}  |  Start: {'✅' if hs else '❌'}  Deliveries: {nd}"

    def select_tool(index):
        selected[0] = index
        msg[0] = f"Selected: {EDITOR_TOOLS[index][1]} ({EDITOR_TOOLS[index][0]})"

    def draw_editor_grid():
        for r in range(rows):
            for c in range(cols):
                x, y = c * CELL_SIZE, r * CELL_SIZE
                rect = pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)
                sym = grid[r][c]
                pygame.draw.rect(screen, _cell_color(sym), rect)
                pygame.draw.rect(screen, COLORS["dark_gray"], rect, 1)
                if sym not in (".", "~", "^", "#"):
                    cx, cy = x + CELL_SIZE // 2, y + CELL_SIZE // 2
                    pygame.draw.circle(screen, COLORS["dark_gray"], (cx, cy), CELL_SIZE // 3 + 2)
                    pygame.draw.circle(screen, _cell_color(sym), (cx, cy), CELL_SIZE // 3)
                    txt = font_md.render(sym, True, COLORS["white"])
                    screen.blit(txt, (cx - txt.get_width() // 2, cy - txt.get_height() // 2))

    def draw_toolbar():
        ty = grid_h
        pygame.draw.rect(screen, (30, 30, 40), pygame.Rect(0, ty, width, toolbar_h))
        pygame.draw.line(screen, COLORS["hud_accent"], (0, ty), (width, ty), 2)
        toolbar_rects.clear()
        bx, by = 12, ty + 10
        for i, (sym, name, color) in enumerate(EDITOR_TOOLS):
            box = pygame.Rect(bx, by, 60, 36)
            toolbar_rects.append(box)
            if i == selected[0]:
                pygame.draw.rect(screen, COLORS["white"], box.inflate(6, 6), border_radius=6)
            pygame.draw.rect(screen, color, box, border_radius=4)
            pygame.draw.rect(screen, COLORS["dark_gray"], box, 1, border_radius=4)
            lbl = font_sm.render(f"{i+1}:{sym}", True, COLORS["white"] if sym != "." else COLORS["black"])
            screen.blit(lbl, (bx + 30 - lbl.get_width() // 2, by + 18 - lbl.get_height() // 2))
            bx += 70
        screen.blit(font_sm.render(msg[0], True, COLORS["hud_text"]), (12, ty + 58))
        screen.blit(font_md.render("[ENTER] Run  [C] Clear  [ESC] Quit", True, COLORS["hud_accent"]), (12, ty + 76))

    while True:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return None
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    return None
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if not has_start():
                        msg[0] = "⚠ Place a Start (S) first!"
                    elif count_deliveries() == 0:
                        msg[0] = "⚠ Place at least one Delivery (D)!"
                    else:
                        pygame.quit()
                        return grid
                elif event.key == pygame.K_c:
                    for r in range(rows):
                        for c in range(cols):
                            grid[r][c] = "."
                    msg[0] = "Grid cleared."
                elif pygame.K_1 <= event.key <= pygame.K_7:
                    select_tool(event.key - pygame.K_1)
                elif pygame.K_KP1 <= event.key <= pygame.K_KP7:
                    select_tool(event.key - pygame.K_KP1)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_held[0] = True
                mx, my = event.pos
                if my < grid_h:
                    r, c = my // CELL_SIZE, mx // CELL_SIZE
                    if 0 <= r < rows and 0 <= c < cols:
                        place(r, c)
                else:
                    for i, box in enumerate(toolbar_rects):
                        if box.collidepoint(mx, my):
                            select_tool(i)
                            break
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                mouse_held[0] = False

        if mouse_held[0] and EDITOR_TOOLS[selected[0]][0] in (".", "~", "^", "#"):
            mx, my = pygame.mouse.get_pos()
            if my < grid_h:
                r, c = my // CELL_SIZE, mx // CELL_SIZE
                if 0 <= r < rows and 0 <= c < cols and grid[r][c] != EDITOR_TOOLS[selected[0]][0]:
                    place(r, c)

        screen.fill(COLORS["black"])
        draw_editor_grid()
        draw_toolbar()
        mx, my = pygame.mouse.get_pos()
        if my < grid_h:
            hr, hc = my // CELL_SIZE, mx // CELL_SIZE
            if 0 <= hr < rows and 0 <= hc < cols:
                s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                s.fill((255, 255, 255, 40))
                screen.blit(s, (hc * CELL_SIZE, hr * CELL_SIZE))
        pygame.display.flip()


# ═══════════════════════════════════════════════════
#  SIMULATION
# ═══════════════════════════════════════════════════

def run_simulation(env, robot):
    pygame.init()
    rows, cols = env.rows, env.cols
    grid_w, grid_h = cols * CELL_SIZE, rows * CELL_SIZE
    hud_h = 140
    width, height = grid_w, grid_h + hud_h

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    font_sm = pygame.font.SysFont("Consolas", 14)
    font_md = pygame.font.SysFont("Consolas", 18, bold=True)
    font_xl = pygame.font.SysFont("Consolas", 32, bold=True)
    font_label = pygame.font.SysFont("Consolas", 13, bold=True)

    sim_active = True
    end_timer = 0

    def draw_grid():
        for r in range(rows):
            for c in range(cols):
                rect = pygame.Rect(c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(screen, _cell_color(env.grid[r][c]), rect)
                pygame.draw.rect(screen, COLORS["dark_gray"], rect, 1)

    def draw_delivery_markers():
        for label, pos in zip(robot.delivery_labels, robot.deliveries):
            r, c = pos
            x, y = c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2
            done = pos in robot.completed
            color = COLORS["delivered"] if done else COLORS["destination"]
            rad = CELL_SIZE // 3
            pygame.draw.circle(screen, color, (x, y), rad)
            pygame.draw.circle(screen, COLORS["dark_gray"], (x, y), rad, 2)
            short = label.replace("D", "") if len(label) > 1 else "📦"
            txt = font_md.render(short or "D", True, COLORS["white"])
            screen.blit(txt, (x - txt.get_width() // 2, y - txt.get_height() // 2))
            if done:
                pygame.draw.line(screen, COLORS["white"],
                                 (x - CELL_SIZE // 4, y), (x + CELL_SIZE // 4, y), 2)

    def draw_chargers():
        for pos in robot.chargers:
            r, c = pos
            x, y = c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(screen, COLORS["charger"], (x, y), CELL_SIZE // 3)
            pygame.draw.circle(screen, COLORS["dark_gray"], (x, y), CELL_SIZE // 3, 2)
            txt = font_label.render("CHG", True, COLORS["dark_gray"])
            screen.blit(txt, (x - txt.get_width() // 2, y - txt.get_height() // 2))

    def draw_sensor_glow():
        if not robot.sensor_mode:
            return
        visible = env.get_visible_cells(robot.pos)
        glow = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        glow.fill((255, 255, 200, 35))
        dim = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 140))
        for r in range(rows):
            for c in range(cols):
                if (r, c) in visible:
                    screen.blit(glow, (c * CELL_SIZE, r * CELL_SIZE))
                else:
                    screen.blit(dim, (c * CELL_SIZE, r * CELL_SIZE))

    def draw_trail():
        if len(robot.position_history) < 2:
            return
        overlay = pygame.Surface((grid_w, grid_h), pygame.SRCALPHA)
        total = len(robot.position_history)
        for i, (r, c) in enumerate(robot.position_history[:-1]):
            alpha = max(30, int(180 * (i + 1) / total))
            x = c * CELL_SIZE + CELL_SIZE // 2
            y = r * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.circle(overlay, (0, 200, 220, alpha), (x, y), 6)
            if i > 0:
                pr, pc = robot.position_history[i - 1]
                px = pc * CELL_SIZE + CELL_SIZE // 2
                py = pr * CELL_SIZE + CELL_SIZE // 2
                pygame.draw.line(overlay, (0, 200, 220, alpha // 2), (px, py), (x, y), 2)
        screen.blit(overlay, (0, 0))

    def draw_path_preview():
        if not robot.path_cache:
            return
        points = [robot.pos] + robot.path_cache
        overlay = pygame.Surface((grid_w, grid_h), pygame.SRCALPHA)
        for i in range(len(points) - 1):
            r1, c1 = points[i]
            r2, c2 = points[i + 1]
            x1, y1 = c1 * CELL_SIZE + CELL_SIZE // 2, r1 * CELL_SIZE + CELL_SIZE // 2
            x2, y2 = c2 * CELL_SIZE + CELL_SIZE // 2, r2 * CELL_SIZE + CELL_SIZE // 2
            alpha = max(40, 150 - i * 15)
            pygame.draw.line(overlay, (52, 152, 219, alpha), (x1, y1), (x2, y2), 3)
            pygame.draw.circle(overlay, (52, 152, 219, alpha), (x2, y2), 4)
        screen.blit(overlay, (0, 0))

    def draw_robot():
        r, c = robot.pos
        cx, cy = c * CELL_SIZE + CELL_SIZE // 2, r * CELL_SIZE + CELL_SIZE // 2
        rad = CELL_SIZE // 3
        pygame.draw.circle(screen, (0, 0, 0, 60), (cx + 2, cy + 2), rad)
        pygame.draw.circle(screen, COLORS["robot"], (cx, cy), rad)
        pygame.draw.circle(screen, COLORS["robot_outline"], (cx, cy), rad, 3)
        pygame.draw.circle(screen, COLORS["white"], (cx, cy), 5)

    def draw_hud():
        hud_y = grid_h
        pygame.draw.rect(screen, COLORS["hud_bg"][:3], pygame.Rect(0, hud_y, width, hud_h))
        pygame.draw.line(screen, COLORS["hud_accent"], (0, hud_y), (width, hud_y), 2)
        pad = 12
        y = hud_y + pad
        lbl = font_md.render("BATTERY", True, COLORS["hud_text"])
        screen.blit(lbl, (pad, y))
        bar_x = pad + lbl.get_width() + 10
        bar_w, bar_h = 200, 20
        pct = max(0, robot.battery / robot.max_battery)
        color = COLORS["battery_high"] if pct > 0.5 else COLORS["battery_mid"] if pct > 0.25 else COLORS["battery_low"]
        pygame.draw.rect(screen, COLORS["dark_gray"], (bar_x, y, bar_w, bar_h), border_radius=4)
        if (fill := int(bar_w * pct)) > 0:
            pygame.draw.rect(screen, color, (bar_x, y, fill, bar_h), border_radius=4)
        pygame.draw.rect(screen, COLORS["gray"], (bar_x, y, bar_w, bar_h), 1, border_radius=4)
        screen.blit(font_sm.render(f"{robot.battery}/{robot.max_battery}", True, COLORS["white"]), (bar_x + bar_w + 8, y + 2))
        y += 28
        screen.blit(font_md.render(f"STATUS: {robot.status}", True, COLORS["hud_accent"]), (pad, y))
        y += 24
        screen.blit(font_sm.render(
            f"Steps: {robot.total_steps}  |  Target: {robot.target_label or '—'}  |  "
            f"Recharges: {robot.total_recharges}  |  Delivered: {len(robot.completed)}/{len(robot.deliveries)}",
            True, COLORS["hud_text"]), (pad, y))
        y += 20
        screen.blit(font_sm.render(
            f"Position: {robot.pos}  |  Terrain: {env.get_terrain_name(*robot.pos)}  |  "
            f"Sensor: {'ON' if robot.sensor_mode else 'OFF'}",
            True, COLORS["gray"]), (pad, y))

    def draw_end_screen():
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        cx, cy = width // 2, height // 2 - 50
        if robot.battery <= 0:
            title = font_xl.render("MISSION FAILED", True, COLORS["battery_low"])
        elif len(robot.completed) == len(robot.deliveries):
            title = font_xl.render("MISSION COMPLETE!", True, COLORS["battery_high"])
        else:
            title = font_xl.render("MISSION FAILED", True, COLORS["battery_low"])
        screen.blit(title, (cx - title.get_width() // 2, cy - 60))
        m = robot.get_metrics()
        lines = [
            f"Total Steps:        {m['total_steps']}",
            f"Deliveries:         {m['deliveries_completed']}/{m['deliveries_total']}",
            f"Recharges:          {m['total_recharges']}",
            f"Battery Remaining:  {m['battery_remaining']}/{robot.max_battery}",
        ]
        for i, line in enumerate(lines):
            txt = font_md.render(line, True, COLORS["hud_text"])
            screen.blit(txt, (cx - txt.get_width() // 2, cy + i * 28))
        bottom_y = cy + len(lines) * 28
        if robot.failure_reason:
            reason = font_sm.render(f"Reason: {robot.failure_reason}", True, COLORS["battery_low"])
            screen.blit(reason, (cx - reason.get_width() // 2, bottom_y + 10))
            bottom_y += 30
        hint = font_sm.render("Press ESC or close window to exit", True, COLORS["gray"])
        screen.blit(hint, (cx - hint.get_width() // 2, bottom_y + 10))

    running = True
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False

        if sim_active:
            sim_active = robot.move()
            if not sim_active:
                robot.print_metrics()

        screen.fill(COLORS["black"])
        draw_grid()
        draw_sensor_glow()
        draw_trail()
        draw_path_preview()
        draw_chargers()
        draw_delivery_markers()
        draw_robot()
        draw_hud()

        if not sim_active:
            end_timer += 1
            if end_timer > 3:
                draw_end_screen()

        pygame.display.flip()

    pygame.quit()
