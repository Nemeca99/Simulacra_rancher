# SIMULACRA RANCHER - FILE CLEANUP GUIDE

## 🎮 NEW GAME (Phase 1 Complete - Digital Resources)

### Core Systems (✅ KEEP)
```
game_systems/
├── combat.py          ✅ Turn-based RPS combat
├── resources.py       ✅ Cycles/Bitcoins/Silicon
├── gathering.py       ✅ Inventory-based gathering
├── pulse.py           ✅ Digital seasons (phase pools)
├── events.py          ✅ Random digital events
├── jobs.py            ✅ Job assignments (farmers, data brokers, etc.)
├── buildings.py       ✅ Building system
├── equipment.py       ✅ Limb system (Small/Med/Large)
├── drone.py           ✅ Drone dataclass
├── training.py        ✅ Training system
├── research.py        ✅ Tech tree (Phase 2 stub)
├── crafting.py        ✅ Crafting (Phase 2 stub)
└── game_state.py      ✅ Main game loop
```

### Tests (✅ KEEP)
```
simulation/
├── aria_plays_simulacra.py       ✅ Main AI test (8 hours)
├── test_phase1_integration.py    ✅ Integration tests (10/10 passing)
├── test_backend_functions.py     ✅ Backend unit tests
├── test_buildings.py             ✅ Building system tests
└── test_game_balance.py          ✅ Balance simulations
```

---

## 🗑️ OLD GAME (Discord Bot / Pre-Refactor)

### Old Simulation Engines (❌ DELETE or ARCHIVE)
```
simulation/
├── full_simulation_engine.py      ❌ Discord bot simulation (imports core/mod_system)
├── infinite_simulation_engine.py  ❌ Discord bot simulation
├── school_system.py               ❌ Discord bot feature
├── standalone_mod_system.py       ❌ Discord bot mod system
├── quick_test_sim.py              ❌ Old quick test
├── quick_test_sim_OLD.py          ❌ Even older test
└── ai_plays_game.py               ❌ References food/ore (pre-refactor)
```

### Old Training Debug Tests (❌ DELETE - Fixed Issues)
```
simulation/
├── test_training_correct.py
├── test_training_debug.py
├── test_training_detailed.py
├── test_training_final.py
├── test_training_fixed.py
├── test_training_integration.py
├── test_training_verbose.py
└── test_training_with_food_check.py
```
**Reason:** These were all debug/iteration tests when we fixed training. Not needed anymore.

### Old Combat Tests (❌ CHECK)
```
simulation/
├── test_combat_integration.py  ❓ Might be Phase 1 (check references)
├── test_combat_victory.py      ❓ Might be Phase 1 (check references)
└── test_fixed_costs_simple.py  ❓ Unknown purpose
```

### Old Archive Folder (❌ PROBABLY DELETE)
```
simulation/archive/
├── auto_stress_test_v2.py
├── auto_stress_test.py
├── complete_game_simulation.py
├── full_simulation_test_v2.py
├── full_simulation_test.py
├── monthly_simulation_test.py
├── simulated_discord_test.py
└── test_solo_development.py
```
**Reason:** All old iterations/tests

### Old Data Folders (❌ DISCORD BOT DATA)
```
simulation/data/
├── beautiful_progress_mods.db
├── direct_import_mods.db
├── full_simulation_mods.db
├── infinite_simulation_mods.db
├── simulation_mods.db
├── test_mods.db
└── [many more .db files]
```
**Reason:** Discord bot mod databases - not related to current game

---

## 📋 RECOMMENDED ACTIONS:

**Option 1: SAFE CLEANUP (Recommended)**
1. Move all OLD files to `F:\Archive_Projects\Simulacra_OLD\`
2. Keep only NEW files in `F:\Archive\`
3. Preserve everything (just organized)

**Option 2: AGGRESSIVE CLEANUP**
1. Delete all old simulation engines
2. Delete all training debug tests
3. Delete simulation/archive/ folder
4. Delete simulation/data/ folder
5. Delete simulation/engines/ folder
6. Keep only Phase 1 tests

---

**What do you want me to do?**

