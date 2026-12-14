"""Road Trip Fuel Planner - India.

Estimates fuel stops, litres/kWh and total cost for Indian road trips
across petrol, diesel, CNG and electric vehicles, including tolls.
Pure standard library.
"""

import math
from dataclasses import dataclass

# Indicative 2026 prices - edit to match your city.
FUEL_PRICES = {"petrol": 104.0, "diesel": 92.0, "cng": 76.0, "electric": 18.0}
FUEL_UNITS = {"petrol": "litres", "diesel": "litres",
              "cng": "kg", "electric": "kWh"}


@dataclass
class Vehicle:
    name: str
    fuel: str               # petrol / diesel / cng / electric
    efficiency: float       # km per litre (or km per kg / km per kWh)
    tank_capacity: float    # litres / kg / kWh battery
    reserve_percent: float = 15.0   # never plan to go below this


@dataclass
class TripPlan:
    vehicle: str
    distance_km: float
    fuel_needed: float
    unit: str
    fuel_cost: float
    toll_cost: float
    stops: list             # km markers where to refuel/recharge
    total_cost: float
    cost_per_km: float


def plan_trip(vehicle: Vehicle, distance_km: float, toll_per_km: float = 1.6,
              price_override: float = None, round_trip: bool = False) -> TripPlan:
    if vehicle.fuel not in FUEL_PRICES:
        raise ValueError(f"fuel must be one of {list(FUEL_PRICES)}")
    if distance_km <= 0 or vehicle.efficiency <= 0:
        raise ValueError("distance and efficiency must be positive")

    distance = distance_km * (2 if round_trip else 1)
    price = price_override if price_override is not None else FUEL_PRICES[vehicle.fuel]
    fuel_needed = distance / vehicle.efficiency
    fuel_cost = fuel_needed * price
    toll_cost = distance * toll_per_km

    # Usable range per fill, keeping the safety reserve untouched.
    usable = vehicle.tank_capacity * (1 - vehicle.reserve_percent / 100)
    range_per_fill = usable * vehicle.efficiency
    stops, covered = [], range_per_fill
    while covered < distance:
        stops.append(round(covered))
        covered += range_per_fill

    total = fuel_cost + toll_cost
    return TripPlan(
        vehicle=vehicle.name, distance_km=distance,
        fuel_needed=round(fuel_needed, 1), unit=FUEL_UNITS[vehicle.fuel],
        fuel_cost=round(fuel_cost), toll_cost=round(toll_cost),
        stops=stops, total_cost=round(total),
        cost_per_km=round(total / distance, 2),
    )


def compare_vehicles(vehicles, distance_km, **kwargs):
    """Rank vehicles for the same trip by total cost."""
    plans = [plan_trip(v, distance_km, **kwargs) for v in vehicles]
    return sorted(plans, key=lambda p: p.total_cost)


ROUTES = {  # popular Indian road trips, one-way km
    "Delhi -> Jaipur": 280,
    "Mumbai -> Pune": 150,
    "Bengaluru -> Mysuru": 145,
    "Delhi -> Manali": 540,
    "Ahmedabad -> Udaipur": 260,
    "Chennai -> Pondicherry": 150,
    "Sagwara -> Udaipur": 160,
    "Kolkata -> Digha": 185,
}


def demo():
    vehicles = [
        Vehicle("Petrol hatchback", "petrol", 18, 37),
        Vehicle("Diesel SUV", "diesel", 15, 55),
        Vehicle("CNG sedan", "cng", 26, 14),
        Vehicle("Electric car", "electric", 6.5, 40),
    ]
    print("Road Trip Fuel Planner (India) - demo")
    for route, km in list(ROUTES.items())[:3]:
        print(f"\n{route} ({km} km one way)")
        for plan in compare_vehicles(vehicles, km):
            stops = ", ".join(f"{s} km" for s in plan.stops) or "none"
            print(f"  {plan.vehicle:<18} {plan.fuel_needed:>6} {plan.unit:<7} "
                  f"fuel Rs {plan.fuel_cost:>6,} | toll Rs {plan.toll_cost:>5,} | "
                  f"total Rs {plan.total_cost:>6,} (Rs {plan.cost_per_km}/km) "
                  f"| refuel at: {stops}")

    print("\nLong trip check: Delhi -> Manali in the electric car")
    plan = plan_trip(vehicles[3], ROUTES["Delhi -> Manali"])
    print(f"  {plan.distance_km:.0f} km, {plan.fuel_needed} kWh, "
          f"{len(plan.stops)} charging stops at {plan.stops} km, "
          f"total Rs {plan.total_cost:,}")


if __name__ == "__main__":
    demo()
