"""
GATHERING SYSTEM
Drones gather resources, fill inventory, return to base, get paid
"""

import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class GatheringState(Enum):
    """States for gathering drones"""
    GATHERING = "gathering"  # Filling inventory
    RETURNING = "returning"  # Inventory full, heading back
    WAITING_PAYMENT = "waiting"  # Can't afford payment
    IDLE = "idle"  # Not assigned to gathering


@dataclass
class GatheringProgress:
    """Tracks a drone's gathering progress"""
    drone_id: str
    resource_type: str  # "cycles", "bitcoins", "silicon"
    state: GatheringState = GatheringState.IDLE
    time_since_last_gather: float = 0.0
    inventory_full_time: float = 0.0  # When inventory became full


class GatheringManager:
    """Manages resource gathering with inventory system"""
    
    def __init__(self):
        self.progress: Dict[str, GatheringProgress] = {}  # drone_id -> progress
        self.gather_interval = 60.0  # 1 resource per 60 seconds (1/min) (HARSH!)
    
    def start_gathering(self, drone_id: str, resource_type: str):
        """Start a drone gathering a resource"""
        self.progress[drone_id] = GatheringProgress(
            drone_id=drone_id,
            resource_type=resource_type,
            state=GatheringState.GATHERING
        )
    
    def stop_gathering(self, drone_id: str):
        """Stop a drone from gathering"""
        if drone_id in self.progress:
            del self.progress[drone_id]
    
    def update_gathering(self, delta_time: float, drone, resource_manager, speed_multiplier: float = 1.0):
        """
        Update gathering for one drone (FREE - no payment required)
        
        Args:
            delta_time: Time since last update
            drone: Drone object
            resource_manager: ResourceManager to deposit resources
            speed_multiplier: Event/pulse bonus (1.25 = +25% speed, 0.75 = -25% speed)
        """
        if drone.id not in self.progress:
            return
        
        progress = self.progress[drone.id]
        
        if progress.state == GatheringState.GATHERING:
            # STR bonus: +1% gathering speed per STR
            str_bonus = 1.0 + (drone.stats.get("STR", 1) * 0.01)
            
            # Job efficiency: Drone's aptitude for this job (STR+CON for gathering)
            job_efficiency = drone.get_job_efficiency()
            
            # Accumulate gathering time (with all multipliers)
            progress.time_since_last_gather += delta_time * speed_multiplier * str_bonus * job_efficiency
            
            # Check if enough time has passed to gather 1 resource
            while progress.time_since_last_gather >= self.gather_interval:
                # Base gather amount
                amount_gathered = 1
                
                # CHA bonus: +1% per CHA for 50% chance to find +1 extra resource
                cha = drone.stats.get("CHA", 1)
                cha_luck_chance = cha * 1.0  # 1% per CHA
                
                if random.random() * 100 < cha_luck_chance:
                    if random.random() < 0.5:
                        # Lucky! Found extra resource
                        amount_gathered = 2
                
                # Try to add to inventory
                if drone.add_to_inventory(progress.resource_type, amount_gathered):
                    progress.time_since_last_gather -= self.gather_interval
                    
                    # Check if inventory full
                    if drone.is_inventory_full():
                        progress.state = GatheringState.RETURNING
                        break
                else:
                    # Inventory full
                    progress.state = GatheringState.RETURNING
                    break
        
        elif progress.state == GatheringState.RETURNING:
            # Drone returns to base (instant) and deposits resources
            resources = drone.clear_inventory()
            
            from .resources import ResourceType
            for resource_type, amount in resources.items():
                if resource_type == "cycles":
                    resource_manager.add_resource(ResourceType.CYCLES, amount)
                elif resource_type == "bitcoins":
                    resource_manager.add_resource(ResourceType.BITCOINS, amount)
                elif resource_type == "silicon":
                    resource_manager.add_resource(ResourceType.SILICON, amount)
            
            # Back to gathering
            progress.state = GatheringState.GATHERING
            progress.time_since_last_gather = 0.0
            
            # Return True to signal successful delivery (for XP gain)
            return True
        
        return False  # No delivery this tick
    
    def get_gathering_stats(self) -> Dict:
        """Get stats for display"""
        total_gathering = sum(1 for p in self.progress.values() if p.state == GatheringState.GATHERING)
        total_returning = sum(1 for p in self.progress.values() if p.state == GatheringState.RETURNING)
        
        return {
            "gathering": total_gathering,
            "returning": total_returning,
        }
    

