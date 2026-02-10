from typing import Dict, List, Tuple
from models import HydroPlant, ThermalPlant

ZONES = ["Costa", "Sierra", "Oriente"]

def default_demand_24h_by_zone() -> Dict[str, List[float]]:
    costa  = [260,250,245,240,235,240,260,300,320,330,335,330,325,320,315,310,320,340,360,350,330,310,290,275]
    sierra = [280,270,265,260,255,260,290,330,360,370,375,370,365,360,355,350,360,380,400,390,370,340,315,300]
    oriente= [ 60, 58, 56, 55, 54, 55, 60, 70, 80, 85, 88, 86, 84, 82, 80, 78, 80, 85, 90, 88, 84, 78, 70, 65]
    return {"Costa": costa, "Sierra": sierra, "Oriente": oriente}

def hydro_plants_24h() -> List[HydroPlant]:
    paute = [380]*24
    agoyan = [150]*24
    sanfran = [120]*24
    coca = [500]*24
    for t in range(24):
        paute[t] += (10 if 18 <= t <= 21 else 0)
        coca[t]  += (15 if 8 <= t <= 12 else 0)
    return [
        HydroPlant("Paute/Sopladora", "Sierra", paute),
        HydroPlant("Agoyán", "Sierra", agoyan),
        HydroPlant("San Francisco", "Sierra", sanfran),
        HydroPlant("Coca Codo Sinclair", "Oriente", coca),
    ]

def thermal_plants() -> List[ThermalPlant]:
    return [
        ThermalPlant("Termogas Machala", "Costa",   200, 120, 3000),
        ThermalPlant("Esmeraldas",       "Costa",   150, 180, 2500),
        ThermalPlant("Quito Backup",     "Sierra",  120, 170, 2000),
        ThermalPlant("Oriente Diesel",   "Oriente", 100, 260, 1500),
    ]

def transmission_penalty_matrix() -> Dict[Tuple[str,str], float]:
    base: Dict[Tuple[str,str], float] = {}
    for a in ZONES:
        for b in ZONES:
            base[(a,b)] = 0.0 if a == b else 15.0
    base[("Oriente","Costa")] = 25.0
    base[("Costa","Oriente")] = 25.0
    return base
