"""
MIGRATION TOOL v2.0
Converts old JSON saves to new SQLite format
"""

import json
from pathlib import Path
from typing import Optional
from .storage import GameStorage
from .game_state import GameState


def migrate_json_to_sqlite(json_path: str, db_path: Optional[str] = None) -> bool:
    """
    Migrate a JSON save file to SQLite format
    
    Args:
        json_path: Path to JSON save file
        db_path: Output path for SQLite database (default: same name with .db extension)
    
    Returns:
        True if migration successful, False otherwise
    """
    json_file = Path(json_path)
    
    if not json_file.exists():
        print(f"[MIGRATION ERROR] JSON file not found: {json_path}")
        return False
    
    # Determine output path
    if db_path is None:
        db_path_final: Path = json_file.with_suffix('.db')
    else:
        db_path_final = Path(db_path)
    
    print(f"[MIGRATION] Converting {json_path} -> {db_path_final}")
    
    try:
        # Load JSON save
        save_data = json.loads(json_file.read_text())
        
        # Create new game state
        game = GameState()
        
        # Load JSON data into game state (using legacy loader)
        game._load_game_json(json_path)
        
        # Save to SQLite
        storage = GameStorage(str(db_path_final))
        success = storage.save_game(game)
        storage.close()
        
        if success:
            print(f"[MIGRATION SUCCESS] Converted to {db_path_final}")
            print(f"  Original JSON: {json_file.stat().st_size} bytes")
            print(f"  New SQLite: {db_path_final.stat().st_size} bytes")
            return True
        else:
            print(f"[MIGRATION ERROR] Failed to save SQLite database")
            return False
            
    except Exception as e:
        print(f"[MIGRATION ERROR] {e}")
        return False


def migrate_all_json_saves(directory: str = ".") -> int:
    """
    Migrate all JSON save files in a directory
    
    Args:
        directory: Directory to search for JSON saves
    
    Returns:
        Number of files successfully migrated
    """
    dir_path = Path(directory)
    json_files = list(dir_path.glob("savegame*.json"))
    
    if not json_files:
        print(f"[MIGRATION] No JSON save files found in {directory}")
        return 0
    
    print(f"[MIGRATION] Found {len(json_files)} JSON save file(s)")
    
    migrated = 0
    for json_file in json_files:
        db_file = json_file.with_suffix('.db')
        
        # Skip if SQLite version already exists
        if db_file.exists():
            print(f"[MIGRATION] Skipping {json_file.name} (SQLite version already exists)")
            continue
        
        if migrate_json_to_sqlite(str(json_file), str(db_file)):
            migrated += 1
    
    print(f"[MIGRATION] Successfully migrated {migrated}/{len(json_files)} file(s)")
    return migrated


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Migrate specific file
        json_path = sys.argv[1]
        db_path = sys.argv[2] if len(sys.argv) > 2 else None
        migrate_json_to_sqlite(json_path, db_path)
    else:
        # Migrate all JSON saves in current directory
        migrate_all_json_saves(".")

