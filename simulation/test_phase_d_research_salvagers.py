"""
Phase D Research Salvagers Test
Tests auto-gathering job that unlocks after Salvage Research
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
import time


def test_salvagers_unlock():
    """Test that Salvage Research unlocks Research Salvagers"""
    print("\n[TEST 1] Research Salvagers Unlock")
    game = GameState()
    
    # Initially locked
    assert not game.research_salvagers_manager.is_unlocked(), "Research Salvagers should be locked initially"
    
    # Unlock manually (simulating Salvage Research completion)
    game.research_salvagers_manager.unlock_salvagers()
    assert game.research_salvagers_manager.is_unlocked(), "Research Salvagers should be unlocked"
    
    print("  [OK] Research Salvagers unlock works")
    return True


def test_auto_gathering_toggle():
    """Test enabling/disabling auto-gathering"""
    print("\n[TEST 2] Auto-Gathering Toggle")
    game = GameState()
    game.research_salvagers_manager.unlock_salvagers()
    
    # Get a researcher
    researcher = game._get_alive_drones()[0]
    researcher.current_job = "research"
    
    # Initially not auto-gathering
    assert not game.research_salvagers_manager.is_auto_gathering(researcher.id), "Should not be auto-gathering initially"
    
    # Enable auto-gathering
    success, message = game.set_research_salvagers_auto_gathering([researcher.id], True)
    assert success, f"Should enable auto-gathering: {message}"
    assert game.research_salvagers_manager.is_auto_gathering(researcher.id), "Should be auto-gathering"
    
    # Disable auto-gathering
    success, message = game.set_research_salvagers_auto_gathering([researcher.id], False)
    assert success, f"Should disable auto-gathering: {message}"
    assert not game.research_salvagers_manager.is_auto_gathering(researcher.id), "Should not be auto-gathering"
    
    print("  [OK] Auto-gathering toggle works")
    return True


def test_auto_gathering_resources():
    """Test that auto-gathering produces resources"""
    print("\n[TEST 3] Auto-Gathering Resources")
    game = GameState()
    game.research_salvagers_manager.unlock_salvagers()
    
    # Add dead drones to graveyard
    from game_systems.drone import Drone
    for i in range(10):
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
    
    # Set to research job
    for r in researchers:
        r.current_job = "research"
    
    # Enable auto-gathering
    success, message = game.set_research_salvagers_auto_gathering(researcher_ids, True)
    assert success, f"Should enable auto-gathering: {message}"
    
    # Get initial resources
    initial_cycles = game.resource_manager.storage.cycles
    initial_bitcoins = game.resource_manager.storage.bitcoins
    initial_silicon = game.resource_manager.storage.silicon
    
    # Run for 60 seconds (1 minute)
    for i in range(60 * 60):  # 60 FPS
        game.update(1.0 / 60.0)
    
    # Check resources increased
    final_cycles = game.resource_manager.storage.cycles
    final_bitcoins = game.resource_manager.storage.bitcoins
    final_silicon = game.resource_manager.storage.silicon
    
    # Resources should increase (cycles might decrease due to consumption, but bitcoins/silicon should increase)
    assert final_bitcoins > initial_bitcoins, f"Bitcoins should increase: {initial_bitcoins} -> {final_bitcoins}"
    assert final_silicon > initial_silicon, f"Silicon should increase: {initial_silicon} -> {final_silicon}"
    
    print(f"  [OK] Auto-gathering works: +{final_bitcoins - initial_bitcoins:.1f} bitcoins, "
          f"+{final_silicon - initial_silicon:.1f} silicon")
    return True


def run_all_tests():
    """Run all Phase D tests"""
    print("=" * 60)
    print("PHASE D RESEARCH SALVAGERS TEST")
    print("=" * 60)
    
    tests = [
        test_salvagers_unlock,
        test_auto_gathering_toggle,
        test_auto_gathering_resources,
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
        print("\n[SUCCESS] ALL TESTS PASSED - Phase D is complete!")
        return True
    else:
        print(f"\n[FAILED] {failed} TEST(S) FAILED")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

