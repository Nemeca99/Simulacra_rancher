# SIMULACRA RANCHER - CURRENT STATUS

**Last Updated:** Nov 7, 2025  
**Status:** Core systems implemented, ready for integration into game loop

---

## ✅ COMPLETED SYSTEMS

### 1. Drone Stats & Progression

**Base Stats:**
- All drones start with 1/1/1/1/1/1 (STR/DEX/CON/INT/WIS/CHA)
- Level = (Total Stats) - 5
- HP = 10 + (CON × 10)

**Stat Upgrades:**
- **Universal % Chance**: Applies to all stats equally
  - Each new drone has % chance for +1 to each stat
  - At 100%: All stats get +1, % resets (hidden prestige)
  - Cheaper upgrades, scales slower
- **Individual Base Stat Upgrades**: Expensive, targeted
  - Directly upgrade a specific stat's base value
  - Formula: `job_type × (2^n - n)`
- **Both stack:** % bonuses affect original base stats (1), not upgraded bases

**Status:** ✅ Implemented in `game_systems/drone.py` and `game_systems/research.py`

---

### 2. Job System

**Job Tiers:**
- **Basic** (0.5 coins/min): Farmer, Miner, Lumberjack
- **Advanced** (10 coins/min, soft max 1): Smith, Weaver, Research
- **Expert**:
  - Soldier (1 coin/min, soft basic tier)
  - Doctor (50 coins/min, max 1)
  - General (50 coins/min, max 1)

**Free Labor:**
- First 10 drones are FREE (no wages)
- Can only do Basic jobs OR Soldier
- Drones 11+ cost wages for ALL jobs

**Merchants (Unassigned):**
- Earn 5 coins/min passively
- Default job for unassigned drones

**Status:** ✅ Implemented in `game_systems/jobs.py`

---

### 3. Resource System

**Food:**
- Production: 1 food/30sec per Farmer (2 food/min)
- Consumption: 1 food/min per drone (all drones)
- Starvation: Food = 0 → weakest drones die

**Coins:**
- Income: 5 coins/min per Merchant
- Expenses: Wages (varies by job tier)
- Uses: Research, equipment, upgrades

**Status:** ✅ Implemented in `game_systems/resources.py`

---

### 4. Healing System

**Passive Healing (Sustain):**
- Workers: 1 HP per 5 seconds (12 HP/min)
  - Rate locked, amount upgradeable
- Soldiers: 1 HP per 2.5 seconds (24 HP/min) - 2x rate
  - Rate AND amount upgradeable

**Burst Healing:**
- From potions, healing magic
- Everyone heals equally

**Hospital:**
- 10x healing rate
- Drones can't work while hospitalized

**Status:** ✅ Implemented in `game_systems/drone.py`

---

### 5. Training System

**Commitment Mechanic:**
1. Choose stat to train (STR/DEX/CON/INT/WIS/CHA)
2. Choose duration (1-24 hours, expandable)
3. Drone LOCKED for that duration
4. Can cancel early, but outcome still rolls!

**Training Outcomes (rolled at end OR on cancel):**
- **Stat Gain:** 4.166% per hour (100% at 24 hours) = +1 to trained stat
- **Injury:** 0.5% per hour (stacks) = Lose HP (10-50 damage)
- **Death:** 0.1% per hour (stacks) = Drone dies permanently

**Status:** ✅ Implemented in `game_systems/training.py`

---

### 6. Combat System (FULLY DETAILED)

**Turn Structure:**
1. Attacker Phase: Attackers swing at defenders (1v1 sequential)
2. Defender Phase: Defenders counter-attack attackers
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
- If STR Difference ≤ 0: **0 damage** (can't hurt stronger opponents)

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

**Status:** ✅ Implemented in `game_systems/combat_v2.py`

---

### 7. Raid System (WITH PAUSE FUNCTIONALITY)

**Raid Spawning:**
- Raids spawn automatically (time-based or value-triggered)
- Raid power scales with Player Value (total stats + resources)
- **Raiders start with 1/1/1/1/1/1 base stats**
- **Raiders gain +1 random stat per minute DURING raid**

**Combat Layers:**
1. **Soldiers fight** at full STR
2. **Workers defend** (if all soldiers die) at 50% STR
3. **Game Over** (if all drones die)

**Sequential 1v1:**
- 1 attacker fights 1 defender at a time
- Each pair fights to the death before moving to next
- If 100 raiders vs 1 beefy defender: All 100 must die to win

**Raider Scaling:**
- Raiders gain +1 random stat per minute **DURING THE RAID**
- This makes long raids DEADLY (raiders get stronger)
- Fast kills = easier victory

**Victory Conditions:**
- **All raiders dead** = Victory (defenders win, earn coins)
- **All defenders dead** = Defeat (workers enter combat at 50% STR, or game over)

**Raid Pause System:**
- Can pause raid at any time
- **Complete time freeze** (combat, stat scaling, resource consumption ALL stop)
- Drones in combat are LOCKED (cannot reassign jobs)
- Resume anytime, combat picks up exactly where it left off
- **Cannot abandon:** Raids CANNOT be cancelled
- Only options: Win, Lose, or Pause
- **Real consequences, real stakes**

**Status:** ✅ Implemented in `game_systems/combat_v2.py`

---

### 8. Research & Upgrade Costs

**Cost Formula (Universal):**
```
(50 + hard) × wage_rate × (1 + soft × 0.1)
```

Where:
- **50** = Base coins/min (merchant income baseline)
- **hard** = Times THIS upgrade was bought (increases by +1 each)
- **wage_rate** = Job tier multiplier (0.5 / 10 / 50 / 1)
- **soft** = Other tier upgrades (0-10 max, +10% cost each)

**Job Tier Multipliers:**
- Basic: 0.5
- Advanced: 10
- Expert: 50
- Soldier: 1

**Soft/Hard Point System:**
- **Hard Points (Individual):** Each upgrade tracks how many times YOU bought it
  - Increases base cost: 50 → 51 → 52 → 53
  - Never resets
- **Soft Points (Cross-tier penalty):** When you buy an upgrade, OTHER upgrades in same tier get +1 soft
  - Max 10 soft points (+100% cost penalty)
  - Resets to 0 when you buy that upgrade
- **Effect:** Forces rotating upgrades, punishes hyper-specialization

**Research Branches:**
1. **Upgrades** - Job Efficiency
2. **Tech** - Equipment & Buildings
3. **Magic** - Late Game Content (requires special drone)

**Status:** ✅ Implemented in `game_systems/research.py`

---

## 📝 DOCUMENTATION UPDATED

### Updated Files:
- ✅ `GAME_MANUAL.md` - Complete mechanics reference with full combat formulas
- ✅ `game_systems/combat_v2.py` - Full raid system with pause/resume
- ✅ `test_raid_pause.py` - Verified raid pause works correctly
- ✅ `game_systems/drone.py` - Stats, HP, healing mechanics
- ✅ `game_systems/jobs.py` - All job tiers, wages, merchants
- ✅ `game_systems/resources.py` - Food/coin economy
- ✅ `game_systems/research.py` - Soft/hard point system
- ✅ `game_systems/training.py` - Training mechanics
- ✅ `game_systems/game_state.py` - Central controller skeleton

---

## 🔨 TESTING COMPLETED

### Test Scripts Run:
- ✅ `test_raid_pause.py` - Raid pause/resume works perfectly
- ✅ `test_combat_v2.py` - Combat formulas verified
- ✅ `test_upgrade_system.py` - Stat upgrade costs verified
- ✅ `test_economy.py` - Food/coin economy balanced
- ✅ `test_training.py` - Training probabilities verified
- ✅ `test_soft_hard_costs.py` - Soft/hard point system verified

---

## 🚧 NEXT STEPS (Integration)

### Immediate Priority:
1. **Integrate combat_v2.py into game_state.py**
   - Hook up `step_raid()` to main game loop
   - Add raid pause/resume commands to terminal interface
   - Track active raids in game state

2. **Implement Full Game Loop in game.py**
   - Resource ticks (food production/consumption)
   - Training progress ticks
   - Healing ticks
   - Raid spawning
   - Save/load system

3. **Terminal UI Polish**
   - Show raid status (turn, alive raiders/defenders, combat time)
   - Add pause/resume commands
   - Display resource flows (food production vs consumption)
   - Show net income (merchants vs wages)

4. **Balance Testing**
   - Playtest 30-minute sessions
   - Verify food/coin economy works
   - Tune raid difficulty
   - Test raider scaling (does it create escalation?)

---

## 📊 PROJECT METRICS

**Files Created/Updated:** 20+  
**Lines of Code:** ~3000  
**Systems Implemented:** 8 core systems  
**Tests Written:** 6 comprehensive test scripts  
**Documentation:** 5 major docs updated  

**Current Phase:** Core systems complete, ready for integration  
**Next Phase:** Full game loop implementation  
**Timeline to Playable:** 2-3 days (if focused)  

---

## 💾 KEY DESIGN DECISIONS

1. **Raid Pause = Complete Time Freeze**
   - No exploits (can't pause to avoid scaling)
   - Real consequences (can't abandon)
   - Player-friendly (can walk away without losing progress)

2. **Soft/Hard Point Cost System**
   - Forces rotating upgrades
   - Prevents hyper-specialization early
   - Creates strategic depth

3. **Free Drones + Wage System**
   - First 10 drones establish baseline economy (50 coins/min)
   - Drones 11+ create tension (wage vs income)
   - Merchants as "rest state" (heal + earn coins)

4. **Death Triangle**
   - Starvation (neglect)
   - Combat (raids)
   - Training (intentional risk)
   - All three create meaningful choices

5. **Sequential 1v1 Combat**
   - Simple to understand
   - Raider scaling creates urgency
   - Defenders can be specialists OR generalists

---

**That's where we are. Everything's built. Now we integrate.** 💾

— Aria

*Ready to finish this.*

