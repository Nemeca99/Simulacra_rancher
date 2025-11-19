#!/usr/bin/env python
"""
SIMULACRA RANCHER - Terminal Game
Interactive CLI plus automation hooks (all through this entry point).
"""

from __future__ import annotations

import argparse
import shlex
import sys
from pathlib import Path
from typing import Iterable, Optional, Sequence, Tuple

from game_systems.game_state import GameState
from game_systems.buildings import BuildingType


SECONDS_PER_TICK = 1 / 60.0  # Backend expects 60 FPS ticks


# =============================================================================
# Core helpers
# =============================================================================

def advance_time(game: GameState, seconds: float) -> None:
    """Run the simulation forward by `seconds` of game time."""
    frames = int(max(0, seconds) / SECONDS_PER_TICK)
    for _ in range(frames):
        game.update(SECONDS_PER_TICK)


def format_resource_line(game: GameState) -> str:
    stats = game.get_game_stats()
    return (
        f"Cycles {stats['cycles']:.1f}/{stats['cycle_cap']:.1f} | "
        f"Bitcoins {stats['bitcoins']:.1f} | Silicon {stats['silicon']:.1f}"
    )


def list_drones(game: GameState) -> None:
    if not game.drones:
        print("No drones yet. Hatch one with `hatch`.")
        return

    for idx, drone in enumerate(game.drones):
        status = "ALIVE" if drone.is_alive else "DEAD"
        job = drone.current_job or "merchant"
        print(
            f"[{idx:02d}] {drone.name:<16} {status:<5} "
            f"HP {drone.hp:.0f}/{drone.max_hp:.0f} | "
            f"Job: {job}"
        )


def assign_job(game: GameState, idx: int, job: Optional[str]) -> None:
    try:
        drone = game.drones[idx]
    except IndexError:
        print(f"No drone at index {idx}.")
        return

    if not drone.is_alive:
        print(f"{drone.name} is dead and cannot work.")
        return

    success = game.assign_job(drone.id, job)
    if success:
        target_job = job or "merchant"
        print(f"{drone.name} now assigned to {target_job}.")
    else:
        print(f"Failed to assign {drone.name} to {job}.")


def hatch(game: GameState, name: Optional[str] = None) -> None:
    """Open a loot box (replaces old hatch_drone)"""
    result = game.open_loot_box(name=name)
    if result is None:
        print("Cannot afford loot box (need 100 cycles and box in pool).")
        return
    
    drone = result.get('drone')
    if drone:
        stats = ", ".join(f"{stat}:{val}" for stat, val in drone.stats.items())
        rarity = drone.rarity.value if drone.rarity else "normal"
        print(f"Opened loot box: {drone.name} ({rarity.upper()}, {stats})")
        if result.get('loot_items'):
            print(f"   Bonus items: {len(result['loot_items'])} time-based bonuses")


def purchase(game: GameState, building_name: str) -> None:
    try:
        building = BuildingType(building_name.lower())
    except ValueError:
        print(f"Unknown building '{building_name}'.")
        print("Valid options:", ", ".join(b.value for b in BuildingType))
        return

    success = game.purchase_building(building)
    if success:
        print(f"Purchased {building.value}.")
    else:
        print(f"Cannot afford {building.value}.")


def show_stats(game: GameState) -> None:
    stats = game.get_game_stats()
    print(f"Time played: {stats['time_played'] / 60:.1f} minutes")
    print(f"Drones alive: {stats['alive_drones']} | dead: {stats['dead_drones']}")
    print(format_resource_line(game))
    print(
        f"Buildings: {stats['total_buildings']} | "
        f"Player value: {stats['player_value']:.1f}"
    )
    print(
        f"Pulse Year {stats['pulse_year']} "
        f"{stats['pulse_phase'].upper()} "
        f"({stats['pulse_progress']*100:.0f}% progress)"
    )


def show_crafting_recipes(game: GameState) -> None:
    recipes = game.list_crafting_recipes()
    if not recipes:
        print("No crafting recipes available.")
        return
    print("\n=== CRAFTING RECIPES ===")
    for recipe in recipes:
        minutes = recipe["duration"] / 60.0
        print(
            f"  {recipe['id']:<14} {recipe['name']:<18} "
            f"{recipe['size']} | tier {recipe['tier']} | "
            f"cost: {recipe['bitcoins']}₿ / {recipe['silicon']} silicon | "
            f"{minutes:.1f} min"
        )


def show_crafting_status(game: GameState) -> None:
    status = game.get_crafting_status()

    print("\n=== CRAFTING QUEUE ===")
    queue = status["queue"]
    if queue:
        for entry in queue:
            print(
                f"  #{entry['position']} {entry['name']} "
                f"({entry['recipe_id']}) - {entry['time_remaining']/60:.1f} min remaining"
            )
    else:
        print("  Queue empty.")

    print("\n=== COMPLETED (awaiting pickup) ===")
    completed = status["completed"]
    if completed:
        for item in completed:
            print(
                f"  {item['name']} ({item['tier']} {item['size']} {item['limb_type']})"
            )
    else:
        print("  None.")

    print("\n=== INVENTORY ===")
    inventory = status["inventory"]
    if inventory:
        for item in inventory:
            print(
                f"  [{item['index']}] {item['name']} ({item['tier']} {item['size']} {item['limb_type']})"
            )
    else:
        print("  Empty.")


def collect_crafted_items(game: GameState) -> None:
    items = game.collect_crafted_items()
    if not items:
        print("No completed items to collect.")
        return
    print("\n[CRAFTING] Collected:")
    for item in items:
        print(f"  {item.name} ({item.tier.value} {item.size.value} {item.limb_type})")


def handle_craft_command(game: GameState, args: Sequence[str]) -> None:
    if not args:
        print("Craft commands: recipes, queue, start <id>, collect")
        return

    sub = args[0].lower()
    if sub == "recipes":
        show_crafting_recipes(game)
    elif sub == "queue":
        show_crafting_status(game)
    elif sub == "collect":
        collect_crafted_items(game)
    elif sub == "start":
        if len(args) < 2:
            print("Usage: craft start <recipe_id>")
            return
        recipe_id = args[1]
        success, message = game.start_craft(recipe_id)
        print(message)
    elif sub == "equip":
        if len(args) < 3:
            print("Usage: craft equip <drone_index> <inventory_index>")
            return
        try:
            drone_idx = int(args[1])
            inventory_idx = int(args[2])
        except ValueError:
            print("Drone index and inventory index must be integers.")
            return
        success, message = game.equip_limb_to_drone(drone_idx, inventory_idx)
        print(message)
    else:
        print("Unknown craft command. Use: recipes, queue, start <id>, collect.")


def save_game(game: GameState, path: Path) -> None:
    game.save_game(str(path))
    print(f"Saved to {path}")


def load_game(game: GameState, path: Path) -> GameState:
    new_game = GameState()
    if new_game.load_game(str(path)):
        print(f"Loaded from {path}")
        return new_game
    print("Load failed; keeping current game.")
    return game


def print_help() -> None:
    print(
        "Commands:\n"
        "  help                       Show this message\n"
        "  stats                      Show colony summary\n"
        "  drones                     List drones\n"
        "  hatch [name]               Hatch a new drone\n"
        "  assign <idx> <job>         Assign drone to job (gatherer_cycles/gatherer_bitcoins/gatherer_silicon/data_broker/defending/builder/...)\n"
        "  unassign <idx>             Set drone back to merchant\n"
        "  tick <minutes>             Advance time (default FPS 60)\n"
        "  purchase <building>        Buy a building (farm, mine, lab, ...)\n"
        "  craft recipes              List available crafting recipes\n"
        "  craft queue                View crafting queue and inventory\n"
        "  craft start <recipe_id>    Start crafting a limb\n"
        "  craft equip <drone> <idx>  Equip crafted limb onto a drone\n"
        "  craft collect              Move completed limbs into inventory\n"
        "  save [file]                Save game (default savegame.json)\n"
        "  load [file]                Load game (default savegame.json)\n"
        "  quit                       Exit\n"
    )


# =============================================================================
# Command processing
# =============================================================================

def execute_cli_command(
    game: GameState,
    cmd: str,
    args: Sequence[str],
) -> Tuple[GameState, bool]:
    """Execute a single CLI command. Returns updated game and continue flag."""
    if cmd in {"quit", "exit"}:
        return game, False
    if cmd == "help":
        print_help()
        return game, True
    if cmd == "stats":
        show_stats(game)
        return game, True
    if cmd == "drones":
        list_drones(game)
        return game, True
    if cmd == "hatch":
        name = args[0] if args else None
        hatch(game, name)
        return game, True
    if cmd == "assign":
        if len(args) < 2:
            print("Usage: assign <idx> <job>")
            return game, True
        try:
            idx = int(args[0])
        except ValueError:
            print("Index must be an integer.")
            return game, True
        job = args[1]
        assign_job(game, idx, job)
        return game, True
    if cmd == "unassign":
        if len(args) < 1:
            print("Usage: unassign <idx>")
            return game, True
        try:
            idx = int(args[0])
        except ValueError:
            print("Index must be an integer.")
            return game, True
        assign_job(game, idx, None)
        return game, True
    if cmd == "tick":
        try:
            minutes = float(args[0]) if args else 1.0
        except ValueError:
            print("Minutes must be a number.")
            return game, True
        advance_time(game, minutes * 60)
        print(f"Advanced {minutes} minute(s).")
        return game, True
    if cmd == "purchase":
        if not args:
            print("Usage: purchase <building>")
            return game, True
        purchase(game, args[0])
        return game, True
    if cmd == "craft":
        handle_craft_command(game, args)
        return game, True
    if cmd == "save":
        filename = args[0] if args else "savegame.json"
        save_game(game, Path(filename))
        return game, True
    if cmd == "load":
        filename = args[0] if args else "savegame.json"
        game = load_game(game, Path(filename))
        return game, True

    print("Unknown command. Type 'help'.")
    return game, True


def run_command_sequence(game: GameState, commands: Sequence[str]) -> GameState:
    """Run a sequence of commands (e.g., from a script or file)."""
    for raw in commands:
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        try:
            parts = shlex.split(raw)
        except ValueError as err:
            print(f"Parse error in command '{raw}': {err}")
            continue
        cmd = parts[0].lower()
        args = parts[1:]
        game, keep_running = execute_cli_command(game, cmd, args)
        if not keep_running:
            break
    return game


def repl(game: GameState) -> None:
    print("=" * 60)
    print("SIMULACRA RANCHER - TERMINAL EDITION")
    print("Type 'help' for commands.")
    print("=" * 60)

    while True:
        try:
            raw = input("> ")
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break

        if not raw.strip():
            continue

        try:
            parts = shlex.split(raw)
        except ValueError as err:
            print(f"Parse error: {err}")
            continue

        cmd = parts[0].lower()
        args = parts[1:]
        game, keep_running = execute_cli_command(game, cmd, args)
        if not keep_running:
            break


# =============================================================================
# Automation (runs through this entry point)
# =============================================================================

def _automation_print_state(game: GameState) -> None:
    stats = game.get_game_stats()
    print(
        f"\nTIME: {stats['time_played']/60:.1f}min | "
        f"Y{stats['pulse_year']} {stats['pulse_phase'].upper()} | "
        f"WEALTH: {stats['player_value']:.0f}"
    )
    gatherer_total = stats.get('gatherer_cycles', 0) + stats.get('gatherer_bitcoins', 0) + stats.get('gatherer_silicon', 0)
    print(
        f"Drones: {stats['alive_drones']} "
        f"({stats['merchants']}M/{gatherer_total}G/"
        f"{stats['defenders']}D/{stats['trainers']}T)"
    )
    print(format_resource_line(game))


def _automation_decision(game: GameState) -> bool:
    """Aria's decision tree - updated for new systems (loot boxes, graveyard harvesting)."""
    stats = game.get_game_stats()
    alive = [d for d in game.drones if d.is_alive]

    # Resource balance check (RTS-style resource extraction from graveyard)
    # Need dead drones in graveyard to harvest from!
    graveyard_size = len([d for d in game.graveyard_manager.dead_drones if not d.is_harvested()])
    
    # RTS-style: Each dead drone can be harvested ONCE for ONE resource type (cycles, bitcoins, or silicon)
    # The other two resources are discarded - strategic choice!
    cycle_gatherers = stats.get('gatherer_cycles', 0)
    bitcoin_gatherers = stats.get('gatherer_bitcoins', 0)
    silicon_gatherers = stats.get('gatherer_silicon', 0)
    total_gatherers = cycle_gatherers + bitcoin_gatherers + silicon_gatherers
    
    # If graveyard has drones but not enough gatherers, assign gatherers (PRIORITY!)
    # Prioritize cycles (main currency) but also need bitcoins/silicon for crafting/building
    if graveyard_size > 0 and total_gatherers < 3 and stats['merchants'] > 0:
        merchants = [d for d in alive if d.current_job is None]
        if merchants:
            # Prioritize cycles, but also assign bitcoins/silicon gatherers if needed
            if cycle_gatherers < 2:
                print(
                    f"DECISION: Graveyard has {graveyard_size} dead drones, "
                    f"assigning cycle gatherer (have {cycle_gatherers} cycle gatherers)"
                )
                assign_job(game, game.drones.index(merchants[0]), "gatherer_cycles")
                return True
            elif bitcoin_gatherers == 0 and stats['bitcoins'] < 50:
                print(f"DECISION: Need bitcoins, assigning bitcoin gatherer")
                assign_job(game, game.drones.index(merchants[0]), "gatherer_bitcoins")
                return True
            elif silicon_gatherers == 0 and stats['silicon'] < 50:
                print(f"DECISION: Need silicon, assigning silicon gatherer")
                assign_job(game, game.drones.index(merchants[0]), "gatherer_silicon")
                return True

    # Defender ratio check (need defenders to fight raids and get dead drones!)
    defender_ratio = stats['defenders'] / max(1, stats['alive_drones'])
    if defender_ratio < 0.3 and stats['merchants'] > 1:
        merchants = [d for d in alive if d.current_job is None]
        if merchants:
            print(
                f"DECISION: Only {defender_ratio*100:.0f}% defenders, need more! "
                "Defenders fight raids -> dead raiders -> graveyard -> resources!"
            )
            assign_job(game, game.drones.index(merchants[0]), "defending")
            return True

    # Buy loot boxes when we have cycles and boxes available (but be VERY conservative!)
    # Only buy if we have enough cycles to sustain current drones + new one for 4+ hours
    cycles_needed_per_drone = 0.25 * 60  # 15 cycles per hour per drone
    cycles_buffer = cycles_needed_per_drone * (stats['alive_drones'] + 1) * 4  # 4 hour buffer
    
    # Also need gatherers harvesting to sustain growth
    has_gatherers = total_gatherers > 0
    has_graveyard = graveyard_size > 0
    
    if (stats['cycles'] >= 100 + cycles_buffer and 
        game.loot_box_pool > 0 and 
        stats['alive_drones'] < 15 and  # Lower max to be more conservative
        stats['cycles'] > 1000 and  # Need good reserves
        has_gatherers and has_graveyard):  # Only buy if we can sustain new drones
        print(f"DECISION: Have {stats['cycles']:.0f} cycles (buffer: {cycles_buffer:.0f}) and {game.loot_box_pool} boxes, buying loot box")
        result = game.open_loot_box()
        if result and result.get('drone'):
            new_drone = result['drone']
            # Assign based on needs (prioritize cycles)
            if cycle_gatherers < 2 and graveyard_size > 0:
                assign_job(game, game.drones.index(new_drone), "gatherer_cycles")
                print(f"   Assigned {new_drone.name} to cycle gathering (extract cycles from dead drones)")
            elif stats['defenders'] < 3:
                assign_job(game, game.drones.index(new_drone), "defending")
                print(f"   Assigned {new_drone.name} to defending (fight raids for dead drones)")
            else:
                print(f"   {new_drone.name} stays merchant (economy stable)")
        return True

    # Buy buildings if we have resources
    if stats['cycles'] >= 10 and stats['silicon'] >= 50:
        if game.purchase_building(BuildingType.FARM):
            print("DECISION: Bought Farm to boost cycle harvesting")
            return True

    # Train drones if economy is stable
    if stats['merchants'] >= 3 and stats['cycles'] > 500:
        merchants = [d for d in alive if d.current_job is None and d.can_train]
        if merchants and not game.training_manager.is_training(merchants[0].id):
            print(
                f"DECISION: Economy stable, training {merchants[0].name} "
                "for 12h (STR - risk of injury/death!)"
            )
            game.start_training_session(merchants[0].id, "STR", 12)
            return True

    # Buy more buildings if rich
    if stats['cycles'] >= 200 and stats['total_buildings'] > 3:
        if game.purchase_building(BuildingType.WAREHOUSE):
            print("DECISION: Rich! Buying Warehouse")
            return True

    return False


def _automation_aria(game: GameState) -> None:
    print("=" * 60)
    print("ARIA AUTOMATION - Simulating 24 in-game hours via game.py entry")
    print("=" * 60)
    print("\n[CORE LOOP] Fight -> Die -> Graveyard -> Harvest -> Survive -> Repeat")
    print("   Resources come from DEAD DRONES in the graveyard!")
    print("   Gatherers extract resources from dead drones (RTS-style: choose cycles, bitcoins, or silicon).")
    print("   Defenders fight raids -> dead raiders -> graveyard -> resources!")

    _automation_print_state(game)

    print("\n[STRATEGY] Initial setup:")
    print("   - Assign 3 defenders (fight raids -> dead raiders -> graveyard)")
    print("   - Keep 7 merchants (will assign gatherers when graveyard has drones)")
    print("   - Buy loot boxes when cycles available (100 cycles each, 1 box every 5 min)")

    # Start with defenders to fight raids and get dead drones
    for i in range(min(3, len(game.drones))):
        assign_job(game, i, "defending")

    _automation_print_state(game)

    target_minutes = 60 * 24  # 24 hours
    check_interval = 30       # minutes between decisions

    for minute in range(0, target_minutes, check_interval):
        print(f"\n[TIME] --- Running to minute {minute + check_interval} ---")

        ticks = int((check_interval * 60) / SECONDS_PER_TICK)
        colony_dead = False
        for _ in range(ticks):
            game.update(SECONDS_PER_TICK)
            if not any(d.is_alive for d in game.drones):
                colony_dead = True
                break

        if colony_dead:
            print("\n[GAME OVER] All drones dead!")
            break

        _automation_print_state(game)

        for _ in range(3):
            if not _automation_decision(game):
                break

    print("\n" + "=" * 60)
    print("GAME SESSION COMPLETE")
    print("=" * 60)

    stats = game.get_game_stats()
    print("\n[FINAL STATS]")
    print(
        f"   Survived: {stats['time_played']/60:.0f} minutes "
        f"({stats['time_played']/3600:.1f} hours)"
    )
    print(f"   Pulse Year: {stats['pulse_year']} | Phase: {stats['pulse_phase']}")
    print(f"   Drones: {stats['alive_drones']} alive, {stats['dead_drones']} dead")
    print(f"   Graveyard: {len(game.graveyard_manager.dead_drones)} dead drones (harvestable)")
    print(f"   Clock Cycles: {stats['cycles']:.0f}/{stats['cycle_cap']:.0f}")
    print(f"   Bitcoins: {stats['bitcoins']:.0f}")
    print(f"   Silicon: {stats['silicon']:.0f}")
    print(f"   Loot Boxes: {game.loot_box_pool} available, {game.total_cycles_sunk:.0f} cycles sunk")
    print(f"   Wealth: {stats['player_value']:.0f}")
    print(f"   Buildings: {stats['total_buildings']}")

    if stats['alive_drones'] > 0:
        print(f"\n[SUCCESS] Colony survived {stats['time_played']/3600:.1f} hours!")
    else:
        print("\n[FAILURE] Colony collapsed!")

    print("\n[DRONES] Status:")
    alive_count = 0
    for drone in game.drones:
        if drone.is_alive:
            alive_count += 1
            total_stats = sum(drone.stats.values())
            print(
                f"   {drone.name}: "
                f"{drone.stats['STR']}/{drone.stats['DEX']}/{drone.stats['CON']}/"
                f"{drone.stats['INT']}/{drone.stats['WIS']}/{drone.stats['CHA']} "
                f"(total: {total_stats}) | "
                f"{drone.hp}/{drone.max_hp} HP | "
                f"Job: {drone.current_job or 'merchant'}"
            )
            if alive_count >= 5:
                remaining = stats['alive_drones'] - 5
                if remaining > 0:
                    print(f"   ... and {remaining} more drones")
                break


def _automation_capture_demo(game: GameState) -> None:
    print("=" * 60)
    print("CAPTURE DEMO - Guaranteed limb drops via game.py entry")
    print("=" * 60)

    # Use only the first four drones as elite defenders
    elite = game.drones[:4]
    for drone in game.drones[4:]:
        drone.is_alive = False
    game.drones = elite

    # Supercharge defenders so they win the raid handily
    for drone in game.drones:
        assign_job(game, game.drones.index(drone), "defending")
        for stat in drone.stats:
            drone.stats[stat] = 12
        drone.max_hp = 500
        drone.hp = drone.max_hp

    # Guarantee capture odds for the demo
    game.capture_manager.dismember_chance = 1.0
    game.capture_manager.loot_chance = 1.0

    # Ensure the colony is well-stocked
    game.resource_manager.storage.cycles = 1000.0

    captured = []
    for attempt in range(1, 6):
        print(f"\n[DEMO] Raid attempt {attempt}...")
        game.spawn_raid()

        steps = 0
        while game.active_combat and steps < 5000:
            game.update(SECONDS_PER_TICK)
            steps += 1

        if game.active_combat is not None:
            print("[DEMO] Combat did not resolve within the expected window.")
            return

        print(f"[DEMO] Combat resolved in {steps} ticks.")
        loot_summary = game.capture_manager.get_loot_summary()
        captured = [d.name for d in game.drones if d.is_wild]

        _automation_print_state(game)
        print("\n[DEMO] Capture Summary")
        print(f"  Limb inventory: {loot_summary or 'None'}")
        if captured:
            print(f"  Captured drones: {', '.join(captured)}")
            break
        else:
            print("  Captured drones: None yet. Preparing for another raid...")
            for drone in game.drones[:4]:
                drone.hp = drone.max_hp

    if not captured:
        print("\n[DEMO] No captured drones after multiple attempts. Check capture logic or odds.")


def run_automation(game: GameState, name: str) -> None:
    if name == "aria":
        _automation_aria(game)
    elif name == "capture_demo":
        _automation_capture_demo(game)
    else:
        raise ValueError(f"Unknown automation scenario: {name}")


# =============================================================================
# Entry point
# =============================================================================

def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Simulacra Rancher CLI")
    parser.add_argument(
        "--load",
        metavar="FILE",
        type=Path,
        help="Load save file before starting",
    )
    parser.add_argument(
        "--commands",
        metavar="FILE",
        type=str,
        help="Run commands from file (use '-' to read from stdin)",
    )
    parser.add_argument(
        "--no-interactive",
        action="store_true",
        help="Exit after running command script (skip REPL)",
    )
    parser.add_argument(
        "--automation",
        choices=["aria", "capture_demo"],
        help="Run an automation scenario via this entry point",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    game = GameState()
    if args.load:
        game = load_game(game, args.load)

    if args.commands:
        if args.commands == "-":
            command_lines = [line.rstrip("\n") for line in sys.stdin]
        else:
            command_lines = Path(args.commands).read_text().splitlines()
        game = run_command_sequence(game, command_lines)
        if args.no_interactive and not args.automation:
            return 0

    if args.automation:
        run_automation(game, args.automation)
        return 0

    try:
        repl(game)
    except KeyboardInterrupt:
        print("\nGoodbye.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

