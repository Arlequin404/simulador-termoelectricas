from typing import Dict, List, Tuple, Any
from math import ceil
from models import ThermalPlant

INF = 10**18

def effective_costs(deficit_by_zone: Dict[str, float],
                    plants: List[ThermalPlant],
                    penalty: Dict[Tuple[str,str], float]) -> Dict[str, float]:
    total_def = sum(deficit_by_zone.values())
    if total_def <= 0:
        return {p.name: p.cost for p in plants}
    weights = {z: (deficit_by_zone.get(z, 0.0) / total_def) for z in deficit_by_zone}
    eff: Dict[str, float] = {}
    for p in plants:
        extra = 0.0
        for z, w in weights.items():
            extra += w * penalty[(p.zone, z)]
        eff[p.name] = p.cost + extra
    return eff

def dispatch_dp_knapsack(deficit_total: float,
                         plants: List[ThermalPlant],
                         eff_cost: Dict[str, float],
                         step: int = 10) -> Tuple[Dict[str, float], float, Dict[str, Any]]:
    if deficit_total <= 0:
        return {p.name: 0.0 for p in plants}, 0.0, {"need": 0, "step": step, "stages": []}

    need = int(ceil(deficit_total / step) * step)

    dp = [INF] * (need + 1)
    choice = [None] * (need + 1)
    dp[0] = 0

    stages = []
    for i, p in enumerate(plants):
        max_p = int(p.pmax // step) * step
        options = list(range(0, max_p + 1, step))

        new_dp = dp[:]
        new_choice = choice[:]

        for w in range(need + 1):
            if dp[w] == INF:
                continue
            for add in options:
                nw = w + add
                if nw > need:
                    break
                cost_add = add * eff_cost[p.name]
                if add > 0:
                    cost_add += p.startup
                cand = dp[w] + cost_add
                if cand < new_dp[nw]:
                    new_dp[nw] = cand
                    new_choice[nw] = (i, w, add)

        dp, choice = new_dp, new_choice
        stages.append({
            "plant": p.name,
            "zone": p.zone,
            "pmax": p.pmax,
            "fuel_cost": p.cost,
            "startup": p.startup,
            "eff_cost": eff_cost[p.name],
            "dp": dp[:]
        })

    dispatch = {p.name: 0.0 for p in plants}
    w = need
    while w > 0:
        ch = choice[w]
        if ch is None:
            break
        i, prev, add = ch
        dispatch[plants[i].name] += add
        w = prev

    return dispatch, float(dp[need]), {"need": need, "step": step, "stages": stages}

def pretty_dp(dp: List[int], step: int, max_cols: int = 20) -> str:
    cols = min(len(dp), max_cols)
    header = "MW : " + " ".join([f"{i*step:>6}" for i in range(cols)])
    row =    "$  : " + " ".join([("  inf" if dp[i]==INF else f"{int(dp[i]):>6}") for i in range(cols)])
    if len(dp) > cols:
        header += " ..."
        row += " ..."
    return header + "\n" + row
