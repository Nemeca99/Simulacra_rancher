# PHASE 1: MVP - Minimum Viable Product

**Goal:** Create a playable core loop in terminal/Pygame that demonstrates the game concept

**Time Estimate:** 1-2 weeks

---

## What Goes Into Phase 1

### Core Systems (MUST HAVE)

1. **Basic Drone Management**
   - Hatch drones (free or cheap)
   - Each drone has stats: STR, DEX, CON, INT, WIS, CHA
   - Drones have HP (can die)
   - See list of your drones

2. **Simple Job Assignment**
   - Assign drones to 3 job types only:
     - **Farming** (produces food)
     - **Training** (improves one stat)
     - **Defending** (protects against raids)
   - UI to change assignments
   - Jobs produce/consume resources over time

3. **Resource System (Food Only)**
   - Food storage (current amount / maximum)
   - Farmers produce food passively
   - All drones consume food passively
   - **If food reaches 0 → drones start dying from starvation**

4. **Basic Combat**
   - Raids spawn based on time (every X minutes)
   - Raid difficulty = total of all your drones' stats
   - Defenders auto-fight
   - Combat is simple: compare total stats, apply damage
   - **If all defenders die → you lose HP → game over if HP reaches 0**

5. **Training System**
   - Drones assigned to training slowly gain stats
   - **Small chance of training accident (HP loss or death)**
   - Shows current training progress

6. **Death & Consequences**
   - Drones can die from: Starvation, Combat, Training Accident
   - Dead drones removed from game (permadeath)
   - **Must hatch new drones to continue**

7. **Save/Load**
   - Save game state to JSON file
   - Load on startup
   - Auto-save every X seconds

---

## What's NOT in Phase 1 (Save for Later)

- ❌ Ore and Wood resources
- ❌ Crafting (Smith, Weaver, Alchemist)
- ❌ Equipment and items
- ❌ Tech tree and research
- ❌ Advanced combat roles (Tank, DPS, Healer, Support)
- ❌ Buffs, debuffs, status effects
- ❌ Multiple training types (just generic "Training")
- ❌ AI personality integration (focus on mechanics first)
- ❌ Pygame graphics (terminal first, then add visuals)
- ❌ Coins/currency system

---

## Implementation Order

### Week 1: Core Loop

**Day 1-2: Foundation**
- [ ] Create `Game` class that manages state
- [ ] Drone data structure with stats and HP
- [ ] Simple job assignment (drones → jobs)
- [ ] Resource manager (food only)
- [ ] Time system (game ticks/delta time)

**Day 3-4: Jobs & Resources**
- [ ] Farming produces food over time
- [ ] All drones consume food over time
- [ ] Training increases stats over time
- [ ] Display resource counters
- [ ] Starvation mechanic (food = 0 → drones die)

**Day 5-7: Combat**
- [ ] Raid spawner (time-based)
- [ ] Simple auto-combat system
- [ ] Defenders fight raiders
- [ ] Apply damage to drones
- [ ] Check victory/defeat conditions
- [ ] Game over when base HP = 0

### Week 2: Polish & Playability

**Day 8-9: Death & Balance**
- [ ] Training accident chance
- [ ] Drone death removes them from game
- [ ] Rebalance: food rates, raid difficulty, training speed
- [ ] Make sure it's actually playable

**Day 10-11: UI & Feedback**
- [ ] Clean terminal UI (or basic Pygame window)
- [ ] Show all important info (resources, drone list, job assignments)
- [ ] Add commands/buttons to change jobs
- [ ] Visual feedback for events (raid!, drone died, etc)

**Day 12-14: Save/Load & Testing**
- [ ] Implement save system (JSON)
- [ ] Load game on startup
- [ ] Auto-save every 30 seconds
- [ ] Playtest: Can you survive 30 minutes? Is it fun?

---

## Success Criteria for Phase 1

✅ **You can play for 30+ minutes without getting bored**
✅ **You have to make meaningful decisions** (assign drones, balance food vs training vs defense)
✅ **There's tension** (will my drones survive the next raid?)
✅ **Death matters** (losing drones hurts)
✅ **It's possible to win AND lose** (not too easy, not impossibly hard)

---

## What Phase 2 Will Add

Once Phase 1 is fun and balanced:

- **Phase 2A:** Ore, Wood, Coins, Crafting (weapons/armor make drones stronger)
- **Phase 2B:** Tech tree (research unlocks upgrades)
- **Phase 2C:** Advanced combat (different roles, tactics)
- **Phase 2D:** Pygame graphics and animations
- **Phase 2E:** AI personality integration (talk to your drones)

But Phase 1 MUST be fun first. If the core loop isn't fun, adding more systems won't fix it.

---

## Quick Start Checklist

When Travis wakes up, start here:

1. [ ] Create `game_core.py` - Main game loop
2. [ ] Create `drone.py` - Drone class with stats, HP, job
3. [ ] Create `resources.py` - Just food for now
4. [ ] Create `jobs.py` - Farming, Training, Defending
5. [ ] Create `combat.py` - Simple raid system
6. [ ] Test: Can you hatch drones, assign jobs, survive a raid?

**If yes → Keep building. If no → Fix until it works.**

---

**Remember: PHASE 1 = PROVE THE CONCEPT. Keep it simple. Make it fun. Then expand.**

