"""
Elektrikli Araç Şarj İstasyonu Simülasyonu
SimPy ile PriorityResource ve değişken işlem süreleri kullanarak
optimal DC hızlı şarj ünitesi sayısını belirler.
"""

import simpy
import random
import time
import threading
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional


# ─── Araç Tipleri ───
VEHICLE_TYPES = {
    "Sedan":  {"battery_min": 40, "battery_max": 60},
    "SUV":    {"battery_min": 60, "battery_max": 85},
    "Ticari": {"battery_min": 80, "battery_max": 100},
}


@dataclass
class VehicleRecord:
    vehicle_id: int
    vehicle_type: str
    battery_capacity_kwh: float
    arrival_battery_pct: float
    target_battery_pct: float = 80.0
    priority: int = 3
    arrival_time: float = 0.0
    charge_start_time: float = 0.0
    charge_end_time: float = 0.0
    wait_time: float = 0.0
    charge_duration: float = 0.0
    status: str = "arriving"

    def to_dict(self):
        return asdict(self)


class ChargingStation:
    def __init__(self, num_chargers=3, charger_power_kw=100,
                 arrival_interval=5, sim_duration_hours=8,
                 speed_multiplier=5.0):
        self.num_chargers = num_chargers
        self.charger_power_kw = charger_power_kw
        self.arrival_interval = arrival_interval
        self.sim_duration_minutes = sim_duration_hours * 60
        self.speed_multiplier = speed_multiplier
        self.efficiency = 0.90

        self.env: Optional[simpy.Environment] = None
        self.chargers: Optional[simpy.PriorityResource] = None
        self.running = False
        self.paused = False
        self.vehicle_counter = 0

        self.vehicles: List[VehicleRecord] = []
        self.events: List[dict] = []
        self.event_lock = threading.Lock()

        self.stats = {
            "total_served": 0,
            "total_arrived": 0,
            "current_queue": 0,
            "avg_wait": 0.0,
            "max_wait": 0.0,
            "utilization": 0.0,
            "current_time": 0.0,
            "sim_duration": 0.0,
            "charger_states": [],
            "over_15_min_count": 0,
            "over_15_min_pct": 0.0,
        }

    def _get_priority(self, battery_pct: float) -> int:
        if battery_pct < 10:
            return 1
        elif battery_pct < 20:
            return 2
        elif battery_pct < 30:
            return 3
        else:
            return 4

    def _calc_charge_time(self, capacity_kwh, current_pct, target_pct):
        energy_needed = (target_pct - current_pct) / 100.0 * capacity_kwh
        charge_time_hours = energy_needed / (self.charger_power_kw * self.efficiency)
        return charge_time_hours * 60

    def _generate_vehicle(self) -> VehicleRecord:
        self.vehicle_counter += 1
        vtype = random.choice(list(VEHICLE_TYPES.keys()))
        vinfo = VEHICLE_TYPES[vtype]
        capacity = random.uniform(vinfo["battery_min"], vinfo["battery_max"])
        arrival_pct = random.uniform(5, 40)
        priority = self._get_priority(arrival_pct)
        return VehicleRecord(
            vehicle_id=self.vehicle_counter,
            vehicle_type=vtype,
            battery_capacity_kwh=round(capacity, 1),
            arrival_battery_pct=round(arrival_pct, 1),
            target_battery_pct=80.0,
            priority=priority,
        )

    def _push_event(self, event_type, data):
        with self.event_lock:
            self.events.append({
                "type": event_type,
                "time": round(self.env.now, 1) if self.env else 0,
                "data": data,
                "timestamp": time.time(),
            })

    def _update_stats(self):
        served = [v for v in self.vehicles if v.status == "done"]
        waiting = [v for v in self.vehicles if v.status == "waiting"]
        charging = [v for v in self.vehicles if v.status == "charging"]

        wait_times = [v.wait_time for v in served]
        avg_wait = sum(wait_times) / len(wait_times) if wait_times else 0
        max_wait = max(wait_times) if wait_times else 0
        over_15 = sum(1 for w in wait_times if w > 15)

        charger_states = []
        for i in range(self.num_chargers):
            if i < len(charging):
                v = charging[i]
                elapsed = self.env.now - v.charge_start_time
                progress = min(100, (elapsed / v.charge_duration) * 100) if v.charge_duration > 0 else 0
                charger_states.append({
                    "id": i + 1, "busy": True,
                    "vehicle": v.to_dict(),
                    "progress": round(progress, 1),
                })
            else:
                charger_states.append({"id": i + 1, "busy": False, "vehicle": None, "progress": 0})

        total_busy = sum(v.charge_duration for v in served)
        cap = self.num_chargers * max(self.env.now, 1)
        util = min(100, total_busy / cap * 100) if cap > 0 else 0

        self.stats.update({
            "total_served": len(served),
            "total_arrived": len(self.vehicles),
            "current_queue": len(waiting),
            "avg_wait": round(avg_wait, 1),
            "max_wait": round(max_wait, 1),
            "utilization": round(util, 1),
            "current_time": round(self.env.now, 1) if self.env else 0,
            "sim_duration": self.sim_duration_minutes,
            "charger_states": charger_states,
            "over_15_min_count": over_15,
            "over_15_min_pct": round(over_15 / len(served) * 100 if served else 0, 1),
            "waiting_vehicles": [v.to_dict() for v in waiting],
            "charging_count": len(charging),
        })

    def _vehicle_process(self, env, vehicle):
        vehicle.arrival_time = env.now
        vehicle.status = "waiting"
        self.vehicles.append(vehicle)
        self._push_event("vehicle_arrived", {"vehicle": vehicle.to_dict()})
        self._update_stats()

        with self.chargers.request(priority=vehicle.priority) as req:
            yield req
            vehicle.charge_start_time = env.now
            vehicle.wait_time = round(env.now - vehicle.arrival_time, 1)
            vehicle.status = "charging"
            charge_time = self._calc_charge_time(
                vehicle.battery_capacity_kwh,
                vehicle.arrival_battery_pct,
                vehicle.target_battery_pct,
            )
            vehicle.charge_duration = round(charge_time, 1)
            self._push_event("charge_started", {"vehicle": vehicle.to_dict()})
            self._update_stats()

            yield env.timeout(charge_time)

            vehicle.charge_end_time = env.now
            vehicle.status = "done"
            self._push_event("charge_completed", {"vehicle": vehicle.to_dict()})
            self._update_stats()

    def _vehicle_generator(self, env):
        while True:
            interval = random.expovariate(1.0 / self.arrival_interval)
            yield env.timeout(max(1, interval))
            if not self.running:
                break
            vehicle = self._generate_vehicle()
            env.process(self._vehicle_process(env, vehicle))

    def run_simulation(self):
        self.env = simpy.Environment()
        self.chargers = simpy.PriorityResource(self.env, capacity=self.num_chargers)
        self.running = True
        self.paused = False
        self.vehicle_counter = 0
        self.vehicles = []
        self.events = []

        self.env.process(self._vehicle_generator(self.env))

        step = 1.0
        while self.env.now < self.sim_duration_minutes and self.running:
            if self.paused:
                time.sleep(0.1)
                continue
            target = min(self.env.now + step, self.sim_duration_minutes)
            self.env.run(until=target)
            self._update_stats()
            if self.speed_multiplier > 0:
                delay = max(0.02, min(2.0, step / self.speed_multiplier))
                time.sleep(delay)

        self.running = False
        self._update_stats()

    def stop(self):
        self.running = False

    def pause(self):
        self.paused = not self.paused

    def get_events_since(self, idx):
        with self.event_lock:
            return self.events[idx:]

    def get_snapshot(self):
        self._update_stats()
        return {"stats": self.stats.copy(), "running": self.running, "paused": self.paused}


def run_optimization(num_chargers_range=(1, 10), charger_power_kw=100,
                     arrival_interval=5, sim_duration_hours=8, runs_per_config=3):
    results = []
    for n in range(num_chargers_range[0], num_chargers_range[1] + 1):
        waits_all = []
        over15_list = []
        for _ in range(runs_per_config):
            st = ChargingStation(num_chargers=n, charger_power_kw=charger_power_kw,
                                 arrival_interval=arrival_interval,
                                 sim_duration_hours=sim_duration_hours,
                                 speed_multiplier=9999)
            env = simpy.Environment()
            st.env = env
            st.chargers = simpy.PriorityResource(env, capacity=n)
            st.running = True
            env.process(st._vehicle_generator(env))
            env.run(until=sim_duration_hours * 60)
            st.running = False
            st._update_stats()
            served = [v for v in st.vehicles if v.status == "done"]
            w = [v.wait_time for v in served]
            waits_all.extend(w)
            over15_list.append(sum(1 for x in w if x > 15))

        avg_w = sum(waits_all) / len(waits_all) if waits_all else 0
        max_w = max(waits_all) if waits_all else 0
        avg_o15 = sum(over15_list) / len(over15_list)
        total_v = len(waits_all) // runs_per_config

        results.append({
            "num_chargers": n,
            "avg_wait": round(avg_w, 1),
            "max_wait": round(max_w, 1),
            "avg_over_15": round(avg_o15, 1),
            "total_vehicles": total_v,
            "meets_target": avg_w <= 15 and max_w <= 30,
        })

    optimal = None
    for r in results:
        if r["meets_target"]:
            optimal = r["num_chargers"]
            break

    return {"results": results, "optimal_chargers": optimal,
            "target": "Ortalama bekleme <= 15 dk, Maksimum bekleme <= 30 dk"}
