# GAME SYSTEMS - NEW GAME CODE

**This folder contains the NEW idle defense / Tamagotchi hybrid game systems**

---

## Files

**`jobs.py`** - Job Assignment System
- 6 training jobs (one per stat)
- 7 defending jobs (Tank, DPS, Healer, Support)
- 7 gathering jobs (Farming, Mining, Lumberjack, Smith, Weaver, Alchemist, Research)
- Job efficiency calculations
- Job slot limits

**`combat.py`** - Raid & Auto-Combat System
- Raid spawning based on player value
- Auto-combat with role-based behavior
- Aggro system for tanks
- Victory/defeat conditions
- Damage calculations

**`crafting.py`** - Item Creation System
- Smith: Weapons & armor from ore/wood
- Weaver: Enchantments (max 1)
- Alchemist: Auto-use potions (max 1)
- Item rarities (Common → Legendary)
- Craft quality based on crafter stats

**`research.py`** - Tech Tree System
- Technology definitions
- Research with auto-coin spending
- Failure chance system
- Global modifiers (gathering rate, combat power, etc)
- Example tech tree with prerequisites

**`resources.py`** - Resource Management
- Food, Ore, Wood, Coins
- Production and consumption rates
- Storage limits (upgradeable)
- Resource cost definitions

**`game_state.py`** - Central Game Controller
- Ties all systems together
- Main game loop (update tick)
- Player value calculation
- Save/load system
- Game statistics

---

## Status

**Current:** Skeleton structure only (no logic implemented yet)

**Next:** Implement Phase 1 systems (see PHASE1_PLAN.md in project root)

---

## How To Use

```python
from game_systems import GameState

# Initialize game
game = GameState()

# Main loop
while True:
    game.update(delta_time=1.0)  # 1 second tick
    # ... render, input handling, etc
```

All systems are integrated through `GameState` class.

---

**Clean. Modular. Ready to implement.** 💾

