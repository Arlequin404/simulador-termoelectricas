from typing import Dict, List, Tuple
from models import HydroPlant, ThermalPlant, HourResult
from dp_optimizer import effective_costs, dispatch_dp_knapsack
from data_ecuador import ZONES

def apply_outages(hydro_plants: List[HydroPlant],
                  outage_names: List[str],
                  start_hour: int,
                  duration: int) -> List[HydroPlant]:
    end = min(24, start_hour + duration)
    new_list: List[HydroPlant] = []
    for hp in hydro_plants:
        prof = hp.profile_mw[:]
        if hp.name in outage_names:
            for t in range(start_hour, end):
                prof[t] = 0.0
        new_list.append(HydroPlant(hp.name, hp.zone, prof))
    return new_list

def run_day_simulation(demand_by_zone_24h: Dict[str, List[float]],
                       hydro_plants_24h: List[HydroPlant],
                       thermals: List[ThermalPlant],
                       penalty_matrix: Dict[Tuple[str,str], float],
                       step: int = 10) -> List[HourResult]:
    results: List[HourResult] = []
    for t in range(24):
        demand_z = {z: float(demand_by_zone_24h[z][t]) for z in ZONES}
        hydro_z = {z: 0.0 for z in ZONES}
        for hp in hydro_plants_24h:
            hydro_z[hp.zone] += float(hp.profile_mw[t])

        deficit_z = {z: max(0.0, demand_z[z] - hydro_z[z]) for z in ZONES}
        deficit_total = sum(deficit_z.values())

        eff = effective_costs(deficit_z, thermals, penalty_matrix)
        dispatch, cost, _info = dispatch_dp_knapsack(deficit_total, thermals, eff, step=step)

        results.append(HourResult(
            hour=t,
            demand_by_zone=demand_z,
            hydro_by_zone=hydro_z,
            deficit_by_zone=deficit_z,
            dispatch=dispatch,
            effective_costs=eff,
            total_cost=cost
        ))
    return results
