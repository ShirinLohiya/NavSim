import random
import os

# Display
CELL_SIZE = 80
FPS = 2
WINDOW_TITLE = "Autonomous Delivery Robot Simulator"

# Colors
COLORS = {
    "white":        (255, 255, 255),
    "black":        (20,  20,  20),
    "dark_gray":    (60,  60,  60),
    "gray":         (160, 160, 160),
    "light_gray":   (220, 220, 220),
    "road":         (200, 200, 210),
    "grass":        (144, 190, 109),
    "mud":          (139, 110,  72),
    "obstacle":     (50,  50,  55),
    "charger":      (255, 215,   0),
    "destination":  (46,  204, 113),
    "robot":        (52,  152, 219),
    "robot_outline":(41,  128, 185),
    "start":        (155, 89,  182),
    "path_preview": (52,  152, 219, 80),
    "sensor_glow":  (255, 255, 200, 40),
    "hud_bg":       (30,  30,  40, 220),
    "hud_text":     (230, 230, 240),
    "hud_accent":   (52,  152, 219),
    "battery_high": (46,  204, 113),
    "battery_mid":  (241, 196,  15),
    "battery_low":  (231,  76,  60),
    "delivered":    (149, 165, 166),
}

# Terrain
TERRAIN = {
    ".": {"name": "road",     "cost": 1, "passable": True,  "color": "road"},
    "~": {"name": "grass",    "cost": 2, "passable": True,  "color": "grass"},
    "^": {"name": "mud",      "cost": 3, "passable": True,  "color": "mud"},
    "#": {"name": "obstacle", "cost": 99, "passable": False, "color": "obstacle"},
    "S": {"name": "start",    "cost": 1, "passable": True,  "color": "start"},
    "C": {"name": "charger",  "cost": 1, "passable": True,  "color": "charger"},
    "D": {"name": "delivery", "cost": 1, "passable": True,  "color": "destination"},
}
for i in range(1, 10):
    TERRAIN[f"D{i}"] = {"name": f"delivery_{i}", "cost": 1, "passable": True, "color": "destination"}

# Robot
DEFAULT_BATTERY = 15
BATTERY_CRITICAL = 4
SENSOR_RADIUS = 2


def load_grid(filepath):
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Grid file not found: {filepath}")
    grid = []
    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("//"):
                continue
            row = [cell.strip() for cell in line.split(",")] if "," in line else line.split()
            grid.append(row)
    if not grid:
        raise ValueError("Grid file is empty")
    row_len = len(grid[0])
    for i, row in enumerate(grid):
        if len(row) != row_len:
            raise ValueError(f"Inconsistent row length at row {i}: expected {row_len}, got {len(row)}")
    return grid


def generate_random_grid(rows=8, cols=8, obstacle_pct=0.2,
                         num_chargers=1, num_deliveries=3, seed=None):
    if seed is not None:
        random.seed(seed)

    grid = [[random.choice([".", ".", ".", "~", "^"]) for _ in range(cols)] for _ in range(rows)]
    positions = [(r, c) for r in range(rows) for c in range(cols)]
    random.shuffle(positions)
    idx = 0

    r, c = positions[idx]; idx += 1
    grid[r][c] = "S"

    for _ in range(num_chargers):
        r, c = positions[idx]; idx += 1
        grid[r][c] = "C"

    for i in range(num_deliveries):
        r, c = positions[idx]; idx += 1
        grid[r][c] = f"D{i+1}" if num_deliveries > 1 else "D"

    for _ in range(int(rows * cols * min(obstacle_pct, 0.5))):
        if idx >= len(positions):
            break
        r, c = positions[idx]; idx += 1
        grid[r][c] = "#"

    return grid


def grid_to_string(grid):
    max_len = max(len(cell) for row in grid for cell in row)
    return "\n".join(" ".join(cell.ljust(max_len) for cell in row) for row in grid)


class Environment:

    def __init__(self, grid):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])

    def _info(self, r, c):
        cell = self.get_cell(r, c)
        return TERRAIN.get(cell, TERRAIN["."]) if cell else None

    def get_cell(self, r, c):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return self.grid[r][c]
        return None

    def set_cell(self, r, c, symbol):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.grid[r][c] = symbol

    def is_passable(self, r, c):
        info = self._info(r, c)
        return info["passable"] if info else False

    def get_terrain_cost(self, r, c):
        info = self._info(r, c)
        return info["cost"] if info else 99

    def get_terrain_name(self, r, c):
        info = self._info(r, c)
        return info["name"] if info else "out_of_bounds"

    def get_neighbors(self, pos):
        r, c = pos
        return [(nr, nc) for nr, nc in [(r-1,c),(r+1,c),(r,c-1),(r,c+1)]
                if self.is_passable(nr, nc)]

    def find_symbol(self, symbol):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == symbol:
                    return (r, c)
        return None

    def find_all_symbols(self, prefix):
        results = []
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c].startswith(prefix):
                    results.append((self.grid[r][c], (r, c)))
        return sorted(results, key=lambda x: x[0])

    def get_visible_cells(self, pos, radius=None):
        radius = radius or SENSOR_RADIUS
        r0, c0 = pos
        visible = set()
        for r in range(max(0, r0-radius), min(self.rows, r0+radius+1)):
            for c in range(max(0, c0-radius), min(self.cols, c0+radius+1)):
                if abs(r-r0) + abs(c-c0) <= radius:
                    visible.add((r, c))
        return visible

    def __repr__(self):
        return "\n".join(" ".join(f"{cell:>2}" for cell in row) for row in self.grid)
