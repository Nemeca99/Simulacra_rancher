"""
Phase C Salvage Research Test
Tests manual salvage operations
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
import time


def test_salvage_unlock():
    """Test that Salvage Research unlocks salvage system"""
    print("\n[TEST 1] Salvage Unlock")
    game = GameState()
    
    # Initially locked
    assert not game.salvage_manager.is_unlocked(), "Salvage should be locked initially"
    
    # Unlock manually (simulating research completion)
    game.salvage_manager.unlock_salvage()
    assert game.salvage_manager.is_unlocked(), "Salvage should be unlocked"
    
    print("  [OK] Salvage unlock works")
    return True


def test_salvage_start():
    """Test starting a salvage operation"""
    print("\n[TEST 2] Start Salvage")
    game = GameState()
    game.salvage_manager.unlock_salvage()
    
    # Add some dead drones to graveyard
    from game_systems.drone import Drone
    dead_drone = Drone(
        id="test_dead",
        name="TestDead",
        stats={"STR": 1, "DEX": 1, "CON": 1, "INT": 1, "WIS": 1, "CHA": 1},
        hp=0,
        max_hp=10
    )
    dead_drone.is_alive = False
    game.graveyard_manager.add_dead_drone(dead_drone)
    
    # Get a researcher
    researcher = game._get_alive_drones()[0]
    researcher.current_job = "research"
    
    # Start salvage
    success, message = game.start_salvage([researcher.id])
    assert success, f"Salvage should start: {message}"
    assert game.salvage_manager.active_salvage is not None, "Active salvage should exist"
    
    print("  [OK] Salvage start works")
    return True


def test_salvage_completion():
    """Test salvage operation completion"""
    print("\n[TEST 3] Salvage Completion")
    game = GameState()
    game.salvage_manager.unlock_salvage()
    
    # Add dead drones
    from game_systems.drone import Drone
    for i in range(5):
        dead = Drone(
            id=f"dead_{i}",
            name=f"Dead{i}",
            stats={"STR": 1, "DEX": 1, "CON": 1, "INT": 1, "WIS": 1, "CHA": 1},
            hp=0,
            max_hp=10
        )
        dead.is_alive = False
        game.graveyard_manager.add_dead_drone(dead)
    
    # Get researchers
    researchers = game._get_alive_drones()[:3]
    researcher_ids = [r.id for r in researchers]
    
    # Start salvage
    success, message = game.start_salvage(researcher_ids)
    assert success, f"Salvage should start: {message}"
    
    # Get initial resources
    initial_cycles = game.resource_manager.storage.cycles
    initial_bitcoins = game.resource_manager.storage.bitcoins
    initial_silicon = game.resource_manager.storage.silicon
    
    # Fast-forward 24 hours (86400 seconds)
    # With 3 researchers: speed_mult = 1.0 + (2 * 0.5) = 2.0x
    # So 24 hours = 43200 seconds of game time
    for i in range(int(43200 * 60)):  # 60 FPS
        game.update(1.0 / 60.0)
        if game.salvage_manager.active_salvage is None:
            break
    
    # Check resources increased
    final_cycles = game.resource_manager.storage.cycles
    final_bitcoins = game.resource_manager.storage.bitcoins
    final_silicon = game.resource_manager.storage.silicon
    
    assert game.salvage_manager.active_salvage is None, "Salvage should be complete"
    # Note: Cycles might decrease due to consumption, but bitcoins and silicon should increase
    # Check that at least bitcoins and silicon increased (cycles might be consumed by drones)
    assert final_bitcoins > initial_bitcoins, f"Bitcoins should increase: {initial_bitcoins} -> {final_bitcoins}"
    assert final_silicon > initial_silicon, f"Silicon should increase: {initial_silicon} -> {final_silicon}"
    
    print(f"  [OK] Salvage completed: +{final_cycles - initial_cycles:.1f} cycles, "
          f"+{final_bitcoins - initial_bitcoins:.1f} bitcoins, "
          f"+{final_silicon - initial_silicon:.1f} silicon")
    return True


def run_all_tests():
    """Run all Phase C tests"""
    print("=" * 60)
    print("PHASE C SALVAGE RESEARCH TEST")
    print("=" * 60)
    
    tests = [
        test_salvage_unlock,
        test_salvage_start,
        test_salvage_completion,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            failed += 1
            print(f"  X {test.__name__} FAILED: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed == 0:
        print("\n[SUCCESS] ALL TESTS PASSED - Phase C is complete!")
        return True
    else:
        print(f"\n[FAILED] {failed} TEST(S) FAILED")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

