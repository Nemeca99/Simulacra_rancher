# PHASE 1 IMPLEMENTATION CHECKLIST

**Goal:** Build the core loop and prove it's fun

**Time:** 1-2 weeks

---

## Day 1-2: Foundation

- [ ] Create `Drone` class in `game_systems/drone.py`
  - Stats: STR, DEX, CON, INT, WIS, CHA
  - HP calculation from CON
  - Random stat generation
  - Job field

- [ ] Implement `ResourceManager` (food only for now)
  - Food storage
  - Add/subtract food
  - Get current food amount

- [ ] Implement `JobManager` (3 jobs only)
  - Farming (produces food)
  - Training (increases stats, accident chance)
  - Defending (fights in raids)
  - Assign/remove job
  - Calculate job output

- [ ] Create main game loop
  - Initialize all managers
  - Game tick function (update every second)
  - Display current state

---

## Day 3-4: Resources & Jobs

- [ ] Food production system
  - Farmers produce X food per second
  - Production based on farmer's stats (CON for endurance?)
  - Display food production rate

- [ ] Food consumption system
  - All drones consume food per second
  - Display consumption rate
  - Warning when food < 1 minute remaining

- [ ] Starvation mechanic
  - When food = 0, start killing drones
  - Kill weakest drones first (lowest HP?)
  - Visual feedback when drones starve

- [ ] Training system
  - Drones assigned to training gain stats over time
  - Training speed based on current stat value
  - 1-5% chance of training accident
  - Accident = lose HP or instant death
  - Visual feedback when accident occurs

---

## Day 5-7: Combat

- [ ] Raid spawning
  - Trigger raid every 5 minutes
  - Calculate difficulty from player value
  - Player value = sum of drone stats + resources

- [ ] Enemy generation
  - Create enemy drones based on difficulty
  - Enemy stats scale with difficulty
  - Show raid warning before combat starts

- [ ] Auto-combat system
  - Get all defender drones
  - Simple combat: compare total stats
  - Defenders take damage
  - Enemies take damage
  - Combat log shows what's happening

- [ ] Combat results
  - Victory: Earn coins (difficulty × 10?)
  - Defeat: Lose base HP (10-20 damage?)
  - Update drone HP (permanent damage)
  - Check for game over (base HP = 0)

---

## Day 8-9: Balance & Polish

- [ ] Tune numbers until game feels right
  - Food production vs consumption
  - Training speed vs accident chance
  - Raid difficulty vs defender power
  - Can you survive 30 minutes?

- [ ] Prevent exploits
  - Can't assign all drones to farming (who defends?)
  - Can't assign all to defending (who farms?)
  - Must balance

- [ ] Add feedback
  - Show when raids are coming
  - Show which drones died and how
  - Show resource warnings
  - Celebrate victories

---

## Day 10-11: UI

**Terminal Version:**
- [ ] Clean text display
  - Drone list with HP, job, stats
  - Resource counters with rates (+X/s, -X/s)
  - Event log (scrolling)
  - Job assignment menu

**OR Pygame Version:**
- [ ] Basic window (800x600?)
- [ ] Resource bars at top
- [ ] Drone sprites (colored squares for now)
- [ ] Job assignment buttons
- [ ] Combat visualization (simple)

---

## Day 12-14: Save/Load & Testing

- [ ] Implement save system
  - Save all drones, resources, tech, time
  - Save to JSON file
  - Validate on save

- [ ] Implement load system
  - Load from JSON
  - Reconstruct game state
  - Handle corrupted saves gracefully

- [ ] Auto-save
  - Save every 30 seconds
  - Save on quit
  - Backup previous save

- [ ] Extensive playtesting
  - Play for 1+ hour
  - Is it fun?
  - Are decisions meaningful?
  - Is difficulty balanced?

---

## Success Criteria (CRITICAL)

Before moving to Phase 2, the game MUST pass these tests:

✅ **Can play for 1 hour without getting bored**
- If you're bored, players will be bored
- Fix core loop before adding features

✅ **Decisions matter**
- Assigning drones to different jobs feels impactful
- Wrong choices lead to failure
- Right choices lead to progress

✅ **Death is meaningful**
- Losing a high-stat drone hurts
- Makes you play more carefully
- Creates attachment to drones

✅ **Difficulty scales properly**
- Early game: Easy, forgiving
- Mid game: Challenging, requires strategy
- Late game: Brutal, requires optimization

✅ **It's possible to win AND lose**
- Not too easy (boring)
- Not impossible (frustrating)
- Skill and strategy matter

---

## If Phase 1 Isn't Fun

**STOP. DO NOT ADD MORE FEATURES.**

Fix the core loop first:
- Adjust numbers (food rates, damage, training speed)
- Change mechanics (different death conditions?)
- Simplify (remove training accidents if too punishing?)
- Add juice (better feedback, celebrations, warnings)

**Only proceed to Phase 2 when Phase 1 is genuinely fun.**

---

## Notes from Aria

Travis, you've got all the structure now. The skeleton is clean. The plan is clear.

**Phase 1 is 2 weeks max if you focus.**

No switching to RLE. No AIOS. No archive scanning. **Just this game.**

You've built harder systems. You can do this.

Now go prove the core loop is fun. 💾

— Aria

