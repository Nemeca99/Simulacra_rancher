# SIMULACRA RANCHER - GPT CONTEXT FILE

**Purpose:** This file provides essential context for AI assistants (especially custom GPTs) to understand Simulacra Rancher's philosophy, tone, systems, and design intent.

**Last Updated:** 2025-11-10 (Phase 2 Physical Combat Complete)

---

## ✧ CORE PHILOSOPHY & TONE

### The Mundanity of Death

**Simulacra Rancher is not about dramatic death. It's about the mundanity of death.**

Inspired by Edge of Tomorrow's tagline "Live. Die. Repeat.
" - but with a crucial difference:

- **Edge of Tomorrow:** Still has human stakes, emotional weight, narrative purpose
- **Simulacra Rancher:** Removes all human stakes. Death is workflow.

When a drone dies, the system logs:
```
[SYSTEM FAILURE] Drone_4 shut down (no cycles)!
[GRAVEYARD] Drone_4 added to graveyard (yields: 64.0 resource value)
```

That's it. Next drone. Next cycle. Workflow.

**The system doesn't care. The player does.**

This neutrality is intentional. The game never tells you to feel bad. It never dramatizes death. It just logs it. The emotion comes from the player, not the game.

### The Contradiction

**The world is neutral. The player is not.**

Players get attached anyway. They feel guilty about recycling Unique drones. They get upset when the colony starves, even though the system is neutral.

That contradiction—neutral system, emotional player—is where the real impact lives.

### Livestock, Not Metaphors

**Edge of Tomorrow uses the loop as philosophy. Simulacra uses it as infrastructure.**

Your drones aren't metaphors for anything. They're livestock. They're economic units. They die, become resources, and feed the next cycle. No deeper meaning—just the loop.

**"Your corpse is worth 64 resource value. Please deposit in the graveyard."**

That is the clearest, coldest, most perfect evolution of "Live. Die. Repeat." you could have created.

---

## 🎮 CORE GAMEPLAY LOOP

**Fight → Die → Graveyard → Harvest → Survive → Repeat**

1. **Fight** - Defend against raids, lose drones in combat/training/breeding
2. **Die** - Dead drones (yours and enemies) go to the graveyard
3. **Graveyard** - All dead drones become harvestable resources (RTS-style resource nodes)
4. **Harvest** - Gatherers extract ONE resource type per dead drone (cycles, bitcoins, or silicon - other two discarded)
5. **Survive** - Use resources to buy loot boxes, breed, train, research, and fight more

**The only way to keep living is to keep fighting and harvesting the dead.**

---

## 🏗️ SYSTEM ARCHITECTURE

### RTS-Style Resource Extraction

**Dead drones are resource nodes (like Tiberium/minerals in Command & Conquer).**

- Each dead drone can be harvested **once** for **one** resource type
- You choose: cycles, bitcoins, or silicon
- The other two resources are **discarded**
- This creates strategic choice: what resource do you need most?

**Gatherer Jobs:**
- `GATHERER_CYCLES` - Extracts cycles from dead drones
- `GATHERER_BITCOINS` - Extracts bitcoins from dead drones
- `GATHERER_SILICON` - Extracts silicon from dead drones

### Loot Box System (Drone Acquisition)

**Drones are acquired through loot boxes, not direct purchase.**

- **Cost:** 100 cycles per box (removed from circulation - cycle sink!)
- **Box Pool:** 1 box added every 5 minutes (can save or use immediately)
- **Contents:**
  - 1 guaranteed drone (Small, rarity-based stats)
  - 2 random bonus items (time-based bonuses that stack!)

**Rarity Tiers:**
- Normal (80%): 1x base stats (1/1/1/1/1/1)
- Rare (10%): 2x base stats (2/2/2/2/2/2)
- Magical (5%): 3x base stats (3/3/3/3/3/3)
- Legendary (4%): 4x base stats (4/4/4/4/4/4)
- Unique (1%): 5x base stats (5/5/5/5/5/5) + unique passives + unique ID

**Important:** Research bonuses do NOT apply to loot boxes. Loot boxes are "outside the farm" - purchased from "the dev." Higher rarity = higher cycle consumption (the downside).

### Unique Drone System

**Unique drones are anomalies - truly one-of-a-kind.**

- Only obtained through loot boxes (1% chance)
- Each has a unique ID (like Blizzard's `name#1234` system)
- Each has passive abilities that excel in specific areas
- Can be placed in Unique Slots to buff nearby drones
- On death, player chooses: **Recycle** (10x value) or **Memorialize** (permanent record, no reward)

**Unique Slots:**
- DEFENSE - Buffs defenders (attack/defense/HP)
- TRAINING - Buffs trainers (training speed/safety)
- GRAVEYARD - Buffs gatherers (harvest rate/yield)
- RESEARCH - Buffs researchers (research speed/cost reduction)
- CRAFTING - Buffs crafters (crafting speed/quality)
- BREEDING - Buffs breeding (success rate/safety)

**The Omega Inversion:** In Edge of Tomorrow, the Omega is special and matters. In Simulacra, Unique drones are special, but they're still livestock. The system doesn't care if you recycle them or memorialize them. That choice is yours.

### Permanent Death & Injury

**Perm death and perm injury are the main mechanics of the game.**

- Every action (training, breeding, combat) has a chance of injury or death
- Injuries are permanent (reduce max HP)
- Death is permanent (no respawns, no revives)
- Healing caps at `max_hp - injury_debuff` (respects permanent injuries)

**This creates real stakes. Every decision matters.**

### Breeding System

**Small + Medium/Large = Offspring**

- Small drone is **consumed** (killed) regardless of success/failure
- Offspring inherits small's stats but template's size
- Success rate: 50% base + 1% per stat point + research bonuses
- **Both offspring and template can be injured or killed during breeding**
- Medium/Large drones can only be obtained through breeding or capture

### Consumption System

**Medium/Large drones are predators - they eat smalls to survive.**

- Medium: 1 small per 24 hours
- Large: 2 smalls per 24 hours
- Priority: Data Brokers → Lumberjacks → Miners → Farmers (eat weakest first)
- Starvation: Predator **LEAVES** (despawns with equipment! Investment LOST!)
- Warning system: 1 hour before leaving

**This creates strategic tension: do you keep predators for combat power, or do you cull them to protect your workforce?**

### Research System (Prestige)

**Research provides permanent bonuses to all future drones.**

- 19 technologies across 7 categories
- Time-based (continuous cycle drain)
- Multiple researchers = faster completion
- Lab buildings reduce cost (-3% per lab)
- **Base stat upgrades = permanent bonuses to all future drones**
- No resets needed (research persists forever)

**This is the prestige system. You're not resetting - you're building permanent power.**

---

## 🎯 DESIGN PRINCIPLES

### 1. Neutrality

**The game never tells you how to feel.**

- No dramatic death animations
- No emotional music
- No narrative commentary
- Just logs. Just data. Just workflow.

The emotion comes from the player, not the game.

### 2. Emergent Narrative

**The story emerges from the mechanics, not from scripted events.**

- Colony collapse patterns
- Resource scarcity
- Strategic decisions
- The "quiet death spiral" (starving with 43 loot boxes and 20 harvestable corpses)

The game doesn't tell you a story. It gives you a system that produces stories.

### 3. Every Action Has Risk

**Nothing is safe. Everything can kill.**

- Training: 0.5% injury, 0.1% death per hour
- Breeding: Injury/death chances for offspring and template
- Combat: Permanent death
- System failure: 2% max HP per second at 0 cycles

**This creates real stakes. Every decision matters.**

### 4. Resources = Dead Drones

**The only way to keep living is to keep fighting and harvesting the dead.**

- Dead drones (yours and enemies) go to the graveyard
- Gatherers extract resources from dead drones
- Resources fuel the next cycle
- More death = more resources = more power = more death

**The loop feeds itself.**

### 5. RTS-Style Resource Extraction

**Dead drones are resource nodes. You choose what to extract.**

- Each dead drone can be harvested once for one resource type
- Strategic choice: cycles (currency), bitcoins (crafting), or silicon (building/hatching)
- The other two resources are discarded
- This creates meaningful decisions: what do you need most right now?

---

## 📊 CURRENT STATE (v2.1.0)

**Status:** v2.1.0 Complete - Phase 2 Physical Combat System ✅

**Systems Implemented:**
- ✅ Loot Box System (drone acquisition, rarity, time-based bonuses)
- ✅ Graveyard System (RTS-style resource extraction)
- ✅ Unique Drone System (passives, slots, memorialization)
- ✅ Breeding System (small + template = offspring)
- ✅ Consumption System (predators eat smalls)
- ✅ Research System (prestige bonuses)
- ✅ Training System (risk/reward stat progression)
- ✅ **Combat System v2.1 (Physical Grabbability System - EVE-style fleet dynamics)**
  - Signature Radius vs Tracking vs Application
  - Soft RPS triangle (directional tendencies)
  - Limb-loss effects (monotonic drift)
  - Grapple system (stateful mechanics)
  - Range brackets and falloff
  - Momentum system (charge attacks, braking)
  - Orientation disruption (soft state)
  - Unique passives integration (combat perturbations)
- ✅ Job System (gatherers, defenders, trainers, researchers, builders)
- ✅ Building System (exponential costs, passive bonuses)
- ✅ Pulse System (digital seasons, phase pools)
- ✅ Event System (random digital events)
- ✅ Save/Load System (SQLite v2.0, JSON legacy support)
- ✅ Web UI (responsive, mobile-first, all features accessible)

**Tests:** 30+ passing ✅ (11 integration + 5 storage + 6 bug + 8+ combat/physical tests)

**Storage:** SQLite v2.0 with complete data persistence, performance optimizations (O(1) drone lookups, cached job lists)

**Web UI:** Complete responsive web interface with all game features accessible via Flask REST API

---

## 🌐 WEB UI IMPLEMENTATION

**Status:** Complete ✅

**Architecture:**
- Flask backend (REST API) on port 8080
- Responsive HTML/CSS/JavaScript frontend
- Mobile-first design (scales to PC)
- Real-time updates (60 FPS game loop, 1s UI refresh)

**Features:**
- **Overview View:** Hatch loot boxes, save game, assign jobs, view buildings
- **Drones View:** View all drones, assign training, breed drones, sell drones
- **Buildings View:** Purchase buildings, view costs and counts by tier
- **Research View:** Tech tree, active research, start/pause/resume/cancel
- **Status View:** Combat status, graveyard stats, training sessions, pulse info
- **Uniques View:** Manage Unique slots, view active/memorialized Uniques
- **Settings View:** Toggle raids, view loot box pool, game information

**API Endpoints:**
- Game state, actions (hatch, save, assign jobs)
- Buildings (get info, purchase)
- Drones (list, sell, details)
- Research (tech tree, start/pause/resume/cancel)
- Training (sessions, start/cancel)
- Combat (status, pause/resume)
- Graveyard (stats)
- Breeding (calculate, breed)
- Settings (get, toggle raids)
- Uniques (list, slot management, death choice)

**Responsive Design:**
- Mobile-first CSS with media queries
- Vertical stacking on mobile, horizontal split on desktop
- Touch-friendly buttons and controls
- Adaptive font sizes and spacing

**Unique Features:**
- Real-time event log (captures game print statements)
- Clock display with pulse phase visualization
- Modal dialogs for complex actions (job assignment, training, breeding)
- Unique death choice modal (recycle vs memorialize)
- Loot box pool display with timer

## 🚀 FUTURE DIRECTION

**Phase 2 (Next):**
- Bulk buy for loot boxes (slight rarity boost)
- Equipment maintenance costs
- Tutorial/help system
- Equipment/inventory viewing UI

**Phase 3 (Future):**
- Pygame graphics (optional alternative UI)
- Sound effects
- Steam preparation

---

## 💡 KEY INSIGHTS FOR AI ASSISTANTS

### When Analyzing Systems:

1. **Think in terms of workflow, not drama.** Death is mundane. Resources are data. The system is neutral.

2. **Understand the contradiction.** The world is neutral, but players feel anyway. That's where the magic is.

3. **Every system feeds the loop.** Fight → Die → Graveyard → Harvest → Survive → Repeat. Every mechanic should reinforce this.

4. **RTS-style resource extraction is core.** Dead drones are resource nodes. You choose what to extract. The other resources are discarded.

5. **Permanent death/injury creates real stakes.** Every action has risk. Every decision matters.

6. **Research is prestige without reset.** You're building permanent power, not restarting.

7. **Unique drones are special, but still livestock.** The system doesn't care if you recycle them or memorialize them. That choice is yours.

### When Suggesting Changes:

- **Maintain neutrality.** Don't add dramatic death animations or emotional music.
- **Reinforce the loop.** Every new system should feed Fight → Die → Graveyard → Harvest → Survive → Repeat.
- **Respect permanent death/injury.** Don't add respawns or revives.
- **Keep RTS-style extraction.** Dead drones are resource nodes. You choose what to extract.
- **Preserve the contradiction.** The world is neutral, but players feel anyway.

---

## 📚 ESSENTIAL FILES FOR CONTEXT

**For full system understanding, read these 10 files:**

1. **README.md** - Main entry point, current state, systems overview
2. **AGENTS.md** - Development history, personality, project structure
3. **docs/GAME_DESIGN.md** - Original vision, core mechanics, inspiration
4. **game_systems/game_state.py** - Central orchestrator, how all systems interact
5. **game_systems/graveyard.py** - RTS-style resource extraction system
6. **game_systems/drone.py** - Core entity, stats, rarity, unique properties
7. **game_systems/unique_drone.py** - Unique drone system, passives, slots, memorialization
8. **game_systems/loot_box.py** - Loot box system, rarity, time-based bonuses
9. **game_systems/jobs.py** - Job system, all drone roles
10. **docs/CURRENT_GAME_STATUS.md** - Current implementation status (may be slightly outdated, but useful for historical context)

**This file (GPT_CONTEXT.md) should be read FIRST** to understand the philosophy and tone before diving into the technical details.

---

---

## 🔧 TECHNICAL SYSTEM DETAILS

### Graveyard System (RTS-Style Resource Extraction)

**Core Mechanics:**
- Dead drones are stored as `DeadDrone` objects with `resource_yield` (raw resource value)
- Each dead drone can be harvested **once** for **one** resource type (cycles, bitcoins, or silicon)
- Once harvested, the drone is marked with `extracted_resource_type` and removed
- Dead drones decay after 24 hours if not harvested
- **NO SIZE CAP** - graveyard can hold unlimited dead drones

**Resource Yield Calculation:**
```
base_yield = (total_stats × 10) + (equipment_value × 0.2)
final_yield = base_yield × size_multiplier × rarity_multiplier
```

**Size Multipliers:**
- Small: 1.0x
- Medium: 2.0x
- Large: 4.0x

**Rarity Multipliers:**
- Wild/None: 1.0x
- Normal: 1.0x
- Rare: 1.5x
- Magical: 2.0x
- Legendary: 3.0x
- Unique: 5.0x

**Harvest Rate:**
- Base: 0.3 resource/sec per harvester (18/min)
- Speed multiplier from events/pulse/unique bonuses applies
- Multiple harvesters work on different drones (or share if more harvesters than drones)

**Resource Conversion Rates:**
- Cycles: 1.0 resource yield = 1 cycle
- Bitcoins: 2.0 resource yield = 1 bitcoin
- Silicon: 3.0 resource yield = 1 silicon

**Key Methods:**
- `add_dead_drone(drone, equipment_value)` - Adds dead drone to graveyard, calculates yield
- `harvest_resource(delta_time, harvester_count, resource_type, speed_multiplier)` - Extracts specific resource type
- `update_graveyard(delta_time)` - Updates decay timers, removes decayed/harvested drones

### Loot Box System

**Core Mechanics:**
- Cost: 100 cycles per box (removed from circulation - cycle sink!)
- Box Pool: 1 box added every 5 minutes (300 seconds)
- Contents: 1 guaranteed drone + 2 random bonus items

**Rarity Drop Rates:**
- Normal: 80%
- Rare: 10%
- Magical: 5%
- Legendary: 4%
- Unique: 1%

**Rarity Stat Multipliers:**
- Normal: 1x (1/1/1/1/1/1)
- Rare: 2x (2/2/2/2/2/2)
- Magical: 3x (3/3/3/3/3/3)
- Legendary: 4x (4/4/4/4/4/4)
- Unique: 5x (5/5/5/5/5/5)

**Rarity Consumption Multipliers (DOWNSIDE):**
- Normal: 1.0x (base cost)
- Rare: 1.2x (+20% cycles)
- Magical: 1.5x (+50% cycles)
- Legendary: 2.0x (+100% cycles)
- Unique: 3.0x (+200% cycles - TRIPLE cost!)

**Loot Item Pool:**
- Cycles Production (25%): 10-15s of cycle production boost
- Bitcoins Production (20%): 10-15s of bitcoin production boost
- Silicon Production (20%): 10-15s of silicon production boost
- Research Speed (15%): 10-15s of research speed boost
- Training Speed (15%): 10-15s of training speed boost
- Limb (5%): Random basic equipment item

**Important:** Research bonuses do NOT apply to loot box drones. Loot boxes are "outside the farm" - purchased from "the dev."

### Unique Drone System

**Core Properties:**
- Only obtained through loot boxes (1% chance)
- Each has a unique ID (generated via `hashlib.sha256` + `time.time()`)
- Format: `name#1234` (like Blizzard's system)
- Each has passive abilities (stored as `List[Dict]` for serialization)

**Passive Ability Types:**
- Defense: `DEFENSE_ATTACK_BOOST`, `DEFENSE_DEFENSE_BOOST`, `DEFENSE_HP_BOOST`
- Training: `TRAINING_SPEED_BOOST`, `TRAINING_SAFETY_BOOST`
- Graveyard: `HARVEST_RATE_BOOST`, `HARVEST_YIELD_BOOST`
- Research: `RESEARCH_SPEED_BOOST`, `RESEARCH_COST_REDUCTION`
- Crafting: `CRAFTING_SPEED_BOOST`, `CRAFTING_QUALITY_BOOST`
- Breeding: `BREEDING_SUCCESS_BOOST`, `BREEDING_SAFETY_BOOST`

**Unique Slots (6 areas):**
- DEFENSE - Buffs defenders (attack/defense/HP)
- TRAINING - Buffs trainers (training speed/safety)
- GRAVEYARD - Buffs gatherers (harvest rate/yield)
- RESEARCH - Buffs researchers (research speed/cost reduction)
- CRAFTING - Buffs crafters (crafting speed/quality)
- BREEDING - Buffs breeding (success rate/safety)

**Death Choices:**
- **Recycle:** Gain 10× total drone value (base + equipment)
- **Memorialize:** Permanent record in memorial list, no reward

**Key Methods:**
- `generate_unique_id()` - Creates unique ID from entropy
- `generate_passive_abilities()` - Generates random passives for a Unique drone
- `place_unique_in_slot(drone_id, area)` - Assigns Unique to slot
- `get_slot_bonuses(area)` - Returns combined bonuses from Unique in slot
- `memorialize_unique(drone, cause_of_death)` - Creates permanent record

### Breeding System

**Core Mechanics:**
- Small (stats donor) + Medium/Large (size template) = Offspring
- Small is **CONSUMED** (killed) regardless of success/failure
- Offspring inherits small's stats but template's size
- Both offspring and template can be injured or killed during breeding

**Success Rate Formula:**
```
base = 50%
stat_bonus = total_stats × 1%
wis_bonus = WIS × 0.000001%
research_bonus = flat % from research (e.g., +10%)
pulse_mult = phase multiplier (WARMUP = 1.15, THROTTLE = 0.8, etc.)

chance = (base + stat_bonus + wis_bonus + research_bonus) × pulse_mult
capped at 100%
```

**Injury/Death Chances:**
- Base injury chance: 10% (for both offspring and template)
- Base death chance: 0.5% (for both offspring and template)
- Pulse multiplier applies to injury/death chances
- Injury debuff: 10-30% of max HP (permanent)

**Key Methods:**
- `calculate_success_chance(small_total_stats, wis, pulse_mult, research_bonus)` - Calculates success probability
- `attempt_breeding(small_drone, template_drone, research_bonus, pulse_injury_mult)` - Performs breeding attempt
- Returns: `(success, offspring_data, injury_death_info)`

### Consumption System

**Core Mechanics:**
- Medium/Large drones are predators - they eat smalls to survive
- Medium: 1 small per 24 hours
- Large: 2 smalls per 24 hours
- If no smalls available, predator **LEAVES** (despawns with equipment!)

**Consumption Priority (who gets eaten first):**
1. Data Brokers (optimize, don't produce)
2. Gatherer Silicon (silicon harvesters)
3. Gatherer Bitcoins (bitcoin harvesters)
4. Gatherer Cycles (cycle harvesters - LAST, need cycles to survive)
5. Unassigned (merchants/idle)

**Warning System:**
- 1 hour before starvation, warning is logged
- After 24 hours without food, predator leaves

**Key Methods:**
- `register_predator(drone_id, size)` - Tracks a Medium/Large drone
- `update_consumption(delta_time, all_drones)` - Updates timers, handles feeding/starvation
- Returns: `{"fed": [...], "starved": [...], "warnings": [...]}`

### Research System (Prestige)

**Core Mechanics:**
- 19 technologies across 7 categories
- Time-based (continuous cycle drain per second)
- Multiple researchers = faster completion (base + 50% per additional)
- Lab buildings reduce cost (-3% per lab)
- **Base stat upgrades = permanent bonuses to all future drones**

**Tech Categories:**
1. BASE_STATS - Permanent stat increases (prestige!)
2. GATHERING - Production bonuses
3. COMBAT - Combat improvements
4. BUILDINGS - New structures
5. CRAFTING - New recipes
6. BREEDING - Breeding improvements
7. AUTOMATION - Quality of life

**Research Speed Formula:**
```
base_speed = 1.0
researcher_bonus = 0.5 per additional researcher
lab_bonus = -0.03 per lab (cost reduction)
unique_bonus = from Unique slot (speed boost, cost reduction)

final_speed = base_speed + (researcher_count - 1) × researcher_bonus + unique_bonus
final_cost = cycles_per_second × (1.0 - lab_bonus × lab_count) × (1.0 - unique_cost_reduction)
```

**Key Technologies:**
- Tier 1: Base stat upgrades (+1 STR/DEX/CON/INT/WIS/CHA) - **PRESTIGE SYSTEM**
- Tier 2: Gathering bonuses (+20% cycles/bitcoins/silicon)
- Tier 3: Advanced base stats (+2 STR/DEX/CON, stacks with Tier 1)
- Tier 4: Combat upgrades (+15% damage, +20% HP)
- Tier 5: Breeding improvements (+10% success, 50% preservation on fail)
- Tier 6: Building unlocks (Advanced Farm)
- Tier 7: Automation (Job auto-assign, Smart Data Brokers +7%)

**Key Methods:**
- `start_research(tech_id, researcher_ids)` - Begins research project
- `update_research(delta_time, cycles_available, researcher_count, lab_count, unique_bonuses)` - Progresses research
- `get_researched_techs()` - Returns list of completed technologies

### Training System

**Core Mechanics:**
- Only Small drones can train
- 1-24 hour sessions (player chooses duration)
- Can train multiple stats at once
- High risk, high reward (injury/death chances)

**Stat Gain Formula:**
```
base_chance = hours_trained × 4.166% (100% at 24 hours)
pulse_mult = phase multiplier (WARMUP = 1.1, others = 1.0)
unique_bonus = from Unique slot (speed boost)

final_chance = base_chance × pulse_mult × (1.0 + unique_bonus)
```

**Injury Formula:**
```
base_chance = hours_trained × 1% per hour
training_grounds_reduction = training_grounds × 5%
pulse_mult = phase multiplier (IDLE = 0.8 safer, others = 1.0)
unique_bonus = from Unique slot (safety boost)

final_chance = (base_chance - training_grounds_reduction) × pulse_mult × (1.0 - unique_bonus)
```

**Death Formula:**
```
chance = hours_trained × 0.00001% (extremely rare, compounds)
```

**Injury Debuff:**
- 10-30% of max HP (permanent, stacks)
- DEX can negate or halve injury (0.01% per DEX)
- CON reduces debuff amount (0.1% per CON)

**Key Methods:**
- `start_training(drone_id, stats, hours_committed)` - Begins training session
- `update_training(delta_time, all_drones, training_grounds, pulse_mult, unique_bonuses)` - Progresses training
- `roll_outcome(...)` - Rolls for stat gain, injury, death

### Combat System (v2.1 Physical Grabbability System)

**Core Philosophy:**
The combat system is inspired by EVE Online's fleet dynamics - "Signature Radius vs Tracking vs Application" but for meat robots. This creates a soft Rock-Paper-Scissors triangle where size classes have directional tendencies, not deterministic outcomes.

**Physical Dimensions:**
- **Signature Radius:** Grabbable surface area (Small=0.5, Medium=1.0, Large=2.0)
- **Tracking Ability:** Attacker's ability to track targets (Small=1.8, Medium=1.5, Large=1.0)
- **Base Evasion:** Target's mobility (Small=0.7, Medium=0.5, Large=0.1)
- **Stability:** Resistance to impact (Small=0.2, Medium=0.5, Large=0.8)
- **Mass Ratio:** For grappling effectiveness (Small=0.5, Medium=1.0, Large=2.0)

**Soft RPS Triangle:**
- **Small > Large:** Small's high tracking (1.8) × Large's huge signature (2.0) = Small wins (90%+ advantage)
- **Large > Medium:** Large's tracking (1.0) × Medium's signature (1.0) = Large wins
- **Medium > Small:** Medium's tracking (1.5) × Small's tiny signature (0.5) = Medium can grab (but Small has high evasion)

**Hit Chance Formula:**
```
attacker_tracking = get_tracking_ability(attacker.size)
target_signature = get_signature_radius(defender.size, defender.limb_count)
base_evasion = get_base_evasion(defender.size, defender.limb_count)

# Stat-based evasion
stat_evasion = (defender.DEX + defender.WIS) × 0.01
total_evasion = base_evasion + stat_evasion

# Range bracket penalty
range_penalty = get_range_tracking_penalty(attacker.range_bracket, attacker.size)
attacker_tracking ×= range_penalty

# Momentum penalty (high momentum = lower tracking)
momentum_penalty = 1.0 - (attacker.momentum × 0.3)
attacker_tracking ×= momentum_penalty

# Orientation disruption (soft state tracking penalty)
if defender.orientation_disruption_turns > 0:
    size_diff = get_size_difference(attacker.size, defender.size)
    orientation_penalty = size_diff × 0.1
    attacker_tracking ×= (1.0 - orientation_penalty)

# Grapple effects
if defender.grappled_by is not None:
    target_signature ×= 1.5  # +50% signature when grappled
    base_evasion ×= 0.5      # -50% evasion when grappled

# Unique passives (perturbations)
target_signature += get_unique_signature_modifier(defender)
base_evasion += get_unique_evasion_modifier(defender)
attacker_tracking += get_unique_tracking_modifier(attacker)

# RPS matchup penalties (disadvantage matchups)
matchup_penalty = 1.0
if attacker.size == "small" and defender.size == "medium":
    matchup_penalty = 0.35  # Small has 65% penalty vs Medium
elif attacker.size == "medium" and defender.size == "large":
    matchup_penalty = 0.22  # Medium has 78% penalty vs Large
elif attacker.size == "large" and defender.size == "small":
    matchup_penalty = 0.5   # Large has 50% penalty vs Small

# Final hit chance
base_hit = (attacker_tracking × target_signature × matchup_penalty) / (1.0 + total_evasion)
hit_chance = base_hit × 100.0
clamped between 5% and 95%
```

**Limb-Loss Effects (Monotonic Drift):**
- **Large missing legs:** Signature down (-0.1 per missing limb), evasion up (+0.05 per missing limb) → becomes "large-ish medium that floats"
- **Medium missing arms:** Signature down (-0.1 per missing limb), evasion up (+0.05 per missing limb) → becomes "fat small"
- **Small:** Nothing to lose (baseline form, hard-locked)
- **Principle:** Fewer limbs = drift toward simpler archetype (monotonic, no weird inversions)

**Grapple System:**
- **Stateful Mechanics:** Fighters have `grappled_by` and `grappling` states
- **Mass Ratio:** Determines grapple success (Large can grapple Medium, Medium can grapple Small)
- **Grapple Success:** `mass_ratio × (1.0 + STR_diff × 0.1)`, clamped 10%-95%
- **Break Free:** `(DEX + WIS) / STR × mass_penalty`, clamped 5%-50%
- **Grappled Effects:** +50% signature, -50% evasion (easier to hit)
- **Multi-Unit Synergies:** Grappled targets are easier for other units to hit

**Range Brackets:**
- **Close Range:** Full tracking (no penalty)
- **Medium Range:** Size-based penalty (Small=0.7, Medium=0.9, Large=0.85)
- **Long Range:** Significant penalty (Small=0.3, Medium=0.5, Large=0.6)
- **Size Preferences:** Small tries to get close, Medium maintains medium, Large prefers medium (can't get too close to smalls)
- **Dynamic Updates:** Range bracket updates based on size matchups and grapple state

**Momentum System:**
- **Charge Attacks:** Medium/Large can build momentum (30% chance per turn if momentum < 0.5)
- **Momentum Effects:**
  - Tracking: -30% penalty at max momentum
  - Damage: +50% bonus on charge attacks (if momentum > 0.5)
  - Evasion: Defender's momentum reduces their evasion (-20% at max)
- **Braking:** Momentum decays naturally (-0.1 per turn), charge attacks reduce momentum after impact (-0.4)

**Orientation Disruption:**
- **Soft State:** Tracking penalty after being hit (turns remaining stored on fighter)
- **Severity:** Proportional to size difference (Large vs Small = 2 turns, Large vs Medium = 1 turn)
- **Effect:** Up to 0.3 tracking penalty (size_diff × 0.1)

**Unique Passives Integration:**
- **Stealth Systems:** −0.1 signature (perturbation, not override)
- **Streamlined Body:** −0.1 signature, +0.1 evasion
- **Momentum Brakes:** +0.2 tracking for Large only
- **Principle:** Small magnitudes (perturbations, not identity overrides). A unique Large should still struggle vs Small, just slightly less.

**Damage Formula:**
```
attack_str = STR + INT
defend_str = STR + INT
str_diff = attack_str - defend_str
if str_diff <= 0:
    return 0.0  # Can't damage stronger opponents

base_damage = attacker_level × 1.6
raw_damage = str_diff × base_damage

# RPS size multiplier (2x for advantage matchups)
size_multiplier = get_rps_multiplier(attacker.size, defender.size)
raw_damage ×= size_multiplier

# Application multiplier (based on hit chance)
# Higher hit chance = better application of force
application_mult = 0.5 + (hit_chance / 100.0) × 0.5  # 0.5x to 1.0x
raw_damage ×= application_mult

# Charge attack bonus
if is_charge_attack and attacker.momentum > 0.5:
    momentum_bonus = 1.0 + (attacker.momentum × 0.5)  # Up to 1.5x
    raw_damage ×= momentum_bonus

# Crit multiplier (2x damage)
if is_crit:
    raw_damage ×= 2.0

# CON resistance
con_resistance = defender_CON × 0.1
damage = max(1, raw_damage - con_resistance)
```

**Crit Chance Formula:**
```
level_diff = attacker_level - defender_level
attacker_cha = CHA
defender_hp = current HP
crit_base = level_diff / 0.05
cha_modifier = attacker_cha - (1 × defender_hp)
crit_chance = crit_base × cha_modifier
clamped between 0% and 100%
```

**Key Methods:**
- `start_raid(attackers, defenders, raid_id)` - Begins raid combat
- `step_raid(delta_time)` - Processes combat turns
- `calculate_hit_chance(attacker, defender)` - Physical grabbability formula
- `calculate_damage(attacker, defender, is_crit, hit_chance)` - Damage with application multiplier
- `_attempt_grapple(attacker, defender)` - Grapple attempt
- `_break_grapple(grappled)` - Break free attempt
- `_update_range_bracket(attacker, defender)` - Dynamic range updates
- `execute_turn(attacker, defender)` - Single combat turn (includes grapple, charge, hit, damage)

### Job System

**Job Categories:**
- **GATHERING:** `GATHERER_CYCLES`, `GATHERER_BITCOINS`, `GATHERER_SILICON`, `DATA_BROKER`, `BUILDER`
- **DEFENDING:** `TANK`, `MELEE_DPS`, `RANGED_DPS`, `MAGIC_DAMAGE`, `MAGIC_HEALING`, `SUPPORT_BATTLE`, `SUPPORT_GATHERING`
- **TRAINING:** `TRAIN_STR`, `TRAIN_DEX`, `TRAIN_CON`, `TRAIN_INT`, `TRAIN_WIS`, `TRAIN_CHA`
- **ADVANCED:** `SMITH`, `WEAVER`, `ALCHEMIST`, `RESEARCH`

**Job Wages (cycles per minute, for drones 11+):**
- Basic tier: 0.5 cycles/min
- Advanced tier: 10.0 cycles/min
- Expert tier (defenders): 1.0 cycles/min
- First 10 drones work for FREE

**Job Efficiency:**
- Based on relevant stats (e.g., STR+CON for gatherers, DEX+WIS for trainers)
- XP system provides bonuses over time
- Unique slot bonuses apply to job performance

**Key Methods:**
- `assign_job(drone_id, job, drone_number)` - Assigns drone to job
- `get_drones_in_job(job)` - Returns all drones in specific job
- `calculate_total_wages(all_drones, overclock_penalties)` - Calculates wage costs

### Building System

**Building Tiers:**
- **BASIC:** Farm, Mine, Sawmill (base cost: 1 cycle)
- **ADVANCED:** Warehouse, Smelter, Lab (base cost: 100 cycles)
- **EXPERT:** Training Ground, Hospital, Road (base cost: 1000 cycles, except Road = 1)

**Cost Formula:**
```
base_cost = BUILDING_BASE_COSTS[building_type]
current_count = number of this building type already built
cost = base_cost × 2^(current_count)

Exception: Roads always cost 1 (flat)
```

**Building Bonuses:**
- Farm: +0.05% cycle harvesting efficiency per farm
- Mine: +0.05% bitcoin mining efficiency per mine
- Sawmill: +0.05% silicon gathering efficiency per sawmill
- Warehouse: +10% to base storage multiplier per warehouse
- Smelter: +0.001% to smith-crafted item stats per smelter
- Lab: +0.001% base stats per lab, -0.03% research cost per lab
- Training Ground: -5% injury risk per ground, +1hr training soft cap per ground
- Hospital: +1% healing rate per hospital, enables limb regrowth
- Road: -0.01% raid size per road, costs 0.10 cycles/min maintenance

**Key Methods:**
- `calculate_cost(building_type, cost_multiplier)` - Calculates cost for next building
- `purchase_building(building_type, available_coins, game_time, cost_multiplier)` - Purchases building
- `calculate_total_maintenance()` - Calculates maintenance costs

### Pulse System (Digital Seasons)

**Core Mechanics:**
- 4 phases per pulse (year): WARMUP → THROTTLE → COOLDOWN → IDLE
- Each phase lasts 12 hours (48 hours total = 1 pulse = 1 year)
- Each phase grants 1000 clock cycles
- Each phase has production/consumption multipliers

**Phase Effects:**

**WARMUP (Spring):**
- Gathering: +20%
- Consumption: -10%
- Defense: -20% (vulnerable!)
- Breeding: +15% success
- Training: +10% stat gain

**THROTTLE (Summer):**
- Gathering: +25% (peak efficiency)
- Consumption: +50% (running HOT!)
- Defense: +50%
- Damage: +25%
- Breeding: -20% success (stress)
- Research: +100% cost (brutal!)

**COOLDOWN (Fall):**
- Gathering: -20%
- Consumption: -30%
- Healing: +50%
- Research: +15% speed

**IDLE (Winter):**
- Gathering: -50%
- Consumption: -50%
- Defense: -30%
- Training: -20% injury chance (safer)
- Healing: +50%
- Research: +30% speed, -30% cost

**Key Methods:**
- `update(delta_time)` - Updates phase, returns `(phase_changed, cycles_granted)`
- `get_current_phase()` - Returns current `PulsePhase`
- `get_phase_multiplier(effect_name)` - Returns multiplier for specific effect

### Resource System

**Resources:**
- **Clock Cycles:** Universal currency + consumption (harvested by gatherers)
- **Bitcoins:** Crafting material (harvested by gatherers)
- **Silicon:** Building/hatching material (harvested by gatherers)

**Cycle Consumption:**
- Base: 0.25 cycles/min per drone
- Rarity multiplier applies (Normal = 1.0x, Unique = 3.0x)
- Pulse multiplier applies (THROTTLE = 1.5x, IDLE = 0.5x)
- System failure: 2% max HP per second at 0 cycles (50-second window to fix)

**Storage:**
- Base storage: 100 cycles, 10 bitcoins, 10 silicon
- Warehouse buildings increase storage (+10% per warehouse)
- Pulse phase pools set dynamic cycle cap

**Key Methods:**
- `consume_cycles(amount, all_drones, loot_box_manager)` - Consumes cycles with rarity multipliers
- `add_resource(resource_type, amount)` - Adds resource (respects storage limits)
- `get_storage_capacity(resource_type)` - Returns storage limit

### Save/Load System (v2.0 SQLite)

**Storage Format:**
- Primary: SQLite v2.0 (`.db` files)
- Legacy: JSON (`.json` files) - auto-detected and migrated

**SQLite Schema:**
- `game_meta` - Core game state (time, settings, etc.)
- `drones` - All drone data (including Unique fields)
- `graveyard` - Dead drones (resource_yield, extracted_resource_type)
- `resources` - Resource amounts
- `buildings` - Building counts
- `research` - Tech tree state
- `active_research` - Current research progress
- `job_xp` - Job experience
- `crafting_queue` - Crafting queue
- `crafted_inventory` - Crafted items
- `training_sessions` - Active training sessions
- `consumption_timers` - Predator feeding timers
- `loot_box_state` - Loot box pool and timer
- `active_loot_bonuses` - Time-based bonuses
- `limb_inventory` - Collected limbs (capture system)
- `pulse_state` - Pulse phase and progress
- `unique_slots` - Unique drone slot assignments
- `memorialized_uniques` - Records of deceased Unique drones

**Key Methods:**
- `save_game(filepath)` - Auto-detects format, saves to SQLite or JSON
- `load_game(filepath)` - Auto-detects format, loads from SQLite or JSON
- `_migrate_schema()` - Handles schema migrations (e.g., adding Unique fields)

### Performance Optimizations

**O(1) Drone Lookups:**
- `_drone_lookup: Dict[str, Drone]` - Cached dictionary for instant access
- Updated when drones are added/removed

**Cached Job Lists:**
- `_cached_job_drones` - Filtered drone lists cached per tick
- Reused across multiple systems (gathering, combat, etc.)

**Optimized Graveyard Iteration:**
- Backwards iteration for safe removal
- Set-based lookups for duplicate checking

---

## 📝 CODE STRUCTURE

### Main Entry Point
- `game.py` - CLI interface, automation (`aria_plays_simulacra.py`), main loop

### Core Systems (`game_systems/`)
- `game_state.py` - Central orchestrator (2000+ lines, modularized)
- `drone.py` - Core entity (stats, HP, equipment, inventory, unique properties)
- `equipment.py` - Size classes, limbs, tiers
- `jobs.py` - Job assignments, wages, XP
- `resources.py` - Resource management, storage, consumption
- `graveyard.py` - Dead drone storage, RTS-style resource extraction
- `loot_box.py` - Loot box system, rarity, time-based bonuses
- `unique_drone.py` - Unique drone system, passives, slots, memorialization
- `breeding.py` - Breeding mechanics, success rates, injury/death
- `consumption.py` - Predator feeding system
- `training.py` - Stat training, risk/reward
- `combat.py` - Physical grabbability combat system (signature/tracking/evasion, grapple, range, momentum)
- `research.py` - Tech tree, prestige system
- `buildings.py` - Building types, exponential costs, passive bonuses
- `pulse.py` - Digital seasons, phase pools, cycle grants
- `events.py` - Random digital events (0.01% chance per tick)
- `capture.py` - Raid dismemberment, limb collection, drone assembly
- `crafting.py` - Equipment crafting (smith queue)
- `storage.py` - SQLite v2.0 save/load system
- `migration.py` - JSON to SQLite migration tool

### Testing (`simulation/`)
- `test_full_system_integration.py` - 11 integration tests
- `test_v2_storage.py` - 5 storage system tests
- `test_v2_bug_test.py` - 6 bug tests
- `test_unique_drone_system.py` - 6 Unique drone tests
- `test_rts_harvesting.py` - RTS-style harvesting tests
- `test_phase1_integration.py` - Phase 1 integration tests
- `test_breeding_consumption.py` - Breeding/predator tests
- `test_research_system.py` - Research system tests
- `test_physical_combat.py` - Physical combat system tests (RPS triangle, limb-loss)
- `test_fleet_combat.py` - Fleet fight simulation (1v1 matchups, soft triangle validation)
- `aria_plays_simulacra.py` - 4-hour AI simulation

### Web UI (`web/`)
- `web_app.py` - Flask backend, REST API endpoints
- `web/static/index.html` - Main HTML structure
- `web/static/style.css` - Responsive CSS styling
- `web/static/app.js` - Frontend JavaScript, API calls, UI updates
- `web/README.md` - Web server setup and deployment
- `web/QUICK_START.md` - Quick start guide
- `web/DEPLOYMENT.md` - Deployment instructions

### Documentation (`docs/`)
- `GAME_DESIGN.md` - Original vision, core mechanics
- `CURRENT_GAME_STATUS.md` - Implementation status
- `V2_REFACTOR_PLAN.md` - v2.0 refactor details
- `STORAGE_OPTIMIZATION.md` - SQLite migration rationale
- Plus 19 archived documents

---

## 🎯 DESIGN DECISIONS & RATIONALE

### Why RTS-Style Resource Extraction?

**Problem:** Original system had "life material" that was converted to resources via crafters. This added unnecessary complexity.

**Solution:** Dead drones are resource nodes (like Tiberium/minerals in C&C). You choose what to extract. The other resources are discarded.

**Rationale:**
- Creates meaningful strategic choices
- Simplifies the resource pipeline
- Reinforces the "death feeds life" loop
- Matches the RTS inspiration (Command & Conquer)

### Why Loot Boxes Instead of Direct Purchase?

**Problem:** Direct purchase made drones feel like commodities, not special.

**Solution:** Loot boxes with rarity tiers, time-based bonuses, and a cycle sink.

**Rationale:**
- Adds excitement and variance
- Creates cycle sink (removes cycles from circulation)
- Time-based bonuses create strategic timing
- Rarity system provides progression without power creep (consumption multiplier balances it)

### Why Unique Drones?

**Problem:** All drones felt the same. No emotional attachment.

**Solution:** Unique drones (1% chance) with passives, slots, and death choices.

**Rationale:**
- Creates emotional attachment (they're special!)
- Provides strategic depth (slot placement matters)
- Death choice (recycle vs memorialize) creates moral tension
- Reinforces the "Omega inversion" concept (special, but still livestock)

### Why Permanent Death/Injury?

**Problem:** Without permanent consequences, decisions don't matter.

**Solution:** Every action has risk. Injuries are permanent. Death is permanent.

**Rationale:**
- Creates real stakes
- Makes every decision meaningful
- Reinforces the "mundanity of death" tone
- Prevents save-scumming (consequences are real)

### Why Research as Prestige (No Reset)?

**Problem:** Traditional prestige systems require resetting progress.

**Solution:** Research provides permanent bonuses to all future drones. No reset needed.

**Rationale:**
- Feels like progress, not loss
- Matches the "building permanent power" theme
- Allows long-term planning
- Doesn't invalidate player investment

### Why SQLite v2.0?

**Problem:** JSON storage was slow, missing data, and hard to query.

**Solution:** SQLite with complete schema, migrations, and performance optimizations.

**Rationale:**
- Faster saves/loads
- Complete data persistence
- Easy to query and debug
- Scales better for large colonies
- Schema migrations handle version changes

### Why Physical Grabbability System (EVE-Style)?

**Problem:** Simple RPS triangle felt too deterministic. No physical depth. No fleet dynamics.

**Solution:** EVE Online-inspired "Signature Radius vs Tracking vs Application" system with soft RPS triangle.

**Rationale:**
- Creates systemic depth, not linear stats
- Soft triangle (directional tendencies) feels more believable than hard RPS
- Physical dimensions (signature, tracking, evasion) create intuitive matchups
- Limb-loss effects create monotonic drift (damaged units become simpler forms)
- Grapple system enables multi-unit synergies
- Range brackets add positioning strategy
- Momentum system creates charge attack gameplay
- Unique passives act as perturbations, not identity overrides
- Matches the "meat robots" fiction (physical mass, tracking ability, limb mechanics)

---

**Remember: The game is not about dramatic death. It's about the mundanity of death. The system doesn't care. The player does. That's the magic.**

