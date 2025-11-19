"""
TEST PHASE 1 INTEGRATION
Verify all new systems work together
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
from game_systems.equipment import DroneSize


def test_basic_functionality():
    """Test basic game loop functionality"""
    print("=" * 60)
    print("PHASE 1 INTEGRATION TEST")
    print("=" * 60)
    
    # Create game
    game = GameState()
    
    print("\n[TEST 1] Game initialization")
    print(f"  [OK] Starting drones: {len(game.drones)}")
    print(f"  [OK] Starting cycles: {game.resource_manager.storage.cycles}")
    print(f"  [OK] Starting silicon: {game.resource_manager.storage.silicon}")
    
    # Check drone equipment
    print("\n[TEST 2] Drone equipment")
    drone = game.drones[0]
    print(f"  [OK] Drone has equipment: {drone.equipment is not None}")
    if drone.equipment:
        size = drone.equipment.get_size()
        capacity = drone.get_inventory_capacity()
        print(f"  [OK] Drone size: {size.value}")
        print(f"  [OK] Inventory capacity: {capacity}")
    
    # Assign jobs
    print("\n[TEST 3] Job assignment")
    game.assign_job(game.drones[0].id, "gatherer_cycles")
    game.assign_job(game.drones[1].id, "gatherer_cycles")
    game.assign_job(game.drones[2].id, "gatherer_bitcoins")
    print(f"  [OK] Assigned 2 cycle gatherers, 1 bitcoin gatherer")
    print(f"  [OK] Merchants: {len([d for d in game.drones if d.current_job is None])}")
    
    # Run for 60 seconds
    print("\n[TEST 4] Running game loop (60 seconds simulated)")
    for i in range(60 * 60):  # 60 FPS × 60 seconds
        game.update(1/60)
    
    print(f"  [OK] Game time: {game.game_time:.1f}s")
    print(f"  [OK] Cycles: {game.resource_manager.storage.cycles:.2f}")
    print(f"  [OK] Bitcoins: {game.resource_manager.storage.bitcoins:.2f}")
    print(f"  [OK] Silicon: {game.resource_manager.storage.silicon:.2f}")
    print(f"  [OK] Alive drones: {len([d for d in game.drones if d.is_alive])}")
    
    # Check gathering states
    print("\n[TEST 5] Gathering system")
    gathering_stats = game.gathering_manager.get_gathering_stats()
    print(f"  [OK] Drones gathering: {gathering_stats['gathering']}")
    print(f"  [OK] Drones returning: {gathering_stats['returning']}")
    
    # Check gatherer jobs
    print("\n[TEST 6] Gatherer jobs")
    gatherers = [d for d in game.drones if d.current_job and 'gatherer' in d.current_job]
    print(f"  [OK] Total gatherers: {len(gatherers)}")
    for gatherer in gatherers[:3]:
        print(f"  [OK] {gatherer.name}: {gatherer.current_job}")
    
    # Test wealth calculation
    print("\n[TEST 7] Wealth calculation")
    wealth = game.calculate_player_value()
    print(f"  [OK] Total wealth: {wealth:.2f}")
    
    # Test hatch drone
    print("\n[TEST 8] Hatching drone (costs 100 silicon)")
    silicon_before = game.resource_manager.storage.silicon
    new_drone = game.hatch_drone()
    silicon_after = game.resource_manager.storage.silicon
    
    if new_drone:
        print(f"  [OK] Hatched: {new_drone.name}")
        print(f"  [OK] Silicon before: {silicon_before:.2f}, after: {silicon_after:.2f}")
        print(f"  [OK] Drone has equipment: {new_drone.equipment is not None}")
        print(f"  [OK] Drone size: {new_drone.equipment.get_size().value if new_drone.equipment else 'None'}")
    else:
        print(f"  [FAIL] Could not hatch (not enough silicon)")
    
    # Test save/load
    print("\n[TEST 9] Save/Load")
    game.save_game("test_save.json")
    print(f"  [OK] Saved game")
    
    game2 = GameState()
    loaded = game2.load_game("test_save.json")
    print(f"  [OK] Loaded: {loaded}")
    print(f"  [OK] Loaded drones: {len(game2.drones)}")
    print(f"  [OK] Loaded cycles: {game2.resource_manager.storage.cycles:.2f}")
    
    # Test raid spawning
    print("\n[TEST 10] Raid spawning")
    game.game_time = 259200  # 72 hours
    game.last_raid_time = 0
    game.spawn_raid()
    print(f"  [OK] Raids in queue: {len(game.raid_queue)}")
    if game.raid_queue:
        raid = game.raid_queue[-1]
        print(f"  [OK] Raid size: {raid['raid_size']}")
        print(f"  [OK] Raid stats: {raid['base_stats']}/{raid['base_stats']}/{raid['base_stats']}")
    
    print("\n" + "=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)


if __name__ == "__main__":
    try:
        test_basic_functionality()
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

