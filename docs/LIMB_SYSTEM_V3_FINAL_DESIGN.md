# LIMB SYSTEM V3 - FINAL DESIGN (Travis's Vision)

**Date:** November 8, 2025  
**Status:** COMPREHENSIVE DESIGN - Ready to implement

---

## 🎯 CORE SYSTEMS

### **1. DRONE SIZE CLASSES**

**ALL drones hatch as SMALL (100 coins)**

**Size determined by TORSO:**
- Small Torso → Small Drone (5 inventory slots)
- Medium Torso → Medium Drone (10 inventory slots)
- Large Torso → Large Drone (15 inventory slots)

**Equipment Slots by Size:**
- Small: Head + Torso (2 slots)
- Medium: Head + Torso + Arms (3 slots)
- Large: Head + Torso + Arms + Legs (4 slots)

**Upgrade path:**
- Hatch Small drone (100 coins)
- Craft Medium Torso → swap torso → now Medium drone
- Craft Large Torso → swap torso → now Large drone

---

### **2. ROCK-PAPER-SCISSORS COMBAT**

**Type Advantages (MULTIPLICATIVE):**

**Small vs Large:**
- Small deals +50% damage (attacker bonus)
- Large takes +50% damage (defender penalty)
- **TOTAL: 100% more damage** (2x multiplier before other calcs)

**Large vs Medium:**
- Large deals +50% damage
- Medium takes +50% damage
- **TOTAL: 100% more damage**

**Medium vs Small:**
- Medium deals +50% damage
- Small takes +50% damage
- **TOTAL: 100% more damage**

**Example:**
```
Base damage: 10
Small attacking Large: 10 × 1.5 (attacker) × 1.5 (defender) = 22.5 damage
Large attacking Small: 10 × 0.75 (weak attacker) × 0.75 (resistant defender) = 5.625 damage
```

---

### **3. EQUIPMENT MIXING RULES**

**Torso defines size** (you ARE what your torso is)

**Can equip equal or smaller parts:**
- Large drone (Large torso) can use Large/Medium/Small parts
- Medium drone (Medium torso) can use Medium/Small parts
- Small drone (Small torso) can ONLY use Small parts

**Mismatched parts penalty:**
- Smaller parts on larger frame = **50% effective stats**
- Example: Small head (30 HP) on Large drone = 15 HP effective

**Why mismatch?**
- Emergency repairs (no Large parts available)
- Budget builds (Small parts are cheap)
- Temporary until you craft proper parts

---

### **4. DRONE ACQUISITION**

**Hatching (100 coins):**
- Pay 100 coins → get Small drone (Small torso by default)
- Comes with basic wood parts (Small head, Small torso)

**Upgrading:**
- Craft Medium Torso → swap onto drone → now Medium
- Craft Large Torso → swap onto drone → now Large

**Capturing (NEW SYSTEM):**
- Build **Capture Building** (unique, requires blueprint from raids)
- Chance to capture raid drones instead of killing them
- Captured drones can be any size (including Medium/Large early!)

**Finding in wild:**
- Random events? (future feature)
- Exploration? (future feature)

---

### **5. RAID LOOT SYSTEM (NEW)**

**When you defeat raid drones:**

**Coins (guaranteed):**
- Every killed raider drops coins
- Amount scales with raid difficulty

**Dismemberment (chance-based):**
- X% chance to dismember killed raider
- If dismembered → can recover parts (head, torso, arms, legs)
- Recovered parts can be used/equipped immediately

**Blueprints (rare):**
- Low chance to drop blueprints
- Blueprints unlock:
  - Unique buildings (Capture Building)
  - Better limb tiers (Iron, Steel, Legendary)
  - Special abilities? (future)

**Captured Drones (if Capture Building exists):**
- Y% chance to capture instead of kill
- Captured drone joins your army (with their current equipment!)
- Can get Medium/Large drones before you can craft them

---

### **6. GATHERING SYSTEM (COMPLETE REDESIGN)**

**Inventory System:**
- Small: 5 inventory slots
- Medium: 10 inventory slots
- Large: 15 inventory slots

**Gathering Rate (ALL EQUAL):**
- All sizes gather **1 resource per 5 seconds**
- Size does NOT affect gather speed
- Size ONLY affects inventory capacity

**Return Trips:**
- Drone gathers until inventory full
- Returns to base when full
- Deposits all resources
- **You pay 1 coin per return trip** (not per resource, per trip!)

**Example:**
```
SMALL DRONE (5 slots):
- Gathers 5 resources (5s × 5 = 25 seconds)
- Returns to base (instant deposit)
- Cost: 1 coin per trip
- Efficiency: 5 resources / 1 coin = 5:1 ratio
- Speed: 5 resources / 25s = 0.2 resources/second

MEDIUM DRONE (10 slots):
- Gathers 10 resources (5s × 10 = 50 seconds)
- Returns to base
- Cost: 1 coin per trip
- Efficiency: 10 resources / 1 coin = 10:1 ratio
- Speed: 10 resources / 50s = 0.2 resources/second

LARGE DRONE (15 slots):
- Gathers 15 resources (5s × 15 = 75 seconds)
- Returns to base
- Cost: 1 coin per trip
- Efficiency: 15 resources / 1 coin = 15:1 ratio
- Speed: 15 resources / 75s = 0.2 resources/second
```

**Trade-off:**
- **Small:** Fast returns (25s), LOW efficiency (5:1), HIGH cost/resource (0.2 coins/resource)
- **Medium:** Balanced (50s), MEDIUM efficiency (10:1), MEDIUM cost/resource (0.1 coins/resource)
- **Large:** Slow returns (75s), HIGH efficiency (15:1), LOW cost/resource (0.067 coins/resource)

**Strategic Choice:**
- Early game: Use Small (fast resources when you need them NOW)
- Mid game: Mix Small + Medium (balance speed + efficiency)
- Late game: Use Large (maximize efficiency, minimize costs)

---

### **7. RAID SCALING SYSTEM**

**Raid Size Formula:**
```
raid_size = player_drone_count + (total_wealth / scaling_factor)

total_wealth = coins + item_values + building_values
```

**The more you have, the harder raids get:**
- More drones = bigger raids
- More buildings = bigger raids
- More coins = bigger raids
- Better items = bigger raids

**This creates pressure:**
- Can't just hoard wealth (raids scale)
- Must invest in defenses (buildings, equipment)
- Must balance economy vs military

**Raid composition:**
- Raids have mixed sizes (Small/Medium/Large)
- Composition based on raid tier? (early = more Small, late = more Large)
- Or random mix?

---

## 📊 IMPLEMENTATION PRIORITY

### **Phase 1: Core Size System (FIRST)**
**Time: 6-8 hours**

✅ **What to build:**
1. Torso-based size system (Small/Medium/Large)
2. Inventory system (5/10/15 slots)
3. Gathering system (1 per 5s, pay on return)
4. RPS combat modifiers (2x damage multiplier)
5. Equipment mixing rules (equal or smaller, 50% penalty)

❌ **What to skip:**
- Limb targeting/destruction (Phase 2)
- Capturing system (Phase 2)
- Raid loot (Phase 2)
- Blueprints (Phase 2)

---

### **Phase 1.5: Limbs + Loot (SECOND)**
**Time: 12-16 hours**

✅ **What to build:**
1. Limb HP pools (head, torso, arms, legs)
2. Limb targeting in combat (50% body, 50% limb)
3. Limb destruction consequences
4. Raid loot (coins, dismemberment, parts recovery)
5. Basic crafting (smith makes limbs)

❌ **What to skip:**
- Capturing system (Phase 3)
- Blueprints (Phase 3)
- Tier unlocks (Phase 3)

---

### **Phase 2: Advanced Features (THIRD)**
**Time: 16-24 hours**

✅ **What to build:**
1. Capture Building (unique blueprint)
2. Blueprint system (unlock tiers/buildings)
3. Limb tiers (wood, iron, steel, legendary)
4. Equipment swapping/inventory management
5. Hospital limb regrowth

---

## 🤔 QUESTIONS BEFORE IMPLEMENTATION

### **1. Gathering Cost Timing**
You said "You pay when the drone returns" = 1 coin per trip.

**Clarify:**
- If drone has 0 coins to pay, does it refuse to return?
- Or does it go negative (debt)?
- Or does gathering just stop when out of coins?

**My guess:** If coins < 1, gathering pauses (can't pay for trip)

---

### **2. Gathering Job Mechanics**
- Farmers gather food (makes sense)
- Miners gather ore (makes sense)
- Lumberjacks gather wood (makes sense)

**But:**
- Do merchants still earn 5 coins/min flat? (no inventory)
- Or do merchants also have inventory/trips?

**My guess:** Merchants are unchanged (flat 5 coins/min passive income)

---

### **3. Raid Composition**
**Raids have mixed sizes, but HOW?**

**Option A - Random:**
- 30% Small, 50% Medium, 20% Large (fixed distribution)

**Option B - Counter player:**
- You have 10 Large? Raid sends 15 Small (counter)

**Option C - Tiered:**
- Early raids: 80% Small, 20% Medium
- Mid raids: 50% Medium, 30% Small, 20% Large
- Late raids: 60% Large, 30% Medium, 10% Small

**Which do you want?**

---

### **4. Dismemberment Chance**
"Chance to dismember if you build a unique building"

**Wait, do you need the Capture Building for dismemberment?**
- Option A: Dismemberment = base mechanic (always chance)
- Option B: Dismemberment = requires Capture Building

**My guess:** Option A (dismemberment is always possible, Capture Building is for capturing ALIVE)

---

### **5. Raid Wealth Scaling Factor**
```
raid_size = drone_count + (total_wealth / X)
```

**What's X?**
- If X = 100 → every 100 coins adds 1 raid drone
- If X = 1000 → every 1000 coins adds 1 raid drone
- If X = 10 → every 10 coins adds 1 raid drone (brutal!)

**This is CRITICAL for balance.**

**My guess for initial testing:** X = 500 (every 500 coins/building value = +1 raider)

---

### **6. Inventory System for Resources**
**When drone gathers, where does it go?**
- Option A: Drone has personal inventory (5/10/15 slots), resources added to base storage when they return
- Option B: Resources go straight to base storage, "inventory" is just a timer (gather 5/10/15, then walk back)

**I think you mean Option A** (drone physically carries resources, returns, deposits)

**But clarify:** Do drones keep gathering while base storage is full? Or do they stop?

**My guess:** Drones stop gathering when base storage full (can't deposit)

---

### **7. Equipment Starting State**
When you hatch a Small drone for 100 coins:

**What do they come with?**
- Option A: Naked (no equipment, must craft head + torso immediately)
- Option B: Basic Small parts (wood head, wood torso)
- Option C: Free "flesh" parts (can't be removed, but can be upgraded)

**My guess:** Option B (comes with basic wood Small head + Small torso)

**Cost to upgrade to Medium:**
- Craft Medium Torso (ore + wood cost)
- Craft Medium Head (ore + wood cost)
- Craft Medium Arms (ore + wood cost)
- Total: 3 crafts to fully upgrade Small → Medium

---

### **8. Mismatched Parts Visual**
**If I put a Small head on a Large drone:**
- Does it LOOK funny? (future UI/graphics concern)
- Does it affect stats? (yes, 50% effective)
- Does it have lower HP? (yes, Small head = 30 HP, not Large head = 50 HP)

**Just confirming I understand correctly.**

---

## 💭 MY THOUGHTS

**This is REALLY COOL but REALLY COMPLEX.**

You just added:
1. ✅ Inventory system for gathering
2. ✅ Coin cost per trip mechanic
3. ✅ Raid loot (coins, parts, blueprints)
4. ✅ Capture system (unique building)
5. ✅ Raid scaling (wealth-based difficulty)
6. ✅ Equipment mixing with penalties

**The gathering system is genius:**
- Size = efficiency trade-off
- Small = fast but expensive
- Large = slow but cheap
- Creates actual strategic choice

**The raid scaling is BRUTAL but fair:**
- Can't just turtle and hoard
- Must spend resources to defend
- Natural difficulty curve

**The loot system is addictive:**
- Kill raiders → get coins (progress)
- Dismember → get parts (gear progression)
- Blueprints → unlock new stuff (long-term goals)

**But this is LOT of work:**
- Phase 1 alone: 6-8 hours (size, inventory, gathering, RPS)
- Phase 1.5: 12-16 hours (limbs, loot, crafting)
- Phase 2: 16-24 hours (capture, blueprints, tiers)

**Total: 34-48 hours** (still better than original 60+ hours!)

---

## 🎯 RECOMMENDATION

**Let's build Phase 1 FIRST:**
1. Torso-based size (Small/Medium/Large)
2. Inventory system (5/10/15 slots)
3. Gathering system (1 per 5s, 1 coin per return)
4. RPS combat (2x damage multipliers)
5. Equipment mixing (50% penalty if smaller)

**Test if the CORE loop is fun:**
- Does size choice matter?
- Is gathering engaging?
- Does RPS combat create strategy?

**Then** we add limbs, loot, and capturing in Phase 1.5.

---

💾 **Answer my 8 questions and I'll start building Phase 1 immediately!**

