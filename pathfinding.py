import time
from heapq import heappush, heappop
from collections import deque


def heuristic(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _reconstruct(came_from, current):
    path = []
    while current in came_from:
        path.append(current)
        current = came_from[current]
    path.reverse()
    return path


def _result(algo, path, cost, explored, t0):
    return {
        "path": path, "cost": cost,
        "nodes_explored": explored,
        "time_ms": round((time.perf_counter() - t0) * 1000, 3),
        "algorithm": algo,
    }


def astar(env, start, goal):
    t0 = time.perf_counter()
    open_set = [(0, start)]
    came_from = {}
    g_score = {start: 0}
    explored = 0

    while open_set:
        _, current = heappop(open_set)
        explored += 1

        if current == goal:
            path = _reconstruct(came_from, current)
            return _result("A*", path, g_score[goal], explored, t0)

        for neighbor in env.get_neighbors(current):
            new_cost = g_score[current] + env.get_terrain_cost(*neighbor)
            if neighbor not in g_score or new_cost < g_score[neighbor]:
                g_score[neighbor] = new_cost
                heappush(open_set, (new_cost + heuristic(neighbor, goal), neighbor))
                came_from[neighbor] = current

    return _result("A*", None, float("inf"), explored, t0)


def bfs(env, start, goal):
    t0 = time.perf_counter()
    queue = deque([start])
    came_from = {start: None}
    explored = 0

    while queue:
        current = queue.popleft()
        explored += 1

        if current == goal:
            path = []
            while came_from[current] is not None:
                path.append(current)
                current = came_from[current]
            path.reverse()
            cost = sum(env.get_terrain_cost(r, c) for r, c in path)
            return _result("BFS", path, cost, explored, t0)

        for neighbor in env.get_neighbors(current):
            if neighbor not in came_from:
                came_from[neighbor] = current
                queue.append(neighbor)

    return _result("BFS", None, float("inf"), explored, t0)


def dijkstra(env, start, goal):
    t0 = time.perf_counter()
    open_set = [(0, start)]
    came_from = {}
    g_score = {start: 0}
    explored = 0

    while open_set:
        current_cost, current = heappop(open_set)
        explored += 1

        if current == goal:
            path = _reconstruct(came_from, current)
            return _result("Dijkstra", path, g_score[goal], explored, t0)

        if current_cost > g_score.get(current, float("inf")):
            continue

        for neighbor in env.get_neighbors(current):
            new_cost = g_score[current] + env.get_terrain_cost(*neighbor)
            if neighbor not in g_score or new_cost < g_score[neighbor]:
                g_score[neighbor] = new_cost
                heappush(open_set, (new_cost, neighbor))
                came_from[neighbor] = current

    return _result("Dijkstra", None, float("inf"), explored, t0)


def compare_algorithms(env, start, goal):
    results = [astar(env, start, goal), bfs(env, start, goal), dijkstra(env, start, goal)]

    print("\n" + "=" * 65)
    print("  ALGORITHM COMPARISON")
    print("=" * 65)
    print(f"  {'Algorithm':<12} {'Path Len':>10} {'Cost':>8} {'Explored':>10} {'Time(ms)':>10}")
    print("-" * 65)

    for r in results:
        p_len = len(r["path"]) if r["path"] else "N/A"
        cost = r["cost"] if r["path"] else "N/A"
        print(f"  {r['algorithm']:<12} {str(p_len):>10} {str(cost):>8} {r['nodes_explored']:>10} {r['time_ms']:>10.3f}")

    print("=" * 65)
    return results
