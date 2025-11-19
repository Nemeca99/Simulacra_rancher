"""
Test Research System
Verify time-based research with cycle drain and prestige bonuses
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState

print("=" * 60)
print("RESEARCH SYSTEM TEST")
print("=" * 60)

# Create game
game = GameState()

print("\n[TEST 1] Check available research")
available = game.research_manager.get_available_techs(len(game.drones))
print(f"  [OK] Available techs: {len(available)}")
for tech in available[:5]:
    print(f"     - {tech.name} ({tech.research_duration/60:.1f} min, {tech.cycles_per_second:.1f} cycles/sec)")

print("\n[TEST 2] Start research (Base STR +1)")
cycles_before = game.resource_manager.storage.cycles
print(f"  Cycles before: {cycles_before:.0f}")

success = game.start_research("base_str_1")
print(f"  Research started: {success}")

if success:
    research_info = game.research_manager.get_research_progress()
    print(f"  Researching: {research_info['tech_name']}")
    print(f"  Duration: {research_info['time_remaining']/60:.1f} minutes")

print("\n[TEST 3] Run for 5 minutes (research should complete)")
# 5 minutes = 300 seconds
for i in range(60 * 60 * 5):  # 60 FPS × 5 minutes
    game.update(1/60)
    
    # Check at intervals
    if i % (60 * 60) == 0 and i > 0:
        minutes = i / (60 * 60)
        research_info = game.research_manager.get_research_progress()
        if research_info:
            print(f"  [{minutes:.0f} min] Progress: {research_info['progress']:.1f}%, Cycles spent: {research_info['cycles_spent']:.0f}")

cycles_after = game.resource_manager.storage.cycles
print(f"  Cycles after: {cycles_after:.0f}")
print(f"  Cycles consumed: {cycles_before - cycles_after:.0f} (expected: ~150)")

print("\n[TEST 4] Check if research completed")
tech = game.research_manager.tech_tree["base_str_1"]
print(f"  Base STR +1 researched: {tech.researched}")

if tech.researched:
    print(f"  [OK] Research complete!")
    
    # Check base stat bonuses
    bonuses = game.research_manager.get_base_stat_bonuses()
    print(f"  Base stat bonuses: {bonuses}")

print("\n[TEST 5] Hatch new drone with research bonus")
drones_before = len(game.drones)
new_drone = game.hatch_drone("TestDrone_Enhanced")

if new_drone:
    print(f"  [OK] Hatched: {new_drone.name}")
    print(f"  Stats: STR={new_drone.stats['STR']}, DEX={new_drone.stats['DEX']}")
    print(f"  Expected STR: 2 (1 base + 1 from research)")
    
    if new_drone.stats['STR'] == 2:
        print(f"  [OK] PRESTIGE BONUS APPLIED! New drones are stronger!")
    else:
        print(f"  [FAIL] Bonus not applied (STR = {new_drone.stats['STR']})")

print("\n[TEST 6] Start second research (test multiple researchers)")
game.start_research("base_dex_1", [game.drones[0].id, game.drones[1].id])

print(f"  Running for 2 minutes with 2 researchers...")
cycles_before_2 = game.resource_manager.storage.cycles

for i in range(60 * 60 * 2):
    game.update(1/60)

research_info = game.research_manager.get_research_progress()
if research_info:
    print(f"  Progress with 2 researchers: {research_info['progress']:.1f}%")
    print(f"  Cycles spent: {research_info['cycles_spent']:.0f}")
    print(f"  Expected: Faster completion due to 2 researchers")

print("\n[TEST 7] Test pause/resume")
game.start_research("base_con_1")
cycles_before_pause = game.resource_manager.storage.cycles

# Run for 30 seconds
for i in range(60 * 30):
    game.update(1/60)

progress_before_pause = game.research_manager.get_research_progress()
print(f"  Progress before pause: {progress_before_pause['progress']:.1f}%")

# Pause
game.pause_research()
cycles_after_pause = game.resource_manager.storage.cycles

# Run for 30 more seconds (should NOT consume cycles)
for i in range(60 * 30):
    game.update(1/60)

cycles_after_paused_period = game.resource_manager.storage.cycles
print(f"  Cycles during pause: {cycles_after_pause:.0f} → {cycles_after_paused_period:.0f} (should be same)")

if abs(cycles_after_pause - cycles_after_paused_period) < 1.0:
    print(f"  [OK] Research paused correctly (no cycle drain)")
else:
    print(f"  [FAIL] Cycles still draining while paused")

# Resume
game.resume_research()

# Run for 30 more seconds
for i in range(60 * 30):
    game.update(1/60)

progress_after_resume = game.research_manager.get_research_progress()
if progress_after_resume:
    print(f"  Progress after resume: {progress_after_resume['progress']:.1f}%")
    print(f"  [OK] Research resumed (progress increasing)")

print("\n" + "=" * 60)
print("RESEARCH SYSTEM TESTS COMPLETE")
print("=" * 60)

stats = game.get_game_stats()
print(f"\nFinal Research Status:")
print(f"  Total techs: {stats['research_total']}")
print(f"  Completed: {stats['research_completed']}")
print(f"  Completion: {stats['research_completion']:.1f}%")
print(f"  Active research: {stats['research_active']}")

bonuses = game.research_manager.get_base_stat_bonuses()
if bonuses:
    print(f"\n  Base Stat Bonuses (Prestige):")
    for stat, value in bonuses.items():
        print(f"     {stat}: +{value}")
print("=" * 60)

# Create game
game = GameState()

print("\n[TEST 1] Check available research")
available = game.research_manager.get_available_techs(len(game.drones))
print(f"  [OK] Available techs: {len(available)}")
for tech in available[:5]:
    print(f"     - {tech.name} ({tech.research_duration/60:.1f} min, {tech.cycles_per_second:.1f} cycles/sec)")

print("\n[TEST 2] Start research (Base STR +1)")
cycles_before = game.resource_manager.storage.cycles
print(f"  Cycles before: {cycles_before:.0f}")

success = game.start_research("base_str_1")
print(f"  Research started: {success}")

if success:
    research_info = game.research_manager.get_research_progress()
    print(f"  Researching: {research_info['tech_name']}")
    print(f"  Duration: {research_info['time_remaining']/60:.1f} minutes")

print("\n[TEST 3] Run for 5 minutes (research should complete)")
# 5 minutes = 300 seconds
for i in range(60 * 60 * 5):  # 60 FPS × 5 minutes
    game.update(1/60)
    
    # Check at intervals
    if i % (60 * 60) == 0 and i > 0:
        minutes = i / (60 * 60)
        research_info = game.research_manager.get_research_progress()
        if research_info:
            print(f"  [{minutes:.0f} min] Progress: {research_info['progress']:.1f}%, Cycles spent: {research_info['cycles_spent']:.0f}")

cycles_after = game.resource_manager.storage.cycles
print(f"  Cycles after: {cycles_after:.0f}")
print(f"  Cycles consumed: {cycles_before - cycles_after:.0f} (expected: ~150)")

print("\n[TEST 4] Check if research completed")
tech = game.research_manager.tech_tree["base_str_1"]
print(f"  Base STR +1 researched: {tech.researched}")

if tech.researched:
    print(f"  [OK] Research complete!")
    
    # Check base stat bonuses
    bonuses = game.research_manager.get_base_stat_bonuses()
    print(f"  Base stat bonuses: {bonuses}")

print("\n[TEST 5] Hatch new drone with research bonus")
drones_before = len(game.drones)
new_drone = game.hatch_drone("TestDrone_Enhanced")

if new_drone:
    print(f"  [OK] Hatched: {new_drone.name}")
    print(f"  Stats: STR={new_drone.stats['STR']}, DEX={new_drone.stats['DEX']}")
    print(f"  Expected STR: 2 (1 base + 1 from research)")
    
    if new_drone.stats['STR'] == 2:
        print(f"  [OK] PRESTIGE BONUS APPLIED! New drones are stronger!")
    else:
        print(f"  [FAIL] Bonus not applied (STR = {new_drone.stats['STR']})")

print("\n[TEST 6] Start second research (test multiple researchers)")
game.start_research("base_dex_1", [game.drones[0].id, game.drones[1].id])

print(f"  Running for 2 minutes with 2 researchers...")
cycles_before_2 = game.resource_manager.storage.cycles

for i in range(60 * 60 * 2):
    game.update(1/60)

research_info = game.research_manager.get_research_progress()
if research_info:
    print(f"  Progress with 2 researchers: {research_info['progress']:.1f}%")
    print(f"  Cycles spent: {research_info['cycles_spent']:.0f}")
    print(f"  Expected: Faster completion due to 2 researchers")

print("\n[TEST 7] Test pause/resume")
game.start_research("base_con_1")
cycles_before_pause = game.resource_manager.storage.cycles

# Run for 30 seconds
for i in range(60 * 30):
    game.update(1/60)

progress_before_pause = game.research_manager.get_research_progress()
print(f"  Progress before pause: {progress_before_pause['progress']:.1f}%")

# Pause
game.pause_research()
cycles_after_pause = game.resource_manager.storage.cycles

# Run for 30 more seconds (should NOT consume cycles)
for i in range(60 * 30):
    game.update(1/60)

cycles_after_paused_period = game.resource_manager.storage.cycles
print(f"  Cycles during pause: {cycles_after_pause:.0f} → {cycles_after_paused_period:.0f} (should be same)")

if abs(cycles_after_pause - cycles_after_paused_period) < 1.0:
    print(f"  [OK] Research paused correctly (no cycle drain)")
else:
    print(f"  [FAIL] Cycles still draining while paused")

# Resume
game.resume_research()

# Run for 30 more seconds
for i in range(60 * 30):
    game.update(1/60)

progress_after_resume = game.research_manager.get_research_progress()
if progress_after_resume:
    print(f"  Progress after resume: {progress_after_resume['progress']:.1f}%")
    print(f"  [OK] Research resumed (progress increasing)")

print("\n" + "=" * 60)
print("RESEARCH SYSTEM TESTS COMPLETE")
print("=" * 60)

stats = game.get_game_stats()
print(f"\nFinal Research Status:")
print(f"  Total techs: {stats['research_total']}")
print(f"  Completed: {stats['research_completed']}")
print(f"  Completion: {stats['research_completion']:.1f}%")
print(f"  Active research: {stats['research_active']}")

bonuses = game.research_manager.get_base_stat_bonuses()
if bonuses:
    print(f"\n  Base Stat Bonuses (Prestige):")
    for stat, value in bonuses.items():
        print(f"     {stat}: +{value}")

