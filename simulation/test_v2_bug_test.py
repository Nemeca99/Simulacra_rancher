"""
Comprehensive bug test for v2.0 storage system
Tests real-world scenarios to catch edge cases
"""

import os
import sys
import tempfile

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game_systems.game_state import GameState
from game_systems.storage import GameStorage


def test_basic_save_load():
    """Test basic save/load functionality"""
    print("[BUG TEST 1] Basic Save/Load")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        # Create game, make some changes
        game = GameState()
        initial_cycles = game.resource_manager.storage.cycles
        initial_drones = len([d for d in game.drones if d.is_alive])
        
        # Update a few times (60 FPS = 1/60 seconds per frame)
        for _ in range(5):
            game.update(1.0 / 60.0)
        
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
        assert len([d for d in game2.drones if d.is_alive]) == initial_drones, "Drone count should match"
        assert game2.resource_manager.storage.cycles >= 0, "Cycles should be valid"
        print(f"  [OK] Basic save/load: {len([d for d in game2.drones if d.is_alive])} drones, {game2.resource_manager.storage.cycles:.1f} cycles")
        return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_loot_box_persistence():
    """Test loot box state persistence"""
    print("[BUG TEST 2] Loot Box Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Open some loot boxes
        boxes_opened = 0
        for _ in range(3):
            if game.loot_box_pool > 0:
                result = game.open_loot_box()
                if result:
                    boxes_opened += 1
        
        initial_pool = game.loot_box_pool
        initial_sunk = game.total_cycles_sunk
        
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
        assert game2.loot_box_pool == initial_pool, "Loot box pool should match"
        assert game2.total_cycles_sunk == initial_sunk, "Cycles sunk should match"
        print(f"  [OK] Loot boxes persisted: pool={game2.loot_box_pool}, sunk={game2.total_cycles_sunk:.1f}")
        return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_training_persistence():
    """Test training session persistence"""
    print("[BUG TEST 3] Training Session Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Find a small drone to train
        small_drone = None
        for drone in game.drones:
            if drone.is_alive and drone.equipment and drone.equipment.torso.size.value == "small":
                small_drone = drone
                break
        
        if small_drone:
            # Start training
            game.training_manager.start_training(small_drone.id, ['STR'], 2)
            assert game.training_manager.is_training(small_drone.id), "Training should be active"
            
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
            assert game2.training_manager.is_training(small_drone.id), "Training should persist"
            info = game2.training_manager.get_training_info(small_drone.id)
            assert info is not None, "Training info should exist"
            assert 'STR' in info['stats'], "Training stat should match"
            print(f"  [OK] Training persisted: {info['stats']}, {info['hours_committed']} hours")
            return True
        else:
            print("  [SKIP] No small drones available")
            return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_graveyard_persistence():
    """Test graveyard persistence"""
    print("[BUG TEST 4] Graveyard Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Kill a drone and add to graveyard
        if len(game.drones) > 0:
            dead_drone = game.drones[0]
            dead_drone.is_alive = False
            dead_drone.hp = 0
            game.graveyard_manager.add_dead_drone(dead_drone, 50)
            
            initial_count = len(game.graveyard_manager.dead_drones)
            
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
            assert len(game2.graveyard_manager.dead_drones) == initial_count, "Graveyard count should match"
            print(f"  [OK] Graveyard persisted: {len(game2.graveyard_manager.dead_drones)} dead drones")
            return True
        else:
            print("  [SKIP] No drones available")
            return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_research_persistence():
    """Test research state persistence"""
    print("[BUG TEST 5] Research Persistence")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # Get initial research count
        initial_researched = sum(1 for tech in game.research_manager.tech_tree.values() if tech.researched)
        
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
        loaded_researched = sum(1 for tech in game2.research_manager.tech_tree.values() if tech.researched)
        assert loaded_researched == initial_researched, "Research count should match"
        print(f"  [OK] Research persisted: {loaded_researched} technologies researched")
        return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def test_multiple_save_load():
    """Test saving and loading multiple times"""
    print("[BUG TEST 6] Multiple Save/Load Cycles")
    
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    try:
        game = GameState()
        
        # First save
        storage = GameStorage(db_path)
        storage.save_game(game)
        storage.close()
        
        # Load, modify, save again
        game2 = GameState()
        storage2 = GameStorage(db_path)
        storage2.load_game(game2)
        storage2.close()
        
        # Make changes
        if game2.loot_box_pool > 0:
            game2.open_loot_box()
        
        # Save again
        storage3 = GameStorage(db_path)
        storage3.save_game(game2)
        storage3.close()
        
        # Load again
        game3 = GameState()
        storage4 = GameStorage(db_path)
        storage4.load_game(game3)
        storage4.close()
        
        # Verify
        assert len([d for d in game3.drones if d.is_alive]) >= len([d for d in game2.drones if d.is_alive]), "Drones should persist"
        print(f"  [OK] Multiple save/load cycles successful: {len([d for d in game3.drones if d.is_alive])} drones")
        return True
        
    finally:
        if os.path.exists(db_path):
            os.unlink(db_path)


def run_all_bug_tests():
    """Run all bug tests"""
    print("=" * 60)
    print("V2.0 COMPREHENSIVE BUG TEST SUITE")
    print("=" * 60)
    print()
    
    tests = [
        test_basic_save_load,
        test_loot_box_persistence,
        test_training_persistence,
        test_graveyard_persistence,
        test_research_persistence,
        test_multiple_save_load,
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
            failed += 1
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_bug_tests()
    exit(0 if success else 1)

