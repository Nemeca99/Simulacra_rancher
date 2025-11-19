"""
DRONE CONSUMPTION SYSTEM
Medium and Large drones consume small drones to function

Consumption Rates:
- Small: Only clock cycles (0.25/min)
- Medium: Cycles + 1 small per 24 hours
- Large: Cycles + 2 smalls per 24 hours

Priority (who gets eaten first):
1. Data Brokers (optimize, don't produce)
2. Gatherers (cycle harvesters)
3. Miners (bitcoin miners)
4. Farmers (cycle harvesters - LAST)

Starvation:
- If no smalls available, Medium/Large LEAVES FOREVER (despawns, takes equipment)
"""

from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import random


@dataclass
class ConsumptionTimer:
    """Tracks when a predator drone needs to feed"""
    drone_id: str
    time_until_feeding: float  # Seconds until next feeding
    feeding_interval: float  # How often they need to feed (24 hours)
    smalls_per_feeding: int  # 1 for medium, 2 for large


class ConsumptionManager:
    """Manages predator drone feeding"""
    
    def __init__(self):
        self.consumption_timers: dict[str, ConsumptionTimer] = {}
        
        # Consumption rates
        self.medium_interval = 24.0 * 60.0 * 60.0  # 24 hours in seconds
        self.large_interval = 24.0 * 60.0 * 60.0   # 24 hours in seconds
        self.medium_smalls_per_feeding = 1
        self.large_smalls_per_feeding = 2
        
        # Warning threshold (1 hour before starvation)
        self.warning_threshold = 60.0 * 60.0  # 1 hour
        
        # Job priority (who gets eaten first)
        self.consumption_priority = [
            "data_broker",        # 1. Optimize, don't produce
            "gatherer_silicon",   # 2. Silicon harvesters
            "gatherer_bitcoins",  # 3. Bitcoin harvesters
            "gatherer_cycles",    # 4. Cycle harvesters (LAST - need cycles to survive)
        ]
    
    def register_predator(self, drone_id: str, size: str):
        """
        Register a Medium/Large drone for consumption tracking
        
        Args:
            drone_id: Drone ID
            size: "medium" or "large"
        """
        if size == "medium":
            interval = self.medium_interval
            smalls_needed = self.medium_smalls_per_feeding
        elif size == "large":
            interval = self.large_interval
            smalls_needed = self.large_smalls_per_feeding
        else:
            return  # Small drones don't consume others
        
        self.consumption_timers[drone_id] = ConsumptionTimer(
            drone_id=drone_id,
            time_until_feeding=interval,  # Start with full timer
            feeding_interval=interval,
            smalls_per_feeding=smalls_needed
        )
    
    def unregister_predator(self, drone_id: str):
        """Remove a predator from tracking (death, release, etc.)"""
        if drone_id in self.consumption_timers:
            del self.consumption_timers[drone_id]
    
    def update_consumption(self, delta_time: float, all_drones: List) -> dict:
        """
        Update consumption timers and handle feeding
        
        Returns:
            {
                "fed": [(predator_id, [victim_ids])],  # Successful feedings
                "starved": [predator_id],              # Predators that left
                "warnings": [(predator_id, time_left)] # About to starve
            }
        """
        results: Dict[str, List[Any]] = {
            "fed": [],
            "starved": [],
            "warnings": []
        }
        
        # Get alive predators
        predators = [d for d in all_drones if d.is_alive and d.id in self.consumption_timers]
        
        for predator in predators:
            timer = self.consumption_timers[predator.id]
            
            # Decrease timer
            timer.time_until_feeding -= delta_time
            
            # Check for warning
            if 0 < timer.time_until_feeding <= self.warning_threshold:
                results["warnings"].append((predator.id, timer.time_until_feeding))
            
            # Check if needs to feed
            if timer.time_until_feeding <= 0:
                # Find smalls to consume
                victims = self._find_victims(all_drones, timer.smalls_per_feeding)
                
                if len(victims) >= timer.smalls_per_feeding:
                    # SUCCESS - feed the predator
                    victim_ids = []
                    for victim in victims[:timer.smalls_per_feeding]:
                        victim.is_alive = False
                        victim.hp = 0
                        victim_ids.append(victim.id)
                    
                    results["fed"].append((predator.id, victim_ids))
                    
                    # Reset timer
                    timer.time_until_feeding = timer.feeding_interval
                else:
                    # STARVATION - no food available
                    # Predator LEAVES (despawns with all equipment)
                    predator.is_alive = False  # Mark as dead
                    predator.hp = 0
                    results["starved"].append(predator.id)
                    
                    # Remove from tracking
                    self.unregister_predator(predator.id)
        
        return results
    
    def _find_victims(self, all_drones: List, count: int) -> List:
        """
        Find small drones to consume (priority order)
        
        Returns:
            List of small drones to eat (up to count)
        """
        victims: List[Any] = []
        
        # Filter: only alive smalls
        smalls = [d for d in all_drones if d.is_alive and d.equipment and 
                  d.equipment.get_size().value == "small"]
        
        if not smalls:
            return []
        
        # Sort by priority (job type)
        for job_type in self.consumption_priority:
            # Find smalls with this job
            candidates = [s for s in smalls if s.current_job == job_type]
            
            # Sort by total stats (eat weakest first)
            candidates.sort(key=lambda d: sum(d.stats.values()))
            
            for candidate in candidates:
                if len(victims) < count:
                    victims.append(candidate)
                else:
                    return victims
        
        # If still need more, take unassigned (merchants/idle)
        unassigned = [s for s in smalls if s.current_job is None]
        unassigned.sort(key=lambda d: sum(d.stats.values()))
        
        for candidate in unassigned:
            if len(victims) < count:
                victims.append(candidate)
            else:
                return victims
        
        return victims
    
    def get_time_until_feeding(self, drone_id: str) -> Optional[float]:
        """Get seconds until this predator needs to feed"""
        if drone_id in self.consumption_timers:
            return self.consumption_timers[drone_id].time_until_feeding
        return None
    
    def get_consumption_stats(self) -> dict:
        """Get consumption statistics for display"""
        total_predators = len(self.consumption_timers)
        
        # Find which are close to starvation (< 1 hour)
        starving_soon = sum(1 for t in self.consumption_timers.values() 
                           if t.time_until_feeding < self.warning_threshold)
        
        return {
            "active_predators": total_predators,
            "starving_soon": starving_soon,
        }

