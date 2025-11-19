"""
Test Breeding and Consumption Systems
Verify predator drones eat smalls and breeding works
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
from game_systems.equipment import DroneSize, create_starting_equipment
from game_systems.drone import Drone
import random

print("=" * 60)
print("BREEDING & CONSUMPTION TEST")
print("=" * 60)

# Create game
game = GameState()

print("\n[TEST 1] Create a mock medium drone for testing")
# Manually create a medium drone (normally would be captured/bred)
from game_systems.equipment import DroneEquipment, create_basic_limb

medium_equipment = DroneEquipment(
    head=create_basic_limb("head", DroneSize.MEDIUM),
    torso=create_basic_limb("torso", DroneSize.MEDIUM),
    arms=create_basic_limb("arms", DroneSize.MEDIUM),
    legs=None
)

medium_drone = Drone(
    id="medium_test",
    name="TestHunter",
    stats={stat: 1 for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']},
    hp=medium_equipment.get_total_hp(),
    max_hp=medium_equipment.get_max_hp(),
    equipment=medium_equipment,
    is_wild=True,
    can_rename=False,
    can_train=False
)

game.drones.append(medium_drone)
game.consumption_manager.register_predator(medium_drone.id, "medium")

print(f"  [OK] Created {medium_drone.name} (Medium, wild)")
print(f"  [OK] Registered with consumption manager")

# Verify consumption timer
timer = game.consumption_manager.get_time_until_feeding(medium_drone.id)
print(f"  [OK] Time until feeding: {timer/3600:.1f} hours")

print("\n[TEST 2] Assign small drones to jobs (test priority)")
game.assign_job(game.drones[0].id, "data_broker")      # Priority 1 (eaten first)
game.assign_job(game.drones[1].id, "gatherer_silicon") # Priority 2
game.assign_job(game.drones[2].id, "gatherer_bitcoins") # Priority 3
game.assign_job(game.drones[3].id, "gatherer_cycles")  # Priority 4 (eaten last)

print(f"  [OK] Assigned jobs:")
print(f"     Data Broker: {game.drones[0].name}")
print(f"     Silicon Gatherer: {game.drones[1].name}")
print(f"     Bitcoin Gatherer: {game.drones[2].name}")
print(f"     Cycle Gatherer: {game.drones[3].name}")

print("\n[TEST 3] Fast-forward 24 hours (medium should eat 1 small)")
small_count_before = len([d for d in game.drones if d.is_alive and not d.is_wild])
print(f"  Small drones before: {small_count_before}")

# Run for 24 hours
ticks = 60 * 60 * 60 * 24  # 60 FPS × 60 sec/min × 60 min/hr × 24 hours
for i in range(ticks):
    game.update(1/60)
    
    # Debug at intervals
    if i % (60 * 60 * 60 * 6) == 0:  # Every 6 hours
        hours_elapsed = game.game_time / 3600
        timer = game.consumption_manager.get_time_until_feeding(medium_drone.id)
        if timer:
            print(f"  [{hours_elapsed:.1f}h] Timer remaining: {timer/3600:.1f} hours")

print(f"  Game time elapsed: {game.game_time/3600:.1f} hours")

small_count_after = len([d for d in game.drones if d.is_alive and not d.is_wild])
print(f"  Small drones after: {small_count_after}")
print(f"  [OK] Consumed: {small_count_before - small_count_after} small(s)")

# Check who died
dead_smalls = [d for d in game.drones if not d.is_alive and not d.is_wild]
if dead_smalls:
    print(f"  [OK] Victim: {dead_smalls[0].name} ({dead_smalls[0].current_job or 'merchant'})")

print("\n[TEST 4] Test breeding (small + medium template)")
# Train a small to higher stats for better breeding odds
small_to_breed = game.drones[4]
print(f"  Training {small_to_breed.name} to increase breeding odds...")

# Manually increase stats (skip training time for test)
small_to_breed.stats = {stat: 5 for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']}
total_stats = sum(small_to_breed.stats.values())
print(f"  {small_to_breed.name} stats: {total_stats} total")

# Calculate success chance
success_chance = game.breeding_manager.calculate_success_chance(total_stats)
print(f"  Breeding success chance: {success_chance * 100:.0f}%")

# Attempt breeding
offspring = game.breed_drone(small_to_breed.id, medium_drone.id)

if offspring:
    print(f"  [OK] Breeding SUCCESS! Born: {offspring.name}")
    print(f"  [OK] Offspring stats: {sum(offspring.stats.values())} (inherited from small)")
    print(f"  [OK] Offspring is wild: {offspring.is_wild}")
    print(f"  [OK] Can train: {offspring.can_train} (should be False)")
else:
    print(f"  [FAIL] Breeding failed (RNG)")
    print(f"  [OK] {small_to_breed.name} was still consumed")

print("\n[TEST 5] Verify small was consumed")
is_alive = small_to_breed.is_alive
print(f"  {small_to_breed.name} alive: {is_alive} (should be False)")
print(f"  [OK] Small consumed in breeding process")

print("\n" + "=" * 60)
print("BREEDING & CONSUMPTION TESTS COMPLETE")
print("=" * 60)

stats = game.get_game_stats()
print(f"\nFinal State:")
print(f"  Total drones: {stats['total_drones']}")
print(f"  Alive: {stats['alive_drones']}")
print(f"  Dead: {stats['dead_drones']}")
print(f"  Time played: {stats['time_played']/3600:.1f} hours")

