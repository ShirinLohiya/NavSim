import argparse, logging, sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import load_grid, generate_random_grid, grid_to_string, DEFAULT_BATTERY, Environment
from robot import Robot
from pathfinding import compare_algorithms


def setup_logging(verbose=False):
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s [%(levelname)-8s] %(name)-8s: %(message)s",
        datefmt="%H:%M:%S",
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description="Autonomous Delivery Robot Simulator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    grid_group = parser.add_mutually_exclusive_group()
    grid_group.add_argument("--grid", type=str, default=None, help="Path to a grid file")
    grid_group.add_argument("--random", action="store_true", help="Generate a random grid")
    parser.add_argument("--size", type=int, default=8, help="Grid size for random generation")
    parser.add_argument("--obstacles", type=float, default=0.15, help="Obstacle density 0.0-0.5")
    parser.add_argument("--deliveries", type=int, default=3, help="Number of delivery targets")
    parser.add_argument("--seed", type=int, default=None, help="Random seed")
    parser.add_argument("--sensor", action="store_true", help="Enable sensor mode")
    parser.add_argument("--headless", action="store_true", help="Run without Pygame")
    parser.add_argument("--compare", action="store_true", help="Run algorithm comparison")
    parser.add_argument("--editor", action="store_true", help="Open grid editor to build a custom map")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable DEBUG logging")
    return parser.parse_args()


def _load_default(logger):
    default_path = os.path.join(os.path.dirname(__file__), "grids", "default.txt")
    if os.path.exists(default_path):
        logger.info(f"Loading default grid: {default_path}")
        return load_grid(default_path)
    logger.info("No grid file found, generating random 8x8 grid")
    return generate_random_grid(rows=8, cols=8, seed=42)


def main():
    args = parse_args()
    setup_logging(verbose=args.verbose)
    logger = logging.getLogger("main")

    if args.editor:
        from visual import run_editor
        size = args.size
        logger.info(f"Opening grid editor ({size}x{size})")
        grid = run_editor(rows=size, cols=size)
        if grid is None:
            logger.info("Editor closed without saving.")
            return
        logger.info("Grid built in editor, starting simulation.")
    elif args.random:
        logger.info(f"Generating random {args.size}x{args.size} grid "
                     f"(obstacles={args.obstacles}, deliveries={args.deliveries})")
        grid = generate_random_grid(rows=args.size, cols=args.size,
                                    obstacle_pct=args.obstacles,
                                    num_deliveries=args.deliveries, seed=args.seed)
    elif args.grid:
        logger.info(f"Loading grid from: {args.grid}")
        grid = load_grid(args.grid)
    elif args.headless or args.compare or args.sensor:
        grid = _load_default(logger)
    else:
        from visual import show_menu, run_editor
        choice = show_menu()
        if choice is None:
            return
        elif choice == "editor":
            size = args.size
            logger.info(f"Opening grid editor ({size}x{size})")
            grid = run_editor(rows=size, cols=size)
            if grid is None:
                logger.info("Editor closed without saving.")
                return
            logger.info("Grid built in editor, starting simulation.")
        else:
            grid = _load_default(logger)

    env = Environment(grid)
    logger.info(f"Environment created: {env.rows}x{env.cols} grid")
    print(f"\nGrid ({env.rows}x{env.cols}):")
    print(env)
    print()

    if args.compare:
        start = env.find_symbol("S")
        deliveries = env.find_all_symbols("D")
        if not start or not deliveries:
            print("Error: Grid must have a start (S) and at least one delivery (D) target.")
            return
        for label, goal in deliveries:
            print(f"\n>>> Path: S{start} → {label}{goal}")
            compare_algorithms(env, start, goal)
        return

    robot = Robot(env, sensor_mode=args.sensor)

    if args.headless:
        logger.info("Running in headless mode (no GUI)")
        print("\n--- HEADLESS SIMULATION ---\n")
        step = 0
        while robot.move():
            step += 1
            if step > 500:
                logger.warning("Safety limit reached (500 steps), stopping.")
                break
        robot.print_metrics()
    else:
        from visual import run_simulation
        run_simulation(env, robot)


if __name__ == "__main__":
    main()
