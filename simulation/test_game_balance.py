"""
GAME BALANCE SIMULATION TEST
Fast-forward time to test game loop balance

Run 30+ minutes of game time in seconds of real time
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from game_systems.game_state import GameState
from game_systems.jobs import GatheringJob


def format_time(seconds):
    """Convert seconds to readable format"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours}h {minutes}m {secs}s"


def print_status(game: GameState, label: str = ""):
    """Print current game status"""
    alive = [d for d in game.drones if d.is_alive]
    merchants = [d for d in alive if d.current_job is None]
    farmers = [d for d in alive if d.current_job == 'farming']
    
    print(f"\n{'='*70}")
    print(f"{label}")
    print(f"{'='*70}")
    print(f"Game Time: {format_time(game.game_time)}")
    print(f"")
    print(f"DRONES:")
    print(f"  Total: {len(game.drones)}")
    print(f"  Alive: {len(alive)}")
    print(f"  Dead: {len(game.drones) - len(alive)}")
    print(f"  Merchants: {len(merchants)}")
    print(f"  Farmers: {len(farmers)}")
    print(f"")
    print(f"RESOURCES:")
    print(f"  Food: {game.resource_manager.storage.food:.2f}")
    print(f"  Coins: {game.resource_manager.storage.coins}")
    print(f"")
    print(f"ECONOMY:")
    merchant_income = len(merchants) * 5.0  # 5 coins/min per merchant
    total_wages = game.job_manager.calculate_total_wages(alive)
    net_income = merchant_income - total_wages
    print(f"  Merchant Income: {merchant_income:.1f} coins/min")
    print(f"  Total Wages: {total_wages:.1f} coins/min")
    print(f"  Net Income: {net_income:.1f} coins/min")
    print(f"")
    print(f"FOOD BALANCE:")
    food_consumption = len(alive) * 0.25  # 0.25 food/min per drone
    food_production = len(farmers) * 2.0  # 2 food/min per farmer (approx)
    food_net = food_production - food_consumption
    print(f"  Consumption: {food_consumption:.2f} food/min")
    print(f"  Production: {food_production:.2f} food/min")
    print(f"  Net: {food_net:+.2f} food/min")
    if food_net < 0:
        time_to_starve = game.resource_manager.storage.food / abs(food_net)
        print(f"  ⚠️  STARVING! Food runs out in {format_time(time_to_starve * 60)}")
    print(f"{'='*70}")


def simulate_game_time(minutes: float, ticks_per_second: int = 60):
    """
    Simulate game for X minutes of game time
    
    Args:
        minutes: How many in-game minutes to simulate
        ticks_per_second: Game runs at 60 FPS
    """
    print(f"\n🎮 STARTING GAME BALANCE SIMULATION 🎮")
    print(f"Simulating {minutes} minutes of game time...")
    print(f"Tick rate: {ticks_per_second} FPS")
    
    # Create game
    game = GameState()
    
    # Show starting state
    print_status(game, "INITIAL STATE (t=0)")
    
    # Calculate total ticks
    total_seconds = minutes * 60
    total_ticks = int(total_seconds * ticks_per_second)
    delta_time = 1.0 / ticks_per_second  # 16.67ms per frame at 60 FPS
    
    # Checkpoints to print
    checkpoints = [1, 5, 10, 15, 20, 30]  # Minutes
    next_checkpoint_idx = 0
    
    print(f"\nRunning {total_ticks:,} ticks ({total_seconds:.0f} seconds of game time)...")
    
    # Run simulation
    for tick in range(total_ticks):
        game.update(delta_time)
        
        # Check if we hit a checkpoint
        current_minutes = game.game_time / 60
        if next_checkpoint_idx < len(checkpoints) and current_minutes >= checkpoints[next_checkpoint_idx]:
            print_status(game, f"CHECKPOINT: {checkpoints[next_checkpoint_idx]} MINUTES")
            next_checkpoint_idx += 1
        
        # Check for game over
        alive = [d for d in game.drones if d.is_alive]
        if len(alive) == 0:
            print(f"\n💀 GAME OVER at {format_time(game.game_time)} 💀")
            print(f"All drones died!")
            print_status(game, "FINAL STATE (GAME OVER)")
            return
    
    # Final status
    print_status(game, f"FINAL STATE ({minutes} MINUTES)")
    
    # Analysis
    alive = [d for d in game.drones if d.is_alive]
    print(f"\n📊 SIMULATION COMPLETE 📊")
    print(f"Simulated time: {format_time(game.game_time)}")
    print(f"Survival: {'SUCCESS' if len(alive) > 0 else 'FAILURE'}")


def test_scenario_baseline():
    """Test baseline: No job changes, all merchants"""
    print("\n" + "="*70)
    print("TEST SCENARIO 1: BASELINE (All Merchants)")
    print("="*70)
    print("Setup: 10 drones, all merchants, no farmers")
    print("Expected: Should starve around 20 minutes")
    simulate_game_time(30)


def test_scenario_balanced():
    """Test with 5 farmers, 5 merchants"""
    print("\n" + "="*70)
    print("TEST SCENARIO 2: BALANCED (5 Farmers, 5 Merchants)")
    print("="*70)
    print("Setup: 5 farmers, 5 merchants")
    print("Expected: Food neutral or positive, coin income positive")
    
    game = GameState()
    
    # Assign 5 drones to farming
    for i in range(5):
        game.drones[i].current_job = 'farming'
    
    # Show setup
    print_status(game, "INITIAL STATE (5 Farmers Assigned)")
    
    # Simulate
    total_seconds = 30 * 60
    total_ticks = int(total_seconds * 60)
    delta_time = 1.0 / 60
    
    checkpoints = [1, 5, 10, 15, 20, 30]
    next_checkpoint_idx = 0
    
    for tick in range(total_ticks):
        game.update(delta_time)
        
        current_minutes = game.game_time / 60
        if next_checkpoint_idx < len(checkpoints) and current_minutes >= checkpoints[next_checkpoint_idx]:
            print_status(game, f"CHECKPOINT: {checkpoints[next_checkpoint_idx]} MINUTES")
            next_checkpoint_idx += 1
        
        # Check for game over
        alive = [d for d in game.drones if d.is_alive]
        if len(alive) == 0:
            print(f"\n💀 GAME OVER at {format_time(game.game_time)} 💀")
            print_status(game, "FINAL STATE (GAME OVER)")
            return
    
    print_status(game, f"FINAL STATE (30 MINUTES)")
    print(f"\n✅ SCENARIO 2 COMPLETE")


def test_scenario_long_term():
    """Test long-term viability (simulate 2 hours before first raid)"""
    print("\n" + "="*70)
    print("TEST SCENARIO 3: LONG-TERM (2 Hours)")
    print("="*70)
    print("Setup: 3 farmers, 7 merchants")
    print("Expected: Can survive until first raid (72 hours)")
    
    game = GameState()
    
    # Assign 3 farmers (should be enough)
    for i in range(3):
        game.drones[i].current_job = 'farming'
    
    print_status(game, "INITIAL STATE (3 Farmers, 7 Merchants)")
    
    # Simulate 2 hours (120 minutes)
    total_seconds = 120 * 60
    total_ticks = int(total_seconds * 60)
    delta_time = 1.0 / 60
    
    checkpoints = [10, 30, 60, 90, 120]
    next_checkpoint_idx = 0
    
    print(f"\nSimulating 2 hours... (this may take a moment)")
    
    for tick in range(total_ticks):
        game.update(delta_time)
        
        current_minutes = game.game_time / 60
        if next_checkpoint_idx < len(checkpoints) and current_minutes >= checkpoints[next_checkpoint_idx]:
            print_status(game, f"CHECKPOINT: {checkpoints[next_checkpoint_idx]} MINUTES")
            next_checkpoint_idx += 1
        
        alive = [d for d in game.drones if d.is_alive]
        if len(alive) == 0:
            print(f"\n💀 GAME OVER at {format_time(game.game_time)} 💀")
            print_status(game, "FINAL STATE (GAME OVER)")
            return
    
    print_status(game, f"FINAL STATE (2 HOURS)")
    print(f"\n✅ SCENARIO 3 COMPLETE - Ready for first raid!")


if __name__ == "__main__":
    print("\n" + "="*70)
    print(" SIMULACRA RANCHER - GAME BALANCE SIMULATION")
    print("="*70)
    print("Testing game loop with fast-forwarded time")
    print("This simulates 30+ minutes of gameplay in seconds")
    
    # Run tests
    test_scenario_baseline()
    print("\n\n")
    test_scenario_balanced()
    print("\n\n")
    test_scenario_long_term()
    
    print("\n" + "="*70)
    print(" ALL SIMULATIONS COMPLETE")
    print("="*70)

