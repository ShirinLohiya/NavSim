# 🤖 Autonomous Delivery Robot Simulator

A Python-based simulator demonstrating core concepts of autonomous systems: **navigation**, **resource management**, **rule-based decision-making**, and **real-time visualization**. A robot navigates a 2D grid world — avoiding obstacles, traversing varied terrain, managing battery, and completing sequential deliveries — all autonomously.

---

## ✨ Features

| Category | Details |
|---|---|
| **Navigation** | A* Search with Manhattan heuristic, BFS, Dijkstra |
| **Decision Engine** | Priority-based rules — Survival > Mission > Completion |
| **Battery Management** | Auto-recharge at charging stations when critically low |
| **Weighted Terrain** | Road (cost 1), Grass (cost 2), Mud (cost 3), Obstacles |
| **Sensor Simulation** | Optional limited-visibility mode (Manhattan radius) |
| **Visual HUD** | Battery bar, step counter, status, delivery progress |
| **Trail Visualization** | Fading breadcrumb trail showing the robot's path history |
| **Grid Editor** | Click-to-build custom grids with drag painting |
| **Interactive Menu** | Pygame menu to choose Default Grid or Grid Editor |
| **Algorithm Comparison** | Side-by-side A*/BFS/Dijkstra performance table |
| **Configurable Grids** | Load from file, generate randomly, or build in editor |

---

## 📂 Project Structure

```
Autonomous Delivery Robot Simulator/
├── main.py             # Entry point — CLI args + interactive menu
├── config.py           # Constants, terrain, grid I/O, Environment class
├── pathfinding.py      # A*, BFS, Dijkstra + comparison mode
├── robot.py            # Autonomous agent — decisions, movement, metrics
├── visual.py           # Pygame UI — menu, grid editor, simulation renderer
├── requirements.txt    # Dependencies (pygame)
├── grids/
│   ├── default.txt     # Default 5×5 grid
│   └── large.txt       # 10×10 grid with 3 deliveries
└── README.md
```

---

## 🚀 Installation

```bash
# Clone or download the project
cd "Autonomous Delivery Robot Simulator"

# (Optional) Virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt
```

**Requirements:** Python 3.8+, pygame ≥ 2.5.0

---

## 🎮 Usage

### Interactive Mode (Recommended)
```bash
python main.py
```
Opens a **menu screen** with two options:
- **▶ Use Default Grid** — runs the 5×5 default grid
- **🔧 Create Your Own Grid** — opens the grid editor

### Grid Editor
```bash
python main.py --editor              # 8×8 editor
python main.py --editor --size 12    # 12×12 editor
```
Click toolbar buttons (or press **1–7**) to select a tool, then click/drag on the grid. Press **ENTER** to run, **C** to clear, **ESC** to quit.

### Other Modes
```bash
python main.py --grid grids/large.txt          # Custom grid file
python main.py --random --size 10 --deliveries 4   # Random grid
python main.py --sensor                        # Limited visibility
python main.py --headless                      # Console only
python main.py --compare                       # Algorithm comparison
python main.py -v                              # Verbose logging
```

---

## 🗺️ Grid Format

Plain text files with space-separated symbols. Lines starting with `//` are comments.

| Symbol | Meaning | Cost |
|--------|---------|------|
| `S` | Start position | 1 |
| `D`, `D1`–`D9` | Delivery targets | 1 |
| `C` | Charging station | 1 |
| `.` | Road | 1 |
| `~` | Grass | 2 |
| `^` | Mud | 3 |
| `#` | Obstacle | ∞ |

```
// Example 5×5 grid
S  .  .  #  .
.  #  .  ~  .
.  .  C  .  .
#  .  #  .  D
.  .  .  .  .
```

---

## 🧠 System Architecture

### Module Dependency

```mermaid
graph TB
    subgraph Entry["Entry Layer"]
        MAIN["main.py<br/>(CLI + Menu)"]
        MENU["menu.py<br/>(Start Screen)"]
        EDIT["grid_editor.py<br/>(Grid Builder)"]
    end

    subgraph Core["Core Logic Layer"]
        CFG["config.py<br/>(Configuration)"]
        ENV["environment.py<br/>(Grid World)"]
        PF["pathfinding.py<br/>(A*, BFS, Dijkstra)"]
        BOT["robot.py<br/>(Agent)"]
    end

    subgraph Viz["Visualization Layer"]
        VIS["visual.py<br/>(Renderer + HUD)"]
    end

    MAIN --> MENU
    MAIN --> EDIT
    MAIN --> CFG
    MAIN --> ENV
    MAIN --> BOT
    MAIN --> VIS
    MAIN --> PF

    EDIT --> CFG
    MENU --> CFG
    ENV --> CFG
    PF --> ENV
    BOT --> PF
    BOT --> CFG
    BOT --> ENV
    VIS --> ENV
    VIS --> BOT
    VIS --> CFG
```

### Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Main as main.py
    participant Menu as menu.py
    participant Config as config.py
    participant Env as Environment
    participant Robot as Robot
    participant PF as Pathfinding
    participant Visual as visual.py

    User->>Main: python main.py
    Main->>Menu: show_menu()
    Menu-->>Main: "default" or "editor"

    Main->>Config: load_grid() or run_editor()
    Config-->>Main: grid[][]

    Main->>Env: Environment(grid)
    Main->>Robot: Robot(env)
    Robot->>Env: find_symbol("S"), find_all_symbols("D", "C")

    Main->>Visual: run_simulation(env, robot)

    loop Each Frame
        Visual->>Robot: robot.move()
        Robot->>Robot: choose_target()
        Robot->>PF: astar(env, pos, target)
        PF->>Env: get_neighbors(), get_terrain_cost()
        PF-->>Robot: path + metrics
        Visual->>Visual: draw_grid(), draw_trail(), draw_hud()
    end
```

---

## 🔄 System Workflow

### Main Simulation Loop

The robot follows a **sense → decide → plan → act → monitor** cycle:

```mermaid
flowchart TD
    A["🚀 Start"] --> B["Load Grid + Create Robot"]
    B --> E["Simulation Loop"]

    E --> F{"Sense: Check State"}
    F --> G{"Decide: choose_target()"}

    G -->|Battery ≤ 4| H["Target = Nearest Charger"]
    G -->|Deliveries Remain| I["Target = Next Delivery"]
    G -->|All Delivered| J["✅ Mission Complete"]

    H --> K["Plan: A* Pathfinding"]
    I --> K

    K -->|Path Found| L["Act: Move One Step"]
    K -->|No Path| M["❌ Stuck — Abort"]

    L --> N["Monitor: Update State"]
    N --> O{"At Charger?"}
    O -->|Yes| P["Recharge to Full"]
    O -->|No| Q{"At Delivery?"}
    Q -->|Yes| R["Mark Delivered"]
    Q -->|No| S{"Battery = 0?"}
    R --> S
    P --> S

    S -->|Yes| T["💀 Battery Dead"]
    S -->|No| F

    J --> U["Print Mission Report"]
    M --> U
    T --> U
```

### Decision Priority Rules

| Priority | Condition | Action | Rationale |
|----------|-----------|--------|-----------|
| 1 (Highest) | Battery ≤ 4 | Go to nearest charger | Survival |
| 2 | Uncompleted deliveries | Go to next delivery (FIFO) | Mission |
| 3 (Lowest) | All delivered | Stop simulation | Complete |

### Resource Management

```mermaid
flowchart TD
    A["Each Step"] --> B["Battery -= 1"]
    B --> C{"Battery ≤ 4?"}
    C -->|Yes| D["⚠️ Reroute to Charger"]
    C -->|No| E["Continue Mission"]
    D --> F{"Arrived at Charger?"}
    F -->|Yes| G["Battery = 15 (full)"]
    F -->|No| H{"Battery = 0?"}
    H -->|Yes| I["💀 Stranded"]
    H -->|No| D
    G --> E
```

---

## 📊 Algorithm Analysis

### A* Search
Expands nodes by `f(n) = g(n) + h(n)` — path cost + Manhattan heuristic.

| Property | Value |
|----------|-------|
| Optimal? | ✅ Yes (admissible heuristic) |
| Weighted Terrain? | ✅ Yes |
| Nodes Explored | Fewest (heuristic-guided) |

### BFS (Breadth-First Search)
Explores by hop count. FIFO queue, ignores terrain weights.

| Property | Value |
|----------|-------|
| Optimal? | ✅ Unweighted / ❌ Weighted |
| Weighted Terrain? | ❌ No |
| Nodes Explored | Most |

### Dijkstra's Algorithm
Like A* without heuristic (`h = 0`). Guaranteed optimal weighted path.

| Property | Value |
|----------|-------|
| Optimal? | ✅ Yes |
| Weighted Terrain? | ✅ Yes |
| Nodes Explored | More than A* |

### Comparison Summary

| Criterion | A* | BFS | Dijkstra |
|-----------|-----|-----|----------|
| Terrain cost aware | ✅ | ❌ | ✅ |
| Uses heuristic | ✅ | ❌ | ❌ |
| Nodes explored | Fewest | Most | Middle |
| Path optimality | ✅ | ❌ (weighted) | ✅ |

> **Conclusion:** A* is the best choice — optimal weighted path with fewer node expansions than Dijkstra.

### Sample Comparison Output
```
=================================================================
  ALGORITHM COMPARISON
=================================================================
  Algorithm    Path Len     Cost   Explored   Time(ms)
-----------------------------------------------------------------
  A*                  6        6         12      0.015
  BFS                 6        8         18      0.012
  Dijkstra            6        6         15      0.018
=================================================================
```

---

## 🔍 Sensor Simulation

When `--sensor` mode is enabled, the robot has limited visibility (Manhattan distance radius = 2):

```
              [V]
           [V][V][V]
        [V][V][R][V][V]
           [V][V][V]
              [V]

    R = Robot    V = Visible    All others = Hidden (dimmed)
```

---

## 📈 Sample Mission Report

```
==================================================
  MISSION REPORT
==================================================
  Total Steps Taken:      16
  Deliveries Completed:   2/2
  Total Recharges:        1
  Battery Remaining:      4/15
  Battery Efficiency:     16/16 steps on reduced battery
==================================================
```

---

## 🛠️ Extending the Project

| What | How |
|------|-----|
| Add terrain type | Add entry to `TERRAIN` dict + color to `COLORS` in `config.py` |
| Change battery | Edit `DEFAULT_BATTERY` and `BATTERY_CRITICAL` in `config.py` |
| Add grid maps | Create `.txt` files in `grids/` folder |
| Add pathfinding algo | Add function to `pathfinding.py` returning same dict format |
| Change sensor radius | Edit `SENSOR_RADIUS` in `config.py` |

---

## 📋 Monitoring & Logging

All robot actions are logged with Python's `logging` module:

| Level | When Used | Example |
|-------|-----------|---------|
| `INFO` | Normal moves | `Moved to (2,3) (terrain: road) \| Battery: 12/15` |
| `WARNING` | Low battery | `Battery critical (3), rerouting to charger` |
| `CRITICAL` | Failures | `No path from (1,1) to (4,4)!` |

Enable verbose logging with `-v` flag.

---

## 📜 License

This project is for educational purposes as part of an autonomous systems mini-project.
