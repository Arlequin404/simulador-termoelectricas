"""
Simulador Ecuador - Centrales Eléctricas con Programación Dinámica
===================================================================
Aplicación Flask para optimización del despacho eléctrico usando DP tipo Mochila.

Autor: Proyecto de Investigación de Operaciones
Versión: 2.0
"""

from flask import Flask, render_template, request
from data_ecuador import (
    default_demand_24h_by_zone,
    hydro_plants_24h,
    thermal_plants,
    transmission_penalty_matrix,
    ZONES
)
from simulator import apply_outages, run_day_simulation
from dp_optimizer import effective_costs, dispatch_dp_knapsack, pretty_dp

app = Flask(__name__)


def format_money(value: float) -> str:
    """Formatea un valor numérico como moneda."""
    if value == float("inf"):
        return "∞"
    return f"${value:,.2f}"


@app.get("/")
def index():
    """Página principal - Formulario de configuración."""
    hydro = hydro_plants_24h()
    thermal = thermal_plants()
    
    return render_template(
        "index.html",
        hydro=hydro,
        thermal=thermal,
        zones=ZONES,
        defaults={
            "start": 10,
            "dur": 8,
            "step": 10,
            "hour": 12,
            "show_dp": True
        }
    )


@app.post("/simulate")
def simulate():
    """Procesa la simulación y muestra resultados."""
    # Cargar datos base
    demand = default_demand_24h_by_zone()
    hydro_base = hydro_plants_24h()
    thermals = thermal_plants()
    penalty = transmission_penalty_matrix()

    # Obtener parámetros del formulario
    outage_names = request.form.getlist("outages")
    start = int(request.form.get("start", 10))
    dur = int(request.form.get("dur", 8))
    step = int(request.form.get("step", 10))
    hour = int(request.form.get("hour", 12))
    show_dp = request.form.get("show_dp") == "on"

    # Aplicar contingencias y simular
    hydro_mod = apply_outages(hydro_base, outage_names, start, dur)
    results = run_day_simulation(demand, hydro_mod, thermals, penalty, step=step)

    # Procesar resultados para la vista
    rows = []
    total_cost = 0.0
    
    for r in results:
        d_total = sum(r.demand_by_zone.values())
        h_total = sum(r.hydro_by_zone.values())
        def_total = sum(r.deficit_by_zone.values())
        total_cost += r.total_cost
        
        rows.append({
            "hour": r.hour,
            "dem": d_total,
            "hid": h_total,
            "def": def_total,
            "cost": format_money(r.total_cost)
        })

    # Preparar explicación del DP si se solicita
    explanation = None
    if show_dp and 0 <= hour < 24:
        r = results[hour]
        deficit_total = sum(r.deficit_by_zone.values())
        eff = effective_costs(r.deficit_by_zone, thermals, penalty)
        dispatch, cost, info = dispatch_dp_knapsack(deficit_total, thermals, eff, step=step)

        # Generar tablas DP formateadas
        dp_tables = []
        for stage in info["stages"]:
            dp_tables.append({
                "title": f"{stage['plant']} (Zona: {stage['zone']}, Pmax: {stage['pmax']} MW, Costo: ${stage['eff_cost']:.2f}/MWh)",
                "table": pretty_dp(stage["dp"], info["step"])
            })

        explanation = {
            "hour": hour,
            "deficit_by_zone": r.deficit_by_zone,
            "demand_by_zone": r.demand_by_zone,
            "hydro_by_zone": r.hydro_by_zone,
            "deficit_total": deficit_total,
            "effective_costs": eff,
            "dispatch": {k: v for k, v in dispatch.items() if v > 0},
            "cost": format_money(cost),
            "need": info["need"],
            "step": info["step"],
            "dp_tables": dp_tables
        }

    return render_template(
        "result.html",
        outages=outage_names,
        start=start,
        dur=dur,
        step=step,
        hour=hour,
        rows=rows,
        total_cost=format_money(total_cost),
        zones=ZONES,
        explanation=explanation
    )


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("⚡ SIMULADOR ECUADOR - CENTRALES ELÉCTRICAS v2.0")
    print("=" * 60)
    print("🌐 Servidor iniciado en: http://127.0.0.1:5000")
    print("📊 Proyecto de Investigación de Operaciones")
    print("🔧 Programación Dinámica tipo Mochila (Knapsack)")
    print("=" * 60 + "\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)
