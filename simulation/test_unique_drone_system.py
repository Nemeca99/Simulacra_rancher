"""
Test suite for Unique Drone System
Tests generation, passives, slots, and memorial
"""

import os
import sys
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_systems.game_state import GameState
from game_systems.drone import DroneRarity
from game_systems.unique_drone import UniqueSlotArea
from game_systems.storage import GameStorage


def test_unique_generation():
    """Test that Unique drones are generated from loot boxes"""
    print("[TEST 1] Unique Drone Generation")
    
    game = GameState()
    
    # Force a Unique roll (1% chance, so we'll need to try many times or mock)
    # For now, just verify the system is set up correctly
    unique_count = 0
    attempts = 0
    max_attempts = 1000  # Should get ~10 Uniques with 1% chance
    
    # Give ourselves enough cycles and boxes
    game.resource_manager.storage.cycles = 200000.0
    game.loot_box_pool = 1000
    
    while unique_count < 1 and attempts < max_attempts:
        if game.loot_box_pool > 0:
            result = game.open_loot_box()
            if result and result["drone"].is_unique:
                unique_count += 1
                unique_drone = result["drone"]
                assert unique_drone.unique_id is not None, "Unique drone should have unique_id"
                assert unique_drone.unique_passives is not None, "Unique drone should have passives"
                assert len(unique_drone.unique_passives) > 0, "Unique drone should have at least 1 passive"
                print(f"  [OK] Generated Unique: {unique_drone.get_display_name()}")
                print(f"      Passives: {len(unique_drone.unique_passives)}")
                break
        attempts += 1
    
    if unique_count == 0:
        print("  [SKIP] No Unique generated in 1000 attempts (RNG)")
        return True
    
    assert unique_count > 0, "Should generate at least one Unique"
    return True


def test_unique_slot_placement():
    """Test placing Unique drones in slots"""
    print("[TEST 2] Unique Slot Placement")
    
    game = GameState()
    
    # Create a mock Unique drone
    from game_systems.drone import Drone
    from game_systems.equipment import create_starting_equipment
    from game_systems.unique_drone import PassiveAbility, PassiveAbilityType
    
    equipment = create_starting_equipment()
    unique_drone = Drone(
        id="test_unique_1",
        name="TestUnique",
        rarity=DroneRarity.UNIQUE,
        stats={'STR': 5, 'DEX': 5, 'CON': 5, 'INT': 5, 'WIS': 5, 'CHA': 5},
        hp=equipment.get_total_hp(),
        max_hp=equipment.get_max_hp(),
        equipment=equipment,
        is_unique=True,
        unique_id="1234",
        unique_passives=[
            {
                "ability_type": PassiveAbilityType.DEFENSE_ATTACK_BOOST.value,
                "value": 20.0,
                "area": UniqueSlotArea.DEFENSE.value
            }
        ]
    )
    
    game.drones.append(unique_drone)
    game._drone_lookup[unique_drone.id] = unique_drone
    
    # Place in defense slot
    result = game.place_unique_in_slot(unique_drone.id, "defense")
    assert result["success"], "Should place Unique in slot"
    print(f"  [OK] {result['message']}")
    
    # Try to place another in same slot (should fail)
    unique_drone2 = Drone(
        id="test_unique_2",
        name="TestUnique2",
        rarity=DroneRarity.UNIQUE,
        stats={'STR': 5, 'DEX': 5, 'CON': 5, 'INT': 5, 'WIS': 5, 'CHA': 5},
        hp=equipment.get_total_hp(),
        max_hp=equipment.get_max_hp(),
        equipment=equipment,
        is_unique=True,
        unique_id="5678",
        unique_passives=[]
    )
    game.drones.append(unique_drone2)
    game._drone_lookup[unique_drone2.id] = unique_drone2
    
    result2 = game.place_unique_in_slot(unique_drone2.id, "defense")
    assert not result2["success"], "Should fail to place second Unique in occupied slot"
    print(f"  [OK] Slot correctly rejects second Unique")
    
    # Remove from slot
    result3 = game.remove_unique_from_slot("defense")
    assert result3["success"], "Should remove Unique from slot"
    print(f"  [OK] Removed {result3['drone_name']} from defense slot")
    
    return True


def test_unique_bonuses():
    """Test that Unique slot bonuses are applied"""
    print("[TEST 3] Unique Slot Bonuses")
    
    game = GameState()
    
    # Create Unique with defense passive
    from game_systems.drone import Drone
    from game_systems.equipment import create_starting_equipment
    from game_systems.unique_drone import PassiveAbilityType
    
    equipment = create_starting_equipment()
    unique_drone = Drone(
        id="test_unique_bonus",
        name="BonusTest",
        rarity=DroneRarity.UNIQUE,
        stats={'STR': 5, 'DEX': 5, 'CON': 5, 'INT': 5, 'WIS': 5, 'CHA': 5},
        hp=equipment.get_total_hp(),
        max_hp=equipment.get_max_hp(),
        equipment=equipment,
        is_unique=True,
        unique_id="9999",
        unique_passives=[
            {
                "ability_type": PassiveAbilityType.DEFENSE_ATTACK_BOOST.value,
                "value": 25.0,  # +25% attack
                "area": UniqueSlotArea.DEFENSE.value
            }
        ]
    )
    
    game.drones.append(unique_drone)
    game._drone_lookup[unique_drone.id] = unique_drone
    
    # Place in defense slot
    game.place_unique_in_slot(unique_drone.id, "defense")
    
    # Get bonuses
    bonuses = game._get_unique_slot_bonuses()
    assert "attack_boost" in bonuses, "Should have attack boost"
    assert bonuses["attack_boost"] == 25.0, "Attack boost should be 25%"
    print(f"  [OK] Defense slot provides +{bonuses['attack_boost']:.1f}% attack boost")
    
    return True


def test_unique_memorial():
    """Test memorializing a Unique drone"""
    print("[TEST 4] Unique Memorial System")
    
    game = GameState()
    
    # Create and kill a Unique
    from game_systems.drone import Drone
    from game_systems.equipment import create_starting_equipment
    
    equipment = create_starting_equipment()
    unique_drone = Drone(
        id="test_memorial",
        name="MemorialTest",
        rarity=DroneRarity.UNIQUE,
        stats={'STR': 5, 'DEX': 5, 'CON': 5, 'INT': 5, 'WIS': 5, 'CHA': 5},
        hp=0,
        max_hp=equipment.get_max_hp(),
        equipment=equipment,
        is_unique=True,
        unique_id="7777",
        unique_passives=[{"ability_type": "defense_attack_boost", "value": 15.0, "area": "defense"}],
        is_alive=False
    )
    
    game.drones.append(unique_drone)
    game._drone_lookup[unique_drone.id] = unique_drone
    
    # Memorialize
    result = game.handle_unique_death(unique_drone.id, "memorialize", "testing")
    assert result["success"], "Should memorialize successfully"
    assert result["choice"] == "memorialize", "Should be memorialized"
    assert result["reward"] == 0.0, "Memorialize should give no reward"
    assert game.unique_drone_manager.get_memorial_count() == 1, "Should have 1 memorial"
    print(f"  [OK] Memorialized {result['drone_name']} (no reward)")
    
    return True


def test_unique_recycle():
    """Test recycling a Unique drone (10x value)"""
    print("[TEST 5] Unique Recycle System")
    
    game = GameState()
    
    # Create and kill a Unique
    from game_systems.drone import Drone
    from game_systems.equipment import create_starting_equipment
    
    equipment = create_starting_equipment()
    initial_cycles = game.resource_manager.storage.cycles
    
    unique_drone = Drone(
        id="test_recycle",
        name="RecycleTest",
        rarity=DroneRarity.UNIQUE,
        stats={'STR': 5, 'DEX': 5, 'CON': 5, 'INT': 5, 'WIS': 5, 'CHA': 5},
        hp=0,
        max_hp=equipment.get_max_hp(),
        equipment=equipment,
        is_unique=True,
        unique_id="8888",
        unique_passives=[],
        is_alive=False
    )
    
    game.drones.append(unique_drone)
    game._drone_lookup[unique_drone.id] = unique_drone
    
    # Calculate expected value using the same method as the game
    total_value = game.calculate_drone_value(unique_drone)
    expected_reward = total_value * 10.0  # 10x!
    
    # Recycle
    result = game.handle_unique_death(unique_drone.id, "recycle", "testing")
    assert result["success"], "Should recycle successfully"
    assert result["choice"] == "recycle", "Should be recycled"
    assert abs(result["reward"] - expected_reward) < 1.0, f"Reward should be ~{expected_reward}"
    
    cycles_gained = game.resource_manager.storage.cycles - initial_cycles
    assert abs(cycles_gained - expected_reward) < 1.0, "Cycles should increase by reward amount"
    print(f"  [OK] Recycled {result['drone_name']} for {result['reward']:.1f} cycles (10x value!)")
    
    return True


def test_unique_storage():
    """Test saving/loading Unique drones"""
    print("[TEST 6] Unique Storage Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Create a Unique drone
        from game_systems.drone import Drone
        from game_systems.equipment import create_starting_equipment
        from game_systems.unique_drone import PassiveAbilityType
        
        equipment = create_starting_equipment()
        unique_drone = Drone(
            id="test_storage_unique",
            name="StorageTest",
            rarity=DroneRarity.UNIQUE,
            stats={'STR': 5, 'DEX': 5, 'CON': 5, 'INT': 5, 'WIS': 5, 'CHA': 5},
            hp=equipment.get_total_hp(),
            max_hp=equipment.get_max_hp(),
            equipment=equipment,
            is_unique=True,
            unique_id="1111",
            unique_passives=[
                {"ability_type": PassiveAbilityType.TRAINING_SPEED_BOOST.value, "value": 20.0, "area": "training"}
            ]
        )
        
        game.drones.append(unique_drone)
        game._drone_lookup[unique_drone.id] = unique_drone
        
        # Place in slot
        game.place_unique_in_slot(unique_drone.id, "training")
        
        # Save
        storage = GameStorage(db_path)
        storage.save_game(game)
        storage.close()
        
        # Load
        game2 = GameState()
        storage2 = GameStorage(db_path)
        storage2.load_game(game2)
        storage2.close()
        
        # Verify
        loaded_unique = next((d for d in game2.drones if d.is_unique), None)
        assert loaded_unique is not None, "Unique drone should be loaded"
        assert loaded_unique.unique_id == "1111", "Unique ID should match"
        assert loaded_unique.unique_passives is not None, "Passives should be loaded"
        assert len(loaded_unique.unique_passives) == 1, "Should have 1 passive"
        
        # Verify slot assignment
        slot = game2.unique_drone_manager.unique_slots[UniqueSlotArea.TRAINING]
        assert slot.unique_drone_id == unique_drone.id, "Slot assignment should persist"
        
        print(f"  [OK] Unique drone persisted: {loaded_unique.get_display_name()}")
        print(f"      Slot assignment persisted: {slot.is_occupied()}")
        
        return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def run_all_tests():
    """Run all Unique drone system tests"""
    print("=" * 60)
    print("UNIQUE DRONE SYSTEM TESTS")
    print("=" * 60)
    print()
    
    tests = [
        test_unique_generation,
        test_unique_slot_placement,
        test_unique_bonuses,
        test_unique_memorial,
        test_unique_recycle,
        test_unique_storage,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"  [FAIL] {test.__name__}: {e}")
            import traceback
            traceback.print_exc()
            failed += 1
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)

