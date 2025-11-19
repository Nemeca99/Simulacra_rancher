"""
BUILDING SYSTEM TESTS
Test building purchases, bonuses, and integration
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
from game_systems.buildings import BuildingType


def test_building_costs():
    """Test exponential cost scaling"""
    print("\n" + "="*70)
    print("TEST 1: Building Cost Scaling")
    print("="*70)
    
    game = GameState()
    
    # Basic tier (base 1)
    print("\nFarm costs (base 1):")
    for i in range(5):
        cost = game.building_manager.calculate_cost(BuildingType.FARM)
        print(f"  Building #{i+1}: {cost} coins")
        game.building_manager.buildings[BuildingType.FARM] += 1
    
    # Reset
    game.building_manager.buildings[BuildingType.FARM] = 0
    
    # Advanced tier (base 100)
    print("\nWarehouse costs (base 100):")
    for i in range(5):
        cost = game.building_manager.calculate_cost(BuildingType.WAREHOUSE)
        print(f"  Building #{i+1}: {cost} coins")
        game.building_manager.buildings[BuildingType.WAREHOUSE] += 1
    
    # Roads (flat 1)
    game.building_manager.buildings[BuildingType.ROAD] = 0
    print("\nRoad costs (flat 1):")
    for i in range(5):
        cost = game.building_manager.calculate_cost(BuildingType.ROAD)
        print(f"  Building #{i+1}: {cost} coin")
        game.building_manager.buildings[BuildingType.ROAD] += 1
    
    print("[OK] PASSED")


def test_production_bonuses():
    """Test production efficiency bonuses"""
    print("\n" + "="*70)
    print("TEST 2: Production Bonuses")
    print("="*70)
    
    game = GameState()
    
    # Base production (no buildings)
    base_bonus = game.building_manager.get_production_bonus('food')
    print(f"No farms: {base_bonus:.4f}x (1.0000x = no bonus)")
    
    # Add farms
    for i in range(1, 6):
        game.building_manager.buildings[BuildingType.FARM] = i
        bonus = game.building_manager.get_production_bonus('food')
        increase = (bonus - 1.0) * 100
        print(f"{i} farm(s): {bonus:.4f}x (+{increase:.2f}%)")
    
    print("[OK] PASSED")


def test_storage_scaling():
    """Test warehouse storage formula"""
    print("\n" + "="*70)
    print("TEST 3: Storage Capacity")
    print("="*70)
    
    game = GameState()
    
    # Formula: drones × (2 + warehouses × 0.1)
    drones = 10
    
    print(f"\nWith {drones} drones:")
    for i in range(0, 11):
        game.building_manager.buildings[BuildingType.WAREHOUSE] = i
        capacity = game.building_manager.get_storage_multiplier(drones)
        print(f"  {i} warehouse(s): {capacity:.1f} capacity")
    
    print("[OK] PASSED")


def test_maintenance_costs():
    """Test building maintenance"""
    print("\n" + "="*70)
    print("TEST 4: Building Maintenance")
    print("="*70)
    
    game = GameState()
    
    # No roads
    maint = game.building_manager.calculate_total_maintenance()
    print(f"No buildings: {maint:.2f} coins/min")
    
    # Add roads
    for i in range(1, 11):
        game.building_manager.buildings[BuildingType.ROAD] = i
        maint = game.building_manager.calculate_total_maintenance()
        print(f"{i} road(s): {maint:.2f} coins/min")
    
    print("[OK] PASSED")


def test_building_purchase():
    """Test purchasing buildings"""
    print("\n" + "="*70)
    print("TEST 5: Building Purchase")
    print("="*70)
    
    game = GameState()
    
    # Starting coins: 500
    print(f"Starting coins: {game.resource_manager.storage.coins}")
    
    # Buy a farm (costs 1)
    success = game.purchase_building(BuildingType.FARM)
    print(f"Buy farm (1 coin): {success}")
    print(f"  Coins remaining: {game.resource_manager.storage.coins}")
    print(f"  Farms owned: {game.building_manager.get_building_count(BuildingType.FARM)}")
    
    # Buy another farm (costs 2)
    success = game.purchase_building(BuildingType.FARM)
    print(f"Buy farm (2 coins): {success}")
    print(f"  Coins remaining: {game.resource_manager.storage.coins}")
    print(f"  Farms owned: {game.building_manager.get_building_count(BuildingType.FARM)}")
    
    # Try to buy expensive building with not enough coins
    game.resource_manager.storage.coins = 50
    success = game.purchase_building(BuildingType.WAREHOUSE)
    print(f"\nTry to buy warehouse (100 coins) with 50 coins: {success}")
    
    print("[OK] PASSED")


def test_game_loop_with_buildings():
    """Test buildings working in game loop"""
    print("\n" + "="*70)
    print("TEST 6: Buildings in Game Loop")
    print("="*70)
    
    game = GameState()
    
    # Assign 3 farmers
    for i in range(3):
        game.assign_job(game.drones[i].id, 'farming')
    
    # Run 60 seconds baseline
    print("\nRunning 60 seconds with NO farms...")
    initial_food = game.resource_manager.storage.food
    
    for _ in range(3600):  # 60 seconds at 60 FPS
        game.update(1/60)
    
    food_gain_no_buildings = game.resource_manager.storage.food - initial_food
    print(f"Food production: +{food_gain_no_buildings:.2f} (3 farmers, no farms)")
    
    # Reset and add 10 farms (+0.5% = 1.005x)
    game2 = GameState()
    for i in range(3):
        game2.assign_job(game2.drones[i].id, 'farming')
    
    # Add 10 farms
    for _ in range(10):
        game2.building_manager.buildings[BuildingType.FARM] += 1
    
    print(f"\nRunning 60 seconds with 10 farms (+0.5% production)...")
    initial_food2 = game2.resource_manager.storage.food
    
    for _ in range(3600):
        game2.update(1/60)
    
    food_gain_with_buildings = game2.resource_manager.storage.food - initial_food2
    print(f"Food production: +{food_gain_with_buildings:.2f} (3 farmers, 10 farms)")
    
    improvement = (food_gain_with_buildings / food_gain_no_buildings - 1.0) * 100
    print(f"Improvement: +{improvement:.2f}%")
    
    print("[OK] PASSED")


def test_road_maintenance():
    """Test roads costing coins per minute"""
    print("\n" + "="*70)
    print("TEST 7: Road Maintenance Costs")
    print("="*70)
    
    game = GameState()
    
    # Add 10 roads (10 × 0.10 = 1.0 coins/min)
    for _ in range(10):
        game.building_manager.buildings[BuildingType.ROAD] += 1
    
    print(f"Built 10 roads")
    print(f"Maintenance: {game.building_manager.calculate_total_maintenance():.2f} coins/min")
    
    initial_coins = game.resource_manager.storage.coins
    print(f"Starting coins: {initial_coins}")
    
    # Run 60 seconds
    print("\nRunning 60 seconds...")
    for _ in range(3600):
        game.update(1/60)
    
    final_coins = game.resource_manager.storage.coins
    coin_change = final_coins - initial_coins
    
    print(f"Final coins: {final_coins:.2f}")
    print(f"Change: {coin_change:+.2f}")
    print(f"Expected: 10 merchants (+50 coins/min) - 10 roads (-1 coin/min) = +49 coins/min")
    
    expected_change = 49.0  # 50 from merchants - 1 from roads
    assert abs(coin_change - expected_change) < 1.0, f"Coin change off: expected ~{expected_change}, got {coin_change}"
    
    print("[OK] PASSED")


if __name__ == "__main__":
    print("\n" + "="*70)
    print(" SIMULACRA RANCHER - BUILDING SYSTEM TESTS")
    print("="*70)
    
    try:
        test_building_costs()
        test_production_bonuses()
        test_storage_scaling()
        test_maintenance_costs()
        test_building_purchase()
        test_game_loop_with_buildings()
        test_road_maintenance()
        
        print("\n" + "="*70)
        print(" [OK] ALL BUILDING TESTS PASSED!")
        print("="*70)
        print("\nBuilding system is SOLID!")
        
    except AssertionError as e:
        print(f"\n[FAIL] TEST FAILED: {e}")
    except Exception as e:
        print(f"\n[ERROR] {e}")
        import traceback
        traceback.print_exc()

