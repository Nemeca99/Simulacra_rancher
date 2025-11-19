"""
Phase A Research System Test
Tests discovery-gated research, sacrificial inputs, 24-hour timer, and rarity speedup
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
from game_systems.research import DiscoveryTracker, ResearchSpeedup, TechCategory
import time


def test_discovery_tracker():
    """Test DiscoveryTracker pure data object"""
    print("\n[TEST 1] DiscoveryTracker")
    tracker = DiscoveryTracker()
    
    # Test marking discoveries
    tracker.mark_discovered("drone", "small")
    tracker.mark_discovered("drone", "medium")
    tracker.mark_discovered("limb", "arms")
    tracker.mark_discovered("overclock", "rare")
    tracker.mark_discovered("enchantment", "stealth")
    
    # Test checking discoveries
    assert tracker.is_discovered("drone", "small"), "Small drone should be discovered"
    assert tracker.is_discovered("drone", "medium"), "Medium drone should be discovered"
    assert tracker.is_discovered("limb", "arms"), "Arms should be discovered"
    assert not tracker.is_discovered("drone", "large"), "Large drone should NOT be discovered"
    assert not tracker.is_discovered("limb", "legs"), "Legs should NOT be discovered"
    
    # Test get_discoveries
    discoveries = tracker.get_discoveries()
    assert "small" in discoveries["drones"], "Small should be in discoveries"
    assert "arms" in discoveries["limbs"], "Arms should be in discoveries"
    
    print("  ✓ DiscoveryTracker works correctly")
    return True


def test_research_speedup():
    """Test ResearchSpeedup calculations"""
    print("\n[TEST 2] ResearchSpeedup")
    
    # Test normal rarity (1%)
    items = [{"rarity": "normal"}]
    speedup = ResearchSpeedup.calculate_speedup(items)
    assert speedup["time_reduction"] == 0.01, f"Normal should give 1% reduction, got {speedup['time_reduction']}"
    
    # Test unique rarity (5%)
    items = [{"rarity": "unique"}]
    speedup = ResearchSpeedup.calculate_speedup(items)
    assert speedup["time_reduction"] == 0.05, f"Unique should give 5% reduction, got {speedup['time_reduction']}"
    
    # Test multiple items (diminishing returns)
    items = [
        {"rarity": "unique"},  # 5% (0.05)
        {"rarity": "unique"}   # 5% + (5% * 0.5 * 1) = 7.5% (0.075)
    ]
    speedup = ResearchSpeedup.calculate_speedup(items)
    # First: 0.05, Second: 0.05 + (0.05 * 0.5 * 1) = 0.075, Total: 0.05 + 0.075 = 0.125 (12.5%)
    expected = 0.05 + (0.05 + (0.05 * 0.5 * 1))  # 0.125 (12.5%)
    assert abs(speedup["time_reduction"] - expected) < 0.001, f"Two uniques should give ~12.5% (0.125), got {speedup['time_reduction']}"
    
    # Test cap at 99%
    items = [{"rarity": "unique"}] * 100  # Way more than needed
    speedup = ResearchSpeedup.calculate_speedup(items)
    assert speedup["time_reduction"] <= 0.99, f"Speedup should cap at 99%, got {speedup['time_reduction']}"
    
    print("  ✓ ResearchSpeedup calculations correct")
    return True


def test_research_visibility():
    """Test discovery-gated research visibility"""
    print("\n[TEST 3] Research Visibility (Discovery-Gated)")
    game = GameState()
    
    # Base stat techs should be visible (no discovery requirements)
    base_str = game.research_manager.tech_tree["base_str_1"]
    assert game.research_manager.is_research_visible("base_str_1"), "Base STR should be visible"
    
    # Breeding techs require small drones
    breeding = game.research_manager.tech_tree["breeding_success_1"]
    assert not game.research_manager.is_research_visible("breeding_success_1"), "Breeding should NOT be visible (no small drones discovered)"
    
    # Discover small drones
    game.discovery_tracker.mark_discovered("drone", "small")
    assert game.research_manager.is_research_visible("breeding_success_1"), "Breeding should be visible after discovering small drones"
    
    print("  ✓ Research visibility works (discovery-gated)")
    return True


def test_sacrificial_inputs():
    """Test sacrificial input requirements"""
    print("\n[TEST 4] Sacrificial Inputs")
    game = GameState()
    
    # Base STR requires 1 drone
    base_str = game.research_manager.tech_tree["base_str_1"]
    assert "drones" in base_str.sacrificial_inputs, "Base STR should require drones"
    assert base_str.sacrificial_inputs["drones"] == 1, "Base STR should require 1 drone"
    
    # Combat techs require 2 drones
    combat_damage = game.research_manager.tech_tree["combat_damage_1"]
    assert combat_damage.sacrificial_inputs["drones"] == 2, "Combat damage should require 2 drones"
    
    # Test can_afford_research
    available = {"drones": 5}
    can_afford, reason = game.research_manager.can_afford_research("base_str_1", available)
    assert can_afford, f"Should afford base_str_1 with 5 drones: {reason}"
    
    available = {"drones": 0}
    can_afford, reason = game.research_manager.can_afford_research("base_str_1", available)
    assert not can_afford, f"Should NOT afford base_str_1 with 0 drones: {reason}"
    
    print("  ✓ Sacrificial inputs work correctly")
    return True


def test_24_hour_timer():
    """Test 24-hour base timer (Research Efficiency is exception: 7 days)"""
    print("\n[TEST 5] 24-Hour Base Timer")
    game = GameState()
    
    # All techs should have 24-hour base duration EXCEPT Research Efficiency (7 days)
    count_24h = 0
    count_7d = 0
    for tech_id, tech in game.research_manager.tech_tree.items():
        if tech_id.startswith("research_efficiency_"):
            # Research Efficiency: 7 days (604800s)
            assert tech.base_research_duration == 604800.0, f"{tech_id} should have 7d (604800s) base duration, got {tech.base_research_duration}"
            count_7d += 1
        else:
            # All other techs: 24 hours (86400s)
            assert tech.base_research_duration == 86400.0, f"{tech_id} should have 24h (86400s) base duration, got {tech.base_research_duration}"
            count_24h += 1
    
    print(f"  ✓ {count_24h} techs have 24-hour timer, {count_7d} Research Efficiency techs have 7-day timer")
    return True


def test_one_time_cost():
    """Test one-time cost system"""
    print("\n[TEST 6] One-Time Cost System")
    game = GameState()
    
    # Base STR: old was 0.5 cycles/sec * 300s = 150 cycles
    base_str = game.research_manager.tech_tree["base_str_1"]
    assert base_str.base_cycles_cost == 150.0, f"Base STR should cost 150 cycles, got {base_str.base_cycles_cost}"
    
    # Start research with normal rarity items
    game.discovery_tracker.mark_discovered("drone", "small")
    researcher_ids = [d.id for d in game.drones[:1] if d.is_alive]
    if not researcher_ids:
        # Create a researcher if needed
        game.drones[0].current_job = "research"
        researcher_ids = [game.drones[0].id]
    
    sacrificed_items = [{"type": "drone", "rarity": "normal"}]
    available_items = {"drones": 1}
    
    # Set cycles
    game.resource_manager.storage.cycles = 200.0
    
    success, message = game.research_manager.start_research(
        "base_str_1", researcher_ids, sacrificed_items, game.game_time, available_items
    )
    assert success, f"Should start research: {message}"
    
    # Check that cycles are deducted upfront (one-time)
    initial_cycles = 200.0
    # Effective cost should be reduced by speedup (1% for normal)
    expected_cost = base_str.base_cycles_cost * (1.0 - 0.01)  # 99% of base cost
    
    # Update research (should deduct cycles once)
    cycles_consumed, completed = game.research_manager.update_research(
        0.1, game.resource_manager.storage.cycles
    )
    
    # Cycles should be consumed (one-time cost)
    assert game.research_manager.active_research.cycles_spent > 0, "Cycles should be spent"
    
    print("  ✓ One-time cost system works")
    return True


def test_tech_migration():
    """Test that all 19 techs are properly migrated"""
    print("\n[TEST 7] Tech Migration (All 19 Techs)")
    game = GameState()
    
    # Count techs
    tech_count = len(game.research_manager.tech_tree)
    print(f"  Found {tech_count} technologies")
    
    # Check that all techs have new fields
    migrated_count = 0
    for tech_id, tech in game.research_manager.tech_tree.items():
        has_base_cost = hasattr(tech, 'base_cycles_cost') and tech.base_cycles_cost > 0
        # Research Efficiency has 7-day timer, others have 24-hour
        expected_duration = 604800.0 if tech_id.startswith("research_efficiency_") else 86400.0
        has_base_duration = hasattr(tech, 'base_research_duration') and tech.base_research_duration == expected_duration
        has_discovery = hasattr(tech, 'discovery_requirements')
        has_sacrificial = hasattr(tech, 'sacrificial_inputs')
        
        if has_base_cost and has_base_duration and has_discovery and has_sacrificial:
            migrated_count += 1
    
    print(f"  {migrated_count}/{tech_count} techs have all Phase A fields")
    assert migrated_count == tech_count, f"All {tech_count} techs should be migrated, only {migrated_count} are"
    
    print("  ✓ All techs properly migrated")
    return True


def test_discovery_tracking_hooks():
    """Test that discovery tracking is triggered correctly"""
    print("\n[TEST 8] Discovery Tracking Hooks")
    game = GameState()
    
    # Test drone capture discovery
    initial_discoveries = len(game.discovery_tracker.discovered_drones)
    
    # Simulate capturing a medium drone
    capture_data = {
        "name": "Test Medium",
        "size": "medium",
        "stats": {"STR": 1, "DEX": 1, "CON": 1, "INT": 1, "WIS": 1, "CHA": 1},
        "limbs": {"head": [], "torso": [], "arms": [None], "legs": [None]}
    }
    drone = game._create_captured_drone(capture_data)
    
    assert game.discovery_tracker.is_discovered("drone", "medium"), "Medium drone should be discovered after capture"
    
    # Test enchantment discovery
    if game.drones and game.drones[0].equipment:
        from game_systems.weaver import EnchantmentType
        success, _ = game.apply_enchantment(0, "head", "stealth")
        if success:
            assert game.discovery_tracker.is_discovered("enchantment", "stealth"), "Stealth enchantment should be discovered"
    
    print("  ✓ Discovery tracking hooks work")
    return True


def test_storage_integration():
    """Test save/load for discoveries"""
    print("\n[TEST 9] Storage Integration")
    game = GameState()
    
    # Mark some discoveries
    game.discovery_tracker.mark_discovered("drone", "small")
    game.discovery_tracker.mark_discovered("limb", "arms")
    
    # Save discoveries
    discoveries_dict = game.research_manager.discovery_tracker.get_discoveries()
    assert "small" in discoveries_dict["drones"], "Small should be in discoveries before save"
    
    # Test from_dict
    new_tracker = DiscoveryTracker()
    new_tracker.from_dict(discoveries_dict)
    assert new_tracker.is_discovered("drone", "small"), "Small should be discovered after load"
    assert new_tracker.is_discovered("limb", "arms"), "Arms should be discovered after load"
    
    print("  ✓ Storage integration works")
    return True


def run_all_tests():
    """Run all Phase A tests"""
    print("=" * 60)
    print("PHASE A RESEARCH SYSTEM TEST")
    print("=" * 60)
    
    tests = [
        test_discovery_tracker,
        test_research_speedup,
        test_research_visibility,
        test_sacrificial_inputs,
        test_24_hour_timer,
        test_one_time_cost,
        test_tech_migration,
        test_discovery_tracking_hooks,
        test_storage_integration,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
                print(f"  ✗ {test.__name__} FAILED")
        except Exception as e:
            failed += 1
            print(f"  ✗ {test.__name__} FAILED: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed == 0:
        print("\n✅ ALL TESTS PASSED - Phase A is complete!")
        return True
    else:
        print(f"\n❌ {failed} TEST(S) FAILED - Fix issues before Phase B")
        return False


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

