# Storage Optimization Analysis

## Current State (JSON)

**What's Being Saved:**
- ✅ Drones (all data)
- ✅ Resources (cycles, bitcoins, silicon)
- ✅ Buildings
- ✅ Research progress
- ✅ Job XP
- ✅ Crafting queue & inventory

**What's NOT Being Saved (BUGS!):**
- ❌ **Graveyard** (dead drones - LOST ON RELOAD!)
- ❌ **Loot box pool** (available boxes, timer)
- ❌ **Active loot bonuses** (time-based boosts)
- ❌ **Consumption timers** (predator feeding schedules)
- ❌ **Training sessions** (active training progress)
- ❌ **Active combat state** (ongoing raids)
- ❌ **Capture manager** (collected limbs)
- ❌ **Pulse manager** (current phase, elapsed time)
- ❌ **Event manager** (active events)

**Problems with JSON:**
1. **Performance**: Slow for large datasets (100+ drones = huge file)
2. **Atomic writes**: Risk of corruption if game crashes during save
3. **No querying**: Can't efficiently search/filter data
4. **No relationships**: Everything is flat, hard to maintain
5. **Versioning**: Hard to migrate old saves
6. **Missing data**: Easy to forget to save new systems

---

## Recommended Solution: **SQLite**

### Why SQLite?

✅ **Single file** - Easy to backup/share (like JSON)  
✅ **Fast** - Binary format, indexed queries  
✅ **ACID transactions** - Atomic saves (no corruption)  
✅ **Structured** - Tables for different data types  
✅ **Queryable** - Can search/filter efficiently  
✅ **Built into Python** - No external dependencies  
✅ **Portable** - Works everywhere Python works  
✅ **Versioning** - Easy to add migration scripts  

### Alternative Options

**MessagePack** (Binary JSON):
- ✅ Faster than JSON
- ✅ Smaller file size
- ❌ Still flat structure
- ❌ No querying
- ❌ Still need to save everything at once

**Pickle**:
- ✅ Python native
- ❌ Security risk (can execute code)
- ❌ Not portable across Python versions
- ❌ No querying

**PostgreSQL/MySQL**:
- ✅ Full-featured
- ❌ Overkill for single-player game
- ❌ Requires server setup
- ❌ Not portable

**Rust + Python (via PyO3)**:
- ✅ Extremely fast
- ❌ Complex build process
- ❌ Overkill for save files
- ❌ Harder to debug

---

## Proposed SQLite Schema

```sql
-- Core game state
CREATE TABLE game_meta (
    key TEXT PRIMARY KEY,
    value TEXT
);

-- Drones
CREATE TABLE drones (
    id TEXT PRIMARY KEY,
    name TEXT,
    rarity TEXT,
    stats_json TEXT,  -- JSON for stats dict
    hp INTEGER,
    max_hp INTEGER,
    current_job TEXT,
    job_experience INTEGER,
    is_alive BOOLEAN,
    is_wild BOOLEAN,
    injury_debuff INTEGER,
    can_rename BOOLEAN,
    can_train BOOLEAN,
    hunger REAL,
    happiness REAL,
    personality_seed INTEGER,
    equipment_json TEXT,  -- JSON for equipment
    inventory_json TEXT,  -- JSON for inventory
    inventory_mode TEXT
);

-- Dead drones (graveyard)
CREATE TABLE graveyard (
    drone_id TEXT PRIMARY KEY,
    name TEXT,
    size TEXT,
    rarity TEXT,
    stats_json TEXT,
    equipment_value INTEGER,
    time_in_graveyard REAL,
    decay_time REAL,
    harvested_life_material REAL,
    life_material_yield REAL
);

-- Resources
CREATE TABLE resources (
    resource_type TEXT PRIMARY KEY,
    amount REAL,
    cap REAL
);

-- Buildings
CREATE TABLE buildings (
    building_type TEXT PRIMARY KEY,
    count INTEGER,
    last_purchase_time REAL
);

-- Research
CREATE TABLE research (
    tech_id TEXT PRIMARY KEY,
    is_unlocked BOOLEAN,
    is_researched BOOLEAN
);

CREATE TABLE active_research (
    tech_id TEXT PRIMARY KEY,
    researcher_ids_json TEXT,  -- JSON array
    time_elapsed REAL,
    is_paused BOOLEAN
);

-- Job XP
CREATE TABLE job_xp (
    job_name TEXT PRIMARY KEY,
    xp REAL,
    level INTEGER
);

-- Crafting
CREATE TABLE crafting_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipe_id TEXT,
    time_remaining REAL
);

CREATE TABLE crafted_inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    limb_json TEXT  -- JSON for limb
);

-- Training sessions
CREATE TABLE training_sessions (
    drone_id TEXT PRIMARY KEY,
    stat TEXT,
    hours_committed INTEGER,
    time_elapsed REAL,
    is_complete BOOLEAN
);

-- Consumption timers
CREATE TABLE consumption_timers (
    predator_id TEXT PRIMARY KEY,
    time_until_feeding REAL,
    last_fed_time REAL
);

-- Loot box system
CREATE TABLE loot_box_state (
    pool_count INTEGER,
    timer REAL,
    total_cycles_sunk REAL
);

CREATE TABLE active_loot_bonuses (
    bonus_type TEXT PRIMARY KEY,
    time_remaining REAL
);

-- Capture system
CREATE TABLE limb_inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    limb_json TEXT  -- JSON for limb
);

-- Pulse system
CREATE TABLE pulse_state (
    current_phase TEXT,
    pulse_number INTEGER,
    phase_elapsed REAL
);

-- Events
CREATE TABLE active_events (
    event_type TEXT PRIMARY KEY,
    data_json TEXT,
    expires_at REAL
);
```

---

## Migration Strategy

### Phase 1: Dual Save System
1. Keep JSON saves working
2. Add SQLite save alongside
3. Load from SQLite if exists, fallback to JSON
4. Test thoroughly

### Phase 2: Full Migration
1. Make SQLite primary
2. Keep JSON as export/backup option
3. Add migration tool (JSON → SQLite)

### Phase 3: Optimization
1. Add indexes for common queries
2. Implement incremental saves (only changed data)
3. Add compression for large blobs

---

## Implementation Plan

**Estimated Time:** 2-3 days

**Steps:**
1. Create `game_systems/storage.py` with SQLite wrapper
2. Implement save/load methods for each system
3. Add migration from JSON
4. Update `GameState.save_game()` and `load_game()`
5. Test with existing saves
6. Update documentation

**Benefits:**
- ✅ All data saved (no more missing graveyard!)
- ✅ Faster saves/loads
- ✅ Atomic transactions (no corruption)
- ✅ Easy to query ("show all dead drones")
- ✅ Easy to add new fields
- ✅ Better for future features (analytics, replays)

---

## Performance Comparison

**Current (JSON):**
- Save: ~50-200ms (depends on drone count)
- Load: ~50-200ms
- File size: ~100KB-1MB

**SQLite (projected):**
- Save: ~10-50ms (with transactions)
- Load: ~10-50ms (with indexes)
- File size: ~50-500KB (binary format)

**With 1000 drones:**
- JSON: ~2-5 seconds save, ~2-5 seconds load
- SQLite: ~200-500ms save, ~200-500ms load

---

## Recommendation

**Start with SQLite now** - The game is growing, and JSON is already showing limitations. SQLite will:
- Fix the missing save data bugs
- Improve performance as the game scales
- Make future features easier (analytics, replays, modding)
- Provide better data integrity

**Keep JSON as export format** - For sharing saves, backups, or debugging.

