#!/usr/bin/env python
"""
SIMULACRA RANCHER - Template-based Pygame GUI Entry Point
Uses pygame-gui library as base template
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from game_systems.game_state import GameState
from ui.pygame_gui_template import PygameGUITemplate


def main():
    """Main entry point for template-based Pygame GUI"""
    print("=" * 60)
    print("SIMULACRA RANCHER - Template-based Pygame GUI")
    print("=" * 60)
    print("Loading game...")
    
    # Initialize game
    game = GameState()
    
    # Check for save file
    save_path = Path("savegame.db")
    if save_path.exists():
        print(f"Found save file: {save_path}")
        if game.load_game(str(save_path)):
            print("Game loaded successfully!")
        else:
            print("Failed to load save, starting new game.")
    
    print("Starting template-based UI...")
    print("=" * 60)
    
    # Create and run UI
    try:
        ui = PygameGUITemplate(game)
        ui.run()
        print("[MAIN] UI closed.")
    except Exception as e:
        print(f"[MAIN] UI Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

