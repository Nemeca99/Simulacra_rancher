# SIMULACRA RANCHER - BACKEND STATUS

**Last Updated:** November 8, 2025

---

## ✅ COMPLETED SYSTEMS

### 1. **Core Game Loop** (60 FPS)
- **File:** `game_systems/game_state.py`
- **Status:** ✅ Working, tested, integrated

**Features:**
- 60 FPS tick rate (1/60 second delta time)
- Resource gathering (food from farmers)
- Resource consumption (0.25 food/drone/min)
- Economy tick (merchant income + wages + maintenance)
- Passive healing (5s workers, 2.5s soldiers)
- Starvation deaths (random when food <= 0)
- Raid spawning (first at 72hr, then every 60min)
- Auto-save (every 60 seconds)

**Balance Verified:**
- 3 farmers + 7 merchants = sustainable + profitable
- 5 farmers + 5 merchants = food surplus
- 0 farmers = death in ~20 minutes

---

### 2. **Drone System**
- **File:** `game_systems/drone.py`
- **Status:** ✅ Working, tested

**Features:**
- 6 core stats: STR, DEX, CON, INT, WIS, CHA (all start at 1)
- HP formula: `10 + (CON × 10)` (CON 1 = 20 HP)
- Random stat generation with bonus chance
- Passive healing (workers 5s interval, soldiers 2.5s)
- Job assignment tracking
- Personality seed for AI integration
- Death states (combat, starvation, training)
- Save/load serialization

**Current HP System:**
- Base: 10 HP
- CON scaling: +10 HP per CON point
- Example: CON 1 = 20 HP, CON 5 = 60 HP

---

### 3. **Resource System**
- **File:** `game_systems/resources.py`
- **Status:** ✅ Working, tested

**Resources:**
- **Food:** Keeps drones alive (0.25/drone/min consumption)
- **Ore:** For crafting (Phase 2)
- **Wood:** For crafting (Phase 2)
- **Coins:** Currency (float for fractional accumulation)

**Starting Resources:**
- Food: 50 (20 min survival buffer)
- Coins: 500 (10 min merchant income)
- Ore: 0
- Wood: 0

**Production:**
- Farmers: 2 food/min per farmer (1 food per 30 seconds)
- Modified by building bonuses

**Storage:**
- Formula: `drones × (2 + warehouses × 0.1)`
- 10 drones, 0 warehouses = 20 capacity
- 10 drones, 10 warehouses = 30 capacity

---

### 4. **Job System**
- **File:** `game_systems/jobs.py`
- **Status:** ✅ Working, basic integration

**Job Types:**
- **Merchant** (unassigned) - Earns 5 coins/min
- **Farming** - Produces food
- **Mining** - Produces ore (Phase 2)
- **Lumberjack** - Produces wood (Phase 2)
- **Defending** - Combat role
- **Training** - Stat improvement (Phase 2 integration)
- **Research** - Tech unlocks (Phase 2 integration)

**Wages:**
- First 10 drones: FREE (basic/soldier jobs)
- Drones 11+: Pay wages based on job tier
  - Basic (farming, mining, lumber): 0.5 coins/min
  - Advanced (smith, weaver, research): 10 coins/min
  - Soldiers: 1 coin/min

---

### 5. **Building System** ✨ NEW
- **File:** `game_systems/buildings.py`
- **Status:** ✅ Working, tested, integrated

**Cost Formula:** `base_cost × 2^(count)`
- Exception: Roads stay flat at 1 coin

**Basic Tier (base: 1 coin):**
- **Farm** - +0.05% food production per farm
- **Mine** - +0.05% ore production per mine  
- **Sawmill** - +0.05% wood production per sawmill

**Advanced Tier (base: 100 coins):**
- **Warehouse** - +10% storage capacity per warehouse
- **Smelter** - +0.001% to smith-crafted item stats per smelter
- **Lab** - +0.001% base stats per lab, -0.03% research cost per lab

**Expert Tier (base: 1000 coins):**
- **Training Ground** - Reduces injury risk, +1hr training soft cap per ground
- **Hospital** - +1% healing rate per hospital, enables limb regrowth
- **Road** - -0.01% raid size per road, costs 0.10 coins/min maintenance

**Building Bonuses:**
- Production efficiency (farms/mines/sawmills)
- Storage scaling (warehouses)
- Crafting quality (smelters)
- Research costs (labs)
- Training safety (grounds)
- Healing rate (hospitals)
- Raid difficulty (roads)

**Maintenance:**
- Only roads cost maintenance (0.10 coins/min per road)
- All other buildings are free to maintain

---

### 6. **Save/Load System**
- **File:** `game_systems/game_state.py`
- **Status:** ✅ Working, tested

**Saves:**
- Game time, raid timers, raid queue
- All drones (stats, HP, jobs, alive status)
- All resources (food, ore, wood, coins)
- All buildings (counts per type)
- Auto-saves every 60 seconds

**File Format:** JSON (`savegame.json`)

---

### 7. **Player Actions**
- **File:** `game_systems/game_state.py`
- **Status:** ✅ Working, tested

**Available Actions:**
- `hatch_drone(name, bonus_percent)` - Create new drone
- `assign_job(drone_id, job)` - Assign/unassign jobs
- `purchase_building(building_type)` - Buy buildings
- `spawn_raid()` - Trigger raid (manual or auto)
- `save_game(filepath)` - Save game state
- `load_game(filepath)` - Load game state
- `get_game_stats()` - Get current game state for UI

---

## ⏳ PARTIALLY COMPLETE

### 1. **Combat System**
- **File:** `game_systems/combat_v2.py`
- **Status:** ⚠️ Exists but NOT integrated into game loop

**Features (in combat_v2.py):**
- Turn-based combat
- 6-stat damage calculation
- Hit chance based on DEX
- Critical hits
- Pause/resume raids
- Raider stat scaling (+1 random stat per minute)

**NOT YET INTEGRATED:**
- Raid spawning creates queue entry but doesn't start combat
- No defenders vs raiders combat resolution
- No base HP damage on defeat
- No game over on total defeat

---

### 2. **Training System**
- **File:** `game_systems/training.py`
- **Status:** ⚠️ Exists but NOT integrated into game loop

**Features (in training.py):**
- 1-hour training sessions
- Stat gain formulas
- Injury/death chance
- Soft/hard caps

**NOT YET INTEGRATED:**
- Training tick in game loop (drones don't gain stats yet)
- Training ground injury reduction bonus
- Training ground soft cap extension

---

### 3. **Research System**
- **File:** `game_systems/research.py`
- **Status:** ⚠️ Exists but NOT hooked up

**Features (in research.py):**
- Tech tree with 3 branches
- Soft/hard points system
- Cost scaling

**NOT YET INTEGRATED:**
- Lab cost reduction bonus
- Lab base stat bonus
- Research unlocking upgrades

---

## ❌ NOT STARTED (Phase 2+)

### 1. **Limb System**
- 6 body parts (head, torso, 2 arms, 2 legs)
- HP per limb (100 total base)
- 50% chance to hit limb vs body
- Limb destruction mechanics
- Head = instant death
- Hospital regrowth over time

### 2. **Crafting System**
- Smith crafts: limbs, weapons, armor
- Ore + wood costs
- Quality tiers (basic, iron, steel, legendary)
- Smelter quality bonus

### 3. **Equipment System**
- Limbs as equippable items
- Swap limbs between drones
- Inventory management
- Repair damaged limbs in hospital

### 4. **Advanced Combat**
- Limb targeting in combat
- Equipment bonuses in combat
- Special abilities
- Status effects

---

## 📊 CURRENT GAME BALANCE

**Starting State:**
- 10 free drones (all 1/1/1/1/1/1 stats)
- 50 food (20 min buffer)
- 500 coins (10 min merchant income)
- 0 buildings

**Viable Strategies:**
- **3 farmers + 7 merchants** = +3.5 food/min, +35 coins/min (OPTIMAL)
- **5 farmers + 5 merchants** = +7.5 food/min, +25 coins/min (safe)
- **0 farmers** = death in ~20 minutes (emergency mode)

**Resource Rates:**
- Food consumption: 0.25/drone/min
- Food production: 2/farmer/min
- Merchant income: 5 coins/min
- Road maintenance: 0.10 coins/min per road

**Raid Timing:**
- First raid: 72 hours (259,200 seconds)
- Subsequent raids: every 60 minutes (3,600 seconds)
- Raids can be paused by player
- Raids stack if not defeated

---

## 🧪 TESTING STATUS

**Passing Tests:**
- ✅ Hatch drone
- ✅ Assign job
- ✅ Player value calculation
- ✅ Save/Load system
- ✅ Game stats
- ✅ Raid spawning (queue only)
- ✅ Game loop integration
- ✅ Building costs
- ✅ Production bonuses
- ✅ Storage scaling
- ✅ Maintenance costs
- ✅ Building purchase
- ✅ Buildings in game loop
- ✅ Road maintenance

**Simulation Tests:**
- ✅ 30 minutes (baseline starvation)
- ✅ 30 minutes (balanced economy)
- ✅ 2 hours (long-term viability)

**Files:**
- `simulation/test_backend_functions.py`
- `simulation/test_game_balance.py`
- `simulation/test_buildings.py`

---

## 📁 FILE STRUCTURE

```
game_systems/
├── __init__.py
├── drone.py              ✅ Complete
├── resources.py          ✅ Complete
├── jobs.py               ✅ Complete (basic)
├── buildings.py          ✅ Complete
├── game_state.py         ✅ Complete (core loop)
├── combat_v2.py          ⚠️  Not integrated
├── training.py           ⚠️  Not integrated
├── research.py           ⚠️  Not integrated
├── crafting.py           ❌ Stub only
└── README.md

simulation/
├── test_backend_functions.py  ✅ Passing
├── test_game_balance.py       ✅ Passing
└── test_buildings.py           ✅ Passing
```

---

## 🎯 NEXT STEPS

**Phase 1 Completion (Backend):**
1. Integrate training system into game loop
2. Integrate research system
3. Integrate combat system (raid resolution)
4. Apply building bonuses to training/research/combat
5. Game over condition (0 drones)

**Phase 2 (Complex Systems):**
1. Limb system design and implementation
2. Crafting system (smith makes items)
3. Equipment system (swap limbs, inventory)
4. Advanced combat with limbs

**Phase 3 (UI/Frontend):**
1. Terminal UI for testing
2. Pygame graphics
3. Steam release preparation

---

## 💡 DESIGN PHILOSOPHY

**What's Working:**
- Simple, balanced resource economy
- Exponential building costs create meaningful choices
- Passive bonuses stack additively (clear, predictable)
- No time-gating (instant actions)
- Auto-save prevents lost progress

**Design Principles:**
- Function over form (get it working first)
- Test-driven (simulation validates balance)
- Incremental complexity (Phase 1 → Phase 2 → Phase 3)
- Player agency (pause raids, assign jobs, build economy)

---

## 🔧 KNOWN ISSUES

**None** - All implemented systems are working!

**Potential Future Issues:**
- Combat not integrated yet (raid queue builds up but doesn't resolve)
- Training doesn't progress yet
- Research doesn't unlock anything yet
- No limb system yet (just HP pool)

---

**Backend is SOLID for Phase 1 core loop!** 💾

