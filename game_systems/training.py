"""
TRAINING SYSTEM
Drones commit to training sessions to gain stats
High risk, high reward with injury and death chances
"""

import random
from dataclasses import dataclass
from typing import Optional, Dict, List, Any
from enum import Enum


class TrainingStat(Enum):
    """Stats that can be trained"""
    STR = "STR"
    DEX = "DEX"
    CON = "CON"
    INT = "INT"
    WIS = "WIS"
    CHA = "CHA"


class TrainingOutcome(Enum):
    """Possible training results"""
    SUCCESS = "success"  # Gained stat
    INJURY = "injury"    # Lost HP
    DEATH = "death"      # Drone died
    NOTHING = "nothing"  # No gain, no harm


@dataclass
class TrainingSession:
    """Represents an active training session"""
    drone_id: str
    stats: List[TrainingStat]  # Can train multiple stats at once!
    hours_committed: int  # How many hours player chose (1-24+)
    time_elapsed: float = 0.0  # Actual time trained so far
    is_complete: bool = False
    was_cancelled: bool = False
    
    def get_hours_trained(self) -> float:
        """How many hours have actually elapsed"""
        return self.time_elapsed / 3600.0  # Convert seconds to hours
    
    def get_completion_percent(self) -> float:
        """Progress toward completion"""
        total_seconds = self.hours_committed * 3600.0
        return min(100.0, (self.time_elapsed / total_seconds) * 100.0)
    
    def calculate_stat_gain_chance(self, pulse_mult: float = 1.0) -> float:
        """
        Calculate chance to gain +1 stat
        
        Formula: 4.166% per hour (100% at 24 hours) × pulse_mult
        Pulse: WARMUP = 1.1, others = 1.0
        """
        hours = self.get_hours_trained()
        base_chance = hours * 4.166
        return min(100.0, base_chance * pulse_mult)
    
    def calculate_injury_chance(self, training_grounds: int = 0, pulse_mult: float = 1.0) -> float:
        """
        Calculate chance of injury (max HP debuff)
        
        Formula: (1% per hour - training_grounds_reduction) × pulse_mult
        Training Grounds reduce: -5% per ground
        Pulse: IDLE = 0.8 (safer), others = 1.0
        """
        hours = self.get_hours_trained()
        base_chance = hours * 1.0  # 1% per hour
        
        # Training Grounds reduce injury chance
        reduction = training_grounds * 5.0  # -5% per ground
        final_chance = max(0.0, base_chance - reduction)
        
        # Pulse multiplier (IDLE is safer!)
        final_chance *= pulse_mult
        
        return final_chance
    
    def calculate_death_chance(self) -> float:
        """
        Calculate chance of death (only rolls when injured)
        
        Formula: 0.00001% per hour (stacks)
        This is extremely rare but compounds with longer training
        """
        hours = self.get_hours_trained()
        return hours * 0.00001
    
    def roll_outcome(self, drone_max_hp: int = 100, training_grounds: int = 0, drone_stats: Optional[Dict[str, int]] = None, 
                     pulse_stat_mult: float = 1.0, pulse_injury_mult: float = 1.0) -> tuple[List[str], TrainingOutcome, Optional[int]]:
        """
        Roll for training outcome (MULTIPLE STATS)
        Each stat gets its own success roll
        Each stat gets its own injury/death roll (HIGH RISK!)
        
        Args:
            drone_max_hp: Drone's max HP for injury scaling
            training_grounds: Number of Training Grounds (reduces injury chance)
            drone_stats: Drone's stats for DEX/CON bonuses
            pulse_stat_mult: Pulse modifier for stat gain chance
            pulse_injury_mult: Pulse modifier for injury chance
        
        Returns:
            (gained_stats, outcome, debuff) tuple
            - gained_stats: List of stat names that succeeded (e.g., ["STR", "DEX"])
            - outcome: INJURY/DEATH/NOTHING (applied once if ANY roll triggers it)
            - debuff: Injury debuff amount (if injured)
        """
        if drone_stats is None:
            drone_stats = {}
        
        gained_stats = []
        injury_triggered = False
        death_triggered = False
        debuff_amount = 0
        
        # Roll each stat independently
        for trained_stat in self.stats:
            stat_name = trained_stat.value
            
            # 1. Roll for STAT GAIN (with pulse multiplier)
            if random.random() * 100 < self.calculate_stat_gain_chance(pulse_stat_mult):
                gained_stats.append(stat_name)
            
            # CHA luck bonus: Extra chance for stat gain
            cha = drone_stats.get("CHA", 1)
            cha_luck_chance = cha * 1.0  # 1% per CHA
            if random.random() * 100 < cha_luck_chance:
                if random.random() < 0.5:
                    if stat_name not in gained_stats:
                        gained_stats.append(stat_name)  # Lucky bonus!
            
            # 2. Roll for INJURY (each stat = one injury roll! with pulse multiplier)
            if random.random() * 100 < self.calculate_injury_chance(training_grounds, pulse_injury_mult):
                # DEX bonus: +0.01% per DEX to negate or halve injury
                dex = drone_stats.get("DEX", 1)
                dex_save_chance = dex * 0.01
                
                dex_saved = False
                if random.random() * 100 < dex_save_chance:
                    if random.random() < 0.5:
                        # DEX negated injury completely!
                        continue
                    else:
                        dex_saved = True  # Halve injury
                
                injury_triggered = True
                
                # 3. Roll for DEATH (only if injured)
                if random.random() * 100 < self.calculate_death_chance():
                    # CON bonus: +0.00001% per CON to survive death
                    con = drone_stats.get("CON", 1)
                    con_save_chance = con * 0.00001
                    
                    if random.random() * 100 < con_save_chance:
                        # CON saved! Severe injury instead
                        debuff_amount = max(debuff_amount, int(drone_max_hp * 0.75))
                    else:
                        # DEATH
                        death_triggered = True
                        break  # Stop rolling, drone is dead
                else:
                    # Survived - calculate injury debuff
                    debuff_percent = random.uniform(0.10, 0.30)
                    if dex_saved:
                        debuff_percent *= 0.5  # Halve injury
                    debuff_amount = max(debuff_amount, int(drone_max_hp * debuff_percent))
        
        # Determine final outcome
        if death_triggered:
            return ([], TrainingOutcome.DEATH, None)
        elif injury_triggered:
            return (gained_stats, TrainingOutcome.INJURY, debuff_amount)
        elif len(gained_stats) > 0:
            return (gained_stats, TrainingOutcome.SUCCESS, None)
        else:
            return ([], TrainingOutcome.NOTHING, None)


class TrainingManager:
    """Manages all active training sessions"""
    
    def __init__(self):
        self.active_sessions: Dict[str, TrainingSession] = {}
    
    def start_training(self, drone_id: str, stats: List[TrainingStat], hours: int) -> bool:
        """
        Start a training session (CAN TRAIN MULTIPLE STATS!)
        
        Args:
            drone_id: Drone to train
            stats: List of stats to train (e.g., [STR, DEX, CON])
            hours: How many hours to commit (1-24+)
        
        Returns:
            True if training started
        
        Note: Each stat rolls independently! More stats = MORE RISK!
        """
        if drone_id in self.active_sessions:
            return False  # Already training
        
        if not stats:
            return False  # Need at least one stat
        
        # Cap at reasonable max (24 base, upgradeable later)
        hours = min(hours, 24)
        
        session = TrainingSession(
            drone_id=drone_id,
            stats=stats,
            hours_committed=hours
        )
        
        self.active_sessions[drone_id] = session
        return True
    
    def cancel_training(self, drone_id: str) -> Optional[TrainingSession]:
        """
        Cancel training early
        
        Returns the session (outcome still rolls!)
        """
        if drone_id not in self.active_sessions:
            return None
        
        session = self.active_sessions[drone_id]
        session.was_cancelled = True
        session.is_complete = True
        
        return session
    
    def update_training(self, delta_time: float):
        """
        Update all active training sessions
        
        Called every game tick
        """
        completed = []
        
        for drone_id, session in self.active_sessions.items():
            if session.is_complete:
                continue
            
            # Increment time
            session.time_elapsed += delta_time
            
            # Check if completed
            total_seconds = session.hours_committed * 3600.0
            if session.time_elapsed >= total_seconds:
                session.is_complete = True
                completed.append(drone_id)
        
        return completed  # List of drone IDs that finished training
    
    def finalize_training(self, drone_id: str, drone, training_grounds: int = 0, 
                          pulse_stat_mult: float = 1.0, pulse_injury_mult: float = 1.0) -> tuple[List[str], TrainingOutcome, Optional[int]]:
        """
        Complete training and apply results (MULTIPLE STATS!)
        
        Args:
            drone_id: Drone ID
            drone: Drone object
            training_grounds: Number of Training Grounds (reduces injury chance)
            pulse_stat_mult: Pulse modifier for stat gain chance
            pulse_injury_mult: Pulse modifier for injury chance
        
        Returns:
            (gained_stats, outcome, debuff) tuple
            - gained_stats: List of stat names that increased
            - outcome: INJURY/DEATH/SUCCESS/NOTHING
            - debuff: Injury debuff amount
        """
        if drone_id not in self.active_sessions:
            return ([], TrainingOutcome.NOTHING, None)
        
        session = self.active_sessions[drone_id]
        
        # Roll outcome (pass all modifiers including pulse)
        gained_stats, outcome, debuff = session.roll_outcome(
            drone.max_hp, training_grounds, drone.stats, pulse_stat_mult, pulse_injury_mult
        )
        
        # Apply results
        for stat_name in gained_stats:
            # Gain +1 to each stat that succeeded
            drone.modify_stat(stat_name, 1)
        
        if outcome == TrainingOutcome.INJURY:
            # Apply injury debuff (reduces max HP until healed)
            drone.injury_debuff += debuff
        elif outcome == TrainingOutcome.DEATH:
            # Drone dies
            drone.is_alive = False
        
        # Remove from active sessions
        del self.active_sessions[drone_id]
        
        return (gained_stats, outcome, debuff)
    
    def get_training_info(self, drone_id: str) -> Optional[dict]:
        """Get info about a drone's current training"""
        if drone_id not in self.active_sessions:
            return None
        
        session = self.active_sessions[drone_id]
        
        # Calculate ACTUAL risk based on number of stats
        num_stats = len(session.stats)
        injury_per_stat = session.calculate_injury_chance()
        death_per_stat = session.calculate_death_chance()
        
        # Compound probability: 1 - (1 - p)^n
        total_injury_chance = (1 - ((1 - injury_per_stat/100) ** num_stats)) * 100
        total_death_chance = (1 - ((1 - death_per_stat/100) ** num_stats)) * 100
        
        return {
            "stats": [s.value for s in session.stats],  # List of stat names
            "num_stats": num_stats,
            "hours_committed": session.hours_committed,
            "hours_elapsed": session.get_hours_trained(),
            "completion": session.get_completion_percent(),
            "stat_chance": session.calculate_stat_gain_chance(),
            "injury_chance": total_injury_chance,  # Actual compound risk
            "death_chance": total_death_chance,    # Actual compound risk
        }
    
    def is_training(self, drone_id: str) -> bool:
        """Check if a drone is currently training"""
        return drone_id in self.active_sessions

