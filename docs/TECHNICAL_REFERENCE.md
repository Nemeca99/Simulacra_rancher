# SIMULACRA RANCHER - TECHNICAL REFERENCE

**60 FPS Implementation Guide**

---

## Game Loop Structure

**Target FPS:** 60  
**Frame Time:** 1/60 = 0.01667 seconds per frame  
**Delta Time:** Time elapsed since last frame (in seconds)

```python
import pygame

# Initialize
clock = pygame.time.Clock()
game_state = GameState()

# Main game loop
running = True
while running:
    # Calculate delta time (in seconds)
    delta_time = clock.tick(60) / 1000.0  # Convert ms to seconds
    
    # Handle input
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # Update game state
    game_state.update(delta_time)
    
    # Render
    screen.fill((0, 0, 0))
    game_state.render(screen)
    pygame.display.flip()
```

---

## Delta Time Calculations

**All time-based mechanics MUST use delta_time:**

### Per-Second Rates

```python
# Food Production (2 food/min per farmer)
food_per_min = 2.0
food_per_sec = food_per_min / 60.0  # 0.03333 food/sec
food_this_frame = food_per_sec * delta_time

# Food Consumption (1 food/min per drone)
consumption_per_min = 1.0
consumption_per_sec = consumption_per_min / 60.0  # 0.01667 food/sec
consumed_this_frame = consumption_per_sec * delta_time

# Coin Income (5 coins/min per merchant)
income_per_min = 5.0
income_per_sec = income_per_min / 60.0  # 0.08333 coins/sec
coins_this_frame = income_per_sec * delta_time

# Wages (0.5 coins/min for basic worker)
wage_per_min = 0.5
wage_per_sec = wage_per_min / 60.0  # 0.00833 coins/sec
wage_this_frame = wage_per_sec * delta_time
```

### Accumulator Pattern (Healing)

**Use for discrete events that happen at intervals:**

```python
class Drone:
    def __init__(self):
        self.heal_accumulator = 0.0
        self.heal_rate = 5.0  # Workers: 5 seconds
        # self.heal_rate = 2.5  # Soldiers: 2.5 seconds
    
    def passive_heal_tick(self, delta_time: float):
        """
        Accumulate time until heal interval is reached
        """
        self.heal_accumulator += delta_time
        
        # Check if enough time has passed
        if self.heal_accumulator >= self.heal_rate:
            self.heal(1)  # Heal 1 HP
            self.heal_accumulator -= self.heal_rate  # Keep remainder
```

**Why accumulator?**
- Prevents floating-point drift
- Ensures exact timing over long periods
- Handles variable frame rates gracefully

---

## Combat at 60 FPS

**Base Attack Speed:** 1 attack per second

### Method 1: Attack Accumulator (Recommended)

```python
class Fighter:
    def __init__(self):
        self.attack_accumulator = 0.0
        self.attack_speed = 1.0  # 1 attack per second
    
    def can_attack(self, delta_time: float) -> bool:
        """
        Returns True when enough time has passed for next attack
        """
        self.attack_accumulator += delta_time
        
        if self.attack_accumulator >= self.attack_speed:
            self.attack_accumulator -= self.attack_speed
            return True
        
        return False
```

### Method 2: Turn-Based (Current Implementation)

```python
def step_raid(raid: RaidState, delta_time: float = 0.01667):
    """
    Each step = 1 second of combat time
    At 60 FPS, call this once per 60 frames
    OR accumulate delta_time until >= 1.0 second
    """
    if raid.is_paused:
        return None
    
    # Accumulate combat time
    raid.total_combat_time += delta_time
    
    # Execute combat turn every 1 second
    raid.turn_accumulator += delta_time
    
    if raid.turn_accumulator >= 1.0:
        raid.turn_accumulator -= 1.0
        
        # Execute one full combat turn
        execute_combat_turn(raid)
        
        # Check for raider scaling (every 60 seconds)
        if raid.total_combat_time - raid.last_scale_time >= 60.0:
            raid.scale_raiders()
            raid.last_scale_time = raid.total_combat_time
```

---

## Training at 60 FPS

**Training Progress:** Accumulate time, check outcome at end

```python
class TrainingSession:
    def __init__(self, duration_hours: int):
        self.total_duration = duration_hours * 3600  # Convert to seconds
        self.time_elapsed = 0.0
        self.is_complete = False
    
    def update(self, delta_time: float):
        """
        Accumulate training time
        """
        if self.is_complete:
            return
        
        self.time_elapsed += delta_time
        
        if self.time_elapsed >= self.total_duration:
            self.is_complete = True
            self.resolve_outcome()
    
    def resolve_outcome(self):
        """
        Roll for stat gain, injury, death
        """
        hours = self.time_elapsed / 3600.0
        
        stat_gain_chance = 4.166 * hours
        injury_chance = 0.5 * hours
        death_chance = 0.1 * hours
        
        # Roll outcomes...
```

---

## Resource Management at 60 FPS

### Implementation

```python
class ResourceManager:
    def __init__(self):
        self.resources = {
            'FOOD': 100.0,
            'COINS': 0.0,
            'ORE': 0.0,
            'WOOD': 0.0
        }
    
    def process_economy_tick(self, delta_time: float, job_manager):
        """
        Update all resource flows
        
        Called every frame with delta_time
        """
        # Food production (2 food/min per farmer)
        farmers = job_manager.get_job_count('Farmer')
        food_per_sec = farmers * (2.0 / 60.0)
        self.resources['FOOD'] += food_per_sec * delta_time
        
        # Food consumption (1 food/min per drone)
        total_drones = job_manager.get_total_drones()
        consumption_per_sec = total_drones * (1.0 / 60.0)
        self.resources['FOOD'] -= consumption_per_sec * delta_time
        
        # Coin income (5 coins/min per merchant)
        merchants = job_manager.get_merchants()
        income_per_sec = merchants * (5.0 / 60.0)
        self.resources['COINS'] += income_per_sec * delta_time
        
        # Wages (varies by job)
        total_wages_per_min = job_manager.calculate_total_wages()
        wages_per_sec = total_wages_per_min / 60.0
        self.resources['COINS'] -= wages_per_sec * delta_time
        
        # Check for starvation
        if self.resources['FOOD'] <= 0:
            self.resources['FOOD'] = 0
            return 'STARVATION'
        
        return None
```

---

## Performance Considerations

### Frame Budget at 60 FPS

**Total time per frame:** 16.67ms  
**Budget breakdown:**
- Update logic: ~10ms
- Rendering: ~5ms
- OS/overhead: ~1.67ms

### Optimization Tips

1. **Update only what changed**
   ```python
   # BAD: Recalculate every frame
   for drone in all_drones:
       drone.calculate_stats()
   
   # GOOD: Only recalculate when stats change
   if drone.stats_dirty:
       drone.calculate_stats()
       drone.stats_dirty = False
   ```

2. **Batch similar operations**
   ```python
   # BAD: Individual healing per drone per frame
   for drone in drones:
       drone.passive_heal_tick(delta_time)
   
   # GOOD: Calculate all healing at once
   healing_manager.process_all_healing(drones, delta_time)
   ```

3. **Use accumulators for infrequent events**
   ```python
   # Don't check every frame if event happens every 60 seconds
   self.raid_spawn_accumulator += delta_time
   if self.raid_spawn_accumulator >= 300.0:  # 5 minutes
       self.spawn_raid()
       self.raid_spawn_accumulator = 0
   ```

---

## Conversion Table (Per-Frame at 60 FPS)

| Rate (per minute) | Per Second | Per Frame (60 FPS) |
|-------------------|------------|--------------------|
| 1 food/min        | 0.01667    | 0.000278           |
| 2 food/min        | 0.03333    | 0.000556           |
| 5 coins/min       | 0.08333    | 0.001389           |
| 0.5 coins/min     | 0.00833    | 0.000139           |
| 1 coins/min       | 0.01667    | 0.000278           |
| 10 coins/min      | 0.16667    | 0.002778           |
| 50 coins/min      | 0.83333    | 0.013889           |

| Interval       | Seconds | Frames (60 FPS) |
|----------------|---------|-----------------|
| 1 second       | 1.0     | 60              |
| 2.5 seconds    | 2.5     | 150             |
| 5 seconds      | 5.0     | 300             |
| 30 seconds     | 30.0    | 1800            |
| 1 minute       | 60.0    | 3600            |
| 5 minutes      | 300.0   | 18000           |
| 1 hour         | 3600.0  | 216000          |

---

## Testing Delta Time

### Test Script

```python
import time

class DeltaTimeTest:
    def __init__(self):
        self.accumulated_time = 0.0
        self.frame_count = 0
    
    def test_60fps_simulation(self):
        """
        Simulate 60 seconds at 60 FPS
        """
        target_fps = 60
        frame_time = 1.0 / target_fps
        total_frames = 60 * target_fps  # 3600 frames
        
        for i in range(total_frames):
            self.accumulated_time += frame_time
            self.frame_count += 1
        
        print(f"Simulated {self.frame_count} frames")
        print(f"Total time: {self.accumulated_time:.2f}s")
        print(f"Expected: 60.00s")
        print(f"Difference: {abs(60.0 - self.accumulated_time):.6f}s")
```

---

## Game State Update Pattern

### Recommended Structure

```python
class GameState:
    def __init__(self):
        self.job_manager = JobManager()
        self.resource_manager = ResourceManager()
        self.training_manager = TrainingManager()
        self.combat_resolver = CombatResolver()
        self.drones = []
        self.game_time = 0.0
    
    def update(self, delta_time: float):
        """
        Master update function called every frame
        
        Args:
            delta_time: Time since last frame (in seconds)
        """
        # Update game time
        self.game_time += delta_time
        
        # 1. Resource production/consumption
        status = self.resource_manager.process_economy_tick(
            delta_time, 
            self.job_manager
        )
        
        if status == 'STARVATION':
            self.handle_starvation()
        
        # 2. Healing for all drones
        for drone in self.drones:
            if drone.is_alive:
                is_soldier = drone.current_job == 'Soldier'
                drone.passive_heal_tick(delta_time, is_soldier)
        
        # 3. Training progress
        self.training_manager.process_training_tick(delta_time)
        
        # 4. Combat (if raid active)
        if self.combat_resolver.current_raid:
            result = self.combat_resolver.step_raid(
                self.combat_resolver.current_raid,
                delta_time
            )
            
            if result:
                self.handle_raid_complete(result)
        
        # 5. Check for raid spawning
        if self.should_spawn_raid():
            self.spawn_raid()
```

---

## Monetization

**None.**

- No IAP (In-App Purchases)
- No microtransactions
- No premium currency
- No ads

**Only currency: Coins (earned in-game)**

**This is a pure single-player game.**  
Buy once. Own forever. No bullshit.

---

**All time-based systems scale properly to 60 FPS.** 💾

---

*Technical Reference v1.0 - Nov 7, 2025*

