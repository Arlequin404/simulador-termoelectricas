from dp_optimizer import dispatch_dp_knapsack
from models import ThermalPlant

def test_simple_dispatch():
    # 1. Basic Case
    # Deficit 50. Step 10.
    # Plants:
    # A: Cost 10, Pmax 100, Startup 0, Zone Z
    # B: Cost 20, Pmax 100, Startup 0, Zone Z
    
    plants = [
        ThermalPlant("A", "Z", 100, 10, 0),
        ThermalPlant("B", "Z", 100, 20, 0)
    ]
    eff = {"A": 10, "B": 20}
    
    dispatch, cost, info = dispatch_dp_knapsack(50, plants, eff, step=10)
    print(f"Test 1 (Simple): Dispatch {dispatch}, Cost {cost}")
    assert dispatch["A"] == 50
    assert dispatch["B"] == 0
    assert cost == 500

def test_startup_logic():
    # 2. Startup Logic
    # Deficit 10.
    # A: Cost 10, Startup 1000. Total for 10MW = 100 + 1000 = 1100.
    # B: Cost 50, Startup 0.    Total for 10MW = 500.
    # Should pick B.
    
    plants = [
        ThermalPlant("A", "Z", 100, 10, 1000),
        ThermalPlant("B", "Z", 100, 50, 0)
    ]
    eff = {"A": 10, "B": 50}
    
    dispatch, cost, info = dispatch_dp_knapsack(10, plants, eff, step=10)
    print(f"Test 2 (Startup): Dispatch {dispatch}, Cost {cost}")
    assert dispatch["B"] == 10
    assert cost == 500

def test_discretization_rounding():
    # 3. Discretization
    # Deficit 25. Step 10. -> Need 30.
    # A: Cost 10.
    # Plants can do 0, 10, 20, 30.
    # Dispatch should be 30. Cost should be 300.
    
    plants = [
        ThermalPlant("A", "Z", 100, 10, 0)
    ]
    eff = {"A": 10}
    
    dispatch, cost, info = dispatch_dp_knapsack(25, plants, eff, step=10)
    print(f"Test 3 (Rounding): Deficit 25 -> Need {info['need']}. Dispatch {dispatch}, Cost {cost}")
    assert info['need'] == 30
    assert dispatch["A"] == 30
    assert cost == 300

def test_combination():
    # 4. Combination
    # Deficit 30.
    # A: Max 20. Cost 10.
    # B: Max 20. Cost 20.
    # Needs A=20, B=10? Or B=30 (impossible)?
    # Optimal: A=20 (cost 200), B=10 (cost 200). Total 400.
    
    plants = [
        ThermalPlant("A", "Z", 20, 10, 0),
        ThermalPlant("B", "Z", 20, 20, 0)
    ]
    eff = {"A": 10, "B": 20}
    
    dispatch, cost, info = dispatch_dp_knapsack(30, plants, eff, step=10)
    print(f"Test 4 (Combo): Dispatch {dispatch}, Cost {cost}")
    assert dispatch["A"] == 20
    assert dispatch["B"] == 10
    assert cost == 400

if __name__ == "__main__":
    try:
        test_simple_dispatch()
        test_startup_logic()
        test_discretization_rounding()
        test_combination()
        print("All tests passed!")
    except AssertionError as e:
        print("Test failed!")
        raise e
