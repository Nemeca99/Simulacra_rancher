#!/usr/bin/env python
"""
SIMULACRA RANCHER - Pygame UI Entry Point
Run the game with Pygame graphical interface
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from game_systems.game_state import GameState
from ui.pygame_ui import PygameUI


def main():
    """Main entry point for Pygame UI"""
    print("=" * 60)
    print("SIMULACRA RANCHER - Pygame UI")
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
    
    print("Starting Pygame UI...")
    print("Controls:")
    print("  [1] Overview  [2] Drones  [3] Buildings  [4] Research")
    print("  [H] Hatch  [B] Build  [/] Command  [ESC] Quit  [Ctrl+S] Save")
    print("=" * 60)
    print("NOTE: If the window doesn't appear, check if it's behind other windows.")
    print("=" * 60)
    
    # Create and run UI
    try:
        print("[MAIN] Creating UI...")
        ui = PygameUI(game)
        print("[MAIN] UI created, starting main loop...")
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

