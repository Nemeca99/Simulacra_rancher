# SIMULACRA RANCHER - FINAL DESIGN (CONFIRMED)

**Date:** November 8, 2025  
**Status:** Ready to implement

---

## ✅ CONFIRMED MECHANICS

### **1. GATHERING COST SYSTEM**

**Cost: 1 coin per resource (not per trip!)**

```
Small Drone (5 slots):
- Gathers 5 resources in 25s
- Returns, costs 5 coins to process
- Rate: 0.2 resources/second, 1 coin/resource

Medium Drone (10 slots):
- Gathers 10 resources in 50s
- Returns, costs 10 coins to process
- Rate: 0.2 resources/second, 1 coin/resource

Large Drone (15 slots):
- Gathers 15 resources in 75s
- Returns, costs 15 coins to process
- Rate: 0.2 resources/second, 1 coin/resource
```

**ALL SIZES HAVE SAME EFFICIENCY** (1 coin per resource)

**Difference:**
- Small = Fast returns (get resources quickly when needed)
- Medium = Balanced (moderate wait time)
- Large = Bulk gathering (long wait, but bigger batches)

**If can't pay when drone returns:**
- **WAIT mode** (default): Drone waits to be paid, still consumes food
- **AUTO SELL mode**: Drone sells resources at 25% rate (1 resource = 1.25 coins)

---

### **2. MERCHANT SYSTEM (DUAL PURPOSE)**

**Merchants are STORAGE for basic resources!**

**Mechanics:**
- Merchants have **INFINITE inventory** for food/ore/wood
- When gathering drones return, resources go to merchant storage
- No cap on basic resources (can have 999,999 food)

**Merchants also SELL resources:**
- Each merchant sells 1 item per minute
- Each item sold = 5 coins
- You choose which resources to sell (food, ore, wood, or mix)
- Example: 3 merchants selling food = 3 food/min = 15 coins/min

**This creates base income scaling!**

---

### **3. WAREHOUSE SYSTEM**

**Warehouse is ONLY for crafted items!**

**Not for:**
- Food (stored in merchants)
- Ore (stored in merchants)
- Wood (stored in merchants)

**Only for:**
- Limbs (heads, torsos, arms, legs)
- Weapons (future)
- Armor (future)
- Special items (future)

**Storage formula:**
- Base: `drones × 2`
- Each warehouse: +10% to base
- Example: 10 drones, 5 warehouses = 10×2×1.5 = 30 item slots

---

### **4. RAID SCALING FORMULA**

**Raid Size:**
```
raid_drone_count = ceil(player_drones / 3)
```

**Raid Stats:**
```
raid_base_stats = floor(total_wealth / 10000)

total_wealth = coins + food + ore + wood + item_values
```

**Examples:**

**Early game:**
- Player: 10 drones, 500 coins, 100 food, 50 ore, 50 wood
- Total wealth: 500 + 100 + 50 + 50 = 700
- Raid: 4 drones (10/3 = 3.33 → 4), base stats +0 (700/10000 = 0)

**Mid game:**
- Player: 30 drones, 5,000 coins, 1,000 food, 500 ore, 500 wood, 20,000 in items
- Total wealth: 5,000 + 1,000 + 500 + 500 + 20,000 = 27,000
- Raid: 10 drones (30/3), base stats +2 (27000/10000 = 2)

**Late game:**
- Player: 100 drones, 50,000 coins, 10,000 food, 150,000 in items
- Total wealth: 50,000 + 10,000 + 150,000 = 210,000
- Raid: 34 drones (100/3 = 33.33 → 34), base stats +21 (210000/10000)

**Raid composition:**
- Counter player's army composition
- If player has mostly Large → raid sends mostly Small
- If player has mostly Small → raid sends mostly Large
- Mixed player army → mixed raid

---

### **5. DISMEMBERMENT SYSTEM**

**Always active (no building required):**
- Every attack in combat has % chance to dismember
- Base chance: Low (5%? 10%? needs balancing)
- If dismember succeeds:
  - Target loses that limb
  - **Chance to recover limb as loot** (even lower, like 30% of dismemberments)
  - Most of the time, limb is destroyed (not recovered)

**Loot recovery:**
- Dismember head → 30% chance to loot head
- Dismember torso → 30% chance to loot torso
- Dismember arms → 30% chance to loot arms
- Dismember legs → 30% chance to loot legs

**Buildings/stats can increase:**
- Dismember chance (attack with precision)
- Loot recovery chance (salvage skill)

---

### **6. WEALTH CALCULATION**

**Everything has 1:1 wealth value:**

```
total_wealth = coins + food_count + ore_count + wood_count + sum(item_values)
```

**Examples:**
- 100 coins = 100 wealth
- 50 food = 50 wealth
- 1 iron torso (worth 100 coins) = 100 wealth
- Total: 100 + 50 + 100 = 250 wealth

**This means hoarding resources increases raid difficulty!**

---

### **7. STARTING EQUIPMENT (CRITICAL QUESTION)**

**You said "A" (naked drones).**

**BUT:**
- Naked drone = 0 HP? (no torso, no head)
- 0 HP = instant death?
- Can't assign jobs without equipment?

**I need clarification:**

**Option 1 - Truly Naked:**
- Hatch for 100 coins → get drone with 0 equipment
- Must immediately craft Small head + Small torso (2 crafts)
- Drone has 0 HP until equipped (basically "in storage")
- Can't use until equipped

**Option 2 - Comes with "Flesh" (non-removable base):**
- Hatch for 100 coins → get drone with "flesh" head + "flesh" torso
- Flesh parts: 10 HP each, 0 stats, can't be removed
- Can equip better parts ON TOP of flesh
- Upgrades replace flesh

**Option 3 - Comes with Basic Wood:**
- Hatch for 100 coins → get drone with wood Small head + wood Small torso
- Can use immediately
- Upgrade by crafting better parts

**Which do you want?**

If Option 1 (naked), how do we handle 0 HP drones?

---

### **8. MISMATCHED PARTS**

**Confirmed:**
- Small part on Medium/Large frame = 50% stats
- Example: Small head (30 HP, +1 INT) on Large drone = 15 HP, +0.5 INT

---

## 🎯 IMPLEMENTATION PLAN

### **Phase 1: Core Mechanics** (6-10 hours)

**Build:**
1. ✅ Torso-based size system (Small/Medium/Large torsos)
2. ✅ Inventory system (5/10/15 slots per drone size)
3. ✅ Gathering mechanics (1 resource per 5s, 1 coin per resource on return)
4. ✅ WAIT vs AUTO SELL modes (when can't pay)
5. ✅ Merchant storage system (infinite for basic resources)
6. ✅ Merchant selling system (1 item/min = 5 coins, choose which resources)
7. ✅ Warehouse system (crafted items only, limited capacity)
8. ✅ Wealth calculation (coins + resources + items)
9. ✅ Raid scaling (drones/3, wealth/10000)
10. ✅ RPS combat modifiers (2x damage for type advantage)
11. ✅ Equipment mixing rules (50% penalty if wrong size)

**Skip for now:**
- Limb HP/targeting (Phase 2)
- Dismemberment (Phase 2)
- Crafting system (Phase 2)
- Capture building (Phase 3)
- Blueprints (Phase 3)

---

## 🤔 REMAINING QUESTIONS

**1. Starting Equipment - CRITICAL**
- Option 1: Naked (0 HP until equipped)
- Option 2: Flesh base (10 HP, 0 stats, non-removable)
- Option 3: Basic wood (functional immediately)

**2. Merchant Auto-Sell Logic**
**If AUTO SELL mode enabled and drone returns with 5 food:**
- Does it sell for 5 × 1.25 = 6.25 coins? (25% bonus over cost)
- Or does it sell for 5 × 0.25 = 1.25 coins? (25% of normal 5 coin value)

**I think you meant:** Sells at 25% of market value (1 resource normally sells for 5 coins, auto-sell gets 1.25 coins)

**So AUTO SELL is a LOSS** (pay 1 coin to gather, get 1.25 coins when sold = 0.25 profit instead of keeping resource)

**3. Raid Composition Counter**
**If player has 10 Large, 5 Medium, 2 Small:**
- Raid sends mostly Small (to counter Large)?
- What % exactly?

**My guess:**
```
raid_small_percent = (player_large_percent × 2) + base
raid_medium_percent = (player_small_percent × 2) + base
raid_large_percent = (player_medium_percent × 2) + base
```

**Or simpler:** Raid inverts player's composition (your 60% Large → their 60% Small)

**4. Dismember Base Chance**
- 5% per hit?
- 10% per hit?
- Only on kill?

**And loot recovery:**
- 30% of dismemberments? (so 5% dismember × 30% = 1.5% total loot chance per hit)

---

## 💾 READY TO BUILD

**Once you answer those 4 questions, I'll start building Phase 1:**

1. ✅ Size system
2. ✅ Inventory/gathering
3. ✅ Merchant storage/selling
4. ✅ Warehouse (crafted items)
5. ✅ Wealth calculation
6. ✅ Raid scaling
7. ✅ RPS combat

**This is the CORE LOOP.** Everything else (limbs, loot, capturing) comes after.

---

💾 **Answer the 4 questions and I'll build it!**

