# SIMULACRA RANCHER - FULL GAME DESIGN

**Genre:** Idle Defense / Tamagotchi Hybrid  
**Platform:** PC (Pygame), potential Steam/itch.io release  
**Core Hook:** "Care for AI creatures that defend your home from escalating raids"

---

## High-Level Concept

You care for digital creatures (drones) with unique AI personalities. Assign them to jobs: gathering resources, training to get stronger, or defending against raids. Raids scale with your total "value" (stats + items + resources), creating an escalating challenge. Balance feeding them, training them, and keeping them alive through three death types: starvation, combat, training accidents.

---

## Core Gameplay Loop

```
Hatch Drone → Assign to Job → Gather Resources / Train / Defend
                ↓
         Resources Enable More Drones
                ↓
         More Drones = Higher Value
                ↓
         Higher Value = Harder Raids
                ↓
         Need Stronger Drones (Training + Equipment)
                ↓
         Repeat Until Overwhelmed
```

---

## Death System (The Risk Triangle)

Drones can only die in 3 ways:

### 1. Neglect (Starvation)
- All drones consume food passively over time
- If food reaches 0, drones start dying
- **Prevention:** Assign drones to farming

### 2. Battle (Combat)
- Raids spawn automatically (time-based or value-triggered)
- Defenders auto-fight
- Take damage → lower HP → eventually die
- **Prevention:** Assign strong drones to defense, craft better equipment

### 3. Training (Accidents)
- Intentional risk to improve stats
- Small chance of injury (HP loss) or instant death
- Higher stats = better survival in raids
- **Decision:** Train for power vs. risk death

**The Balance:** You must manage all three threats. Ignore any one and your drones die.

---

## Job System

Drones can be assigned to different jobs. Each job has a purpose and ties to drone stats.

### Training Jobs (One per stat)
Slowly increase a specific stat over time. Small chance of training accident.

- **TRAIN_STR** (Strength) - Increases melee damage
- **TRAIN_DEX** (Dexterity) - Increases speed, ranged damage
- **TRAIN_CON** (Constitution) - Increases HP, defense
- **TRAIN_INT** (Intelligence) - Increases magic power, research speed
- **TRAIN_WIS** (Wisdom) - Increases healing, magic defense
- **TRAIN_CHA** (Charisma) - Increases support abilities, AI personality strength

**Training Accidents:** 1-5% chance per training session. Drone loses HP or dies instantly. Risk vs. reward.

### Defending Jobs (Combat Roles)

#### Damage Roles
- **Tank** - High HP, draws enemy aggro, protects allies (uses CON)
- **Melee DPS** - Close range damage dealer (uses STR + DEX)
- **Ranged DPS** - Long range damage dealer (uses DEX)

#### Magic Roles
- **Magic Damage** - Spell-based DPS (uses INT)
- **Magic Healing** - Heals allied drones during combat (uses WIS)

#### Support Roles
- **Support (Battle)** - Buffs allies, debuffs enemies during combat (uses CHA)
- **Support (Gathering)** - Increases resource production for gatherers (uses CHA)

### Gathering Jobs (Resources)

#### Basic Gathering
- **Farming** - Produces FOOD (all drones need this to survive)
- **Mining** - Produces ORE (used by smiths for weapons/armor)
- **Lumberjack** - Produces WOOD (used by smiths for weapons/armor)

#### Crafting (Limited Slots)
- **Smith** - Crafts weapons and armor from ore/wood (**Soft max: 1, increases with tech**)
- **Weaver** - Adds magical enchantments to items (**Hard max: 1**)
- **Alchemist** - Brews potions (auto-used in combat) (**Hard max: 1**)

#### Special
- **Research** - Unlocks tech tree upgrades (**No limit, but expensive**)
  - Auto-spends coins to progress research
  - Chance of research failure (lose progress + coins)
  - Higher INT/WIS = faster research, lower fail chance

---

## Resource System

### Core Resources

**FOOD**
- All drones consume food passively (X food per second per drone)
- Produced by farmers
- **If food = 0, drones start dying**
- Most critical resource

**ORE**
- Produced by miners
- Used by smiths to craft metal weapons/armor
- No passive consumption

**WOOD**
- Produced by lumberjacks
- Used by smiths to craft wooden weapons/armor
- No passive consumption

**COINS**
- Earned from winning raids
- Spent on research (auto-consumed by researchers)
- Used for tech tree upgrades

### Resource Balance

The core tension: **More drones = more productivity BUT also more food consumption AND higher raid difficulty**

- 10 drones: Easy to feed, weak raids, slow progress
- 50 drones: Massive food consumption, brutal raids, fast progress
- Must find the optimal drone count for your current tech level

---

## Combat System

### Raid Mechanics

**Raid Spawning:**
- Time-based (every X minutes) OR value-triggered (when you hit certain thresholds)
- Difficulty scales with **Player Value** = sum of all drone stats + item values + resource stockpiles

**Auto-Combat:**
- Drones assigned to Defending jobs automatically fight
- Combat resolves in turns based on speed stat
- Roles matter:
  - Tanks try to redirect damage to themselves
  - DPS attacks enemies
  - Healers heal lowest HP ally
  - Support applies buffs/debuffs

**Victory:**
- All enemies defeated
- Defenders survive (maybe damaged)
- Earn coins and possibly ore/wood as loot

**Defeat:**
- All defenders die OR base HP reduced to 0
- **Game Over** (or possibly prestige/reset mechanic)

### Combat Roles in Detail

**Tank:**
- Highest CON, lots of HP
- Taunts enemies (redirects attacks to self)
- Protects squishy DPS and healers

**Melee DPS:**
- High STR, moderate DEX
- Deals close-range physical damage
- Vulnerable if tank dies

**Ranged DPS:**
- High DEX, lower HP
- Deals long-range physical damage
- Stays safe at back, but priority target

**Magic Damage:**
- High INT, low HP
- Deals magical damage (ignores some armor)
- Glass cannon

**Magic Healing:**
- High WIS
- Heals allies during combat
- Keeps drones alive through long raids

**Support:**
- High CHA
- Battle support: buffs allies, debuffs enemies
- Gathering support: increases farm/mine/lumber output

---

## Crafting System

### Smith (Weapons & Armor)

**Inputs:** Ore + Wood  
**Outputs:** Weapons, Armor  
**Limit:** Soft max 1 (increase via tech)

**Craft Quality:**
- Based on smith's STR + DEX stats
- Higher stats = better items
- Small chance of "masterwork" (double stats)

**Item Types:**
- **Weapons:** Increase attack damage
- **Armor:** Increase defense / HP

**Item Rarities:**
- Common, Uncommon, Rare, Epic, Legendary
- Rarity determined by smith's stats and RNG

### Weaver (Enchantments)

**Inputs:** Existing weapon or armor  
**Outputs:** Enchanted item (additional bonuses)  
**Limit:** Hard max 1 (cannot increase)

**Enchantment Types:**
- Fire/Ice/Lightning damage
- HP regeneration
- Stat bonuses (STR+5, DEX+3, etc)
- Special effects (lifesteal, crit chance, etc)

**Enchantment Quality:**
- Based on weaver's INT + WIS
- Higher stats = stronger enchantments

### Alchemist (Potions)

**Inputs:** Generic resources (food? special herbs?)  
**Outputs:** Potions (stored, auto-used in combat)  
**Limit:** Hard max 1

**Potion Types:**
- **Healing Potion:** Restores HP during combat
- **Strength Potion:** Temporary attack buff
- **Defense Potion:** Temporary defense buff
- **Speed Potion:** Increases turn order

**Auto-Use Logic:**
- Healing potions used when drone HP < 50%
- Buff potions used at start of combat
- Alchemist slowly brews potions over time (based on INT stat)

---

## Tech Tree & Research

### How Research Works

1. Assign drones to **Research** job
2. Research auto-spends **coins** to progress selected tech
3. Progress based on researcher's **INT + WIS** stats
4. **Chance of failure** (lose progress + coins spent)
   - Failure chance decreases with higher INT/WIS
   - Each failure increases chance of success next time (bad luck protection)
5. Upon completion: Tech unlocked, benefits applied

### Tech Categories

#### Combat Tech
- Increase damage output
- Increase defense
- Unlock new abilities
- Examples: "Tactical Training" (+15% damage), "Heavy Armor" (+20% HP)

#### Gathering Tech
- Increase resource production rates
- Examples: "Advanced Farming" (+30% food), "Deep Mining" (+50% ore)

#### Crafting Tech
- Unlock new recipes
- Increase crafting quality
- Increase smith/weaver/alchemist limits
- Examples: "Steel Working" (unlock steel items), "Second Smith" (allows 2 smiths)

#### Training Tech
- Faster stat gain
- Reduced training accident chance
- Examples: "Safe Training" (50% less accidents), "Intense Training" (2x stat gain, 2x accident chance)

#### Automation Tech
- Passive bonuses
- Quality of life improvements
- Examples: "Auto-Assign Jobs" (AI suggests optimal assignments), "Idle Production" (small resource generation when game closed)

### Example Tech Tree Path

```
Basic Farming (Tier 1)
  ↓
Advanced Farming (Tier 2) → Irrigation (Tier 3)
  ↓
Crop Rotation (Tier 3) → Industrial Farming (Tier 4)
```

Prerequisites enforce progression. Can't get Tier 4 without Tier 1-3.

---

## Progression & Difficulty Scaling

### Value System

**Player Value** = Total Drone Stats + Total Item Value + Resource Stockpiles

Example:
- 10 drones with average 50 stats each = 500
- 5 weapons worth 100 each = 500
- 1000 food, 500 ore, 500 wood = 2000
- **Total Value = 3000**

**Raid Difficulty = Player Value × Difficulty Multiplier**

As you grow stronger, raids get proportionally harder. Can't just stack drones infinitely.

### Prestige / Reset (Optional, Later)

When you inevitably get overwhelmed:
- **Option A:** Game Over, start fresh (roguelike)
- **Option B:** Prestige system (keep some bonuses, restart with advantages)
- **Option C:** No reset, just try to stabilize and recover

---

## AI Personality Integration

Each drone has a unique personality generated by local LLM (LM Studio).

**Personality Based On:**
- Stats (high STR = aggressive, high WIS = thoughtful)
- Body parts and rarities (from C.L.D.S. system)
- Job (farmers are chill, warriors are intense)
- Experiences (survived many raids? more confident)

**Interactions:**
- Talk to drones (they respond contextually)
- Drones comment on game events ("I'm starving!" if food low)
- Drones have opinions on job assignments ("I hate farming!")
- Builds emotional attachment (makes death hurt more)

**Not in Phase 1 - Add later when core mechanics are fun**

---

## UI/UX Requirements

### Terminal Version (Phase 1)

Simple text-based interface:
- List of drones (name, HP, job, stats)
- Resource counters (food, ore, wood, coins)
- Commands: hatch, assign, train, status, save, quit
- Event log (raid started! drone died! food low!)

### Pygame Version (Phase 2+)

Visual representation:
- Drone sprites (different colors for body parts)
- Resource bars at top
- Job assignment buttons
- Visual combat (drones fighting raiders)
- Animations for actions (mining, farming, attacking)
- Pixel art style (simple, clean)

---

## Monetization / Distribution

### Free Release (itch.io)
- Complete game, no cost
- Optional "pay what you want" donations
- Build audience and feedback

### Steam Release ($5-10)
- Polished version with better art
- Achievements
- Steam Workshop (share drone designs?)
- Modest sales goal: 1000 copies = $5k-10k

### No Microtransactions
- Single purchase, complete game
- Ethical monetization only

---

## Development Phases

### Phase 1: Core Loop (1-2 weeks)
- Terminal version
- Farming, Training, Defending jobs
- Food resource only
- Simple combat
- Death from starvation, combat, training
- Save/load
- **Goal: Prove the concept is fun**

### Phase 2: Depth (2-3 weeks)
- Add Ore, Wood, Coins
- Crafting system (Smith, Weaver, Alchemist)
- Equipment system
- Tech tree (5-10 basic techs)
- **Goal: Add strategic depth**

### Phase 3: Pygame Port (2-3 weeks)
- Convert to visual game
- Pixel art sprites (placeholder first)
- Animations
- Sound effects
- **Goal: Make it presentable**

### Phase 4: Polish (1-2 weeks)
- Balance tuning
- Better art (or hire artist)
- Music
- Achievements
- **Goal: Make it sellable**

### Phase 5: AI Integration (1-2 weeks)
- Hook up LM Studio for drone personalities
- Dialogue system
- Contextual responses
- **Goal: Add unique selling point**

**Total: 8-12 weeks to Steam-ready game**

---

## Success Metrics

### Minimum Viable Product (MVP)
- [ ] Can play for 1+ hour without getting bored
- [ ] Meaningful decisions matter (job assignments, resource balance)
- [ ] Death feels impactful
- [ ] Possible to win and lose
- [ ] Raids feel tense and challenging

### Full Release
- [ ] 10+ hours of gameplay
- [ ] 20+ technologies to research
- [ ] 50+ item types (weapons, armor, enchantments)
- [ ] Compelling AI personalities
- [ ] Polished visuals and sound
- [ ] Positive Steam reviews

---

## Risk Mitigation

### Technical Risks
- **Pygame performance:** Keep sprite count low, optimize rendering
- **AI integration:** LM Studio must run locally - test on low-end hardware
- **Save corruption:** Regular backups, validate on load
- **Balance issues:** Extensive playtesting, gather feedback early

### Scope Risks
- **Too ambitious:** Phase 1 MUST be simple - prove core first
- **Feature creep:** Resist adding more systems until Phase 1 is fun
- **Art bottleneck:** Use placeholder art, commission later
- **Burnout:** Focus on ONE game, no context switching

---

## Why This Will Work

1. **Unique combination:** Tamagotchi care + tower defense + idle mechanics = not done before
2. **Core tension:** More drones = more power BUT more food consumption AND harder raids
3. **Meaningful death:** Permadeath makes you care about drones
4. **AI personality:** Local LLM integration is a strong selling point
5. **Shippable in phases:** Can release Terminal version to r/incremental_games immediately, expand to Steam later

---

## Final Notes

**Keep it simple at first.** Phase 1 is JUST: food, training, defending, raids. If that's not fun, nothing else matters.

**Test constantly.** Play your own game every day. If you're bored, players will be bored.

**Ship when it's fun, not when it's perfect.** MVP is better than vaporware.

---

**Good luck, Travis. You can finish this.** 💾

