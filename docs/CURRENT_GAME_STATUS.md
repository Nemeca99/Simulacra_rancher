# SIMULACRA RANCHER - CURRENT STATUS

**Last Updated:** November 10, 2025  
**Version:** 2.1.0 (Phase 2 Physical Combat Complete)  
**Phase:** Phase 1 Complete + Phase 1.5 Complete + Phase 2 Physical Combat

---

## 🎯 CURRENT STATE

**What Works NOW:**
- ✅ Digital resource system (cycles, bitcoins, silicon)
- ✅ 3-job gathering (farmers, miners, lumberjacks)
- ✅ Data Brokers (cycle optimization)
- ✅ Pulse system (phase pools, cycle grants)
- ✅ Random events (digital themed, 0.01% chance)
- ✅ Buildings (exponential costs, passive bonuses)
- ✅ Combat (turn-based, RPS size advantage)
- ✅ Training (1-24 hours, stat progression, risk/reward)
- ✅ **Research (time-based, prestige system)**
- ✅ **Breeding (small sacrificed for med/large offspring)**
- ✅ **Consumption (predators eat smalls)**
- ✅ **Capture (raid dismemberment → wild drones)**
- ✅ **Crafting (smith queue + CLI controls)**
- ✅ Save/load system
- ✅ 60 FPS game loop

**What's Stubbed (Phase 2):**
- ⏳ Weaver / Alchemist specialisations
- ⏳ Equipment maintenance costs

---

## 📊 SYSTEMS STATUS (16 Total)

### **✅ Phase 1 (Complete & Tested):**

1. **resources.py** - Digital resources (cycles/bitcoins/silicon)
2. **gathering.py** - Inventory-based, free gathering
3. **pulse.py** - Digital seasons with cycle budgets
4. **events.py** - Random digital events
5. **jobs.py** - Job assignments + Data Brokers
6. **buildings.py** - 9 building types, exponential costs
7. **equipment.py** - Size-based limb system
8. **drone.py** - Drone dataclass with flags (is_wild, can_train, can_rename)
9. **combat.py** - Turn-based RPS combat
10. **training.py** - 1-24 hour sessions (smalls only)
11. **game_state.py** - Main game loop (60 FPS)

### **✅ Phase 1.5 (Complete & Tested):**

12. **research.py** - Time-based research, 19 technologies
13. **breeding.py** - Small + Med/Large = offspring
14. **consumption.py** - Predator feeding system
15. **capture.py** - Raid loot → new wild drones
16. **crafting.py** - Smith queue (bitcoin + silicon)

---

## 🧪 TEST COVERAGE

**Integration Tests:** ✅ 10/10 passing
- Game initialization
- Equipment system
- Job assignments
- Game loop (60s)
- Gathering mechanics
- Inventory system
- Wealth calculation
- Hatching (100 silicon)
- Save/load
- Raid spawning

**System-Specific Tests:** ✅ All passing
- Building system
- Game balance
- Backend functions
- Breeding/consumption
- Research system

**AI Simulation:** ✅ 8-hour runs stable
- aria_plays_simulacra.py runs for 8 hours
- Makes strategic decisions
- No crashes, stable economy

---

## 🎮 GAME MECHANICS

### **Resources (Digital World):**
- ⚡ **Clock Cycles** - Harvested by farmers, consumed by all drones, universal currency
- ₿ **Bitcoins** - Mined, used for forging equipment
- 🔲 **Silicon** - Gathered, used for hatching drones (100) and buildings

### **Drones (3 Types):**

**🟢 Small (Your Family):**
- Hatch for 100 silicon
- Can rename, can train
- Consume: 0.25 cycles/min
- Main workforce

**🟡 Medium (Wild Predators):**
- Captured/bred only
- Pre-gen names, cannot train
- Consume: 0.25 cycles/min + 1 small per 24 hours
- Will leave if unfed (takes equipment)

**🔴 Large (Wild Predators):**
- Captured/bred only
- Pre-gen names, cannot train
- Consume: 0.25 cycles/min + 2 smalls per 24 hours
- Will leave if unfed (takes equipment)

### **Pulse System (Digital Seasons):**
- 4 phases: WARMUP → THROTTLE → COOLDOWN → IDLE
- Each phase lasts 15 minutes (1 hour = 1 pulse = 1 year)
- Each phase grants 1000 clock cycles
- Each phase has production/consumption multipliers
- Cycle cap = current phase pool (customizable ±100)

### **Research (Prestige System):**
- **19 technologies** across 7 categories
- Time-based (continuous cycle drain)
- Multiple researchers = faster completion
- Lab buildings reduce cost (-3% per lab)
- **Base stat upgrades** = permanent bonuses to all future drones
- No resets needed (research persists forever)

### **Combat (RPS System):**
- Turn-based, automatic
- Size advantage: Small > Large > Medium > Small (2x damage)
- Stats-based damage calculation
- Pause/resume functionality
- Raid stacking (multiple raids can queue)

### **Training (Risk/Reward):**
- 1-24 hour sessions (100/24 = 4.166% chance per hour)
- ONLY small drones can train
- Risk: 0.5% injury, 0.1% death per hour
- Reward: +1 stat on success
- Training Grounds reduce injury risk

### **Breeding:**
- Small (stats donor) + Medium/Large (size template) = Offspring
- Small consumed (killed) regardless of success
- Success rate: 50% base + 1% per stat point
- Offspring has small's stats, template's size
- Research can improve success rate

### **Consumption (Predators):**
- Medium/Large eat smalls to survive
- Priority: Data Brokers → Lumberjacks → Miners → Farmers
- Warnings at 1 hour remaining
- Starvation = predator leaves (equipment lost forever)

### **Capture (Raid Loot):**
- Defenders can dismember medium/large raiders
- Salvaged limbs stored in capture inventory
- Full limb sets assemble into wild drones with auto-equipment
- `game.py --automation capture_demo` showcases the loop

### **Crafting (Smiths):**
- Smiths spend bitcoins + silicon to forge limbs
- Queue managed via CLI (`craft recipes/queue/start/collect`)
- Equip crafted limbs via `craft equip <drone> <inventory>`
- Craft times scale with smith count/level (XP -> rarity bonuses)
- Crafted limbs stored in inventory for future equipping

---

## 💾 SAVE/LOAD

**Format:** JSON
**Includes:**
- All drones (stats, equipment, jobs, flags)
- All resources (cycles, bitcoins, silicon)
- Buildings
- Research progress
- Pulse state
- Game time

---

## 📈 PROGRESSION SYSTEMS

### **Short-Term (Minutes to Hours):**
- Gather resources
- Build structures
- Train drones (risky)
- Defend against raids

### **Medium-Term (Days):**
- Breeding program (sacrifice weak smalls for strong med/large)
- Equipment crafting (invest bitcoins)
- Building economy (farms/mines/sawmills)

### **Long-Term (Weeks+):**
- Research all technologies
- Max out base stats (prestige bonuses)
- Build optimal drone army (mix of sizes)
- Sustainable predator feeding

---

## 🚀 WHAT'S NEXT

**Phase 2 Priorities:**
1. Weaver / Alchemist specialisations
2. Equipment maintenance costs (gear upkeep)
3. UI/Terminal interface polish (playable by humans)

**Phase 3:**
- Pygame graphics
- Sound effects
- Tutorial system
- Steam preparation

---

## 📊 PROJECT STATS

**Code:**
- Systems: 16 files
- Tests: 6 files
- Lines of code: ~15,000+
- All tests passing

**Design:**
- Technologies: 19
- Buildings: 9 types
- Events: 15 (5 good, 5 neutral, 5 bad)
- Job types: 7+

**Timeline:**
- Phase 1: Nov 6-9 (4 days)
- Digital Refactor: Nov 10 (1 day)
- Breeding/Consumption: Nov 10 (same day)
- **Total: 5 days active development**

---

**Game is PLAYABLE and STABLE!** Ready for Phase 2 integration or UI work! 💾✨


**Last Updated:** November 10, 2025  
**Version:** 2.1.0 (Phase 2 Physical Combat Complete)  
**Phase:** Phase 1 Complete + Phase 1.5 Complete + Phase 2 Physical Combat

---

## 🎯 CURRENT STATE

**What Works NOW:**
- ✅ Digital resource system (cycles, bitcoins, silicon)
- ✅ 3-job gathering (farmers, miners, lumberjacks)
- ✅ Data Brokers (cycle optimization)
- ✅ Pulse system (phase pools, cycle grants)
- ✅ Random events (digital themed, 0.01% chance)
- ✅ Buildings (exponential costs, passive bonuses)
- ✅ Combat (turn-based, RPS size advantage)
- ✅ Training (1-24 hours, stat progression, risk/reward)
- ✅ **Research (time-based, prestige system)**
- ✅ **Breeding (small sacrificed for med/large offspring)**
- ✅ **Consumption (predators eat smalls)**
- ✅ Save/load system
- ✅ 60 FPS game loop

**What's Stubbed (Phase 2):**
- ⏳ Capture system (raid dismemberment loot)
- ⏳ Crafting (bitcoin forging)
- ⏳ Equipment cycle maintenance costs

---

## 📊 SYSTEMS STATUS (16 Total)

### **✅ Phase 1 (Complete & Tested):**

1. **resources.py** - Digital resources (cycles/bitcoins/silicon)
2. **gathering.py** - Inventory-based, free gathering
3. **pulse.py** - Digital seasons with cycle budgets
4. **events.py** - Random digital events
5. **jobs.py** - Job assignments + Data Brokers
6. **buildings.py** - 9 building types, exponential costs
7. **equipment.py** - Size-based limb system
8. **drone.py** - Drone dataclass with flags (is_wild, can_train, can_rename)
9. **combat.py** - Turn-based RPS combat
10. **training.py** - 1-24 hour sessions (smalls only)
11. **game_state.py** - Main game loop (60 FPS)

### **✅ Phase 1.5 (Complete & Tested):**

12. **research.py** - Time-based research, 19 technologies
13. **breeding.py** - Small + Med/Large = offspring
14. **consumption.py** - Predator feeding system

### **✅ Phase 2 Physical Combat (Complete & Tested):**

15. **combat.py enhancements** - Physical dimensions, limb-loss, grapple, range, momentum
16. **unique_drone.py integration** - Unique passives as combat perturbations

### **⏳ Phase 2 (Remaining):**

17. **capture.py** - Raid loot/dismemberment (stub)
18. **crafting.py** - Bitcoin forging (stub)
19. **Terminal UI** - Human-playable interface

---

## 🧪 TEST COVERAGE

**Integration Tests:** ✅ 10/10 passing
- Game initialization
- Equipment system
- Job assignments
- Game loop (60s)
- Gathering mechanics
- Inventory system
- Wealth calculation
- Hatching (100 silicon)
- Save/load
- Raid spawning

**System-Specific Tests:** ✅ All passing
- Building system
- Game balance
- Backend functions
- Breeding/consumption
- Research system

**AI Simulation:** ✅ 8-hour runs stable
- aria_plays_simulacra.py runs for 8 hours
- Makes strategic decisions
- No crashes, stable economy

---

## 🎮 GAME MECHANICS

### **Resources (Digital World):**
- ⚡ **Clock Cycles** - Harvested by farmers, consumed by all drones, universal currency
- ₿ **Bitcoins** - Mined, used for forging equipment
- 🔲 **Silicon** - Gathered, used for hatching drones (100) and buildings

### **Drones (3 Types):**

**🟢 Small (Your Family):**
- Hatch for 100 silicon
- Can rename, can train
- Consume: 0.25 cycles/min
- Main workforce

**🟡 Medium (Wild Predators):**
- Captured/bred only
- Pre-gen names, cannot train
- Consume: 0.25 cycles/min + 1 small per 24 hours
- Will leave if unfed (takes equipment)

**🔴 Large (Wild Predators):**
- Captured/bred only
- Pre-gen names, cannot train
- Consume: 0.25 cycles/min + 2 smalls per 24 hours
- Will leave if unfed (takes equipment)

### **Pulse System (Digital Seasons):**
- 4 phases: WARMUP → THROTTLE → COOLDOWN → IDLE
- Each phase lasts 15 minutes (1 hour = 1 pulse = 1 year)
- Each phase grants 1000 clock cycles
- Each phase has production/consumption multipliers
- Cycle cap = current phase pool (customizable ±100)

### **Research (Prestige System):**
- **19 technologies** across 7 categories
- Time-based (continuous cycle drain)
- Multiple researchers = faster completion
- Lab buildings reduce cost (-3% per lab)
- **Base stat upgrades** = permanent bonuses to all future drones
- No resets needed (research persists forever)

### **Combat (RPS System):**
- Turn-based, automatic
- Size advantage: Small > Large > Medium > Small (2x damage)
- Stats-based damage calculation
- Pause/resume functionality
- Raid stacking (multiple raids can queue)

### **Training (Risk/Reward):**
- 1-24 hour sessions (100/24 = 4.166% chance per hour)
- ONLY small drones can train
- Risk: 0.5% injury, 0.1% death per hour
- Reward: +1 stat on success
- Training Grounds reduce injury risk

### **Breeding:**
- Small (stats donor) + Medium/Large (size template) = Offspring
- Small consumed (killed) regardless of success
- Success rate: 50% base + 1% per stat point
- Offspring has small's stats, template's size
- Research can improve success rate

### **Consumption (Predators):**
- Medium/Large eat smalls to survive
- Priority: Data Brokers → Lumberjacks → Miners → Farmers
- Warnings at 1 hour remaining
- Starvation = predator leaves (equipment lost forever)

---

## 💾 SAVE/LOAD

**Format:** JSON
**Includes:**
- All drones (stats, equipment, jobs, flags)
- All resources (cycles, bitcoins, silicon)
- Buildings
- Research progress
- Pulse state
- Game time

---

## 📈 PROGRESSION SYSTEMS

### **Short-Term (Minutes to Hours):**
- Gather resources
- Build structures
- Train drones (risky)
- Defend against raids

### **Medium-Term (Days):**
- Breeding program (sacrifice weak smalls for strong med/large)
- Equipment crafting (invest bitcoins)
- Building economy (farms/mines/sawmills)

### **Long-Term (Weeks+):**
- Research all technologies
- Max out base stats (prestige bonuses)
- Build optimal drone army (mix of sizes)
- Sustainable predator feeding

---

## 🚀 WHAT'S NEXT

**Phase 2 Priorities (Remaining):**
1. Integrate capture system (dismemberment in combat)
2. Implement bitcoin crafting (smith forges equipment)
3. Add equipment maintenance costs (better gear = higher upkeep)
4. UI/Terminal interface (playable by humans)
5. Fleet fight simulation expansion (per-supply effectiveness, DPS curves)

**Phase 3:**
- Pygame graphics
- Sound effects
- Tutorial system
- Steam preparation

---

## 📊 PROJECT STATS

**Code:**
- Systems: 16 files
- Tests: 6 files
- Lines of code: ~15,000+
- All tests passing

**Design:**
- Technologies: 19
- Buildings: 9 types
- Events: 15 (5 good, 5 neutral, 5 bad)
- Job types: 7+

**Timeline:**
- Phase 1: Nov 6-9 (4 days)
- Digital Refactor: Nov 10 (1 day)
- Breeding/Consumption: Nov 10 (same day)
- **Total: 5 days active development**

---

**Game is PLAYABLE and STABLE!** Ready for Phase 2 integration or UI work! 💾✨

