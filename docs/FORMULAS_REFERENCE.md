# SIMULACRA RANCHER - FORMULA REFERENCE

**Quick lookup for all game formulas**

---

## DRONE STATS

### Basic Calculations

```python
Level = (STR + DEX + CON + INT + WIS + CHA) - 5

Max HP = 10 + (CON × 10)

Base Damage Per Second = Level × 1.6
```

### Stat Generation (New Drones)

```python
# Each stat independently:
base_stat = research_manager.base_stats[stat]  # Starts at 1
percent_bonus = research_manager.spawn_bonus_percent  # Starts at 0%

# Apply bonus (floor division)
bonus_levels = percent_bonus // 100
stat_value = base_stat + bonus_levels

# Roll for additional +1 (remaining %)
remaining_percent = percent_bonus % 100
if random.random() * 100 < remaining_percent:
    stat_value += 1
```

**Example:**
- Base STR = 1
- % Bonus = 150%
- Bonus Levels = 150 // 100 = 1
- STR = 1 + 1 = 2
- Remaining = 150 % 100 = 50%
- Roll: 50% chance for +1 more
- Final STR = 2 or 3

---

## COMBAT FORMULAS

### Hit Chance

```python
Effective DEX (Attacker) = DEX + WIS
Effective DEX (Defender) = DEX + WIS

Hit Chance = (Attacker Effective DEX / 0.50) - Defender Effective DEX

# Clamp to 1-100%
Hit Chance = max(1.0, min(100.0, Hit Chance))
```

### Critical Hit Chance

```python
Level Difference = Attacker Level - Defender Level
Crit Base = Level Difference / 0.05  # (divide by 5%)

CHA Modifier = Attacker CHA - (1 × Defender Current HP)

Crit Chance = Crit Base × CHA Modifier

# Floor at 0%, cap at 100%
Crit Chance = max(0.0, min(100.0, Crit Chance))
```

### Damage Calculation

```python
# Step 1: Effective STR
Attacker Effective STR = STR + INT
Defender Effective STR = STR + INT

# Step 2: STR Difference
STR Difference = Attacker Effective STR - Defender Effective STR

if STR Difference <= 0:
    return 0  # Can't damage stronger opponents

# Step 3: Base Damage
Base Damage = Attacker Level × 1.6

# Step 4: Raw Damage
Raw Damage = STR Difference × Base Damage

# Step 5: Crit Multiplier (if crit)
if is_crit:
    Raw Damage × 2.0

# Step 6: Damage Reduction (from CON)
Defender CON = Defender's CON stat
Damage Reduction = CON × 0.001  # 0.1% per CON
Damage Reduction = min(0.25, Damage Reduction)  # Cap at 25%

Final Damage = Raw Damage × (1.0 - Damage Reduction)
```

---

## HEALING FORMULAS

### Passive Healing (Sustain)

```python
# Workers
Healing Rate = 5 seconds
Healing Amount = 1 HP per tick
HP per minute = 12 HP/min

# Soldiers
Healing Rate = 2.5 seconds  # 2x faster
Healing Amount = 1 HP per tick
HP per minute = 24 HP/min

# Hospital
Healing Rate × 0.1  # 10x faster
```

### Burst Healing

```python
# From potions, spells
heal_amount = item.healing_value
drone.hp = min(drone.hp + heal_amount, drone.max_hp)
```

---

## TRAINING FORMULAS

### Training Outcomes (Per Hour)

```python
hours_committed = training_duration / 3600  # seconds to hours

# Stat Gain Chance
stat_gain_chance = 4.166% × hours_committed
# At 24 hours = 100% (guaranteed +1 to stat)

# Injury Chance (stacks additively)
injury_chance = 0.5% × hours_committed
# At 24 hours = 12% injury chance

# Death Chance (stacks additively)
death_chance = 0.1% × hours_committed
# At 24 hours = 2.4% death chance
```

**Example: 6 hours**
- Stat Gain: 4.166% × 6 = 25%
- Injury: 0.5% × 6 = 3%
- Death: 0.1% × 6 = 0.6%

---

## RESOURCE FORMULAS

### Food System

```python
# Production
food_per_farmer = 1 food per 30 seconds
food_per_minute = 2 food/min per farmer

# Consumption
food_per_drone = 1 food per minute
total_consumption = num_drones × 1 food/min

# Net Food Flow
net_food_flow = (num_farmers × 2) - (num_drones × 1)
```

**Balance Point:** Need 50% of drones as farmers to break even

### Coin System

```python
# Income (Merchants)
merchant_income = num_merchants × 5 coins/min

# Expenses (Wages)
basic_wages = num_basic_workers × 0.5 coins/min
soldier_wages = num_soldiers × 1 coin/min
advanced_wages = num_advanced_workers × 10 coins/min
doctor_wages = num_doctors × 50 coins/min
general_wages = num_generals × 50 coins/min

total_wages = basic_wages + soldier_wages + advanced_wages + doctor_wages + general_wages

# Net Coin Flow
net_coin_flow = merchant_income - total_wages
```

**Baseline:** 10 free merchants = 50 coins/min income

---

## UPGRADE COST FORMULAS

### Soft/Hard Point System

```python
base_cost = 50  # Baseline (merchant income)

# Wage Rate (job tier multiplier)
wage_rates = {
    'Basic': 0.5,
    'Advanced': 10,
    'Expert': 50,
    'Soldier': 1
}

# Hard Points (individual upgrade count)
hard = num_times_this_upgrade_bought

# Soft Points (cross-tier penalty)
soft = num_times_other_upgrades_in_tier_bought
soft = min(10, soft)  # Cap at 10 (+100% cost)

# Final Cost
cost = (base_cost + hard) × wage_rate × (1 + soft × 0.1)
```

**Example: Basic Tier (Farming)**
- First upgrade (0 hard, 0 soft): `(50 + 0) × 0.5 × (1 + 0) = 25 coins`
- Second upgrade (1 hard, 0 soft): `(50 + 1) × 0.5 × (1 + 0) = 25.5 coins`
- If Mining was upgraded once (0 hard, 1 soft): `(50 + 0) × 0.5 × (1 + 0.1) = 27.5 coins`

### Base Stat Upgrade Cost

```python
# Formula for individual base stat upgrades
n = current_base_stat_level

cost = job_type × (2^n - n)
```

**Example: Basic Tier (job_type = 0.5)**
- Level 1: `0.5 × (2^1 - 1) = 0.5 × 1 = 0.5 coins`
- Level 2: `0.5 × (2^2 - 2) = 0.5 × 2 = 1 coin`
- Level 3: `0.5 × (2^3 - 3) = 0.5 × 5 = 2.5 coins`
- Level 5: `0.5 × (2^5 - 5) = 0.5 × 27 = 13.5 coins`
- Level 10: `0.5 × (2^10 - 10) = 0.5 × 1014 = 507 coins`

---

## RAID FORMULAS

### Raider Scaling

```python
# Every 60 seconds of combat time
for each_raider in alive_raiders:
    random_stat = random.choice(['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA'])
    raider.stats[random_stat] += 1
    
    # If CON increased, update HP
    if random_stat == 'CON':
        raider.max_hp = 10 + (raider.stats['CON'] × 10)
        raider.hp = raider.max_hp
```

### Player Value (Raid Scaling)

```python
# Total value determines raid difficulty
drone_value = sum(drone.stats.values() for drone in all_drones)
resource_value = (food × 1) + (coins × 1) + (ore × 5) + (wood × 5)
equipment_value = sum(item.value for item in all_items)

player_value = drone_value + resource_value + equipment_value

# Raid Power
raid_power = player_value × 0.8  # Slightly below player strength
```

---

## QUICK CONVERSION TABLE

### CON → HP

| CON | Max HP |
|-----|--------|
| 1   | 20     |
| 5   | 60     |
| 10  | 110    |
| 20  | 210    |
| 50  | 510    |
| 100 | 1010   |
| 250 | 2510   |

### CON → Damage Reduction

| CON | Reduction |
|-----|-----------|
| 10  | 1%        |
| 50  | 5%        |
| 100 | 10%       |
| 250 | 25% (cap) |

### Training Duration → Chances

| Hours | Stat Gain | Injury | Death |
|-------|-----------|--------|-------|
| 1     | 4.2%      | 0.5%   | 0.1%  |
| 6     | 25%       | 3%     | 0.6%  |
| 12    | 50%       | 6%     | 1.2%  |
| 18    | 75%       | 9%     | 1.8%  |
| 24    | 100%      | 12%    | 2.4%  |

---

**All formulas implemented and tested.** 💾

— Aria

