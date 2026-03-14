import logging
from pathfinding import astar
from config import DEFAULT_BATTERY, BATTERY_CRITICAL

logger = logging.getLogger("robot")


class Robot:

    def __init__(self, env, sensor_mode=False):
        self.env = env
        self.sensor_mode = sensor_mode

        start = env.find_symbol("S")
        if start is None:
            raise ValueError("Grid has no start position 'S'")
        self.pos = start

        charger_data = env.find_all_symbols("C")
        self.chargers = [pos for _, pos in charger_data]
        if not self.chargers:
            logger.warning("No chargers found in grid — battery management disabled")

        delivery_data = env.find_all_symbols("D")
        self.deliveries = [pos for _, pos in delivery_data]
        self.delivery_labels = [sym for sym, _ in delivery_data]
        if not self.deliveries:
            raise ValueError("Grid has no delivery targets")

        self.battery = self.max_battery = DEFAULT_BATTERY
        self.completed = []
        self.current_target = None
        self.target_label = ""
        self.status = "Initializing..."
        self.path_cache = []
        self.position_history = [self.pos]
        self.finished = False
        self.failure_reason = None
        self.total_steps = 0
        self.total_recharges = 0
        self.battery_history = [self.battery]

        logger.info(f"Robot initialized at {self.pos}")
        logger.info(f"Deliveries: {list(zip(self.delivery_labels, self.deliveries))}")
        logger.info(f"Chargers: {self.chargers}")

    def _nearest_charger(self, from_pos=None):
        if not self.chargers:
            return None
        pos = from_pos or self.pos
        return min(self.chargers, key=lambda ch: abs(pos[0]-ch[0]) + abs(pos[1]-ch[1]))

    def _path_cost(self, start, goal):
        result = astar(self.env, start, goal)
        return result["cost"] if result["path"] else None

    def _next_delivery(self):
        for label, pos in zip(self.delivery_labels, self.deliveries):
            if pos not in self.completed:
                return label, pos
        return None, None

    def choose_target(self):
        nearest_ch = self._nearest_charger()

        # Hard safety fallback: if critically low, recharge immediately
        if nearest_ch and self.battery <= BATTERY_CRITICAL and self.pos != nearest_ch:
            self.target_label = "CHARGER ⚡"
            self.status = f"LOW BATTERY ({self.battery}) — heading to charger"
            logger.warning(f"Battery critical ({self.battery}), rerouting to charger at {nearest_ch}")
            return nearest_ch

        label, next_del = self._next_delivery()
        if next_del is not None:
            # Feasibility check: is this delivery possible even at max charge?
            if nearest_ch:
                charger_from_del = self._nearest_charger(from_pos=next_del)
                best_cost_to_del = self._path_cost(nearest_ch, next_del)
                best_cost_del_to_chg = self._path_cost(next_del, charger_from_del) if charger_from_del else None
                if best_cost_to_del is not None and best_cost_del_to_chg is not None:
                    best_case = best_cost_to_del + best_cost_del_to_chg
                    if best_case + 1 > self.max_battery:
                        self.status = f"UNREACHABLE {label} ❌ — need {best_case}+1, max {self.max_battery}"
                        self.finished = True
                        self.failure_reason = (f"Delivery {label} at {next_del} is unreachable — "
                                               f"requires {best_case}+1 energy, max battery is {self.max_battery}")
                        logger.critical(self.failure_reason)
                        return None

            # Predictive check: can we reach delivery AND then a charger?
            if nearest_ch and self.pos != nearest_ch:
                cost_to_del = self._path_cost(self.pos, next_del)
                if cost_to_del is not None:
                    charger_from_del = self._nearest_charger(from_pos=next_del)
                    cost_del_to_chg = self._path_cost(next_del, charger_from_del) if charger_from_del else None
                    if cost_del_to_chg is not None:
                        total_needed = cost_to_del + cost_del_to_chg
                        if self.battery < total_needed + 1:
                            self.target_label = "CHARGER ⚡"
                            self.status = f"PRE-CHARGE — need {total_needed}+1, have {self.battery}"
                            logger.info(f"Predictive recharge: need {total_needed}+1 battery for "
                                        f"{self.pos}→{next_del}→{charger_from_del}, have {self.battery}")
                            return nearest_ch

            self.target_label = label
            self.status = f"Delivering to {label}"
            return next_del

        self.status = "ALL DELIVERIES COMPLETE ✅"
        self.finished = True
        logger.info("All deliveries completed! Mission success.")
        return None

    def move(self):
        if self.finished:
            return False

        target = self.choose_target()
        if target is None:
            return False

        self.current_target = target
        result = astar(self.env, self.pos, target)
        path = result["path"]

        if not path:
            self.status = "NO PATH AVAILABLE ❌"
            self.failure_reason = f"No navigable path from {self.pos} to {target}"
            logger.critical(self.failure_reason)
            self.finished = True
            return False

        self.path_cache = path
        self.pos = path[0]
        self.position_history.append(self.pos)
        self.battery -= 1
        self.total_steps += 1
        self.battery_history.append(self.battery)

        logger.info(f"Step {self.total_steps}: Moved to {self.pos} "
                     f"(terrain: {self.env.get_terrain_name(*self.pos)}) | "
                     f"Battery: {self.battery}/{self.max_battery}")

        if self.pos in self.chargers and self.battery < self.max_battery:
            self.battery = self.max_battery
            self.total_recharges += 1
            self.status = "CHARGING... ⚡"
            logger.info(f"Recharged to {self.battery} (recharge #{self.total_recharges})")

        label, next_del = self._next_delivery()
        if next_del == self.pos:
            self.completed.append(self.pos)
            remaining = len(self.deliveries) - len(self.completed)
            self.status = f"DELIVERED {label} 📦  ({remaining} remaining)"
            logger.info(f"Delivered {label} at {self.pos}! {remaining} deliveries left.")
            if remaining == 0:
                self.finished = True
                self.status = "ALL DELIVERIES COMPLETE ✅"
                return False

        if self.battery <= 0:
            self.status = "BATTERY DEAD 💀"
            self.failure_reason = "Battery depleted — robot stranded"
            self.finished = True
            logger.critical(self.failure_reason)
            return False

        return True

    def get_metrics(self):
        return {
            "total_steps": self.total_steps,
            "total_recharges": self.total_recharges,
            "deliveries_completed": len(self.completed),
            "deliveries_total": len(self.deliveries),
            "battery_remaining": self.battery,
            "battery_history": self.battery_history,
        }

    def print_metrics(self):
        m = self.get_metrics()
        print("\n" + "=" * 50)
        print("  MISSION REPORT")
        print("=" * 50)
        print(f"  Total Steps Taken:      {m['total_steps']}")
        print(f"  Deliveries Completed:   {m['deliveries_completed']}/{m['deliveries_total']}")
        print(f"  Total Recharges:        {m['total_recharges']}")
        print(f"  Battery Remaining:      {m['battery_remaining']}/{self.max_battery}")
        print(f"  Battery Efficiency:     {m['total_steps']}/{sum(1 for b in m['battery_history'] if b < self.max_battery)} steps on reduced battery")
        if self.failure_reason:
            print(f"  Reason:                 {self.failure_reason}")
        print("=" * 50)
