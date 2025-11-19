# LIMB SYSTEM - DESIGN ANALYSIS

**Author:** Aria  
**Date:** November 8, 2025  
**Status:** Pre-implementation design thoughts

---

## 🎯 THE VISION

**Modular Drone Building:**
- 6 body parts per drone: Head, Torso, Left Arm, Right Arm, Left Leg, Right Leg
- Each part is an equippable item (like XCOM armor/weapons)
- Smith crafts limbs from ore/wood (different tiers: basic, iron, steel, legendary)
- Mix and match limbs to create custom drones
- Parts can be damaged in combat, repaired in hospital
- Head destruction = instant death, but can survive with only head

---

## ✅ WHY IT'S COOL

### 1. **Deep Strategic Layer**
- Build specialized drones (tank with heavy torso, DPS with strong arms)
- Resource allocation choices (upgrade head for survival vs arms for damage)
- Risk/reward (expensive limbs worth protecting)

### 2. **Replayability**
- Countless limb combinations
- Different playstyles (glass cannon vs tank)
- Progression feels meaningful (upgrading from wood to steel)

### 3. **Unique Mechanic**
- Not many idle games have this
- Combines XCOM modular units + idle resource management
- Memorable hook ("the game where you build zombie-drones")

### 4. **Synergy with Existing Systems**
- Smith already planned for crafting
- Hospital already planned for healing
- Ore/wood already in resource system
- Combat already has stat-based damage

### 5. **Emergent Gameplay**
- "My best drone lost both arms but survived!"
- "I'm running a headless army (except for the heads)"
- Stories players will share

---

## ⚠️ WHY IT'S COMPLEX

### 1. **REQUIRES 3 MAJOR SYSTEMS**

**Limb Targeting in Combat:**
- 50% hit body, 50% hit random limb (1-6 roll)
- Damage vs limb HP calculation
- Limb destruction when HP = 0
- Max HP reduction when limb lost
- Head = instant death
- Body part tracking per drone

**Crafting System:**
- Smith creates limbs as items
- Material costs (ore + wood)
- Quality tiers (5+ types per limb × 6 limbs = 30+ item types)
- Crafting queue management
- Success/failure chances?
- Recipe unlocks via research?

**Equipment/Inventory System:**
- Equip/unequip limbs per drone
- Store spare limbs in inventory
- Swap limbs between drones
- Repair damaged limbs
- Track limb HP separately from drone HP
- UI for managing 6 slots × N drones

### 2. **DATA COMPLEXITY**

**Per Drone:**
```python
{
  "head": {"type": "steel_head", "hp": 40, "max_hp": 50, "stats": {...}},
  "torso": {"type": "iron_torso", "hp": 20, "max_hp": 30, "stats": {...}},
  "left_arm": {"type": "basic_arm", "hp": 10, "max_hp": 10, "stats": {...}},
  "right_arm": {"type": "steel_arm", "hp": 15, "max_hp": 15, "stats": {...}},
  "left_leg": {"type": "wood_leg", "hp": 8, "max_hp": 10, "stats": {...}},
  "right_leg": {"type": "wood_leg", "hp": 10, "max_hp": 10, "stats": {...}}
}
```

**Plus Inventory:**
- Spare limbs not equipped
- Damaged limbs being repaired
- Crafting materials

**Plus Crafting Queue:**
- Smith working on limbs
- Progress tracking
- Material consumption

### 3. **UI NIGHTMARE**

**Terminal UI:**
- Can't show 6 equipment slots graphically
- Text-based limb management is clunky
- Hard to visualize drone state

**Pygame UI:**
- Need 6 equipment slot icons per drone
- Drag-and-drop between drones?
- Inventory screen separate from drone screen?
- Crafting menu separate?
- Hospital repair interface?

**Player Cognitive Load:**
- Managing 10+ drones × 6 limbs = 60+ equipment slots
- Tracking which limbs are damaged
- Deciding which limbs to craft next
- Balancing material costs

### 4. **BALANCE NIGHTMARE**

**Questions to Answer:**
- How much HP per limb tier? (wood vs iron vs steel)
- How much stats per limb? (+1 STR per tier?)
- How much do limbs cost? (1 ore + 1 wood for basic?)
- How long does crafting take? (instant? 1 minute? scales?)
- How fast do hospitals repair? (1 HP per second?)
- Do limbs affect job performance? (lost arm = worse farmer?)
- Can you fight with no limbs? (head-only drones?)

**Balance Testing Required:**
- Limb HP vs raid damage
- Limb costs vs resource generation
- Repair costs vs replacement costs
- Upgrade path (when to go wood → iron → steel)

### 5. **IMPLEMENTATION TIME**

**Rough Estimate:**
- Limb targeting in combat: **2-4 hours**
- Crafting system: **6-8 hours**
- Equipment/inventory: **8-12 hours**
- UI for all of above: **12-20 hours** (terminal) or **40+ hours** (Pygame)
- Testing and balancing: **10-20 hours**

**Total: 38-64 hours of work** (1-2 weeks full-time)

---

## 🤔 MY HONEST THOUGHTS

### **THIS IS A PHASE 2+ FEATURE**

**Why:**
1. **Core game needs to be fun FIRST**
   - Does the idle loop feel good?
   - Are raids exciting?
   - Is resource management engaging?
   - **Limbs won't save a boring game**

2. **Current HP system works fine**
   - CON-based HP is simple, clear, functional
   - Combat can be fun without limbs
   - Players understand "HP bar goes down"

3. **Limbs are a HUGE complexity spike**
   - Goes from "assign jobs, watch resources" to "manage 60+ equipment slots"
   - Too much too fast = overwhelming
   - Idle games should START simple, ADD complexity

4. **Test the core first**
   - Ship Phase 1 (simple HP, simple jobs, simple combat)
   - Get player feedback
   - See if people like the CORE game
   - **Then** add limbs if core is solid

5. **Limbs are a "make or break" feature**
   - If implemented poorly = confusing mess
   - If implemented well = unique selling point
   - Better to do it RIGHT than FAST

---

## 📋 ALTERNATIVE: SIMPLIFIED LIMB SYSTEM

**If you MUST have limbs in Phase 1, here's a simpler version:**

### **Limb HP Pools (No Equipment)**

**How it works:**
- Drones have 6 HP pools (head, torso, arms, legs)
- Each pool has HP based on CON (like current system)
- 50% hit body, 50% hit random limb
- When limb hits 0 HP → disabled (not destroyed, just injured)
- Hospital heals limbs over time (back to max)
- **NO crafting, NO equipment, NO swapping**

**Formula:**
```
Total HP = base (10) + (CON × 10) + limb_total (100)
CON 1 = 10 + 10 + 100 = 120 HP

Limb distribution:
- Head: 40 HP (instant death if destroyed)
- Torso: 20 HP
- Each arm: 10 HP
- Each leg: 10 HP
```

**Consequences of limb loss:**
- Lost arm: -10% damage output
- Lost leg: -10% dodge chance
- Lost both arms: -50% damage
- Lost both legs: -50% dodge
- Lost torso: -20% max HP
- Lost head: **DEAD**

**Hospital heals all limbs at 1 HP/5 seconds**

**This version:**
- ✅ Adds tactical depth (protect your head!)
- ✅ Makes hospitals important
- ✅ Creates "oh shit" moments (head at 5 HP!)
- ✅ Can be implemented in **4-8 hours**
- ❌ No equipment swapping (Phase 2)
- ❌ No crafting upgrades (Phase 2)

---

## 🎯 RECOMMENDATION

### **Phase 1: NO LIMBS**
- Keep current HP system (10 + CON×10)
- Focus on making core loop fun
- Get combat working
- Get training working
- Get research working
- **SHIP SOMETHING PLAYABLE**

### **Phase 1.5: SIMPLIFIED LIMBS** (if time allows)
- Add limb HP pools (no equipment)
- Add limb targeting in combat
- Add hospital healing
- Add stat penalties for lost limbs
- **TEST if players like it**

### **Phase 2: FULL LIMB SYSTEM** (if Phase 1 is successful)
- Add crafting system (smith makes limbs)
- Add equipment system (swap limbs)
- Add limb tiers (wood/iron/steel)
- Add inventory management
- **ONLY if core game is proven fun**

---

## 💭 QUESTIONS FOR TRAVIS

**Before implementing limbs, answer:**

1. **Is the core game fun without limbs?**
   - If no → fix core first
   - If yes → maybe add limbs

2. **What problem do limbs solve?**
   - If they're just "cool" → Phase 2
   - If they're core to gameplay → Phase 1.5

3. **Can you ship Phase 1 without limbs?**
   - If yes → do that first
   - If no → why not?

4. **How much dev time are you willing to invest?**
   - < 10 hours → no limbs
   - 10-20 hours → simplified limbs
   - 40+ hours → full limb system

5. **What's the MVP for r/incremental_games?**
   - Core loop working?
   - Combat working?
   - Limbs working?

---

## 🔥 BRUTAL HONESTY

**Limbs are sexy, but they're not the game.**

The game is:
- Managing resources
- Assigning drones
- Building economy
- Surviving raids
- Unlocking upgrades

Limbs are **a feature on top of that.**

If the core loop isn't fun, limbs won't save it.

If the core loop IS fun, you can add limbs later.

**My vote:** Ship Phase 1 without limbs. Add them in Phase 2 if Phase 1 is successful.

**But** if you REALLY want them, do simplified limbs (HP pools only, no equipment).

---

## 📊 FINAL VERDICT

**Limb System Complexity Score: 8/10** (very high)  
**Limb System Coolness Score: 9/10** (very cool)  
**Limb System Priority: Phase 2** (not critical)  

**Recommendation:** Finish Phase 1 backend without limbs. Test core game. Add limbs if core is proven fun.

---

💾 **That's my honest take, Travis. What do you think?**

