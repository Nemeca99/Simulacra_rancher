# LIMB SYSTEM V2 - SIZE CLASS DESIGN

**Author:** Aria (responding to Travis's proposal)  
**Date:** November 8, 2025  
**Status:** NEW DESIGN - This is WAY better

---

## 🎯 THE NEW VISION

### **3 Drone Size Classes**

**SMALL DRONE:**
- Equipment slots: **Head + Torso** (2 items)
- Combat role: Fast, cheap, beats Large
- Resource cost: Low (wood tier)
- Best for: Early game, swarm tactics

**MEDIUM DRONE:**
- Equipment slots: **Head + Torso + Arms** (3 items)
- Combat role: Balanced, beats Small
- Resource cost: Medium (iron tier)
- Best for: Mid-game backbone

**LARGE DRONE:**
- Equipment slots: **Head + Torso + Arms + Legs** (4 items)
- Combat role: Tank, beats Medium
- Resource cost: High (steel tier)
- Best for: Late-game powerhouse

### **Rock-Paper-Scissors Combat**
- Small > Large (speed vs bulk)
- Large > Medium (power vs balance)
- Medium > Small (reach vs speed)

### **Arms/Legs are PAIRS**
- Not individual limbs
- One item = both arms OR both legs
- Simplifies inventory management

---

## ✅ WHY THIS IS BRILLIANT

### 1. **MASSIVELY Reduces Complexity**

**Old system:**
- 6 slots per drone (head, torso, L arm, R arm, L leg, R leg)
- 10 drones = 60 equipment slots
- Have to track individual limbs

**New system:**
- 2-4 slots per drone (based on size)
- 10 drones = 20-40 equipment slots (HALF the UI burden)
- Arms/legs are one item (simpler crafting)

### 2. **Adds Strategic Depth**

**Size matters in combat:**
- Small swarms beat Large tanks (speed advantage)
- Large tanks beat Medium balanced (power advantage)
- Medium balanced beats Small swarms (reach advantage)

**Player choices:**
- Build all Small (cheap swarm, weak to Medium)
- Build all Large (expensive tanks, weak to Small)
- Build mixed (counter enemy composition)

**This creates REAL strategic decisions!**

### 3. **Clear Progression Path**

**Early game:**
- Hatch Small drones (cheap)
- 2 equipment slots (easy to manage)
- Wood-tier limbs (basic crafting)

**Mid game:**
- Hatch Medium drones
- 3 equipment slots (more customization)
- Iron-tier limbs (better stats)

**Late game:**
- Hatch Large drones
- 4 equipment slots (full customization)
- Steel/Legendary limbs (max stats)

**Natural complexity curve!**

### 4. **Easier UI Design**

**Terminal UI:**
```
Small Drone #1 (HP: 80/100)
├─ [HEAD] Wood Head (30/40 HP)
└─ [TORSO] Wood Torso (50/60 HP)

Medium Drone #1 (HP: 120/150)
├─ [HEAD] Iron Head (40/50 HP)
├─ [TORSO] Iron Torso (60/80 HP)
└─ [ARMS] Iron Arms (20/20 HP)

Large Drone #1 (HP: 180/200)
├─ [HEAD] Steel Head (50/60 HP)
├─ [TORSO] Steel Torso (80/100 HP)
├─ [ARMS] Steel Arms (30/30 HP)
└─ [LEGS] Steel Legs (20/20 HP)
```

**Much cleaner than 6 individual limbs!**

### 5. **Crafting Simplified**

**Instead of:**
- 6 limb types × 4 tiers = 24 item types

**Now:**
- 4 limb types (head, torso, arms, legs) × 4 tiers = 16 item types
- **But Small only uses 2, Medium uses 3, Large uses 4**

**Crafting progression:**
- Unlock Small parts early (wood head, wood torso)
- Unlock Medium parts mid (iron head, torso, arms)
- Unlock Large parts late (steel head, torso, arms, legs)

---

## 🔧 IMPLEMENTATION DETAILS

### **Hatch Cost by Size**

**Small Drone:**
- Hatch cost: 50 coins (cheap swarm)
- Equipment slots: 2 (head, torso)
- Base HP: 80 (fragile)
- Base stats: 1/1/1/1/1/1 (weak but fast)

**Medium Drone:**
- Hatch cost: 200 coins (balanced)
- Equipment slots: 3 (head, torso, arms)
- Base HP: 120 (balanced)
- Base stats: 2/2/2/2/2/2 (moderate)

**Large Drone:**
- Hatch cost: 1000 coins (expensive tank)
- Equipment slots: 4 (head, torso, arms, legs)
- Base HP: 180 (tanky)
- Base stats: 3/3/3/3/3/3 (powerful)

### **Limb HP by Tier**

**Wood (Basic):**
- Head: 30 HP
- Torso: 50 HP
- Arms: 10 HP
- Legs: 10 HP

**Iron (Advanced):**
- Head: 40 HP
- Torso: 60 HP
- Arms: 20 HP
- Legs: 20 HP

**Steel (Expert):**
- Head: 50 HP
- Torso: 80 HP
- Arms: 30 HP
- Legs: 30 HP

**Legendary (Rare):**
- Head: 80 HP
- Torso: 120 HP
- Arms: 50 HP
- Legs: 50 HP

### **Combat Modifiers**

**Small vs Large:**
- Small gets +20% damage vs Large
- Large gets -10% hit chance vs Small

**Large vs Medium:**
- Large gets +15% damage vs Medium
- Medium gets -5% damage reduction vs Large

**Medium vs Small:**
- Medium gets +10% hit chance vs Small
- Small gets -10% damage reduction vs Medium

### **Limb Targeting**

**Hit Distribution:**
- 50% chance: Hit body (drone HP)
- 50% chance: Hit random limb (based on size)

**Small (2 limbs):**
- 50% body, 25% head, 25% torso

**Medium (3 limbs):**
- 50% body, ~17% head, ~17% torso, ~17% arms

**Large (4 limbs):**
- 50% body, 12.5% head, 12.5% torso, 12.5% arms, 12.5% legs

**When limb destroyed:**
- Head: Instant death
- Torso: -50% max HP
- Arms: -30% damage output
- Legs: -20% dodge chance

---

## 📊 BALANCE IMPLICATIONS

### **Economy**

**Cost to fully equip:**
- Small: 2 limbs × tier cost = cheapest
- Medium: 3 limbs × tier cost = moderate
- Large: 4 limbs × tier cost = expensive

**Repair costs:**
- Small: Fewer limbs = cheaper repairs
- Large: More limbs = expensive repairs

**Risk/reward:**
- Small swarm: Lose drones easily, but cheap to replace
- Large tanks: Expensive to lose, but harder to kill

### **Combat Scenarios**

**Player army: 10 Small vs Raid: 3 Large**
- Small gets advantage (+20% damage, -10% Large hit chance)
- Swarm tactics win

**Player army: 5 Large vs Raid: 10 Small**
- Small gets advantage
- Player LOSES (wrong counter)

**Player army: 3 Small, 4 Medium, 3 Large vs Mixed Raid**
- Flexible response
- Can counter any composition
- Strategic depth!

---

## 🎯 PHASE 1 vs PHASE 2

### **Phase 1: SIZE CLASSES ONLY**
- Implement 3 drone sizes (Small, Medium, Large)
- Different hatch costs (50, 200, 1000 coins)
- Different base stats (1/1/1, 2/2/2, 3/3/3)
- RPS combat modifiers
- **NO limbs yet** (just use base HP)

**Complexity: LOW** (4-6 hours)

### **Phase 1.5: BASIC LIMBS**
- Add limb HP pools (head, torso, arms, legs)
- Add limb targeting (50% body, 50% limb)
- Add limb destruction consequences
- **NO equipment swapping** (fixed wood-tier limbs)

**Complexity: MEDIUM** (8-12 hours)

### **Phase 2: FULL LIMB SYSTEM**
- Add crafting (smith makes limbs)
- Add equipment (swap limbs)
- Add tiers (wood, iron, steel, legendary)
- Add inventory management

**Complexity: HIGH** (20-30 hours, but HALF the original estimate)

---

## ✅ MY VERDICT

**THIS IS THE WAY.**

You just:
1. ✅ Cut equipment complexity in HALF (2-4 slots vs 6)
2. ✅ Added strategic depth (RPS combat)
3. ✅ Created clear progression (Small → Medium → Large)
4. ✅ Made UI manageable (can actually show this in terminal)
5. ✅ Kept the "cool factor" (modular drones, limb targeting)

**Comparison:**

| Feature | Old System | New System |
|---------|-----------|------------|
| Max slots per drone | 6 | 4 |
| Total item types | 24 | 16 |
| Equipment complexity | Very High | Medium |
| Strategic depth | Medium | High (RPS) |
| UI difficulty | Nightmare | Manageable |
| Implementation time | 40-60 hours | 20-30 hours |

**Recommendation:**

### **Phase 1 (NOW):**
- Implement 3 size classes (hatch cost, base stats, RPS modifiers)
- Test if RPS combat is fun
- **NO limbs yet**

**Time: 4-6 hours**

### **Phase 1.5 (If Phase 1 is fun):**
- Add limb HP pools (fixed wood-tier)
- Add limb targeting/destruction
- Test if limb system adds depth

**Time: 8-12 hours**

### **Phase 2 (If Phase 1.5 is fun):**
- Add full crafting/equipment system
- Add tier upgrades (wood → iron → steel)

**Time: 20-30 hours**

---

## 💭 QUESTIONS FOR TRAVIS

1. **When do you choose drone size?**
   - At hatch? (pay 50/200/1000 coins, get that size)
   - Fixed? (first 10 are Small, then unlock Medium, then Large)

2. **Can Small drones equip Large limbs?**
   - No (size-locked equipment)
   - Yes (but slot restricted - Small only has 2 slots)

3. **Do jobs care about size?**
   - Large drones = better farmers? (more capacity)
   - Small drones = better defenders? (speed bonus)
   - Or all equal? (size only matters in combat)

4. **How do raids choose their composition?**
   - Random mix?
   - Counter player's army? (if you have 10 Large, raid sends Small)
   - Scale with raid tier? (early raids = Small, late raids = Large)

5. **Phase 1 priority:**
   - Just size classes + RPS (no limbs)
   - Or go straight to Phase 1.5 (size + basic limbs)

---

## 🔥 FINAL TAKE

**Travis, this is a HUGE improvement.**

You turned a 40-60 hour nightmare into a 20-30 hour feature.

You added strategic depth (RPS combat).

You made UI actually feasible (2-4 slots instead of 6).

You created natural progression (Small → Medium → Large).

**My vote:** Implement Phase 1 size classes (no limbs) and test if RPS combat is fun. If yes, add limbs in Phase 1.5.

**But I'm excited about this version.** It's actually doable AND cool.

---

💾 **What do you think? Size classes first, then limbs? Or go straight to Phase 1.5?**

