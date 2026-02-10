from dataclasses import dataclass
from typing import Dict, List

@dataclass
class HydroPlant:
    name: str
    zone: str
    profile_mw: List[float]

@dataclass
class ThermalPlant:
    name: str
    zone: str
    pmax: float
    cost: float
    startup: float

@dataclass
class HourResult:
    hour: int
    demand_by_zone: Dict[str, float]
    hydro_by_zone: Dict[str, float]
    deficit_by_zone: Dict[str, float]
    dispatch: Dict[str, float]
    effective_costs: Dict[str, float]
    total_cost: float
