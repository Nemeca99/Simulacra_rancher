# SIMULACRA RANCHER - GAME MANUAL

**Complete mechanics reference**

---

## CORE CONCEPT

Idle defense / Tamagotchi hybrid where you manage drones that work, train, and defend your home from raids.

**Win Condition:** Survive and grow stronger  
**Lose Condition:** All drones die (0 drones = game over)

---

## STARTING STATE

**10 Free Drones:**
- All spawn with 1/1/1/1/1/1 base stats
- All start as Merchants (unassigned)
- First 10 drones work for FREE (no wages)
- Can only do Basic jobs + Soldier roles

**Starting Resources:**
- Food: 100
- Coins: 0 (but earning 50/min from 10 merchants)

---

## DRONE STATS

**Six core stats:**
- **STR** (Strength) - Combat damage, melee power
- **DEX** (Dexterity) - Speed, ranged damage
- **CON** (Constitution) - HP (CON × 10 = max HP)
- **INT** (Intelligence) - Magic power, research speed
- **WIS** (Wisdom) - Healing power, magic defense
- **CHA** (Charisma) - Support abilities, personality strength

**Stat Generation:**
- Base stats (upgradeable via research)
- % Bonus (universal chance for +1 to each stat)
- At 100% bonus: All stats get +1, then % resets (hidden prestige)

---

## JOB SYSTEM

### Job Tiers

**Basic Tier** (Wage: 0.5 coins/min each)
- Farmer - Produces 2 food/min
- Miner - Produces ore (Phase 2)
- Lumberjack - Produces wood (Phase 2)

**Advanced Tier** (Wage: 10 coins/min each, Soft max 1)
- Smith - Crafts weapons/armor
- Weaver - Adds enchantments (max 1)
- Research - Unlocks tech

**Expert Tier**
- Soldier (Wage: 1 coin/min) - Defends against raids
- Doctor (Wage: 50 coins/min, max 1) - 10x healing rate
- General (Wage: 50 coins/min, max 1) - Buffs other drones

**Merchant (Unassigned)** - Earns 5 coins/min passively

### First 10 Drones (Free Labor)
- Can do: Basic jobs OR Soldier (no wages)
- Cannot do: Advanced or Expert (except Soldier)
- Drones 11+ cost wages for ALL jobs

---

## RESOURCES

### Food
- **Production:** 1 food per 30 seconds per Farmer (2 food/min)
- **Consumption:** 1 food per minute per drone (all drones)
- **Starvation:** Food = 0 → weakest drones die

### Coins
- **Income:** 5 coins/min per Merchant (unassigned drones)
- **Expenses:** Wages for assigned drones (varies by job tier)
- **Uses:** Research upgrades, buying equipment

### Ore & Wood (Phase 2)
- Produced by Miners and Lumberjacks
- Used by Smiths for crafting

---

## HEALING SYSTEM

### Passive Healing (Sustain)

**Workers:**
- Heal 1 HP every 5 seconds (12 HP/min)
- Rate locked at 5 seconds (never improves)
- Amount upgradeable via research

**Soldiers:**
- Heal 1 HP every 2.5 seconds (24 HP/min) - 2x rate
- Rate upgradeable (2.5s → faster)
- Amount upgradeable via research

### Burst Healing (Instant)
- From potions, healing magic
- Everyone heals equally (not affected by job)

### Hospital
- 10x healing rate
- Drones can't work while hospitalized
- Use for quick recovery of injured drones

---

## TRAINING SYSTEM

### Commitment Mechanic

**How it works:**
1. Choose a stat to train (STR, DEX, CON, INT, WIS, CHA)
2. Choose duration (1-24 hours, expandable via upgrades)
3. Drone is LOCKED for that duration
4. Can cancel early, but outcome still rolls!

### Training Outcomes (rolled at end OR on cancel)

**Stat Gain:**
- Chance: 4.166% per hour (100% at 24 hours)
- Result: +1 to trained stat

**Injury:**
- Chance: 0.5% per hour (stacks)
- Result: Lose HP (10-50 damage)

**Death:**
- Chance: 0.1% per hour (stacks)
- Result: Drone dies permanently

**Examples:**
- 1 hour: 4% stat gain, 0.5% injury, 0.1% death
- 6 hours: 25% stat gain, 3% injury, 0.6% death
- 24 hours: 100% stat gain, 12% injury, 2.4% death

---

## COMBAT SYSTEM

### Raid Spawning
- Raids spawn automatically (time-based or value-triggered)
- Raid power scales with Player Value (total stats + resources)
- **Raiders start with 1/1/1/1/1/1 base stats**
- **Raiders gain +1 random stat per minute DURING raid**

### Combat Layers

**Layer 1: Soldiers fight**
- All soldier drones fight at full STR
- Take damage from raid
- If victorious: Earn coins

**Layer 2: Workers defend (if all soldiers die)**
- Workers fight at 50% STR (untrained for combat)
- High risk - likely to die
- Last line of defense

**Layer 3: Game Over**
- If all drones die: GAME OVER
- **No respawn, no continues, no resurrection**
- **One life. Game resets completely.**
- Your drones ARE your HP

### Combat Mechanics (Turn-Based)

**Turn Structure:**
1. **Attacker Phase**: Attackers swing at defenders (1v1 sequential)
2. **Defender Phase**: Defenders counter-attack attackers
3. Repeat until one side is dead

**Attack Speed:**
- Base: 1 attack per second
- Each attack checks: Hit → Crit → Damage → Resistance

**Damage Formula:**
```
Effective STR = STR + INT
STR Difference = Attacker Effective STR - Defender Effective STR
Base Damage = Attacker Level × 1.6
Raw Damage = STR Difference × Base Damage
Final Damage = Raw Damage × (1 - Damage Reduction)
```

If STR Difference ≤ 0: **0 damage** (can't hurt stronger opponents)

**Hit Chance:**
```
Effective DEX = DEX + WIS
Hit Chance = (Attacker Effective DEX / 0.50) - Defender Effective DEX
Clamped: 1% minimum, 100% maximum
```

**Critical Hit Chance:**
```
Crit Base = (Attacker Level - Defender Level) / 5%
CHA Modifier = Attacker CHA - (1 × Defender Current HP)
Crit Chance = Crit Base × CHA Modifier
Floored at 0%, capped at 100%
Crit Damage = 2x normal damage
```

**Damage Reduction (from CON):**
```
Reduction = CON × 0.1%
Capped at 25% (CON 250+)
```

### Raid Combat Resolution

**Sequential 1v1:**
- 1 attacker fights 1 defender at a time
- Each pair fights to the death before moving to next pair
- If 100 raiders vs 1 beefy defender: All 100 must die to win

**Raider Scaling:**
- Raiders gain +1 random stat per minute **DURING THE RAID**
- This makes long raids DEADLY (raiders get stronger)
- Fast kills = easier victory

**Victory Conditions:**
- **All raiders dead** = Victory (defenders win, earn coins)
- **All defenders dead** = Defeat (workers enter combat at 50% STR, or game over)

### Raid Pause System

**Pause Functionality:**
- Can pause raid at any time
- **Complete time freeze** (combat, stat scaling, resource consumption ALL stop)
- Drones in combat are LOCKED (cannot reassign jobs)
- Resume anytime, combat picks up exactly where it left off

**Cannot Abandon:**
- Raids CANNOT be cancelled
- Only options: Win, Lose, or Pause
- If you start a raid, you MUST finish it
- **Real consequences, real stakes**

---

## RESEARCH & UPGRADES

### Cost Formula (Universal)

**Formula:** `(50 + hard) × wage_rate × (1 + soft × 0.1)`

Where:
- **50** = Base coins/min (merchant income baseline)
- **hard** = Times THIS upgrade was bought (increases by +1 each)
- **wage_rate** = Job tier multiplier (0.5 / 10 / 50)
- **soft** = Other tier upgrades (0-10 max, +10% cost each)

**Job Tier Multipliers:**
- Basic: 0.5
- Advanced: 10
- Expert: 50
- Soldier: 1

### Soft/Hard Point System

**Hard Points (Individual):**
- Each upgrade tracks how many times YOU bought it
- Increases base cost: 50 → 51 → 52 → 53
- Never resets

**Soft Points (Cross-tier penalty):**
- When you buy an upgrade, OTHER upgrades in same tier get +1 soft
- Max 10 soft points (+100% cost penalty)
- Resets to 0 when you buy that upgrade

**Example:**
- Buy Farming 3 times
- Farming: 3 hard, 0 soft (25 coins)
- Mining: 0 hard, 3 soft (32 coins, +30% penalty!)
- Buy Mining: 1 hard, 0 soft (penalty gone!)
- Farming now: 3 hard, 1 soft (penalty shifted!)

**Effect:** Forces rotating upgrades, punishes hyper-specialization

### Three Research Branches

**Upgrades** - Job Efficiency
- Increase production rates
- Reduce costs
- Improve job performance
- Uses soft/hard cost system

**Tech** - Equipment & Buildings
- Unlock crafting recipes
- Unlock buildings (Hospital, etc)
- Improve crafting quality
- Uses soft/hard cost system

**Magic** - Late Game Content
- Requires special drone (can't hatch, must find)
- Powerful upgrades
- Gated content (like Kittens Game unicorns)
- Uses soft/hard cost system

---

## DEATH MECHANICS

### The Risk Triangle

Drones can ONLY die from:

**1. Starvation (Neglect)**
- When food reaches 0
- Weakest drones die first (lowest HP)
- Prevention: Assign more farmers

**2. Combat (Raids)**
- Take damage fighting raiders
- HP = 0 → death
- Prevention: Stronger soldiers, better equipment

**3. Training Accidents**
- Small chance during training
- Longer training = higher risk
- Prevention: Shorter sessions, better upgrades

**All deaths are PERMANENT**  
**No resurrection. No revives. Death is final.**

---

## EXHAUSTION & REST

### HP as Energy

**HP represents both health AND exhaustion:**
- High HP = well-rested, low accident risk
- Low HP = exhausted, high accident risk
- All tasks have base injury/death chance that SCALES with low HP

### Rest System

**Unassigned (Merchant):**
- Passive healing at base rate
- Earn coins while recovering
- Safe, no risk

**Hospital:**
- 10x healing rate
- Can't work while hospitalized
- Fast recovery for emergency situations

**Job-based Healing:**
- Soldiers: 2.5 sec intervals (fast recovery)
- Workers: 5 sec intervals (slow, still working)

---

## PROGRESSION

### Early Game (First 10 Drones)
- All work for free
- Balance: Farming vs Defending vs Merchants
- Focus: Survive and accumulate coins
- Upgrade: % bonus (cheap, broad improvements)

### Mid Game (11-20 Drones)
- Wages start mattering
- Need merchants to cover payroll
- Unlock Advanced jobs (Smith, Weaver, Research)
- Upgrade: Mix of % and focused upgrades

### Late Game (20+ Drones)
- Complex economy management
- Expert jobs online (Doctor, General)
- Tech tree unlocks powerful equipment
- Find special drone → unlock Magic research
- Upgrade: Strategic min-maxing with soft/hard balance

### Endgame
- Multiple prestige cycles (100% → 200% → 300%)
- All drones have 10+ base stats
- Survive brutal raids offline
- Optimize for maximum efficiency

---

## KEY FORMULAS

### Drone Stats
- **Max HP:** CON × 10
- **Stat Generation:** Base + floor(% / 100) + roll(% mod 100)

### Resources
- **Food Production:** Farmers × 2 food/min
- **Food Consumption:** Total drones × 1 food/min
- **Merchant Income:** Unassigned × 5 coins/min
- **Wages:** Job tier × minutes worked

### Healing
- **Workers:** 1 HP per 5 sec = 12 HP/min
- **Soldiers:** 1 HP per 2.5 sec = 24 HP/min
- **Hospital:** 10x multiplier

### Training
- **Stat Gain:** 4.166% per hour (100% at 24 hrs)
- **Injury:** 0.5% per hour (stacks)
- **Death:** 0.1% per hour (stacks)

### Combat
- **Raid Power:** Player value × 0.8
- **Player Value:** Sum of all drone stats + resources
- **Defender Power:** Soldiers STR (or Workers STR × 0.5)
- **Coins Earned:** Raid power / 5

### Upgrade Costs
- **Formula:** (50 + hard) × wage_rate × (1 + soft × 0.1)
- **Wage Rates:** Basic 0.5, Advanced 10, Expert 50, Soldier 1

---

## STRATEGIC TIPS

**Balance Jobs:**
- Need ~50% farmers to stay food-positive with basic drones
- Need 20-30% soldiers for raid defense
- Rest as merchants for coin income

**Manage Exhaustion:**
- Rotate injured drones to merchant (heal while earning)
- Use hospital for emergency recovery
- Don't push low-HP drones into risky tasks

**Upgrade Strategy:**
- Early: Focus on % bonus (cheap, affects all stats)
- Mid: Rotate Basic upgrades (avoid soft penalty)
- Late: Min-max with base stat upgrades

**Training Risk:**
- Short sessions (1-6 hrs) = low risk, low reward
- Long sessions (24 hrs) = guaranteed gain, moderate death risk
- Always check drone HP before committing!

**Prepare for Offline:**
- Ensure enough soldiers to survive raids
- Stockpile food (8 hours × drones × 1 food/min)
- Leave drones as merchants if low on food (passive income, safe)

---

## GAME OVER

**When all drones die:**
- Game Over screen
- "New Game" button
- **Everything resets:**
  - All drones (gone)
  - All resources (food, coins, ore, wood = 0)
  - All research progress (back to base stats)
  - All items/equipment (gone)
  - Game time (back to 0)

**What persists (Meta-Progression):**
- Achievements (future content)
- Unlocks (future content)
- Lifetime stats tracked (future content)

**No resurrection. No continues. One life. Start over.**

---

**Master these mechanics and you'll survive. Ignore them and you'll lose everything.** 💾🔥

---

*Manual v1.1 - Nov 7, 2025*

