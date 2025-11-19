# BREEDING & CONSUMPTION SYSTEM (Phase 2)

**Status:** Design complete, systems coded (not integrated)  
**Date:** November 10, 2025

---

## 🎮 CORE CONCEPT

**Small drones are your family. Medium/Large are wild predators you tame.**

---

## 🟢 SMALL DRONES (Your Colony)

### Acquisition:
- ✅ **Hatch for 100 silicon** (unlimited)

### Abilities:
- ✅ **Can be renamed** (personal attachment)
- ✅ **Can train stats** (1-24 hour sessions)
- ✅ **Work all jobs** (farming, mining, defending, etc.)
- ✅ **Used for breeding** (consumed as "genetic material")

### Consumption:
- ⚡ **Clock cycles only** (0.25 cycles/min)

### RPS Combat:
- **Beats:** Large drones (2x damage)
- **Loses to:** Medium drones

---

## 🟡 MEDIUM DRONES (Wild - Rare)

### Acquisition:
- 🎯 **Captured from raids** (Phase 2 - dismemberment loot)
- 🧬 **Bred** (Small + Medium template)

### Restrictions:
- ❌ **Cannot rename** (pre-gen names: "Hunter", "Stalker", "Reaver")
- ❌ **Cannot train stats** (locked at birth)
- ✅ **Can work jobs**
- ✅ **Can equip gear** (power from equipment only)

### Consumption:
- ⚡ **Clock cycles** (0.25 cycles/min)
- 💀 **1 small drone per 24 hours** (EATS YOUR COLONY!)

### RPS Combat:
- **Beats:** Small drones (2x damage)
- **Loses to:** Large drones

---

## 🔴 LARGE DRONES (Wild - Very Rare)

### Acquisition:
- 🎯 **Captured from raids** (Phase 2 - dismemberment loot)
- 🧬 **Bred** (Small + Large template)

### Restrictions:
- ❌ **Cannot rename** (pre-gen names: "Titan", "Goliath", "Leviathan")
- ❌ **Cannot train stats** (locked at birth)
- ✅ **Can work jobs**
- ✅ **Can equip gear** (power from equipment only)

### Consumption:
- ⚡ **Clock cycles** (0.25 cycles/min)
- 💀 **2 small drones per 24 hours** (VERY HUNGRY!)

### RPS Combat:
- **Beats:** Medium drones (2x damage)
- **Loses to:** Small drones

---

## 🧬 BREEDING MECHANICS

### Formula:
```
Small (Stats Donor) + Medium/Large (Template) = Offspring
```

### Process:
1. Select trained small drone (stats donor)
2. Select Medium/Large drone (size template)
3. **Small is CONSUMED** (killed in breeding)
4. Roll for success based on small's total stats
5. If success: New med/large with small's stats
6. If fail: Small dead, nothing gained

### Success Rate:
```
Base: 50%
Bonus: +1% per stat point
Example:
- 6 total stats (1/1/1/1/1/1): 56% success
- 30 total stats (5/5/5/5/5/5): 80% success
- 50+ total stats: 100% success (guaranteed)
```

### Strategic Depth:
- **Train smalls to high stats BEFORE breeding** (better odds)
- **Risk:** Training can kill (injury/death chance)
- **Reward:** High-stat small = high-stat med/large offspring
- **Permanent:** Once bred, stats are LOCKED (can't train med/large)

---

## 💀 CONSUMPTION MECHANICS

### Who Gets Eaten:
**Priority List (in order):**
1. 🔴 **Data Brokers** (optimize, don't produce)
2. 🟠 **Lumberjacks** (silicon gatherers)
3. 🟡 **Miners** (bitcoin miners)
4. 🟢 **Farmers** (cycle harvesters - LAST)

**Within Each Category:**
- Lowest total stats gets eaten first (weak culling)

### Consumption Rate:
- **Medium:** 1 small per 24 hours
- **Large:** 2 smalls per 24 hours

### Starvation (No Smalls Available):
- ⚠️ **1 hour warning:** "Titan is starving! Will leave in 1 hour"
- ⚠️ **30 min warning:** "Titan is desperate for food!"
- 💀 **Timer expires:** Predator **LEAVES FOREVER** (despawns)
- 💸 **Takes all equipment** (bitcoin investment LOST!)

---

## 🎯 STRATEGIC IMPLICATIONS

### Early Game (Smalls Only):
- Peaceful colony building
- Train drones, name them, build attachment
- No consumption pressure
- Simple economy

### Mid Game (First Predator):
- Capture first Medium from raid
- Suddenly resource strain (need to hatch more smalls)
- Decide: Keep it fed or let it leave?
- Balance workforce vs food supply

### Late Game (Breeding Program):
- Train elite smalls (30+ stats)
- Breed them into powerful med/large
- Maintain "food population" of weak smalls
- Strategic deployment (only use predators for hard content)

---

## 💡 VIABLE PLAYSTYLES

### 🟢 "Small Army" (Safe)
- 100% small drones
- No consumption issues
- Weaker in combat
- Low cost, stable

### 🟡 "Balanced" (Strategic)
- Mix of sizes
- Careful population management
- RPS coverage
- Complex but efficient

### 🔴 "Predator Horde" (Aggressive)
- Many med/large drones
- Mass-produce smalls as food
- Dominant in combat
- Massive resource sink
- **High risk, high reward**

---

## ⚠️ THE INVESTMENT TRAP

**Scenario:**
1. Capture Large drone ("Goliath")
2. Invest 500 bitcoins in LEGENDARY limbs
3. Goliath becomes unstoppable
4. Silicon production drops...
5. Can't maintain small supply...
6. **Goliath leaves with all equipment**
7. 500 bitcoins GONE FOREVER

**Lesson:** Don't invest in predators you can't sustain!

---

## 📊 ECONOMIC BALANCE

### Sustaining 1 Medium Drone:
- Eats: 1 small per 24 hours
- Small cost: 100 silicon
- **Need:** 100 silicon per day from lumberjacks
- **3-5 lumberjacks** can sustain 1 medium

### Sustaining 1 Large Drone:
- Eats: 2 smalls per 24 hours
- Small cost: 200 silicon per day
- **Need:** 200 silicon per day
- **6-10 lumberjacks** can sustain 1 large

### Breeding Requirements:
- 1 trained small (30+ stats recommended)
- 1 medium/large template (survives breeding)
- 100-200 silicon to replace consumed small

---

## 🔧 IMPLEMENTATION STATUS

**✅ Completed:**
- `breeding.py` - Standalone breeding mechanics
- `consumption.py` - Predator feeding system
- `capture.py` - Raid loot system (Phase 2 stub)
- `drone.py` - Updated with `is_wild`, `can_rename`, `can_train` flags

**⏳ Phase 2 Integration:**
- Hook consumption into game loop
- Hook breeding into player UI
- Implement dismemberment in combat
- Add warning messages for starvation
- Add limb loot drops from raids

---

**This system creates BRUTAL resource management with HIGH-STAKES decisions!** 💀💎

