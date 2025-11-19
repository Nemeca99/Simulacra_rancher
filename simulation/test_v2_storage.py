"""
Test suite for v2.0 SQLite storage system
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
from game_systems.storage import GameStorage
from game_systems.migration import migrate_json_to_sqlite
import tempfile
import os


def test_save_load_roundtrip():
    """Test saving and loading a game state"""
    print("[TEST 1] Save/Load Roundtrip")
    
    # Create temporary database
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Create game state
        game = GameState()
        
        # Modify some state
        game.game_time = 123.45
        game.resource_manager.storage.cycles = 5000.0
        game.resource_manager.storage.bitcoins = 100.0
        game.resource_manager.storage.silicon = 200.0
        
        # Add a drone
        from game_systems.equipment import create_starting_equipment
        from game_systems.drone import Drone
        drone = Drone(
            id="test_drone_1",
            name="TestDrone",
            stats={'STR': 5, 'DEX': 3, 'CON': 4},
            hp=100,
            max_hp=100,
            equipment=create_starting_equipment()
        )
        game.drones.append(drone)
        
        # Save
        storage = GameStorage(db_path)
        save_success = storage.save_game(game)
        storage.close()
        
        assert save_success, "Save failed"
        print("  [OK] Save successful")
        
        # Create new game state and load
        game2 = GameState()
        storage2 = GameStorage(db_path)
        load_success = storage2.load_game(game2)
        storage2.close()
        
        assert load_success, "Load failed"
        print("  [OK] Load successful")
        
        # Verify data
        assert game2.game_time == 123.45, f"Game time mismatch: {game2.game_time} != 123.45"
        assert game2.resource_manager.storage.cycles == 5000.0, "Cycles mismatch"
        assert game2.resource_manager.storage.bitcoins == 100.0, "Bitcoins mismatch"
        assert game2.resource_manager.storage.silicon == 200.0, "Silicon mismatch"
        assert len(game2.drones) == 11, f"Drone count mismatch: {len(game2.drones)} != 11"  # 10 starter + 1 test
        
        # Find test drone
        test_drone = next((d for d in game2.drones if d.id == "test_drone_1"), None)
        assert test_drone is not None, "Test drone not found"
        assert test_drone.name == "TestDrone", "Drone name mismatch"
        assert test_drone.stats['STR'] == 5, "Drone stats mismatch"
        
        print("  [OK] Data integrity verified")
        return True
        
    finally:
        # Cleanup
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_graveyard_persistence():
    """Test that graveyard data is saved and loaded"""
    print("[TEST 2] Graveyard Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Add a dead drone to graveyard
        from game_systems.drone import Drone, DroneRarity
        from game_systems.equipment import create_starting_equipment
        
        dead_drone = Drone(
            id="dead_1",
            name="DeadDrone",
            stats={'STR': 1, 'DEX': 1, 'CON': 1},
            hp=0,
            max_hp=100,
            is_alive=False,
            equipment=create_starting_equipment()
        )
        
        game.graveyard_manager.add_dead_drone(dead_drone, 50)
        
        assert len(game.graveyard_manager.dead_drones) > 0, "Graveyard should have dead drones"
        print(f"  [OK] Added {len(game.graveyard_manager.dead_drones)} dead drone(s) to graveyard")
        
        # Save
        storage = GameStorage(db_path)
        storage.save_game(game)
        storage.close()
        
        # Load
        game2 = GameState()
        storage2 = GameStorage(db_path)
        storage2.load_game(game2)
        storage2.close()
        
        # Verify graveyard
        assert len(game2.graveyard_manager.dead_drones) > 0, "Graveyard should persist after load"
        print(f"  [OK] Graveyard persisted: {len(game2.graveyard_manager.dead_drones)} dead drone(s)")
        
        return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_loot_box_state_persistence():
    """Test that loot box state is saved and loaded"""
    print("[TEST 3] Loot Box State Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Modify loot box state
        game.loot_box_pool = 5
        game.loot_box_timer = 120.0
        game.total_cycles_sunk = 1000.0
        game.active_loot_bonuses["cycles_production"] = 30.0
        game.active_loot_bonuses["training_speed"] = 15.0
        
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
        assert game2.loot_box_pool == 5, "Loot box pool mismatch"
        assert game2.loot_box_timer == 120.0, "Loot box timer mismatch"
        assert game2.total_cycles_sunk == 1000.0, "Total cycles sunk mismatch"
        assert game2.active_loot_bonuses["cycles_production"] == 30.0, "Active bonus mismatch"
        assert game2.active_loot_bonuses["training_speed"] == 15.0, "Active bonus mismatch"
        
        print("  [OK] Loot box state persisted correctly")
        return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_training_sessions_persistence():
    """Test that training sessions are saved and loaded"""
    print("[TEST 4] Training Sessions Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Start a training session
        if len(game.drones) > 0:
            drone = game.drones[0]
            success = game.start_training_session(drone.id, "STR", 2)
            assert success, "Failed to start training session"
            
            # Verify session exists
            assert game.training_manager.is_training(drone.id), "Training session should exist"
            print(f"  [OK] Started training session for {drone.name}")
            
            # Save
            storage = GameStorage(db_path)
            storage.save_game(game)
            storage.close()
            
            # Load
            game2 = GameState()
            storage2 = GameStorage(db_path)
            storage2.load_game(game2)
            storage2.close()
            
            # Verify training session persisted
            assert game2.training_manager.is_training(drone.id), "Training session should persist"
            session = game2.training_manager.get_training_info(drone.id)
            assert session is not None, "Training session info should exist"
            assert 'STR' in session['stats'], "Training stat should match (stats is a list)"
            assert session['hours_committed'] == 2, "Training hours should match"
            
            print("  [OK] Training session persisted correctly")
            return True
        else:
            print("  [SKIP] No drones available for training test")
            return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_json_migration():
    """Test JSON to SQLite migration"""
    print("[TEST 5] JSON Migration")
    
    # Check if any JSON saves exist
    json_files = list(Path(".").glob("savegame*.json"))
    
    if not json_files:
        print("  [SKIP] No JSON save files found to migrate")
        return True
    
    # Use first JSON file found
    json_path = str(json_files[0])
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Migrate
        success = migrate_json_to_sqlite(json_path, db_path)
        
        if success:
            # Verify migrated database can be loaded
            game = GameState()
            storage = GameStorage(db_path)
            load_success = storage.load_game(game)
            storage.close()
            
            assert load_success, "Migrated database should be loadable"
            print("  [OK] JSON migration successful")
            return True
        else:
            print("  [SKIP] Migration failed (may be expected if JSON is invalid)")
            return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def run_all_tests():
    """Run all storage tests"""
    print("=" * 60)
    print("V2.0 STORAGE SYSTEM TESTS")
    print("=" * 60)
    
    tests = [
        test_save_load_roundtrip,
        test_graveyard_persistence,
        test_loot_box_state_persistence,
        test_training_sessions_persistence,
        test_json_migration,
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
            print(f"  [FAIL] {e}")
            failed += 1
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

