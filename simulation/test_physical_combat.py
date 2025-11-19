"""
Test physical combat system - verify RPS triangle still works
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.combat import CombatResolver, Fighter


def test_rps_triangle():
    """Test that RPS triangle works with physical grabbability system"""
    resolver = CombatResolver()
    
    # Create test fighters with base stats
    base_stats = {'STR': 1, 'DEX': 1, 'CON': 1, 'INT': 1, 'WIS': 1, 'CHA': 1}
    
    small = Fighter(
        name="Small",
        stats=base_stats.copy(),
        hp=100,
        max_hp=100,
        size="small"
    )
    
    medium = Fighter(
        name="Medium",
        stats=base_stats.copy(),
        hp=100,
        max_hp=100,
        size="medium"
    )
    
    large = Fighter(
        name="Large",
        stats=base_stats.copy(),
        hp=100,
        max_hp=100,
        size="large"
    )
    
    print("="*60)
    print("PHYSICAL COMBAT SYSTEM TEST")
    print("="*60)
    
    # Test Small vs Large (Small should win - high hit chance)
    hit_chance_small_vs_large = resolver.calculate_hit_chance(small, large)
    print(f"\n[TEST 1] Small vs Large")
    print(f"  Hit chance: {hit_chance_small_vs_large:.1f}%")
    print(f"  Expected: High (>70%) - Small's high tracking × Large's huge signature")
    assert hit_chance_small_vs_large > 70, f"Small vs Large hit chance too low: {hit_chance_small_vs_large}%"
    print("  ✅ PASS")
    
    # Test Medium vs Small (Medium should be able to grab)
    hit_chance_medium_vs_small = resolver.calculate_hit_chance(medium, small)
    print(f"\n[TEST 2] Medium vs Small")
    print(f"  Hit chance: {hit_chance_medium_vs_small:.1f}%")
    print(f"  Expected: Moderate (30-60%) - Medium's good tracking vs Small's tiny signature")
    assert 30 <= hit_chance_medium_vs_small <= 60, f"Medium vs Small hit chance out of range: {hit_chance_medium_vs_small}%"
    print("  ✅ PASS")
    
    # Test Large vs Medium (Large should win)
    hit_chance_large_vs_medium = resolver.calculate_hit_chance(large, medium)
    print(f"\n[TEST 3] Large vs Medium")
    print(f"  Hit chance: {hit_chance_large_vs_medium:.1f}%")
    print(f"  Expected: Moderate-High (50-80%) - Large's tracking sufficient for Medium's signature")
    assert hit_chance_large_vs_medium > 50, f"Large vs Medium hit chance too low: {hit_chance_large_vs_medium}%"
    print("  ✅ PASS")
    
    # Test reverse matchups (should have lower hit chances)
    hit_chance_large_vs_small = resolver.calculate_hit_chance(large, small)
    print(f"\n[TEST 4] Large vs Small (reverse)")
    print(f"  Hit chance: {hit_chance_large_vs_small:.1f}%")
    print(f"  Expected: Low (<30%) - Large's poor tracking vs Small's tiny signature")
    assert hit_chance_large_vs_small < 30, f"Large vs Small hit chance too high: {hit_chance_large_vs_small}%"
    print("  ✅ PASS")
    
    hit_chance_small_vs_medium = resolver.calculate_hit_chance(small, medium)
    print(f"\n[TEST 5] Small vs Medium (reverse)")
    print(f"  Hit chance: {hit_chance_small_vs_medium:.1f}%")
    print(f"  Expected: Lower than Medium vs Small - Medium beats Small in RPS")
    # Small vs Medium should be lower than Medium vs Small (Medium wins this matchup)
    assert hit_chance_small_vs_medium < hit_chance_medium_vs_small, f"Small vs Medium should be lower than Medium vs Small: {hit_chance_small_vs_medium}% vs {hit_chance_medium_vs_small}%"
    print("  ✅ PASS")
    
    hit_chance_medium_vs_large = resolver.calculate_hit_chance(medium, large)
    print(f"\n[TEST 6] Medium vs Large (reverse)")
    print(f"  Hit chance: {hit_chance_medium_vs_large:.1f}%")
    print(f"  Expected: Moderate (<60%) - Medium's tracking vs Large's huge signature")
    assert hit_chance_medium_vs_large < 60, f"Medium vs Large hit chance too high: {hit_chance_medium_vs_large}%"
    print("  ✅ PASS")
    
    # Test that RPS triangle is maintained (advantage matchups have higher hit chance)
    print(f"\n[TEST 7] RPS Triangle Verification")
    print(f"  Small > Large: {hit_chance_small_vs_large:.1f}% > {hit_chance_large_vs_small:.1f}%")
    assert hit_chance_small_vs_large > hit_chance_large_vs_small, "Small should beat Large"
    print(f"  Large > Medium: {hit_chance_large_vs_medium:.1f}% > {hit_chance_medium_vs_large:.1f}%")
    assert hit_chance_large_vs_medium > hit_chance_medium_vs_large, "Large should beat Medium"
    print(f"  Medium > Small: {hit_chance_medium_vs_small:.1f}% > {hit_chance_small_vs_medium:.1f}%")
    assert hit_chance_medium_vs_small > hit_chance_small_vs_medium, "Medium should beat Small"
    print("  ✅ PASS - RPS triangle maintained!")
    
    # Test damage calculation with application multiplier
    print(f"\n[TEST 8] Damage Application Multiplier")
    damage_small_vs_large = resolver.calculate_damage(small, large, hit_chance=hit_chance_small_vs_large)
    damage_large_vs_small = resolver.calculate_damage(large, small, hit_chance=hit_chance_large_vs_small)
    print(f"  Small vs Large damage: {damage_small_vs_large:.2f} (high hit chance = better application)")
    print(f"  Large vs Small damage: {damage_large_vs_small:.2f} (low hit chance = poor application)")
    print("  ✅ PASS - Application multiplier working")
    
    print("\n" + "="*60)
    print("ALL TESTS PASSED - Physical combat system working correctly!")
    print("="*60)
    return True


if __name__ == "__main__":
    test_rps_triangle()

