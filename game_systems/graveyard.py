"""
GRAVEYARD SYSTEM - RTS-STYLE RESOURCE EXTRACTION
All dead drones (yours and enemies) go to the graveyard
Dead drones are resource nodes (like Tiberium/minerals in C&C)

Core Mechanics:
- Dead drones can be harvested ONCE for ONE resource type (cycles, bitcoins, or silicon)
- You choose which resource to extract - the other two are discarded (opportunity cost!)
- Once harvested, the drone is removed from the graveyard
- Dead drones decay over time (eventually disappear if not harvested)
- Higher tier/rarity drones = more resources
- RTS-style: Like harvesting minerals in C&C, you choose what to extract
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional
from enum import Enum
import random


class ResourceType(Enum):
    """Resource types that can be extracted from dead drones"""
    CYCLES = "cycles"
    BITCOINS = "bitcoins"
    SILICON = "silicon"


@dataclass
class DeadDrone:
    """A dead drone in the graveyard - a resource node (like Tiberium/minerals in C&C)"""
    drone_id: str
    name: str
    size: str  # "small", "medium", "large"
    rarity: Optional[str] = None  # "normal", "rare", "magical", "legendary", "unique", or None (wild)
    stats: Dict[str, int] = field(default_factory=dict)  # Total stats when died
    equipment_value: int = 0  # Total equipment value
    time_in_graveyard: float = 0.0  # How long it's been dead
    decay_time: float = 86400.0  # 24 hours before decay (disappears)
    
    # RTS-style resource extraction: Each drone yields ONE resource type
    # Resource yield (based on drone stats/equipment)
    # This is the "Tiberium" - raw resource value that gets extracted
    resource_yield: float = 0.0  # Total resource value this drone can yield
    
    # Track which resource type was extracted (or None if not harvested yet)
    extracted_resource_type: Optional[ResourceType] = None
    
    def is_harvested(self) -> bool:
        """Check if this drone has been harvested (extracted for a resource)"""
        return self.extracted_resource_type is not None
    
    def is_decayed(self) -> bool:
        """Check if drone has decayed (disappears)"""
        return self.time_in_graveyard >= self.decay_time


class GraveyardManager:
    """
    Manages dead drones and RTS-style resource extraction (Tiberium/minerals in C&C)
    
    CORE LOOP: Fight → Dead → Graveyard → Choose Resource → Extract → Survive
    
    - All dead drones (yours and enemies) go to graveyard
    - Dead drones are resource nodes (like Tiberium/minerals in C&C)
    - Each dead drone can be harvested ONCE for ONE resource type (cycles, bitcoins, or silicon)
    - You choose which resource to extract - the other two are discarded (opportunity cost!)
    - Once harvested, the drone is removed from the graveyard
    - NO SIZE CAP - graveyard can hold unlimited dead drones
    - Dead drones decay after 24 hours (disappear if not harvested)
    - Higher tier/rarity drones = more resources
    """
    
    def __init__(self):
        self.dead_drones: List[DeadDrone] = []  # NO SIZE CAP - unlimited storage
        
        # Harvest rate (resource value per second per harvester)
        # Each harvester extracts resources from dead drones
        self.harvest_rate = 0.3 / 60.0  # 0.3 resource/sec = 18/min per harvester
        
        # Resource conversion rates (how much resource yield = 1 unit of that resource)
        # Different resources have different conversion rates
        self.resource_conversion_rates = {
            ResourceType.CYCLES: 1.0,      # 1 resource yield = 1 cycle
            ResourceType.BITCOINS: 2.0,    # 2 resource yield = 1 bitcoin
            ResourceType.SILICON: 3.0,     # 3 resource yield = 1 silicon
        }
        
        # Yield multipliers (how much each drone type yields)
        self.size_yield_multipliers = {
            "small": 1.0,    # Base yield
            "medium": 2.0,   # 2x yield
            "large": 4.0,    # 4x yield
        }
        
        self.rarity_yield_multipliers = {
            None: 1.0,           # Wild/captured
            "normal": 1.0,       # Normal
            "rare": 1.5,         # 1.5x yield
            "magical": 2.0,      # 2x yield
            "legendary": 3.0,    # 3x yield
            "unique": 5.0,       # 5x yield
        }
    
    def add_dead_drone(self, drone, equipment_value: int = 0):
        """
        Add a dead drone to the graveyard
        
        Args:
            drone: Drone object (should be dead)
            equipment_value: Total value of equipment (for yield calculation)
        """
        if drone.is_alive:
            return  # Can't add living drones!
        
        # Get size
        size = "small"
        if drone.equipment and drone.equipment.torso:
            size = drone.equipment.torso.size.value
        
        # Get rarity
        rarity = None
        if drone.rarity:
            rarity = drone.rarity.value
        
        # Calculate total stats
        total_stats = sum(drone.stats.values())
        
        # Calculate resource yield (like Tiberium - raw resource value)
        # Based on stats, size, rarity, equipment
        base_resource_yield = total_stats * 10.0  # 10 resource yield per stat point
        
        # Add equipment value to resource yield
        base_resource_yield += equipment_value * 0.2  # 20% of equipment value as resource yield
        
        # Apply size multiplier
        size_mult = self.size_yield_multipliers.get(size, 1.0)
        resource_yield = base_resource_yield * size_mult
        
        # Apply rarity multiplier
        rarity_mult = self.rarity_yield_multipliers.get(rarity, 1.0)
        resource_yield *= rarity_mult
        
        dead_drone = DeadDrone(
            drone_id=drone.id,
            name=drone.name,
            size=size,
            rarity=rarity,
            stats=drone.stats.copy(),
            equipment_value=equipment_value,
            resource_yield=resource_yield,
            extracted_resource_type=None,  # Not harvested yet
        )
        
        self.dead_drones.append(dead_drone)
        print(f"[GRAVEYARD] {drone.name} added to graveyard (yields: {resource_yield:.1f} resource value)")
    
    def update_graveyard(self, delta_time: float):
        """
        Update graveyard (decay timers, remove decayed drones)
        
        Returns:
            List of decayed drone names
        """
        decayed_names = []
        
        # OPTIMIZATION: Iterate backwards to safely remove items without copying list
        for i in range(len(self.dead_drones) - 1, -1, -1):
            dead_drone = self.dead_drones[i]
            dead_drone.time_in_graveyard += delta_time
            
            # Check if decayed or harvested (remove harvested drones)
            if dead_drone.is_decayed() or dead_drone.is_harvested():
                if dead_drone.is_decayed():
                    decayed_names.append(dead_drone.name)
                self.dead_drones.pop(i)  # More efficient than remove()
        
        return decayed_names
    
    def harvest_resource(self, delta_time: float, harvester_count: int, resource_type: ResourceType, speed_multiplier: float = 1.0) -> float:
        """
        Harvest a specific resource type from dead drones in graveyard (RTS-style)
        Each dead drone can be harvested ONCE for ONE resource type - the other two are discarded
        
        Args:
            delta_time: Time elapsed
            harvester_count: Total number of gatherers for this resource type
            resource_type: Which resource to extract (cycles, bitcoins, or silicon)
            speed_multiplier: Event/pulse/job bonuses
        
        Returns:
            Amount of the specified resource extracted this tick
        """
        if harvester_count == 0 or not self.dead_drones:
            return 0.0
        
        # Get available drones (not yet harvested)
        available_drones = [d for d in self.dead_drones if not d.is_harvested()]
        
        if not available_drones:
            return 0.0
        
        total_resource_extracted = 0.0
        harvest_rate = self.harvest_rate * speed_multiplier * harvester_count
        
        # Each harvester works on a different drone (or shares if more harvesters than drones)
        harvest_per_drone = harvest_rate * delta_time / len(available_drones)
        
        for dead_drone in available_drones:
            # Calculate how much resource yield we can extract from this drone
            remaining_yield = dead_drone.resource_yield
            yield_extracted = min(harvest_per_drone, remaining_yield)
            
            # Convert resource yield to actual resource amount
            conversion_rate = self.resource_conversion_rates[resource_type]
            resource_amount = yield_extracted / conversion_rate
            
            total_resource_extracted += resource_amount
            
            # Reduce the drone's resource yield (partial harvesting)
            dead_drone.resource_yield -= yield_extracted
            
            # If we extracted all the yield, mark this drone as harvested
            if dead_drone.resource_yield <= 0:
                dead_drone.extracted_resource_type = resource_type
                dead_drone.resource_yield = 0  # Ensure it's exactly 0
        
        return total_resource_extracted
    
    def get_graveyard_stats(self) -> Dict:
        """Get graveyard statistics"""
        available_drones = [d for d in self.dead_drones if not d.is_harvested()]
        total_resource_yield = sum(d.resource_yield for d in available_drones)
        
        # Calculate potential resources (if all extracted as each type)
        potential_cycles = sum(d.resource_yield / self.resource_conversion_rates[ResourceType.CYCLES] for d in available_drones)
        potential_bitcoins = sum(d.resource_yield / self.resource_conversion_rates[ResourceType.BITCOINS] for d in available_drones)
        potential_silicon = sum(d.resource_yield / self.resource_conversion_rates[ResourceType.SILICON] for d in available_drones)
        
        return {
            "total_dead": len(self.dead_drones),
            "available_for_harvest": len(available_drones),
            "total_resource_yield": total_resource_yield,
            "potential_cycles": potential_cycles,
            "potential_bitcoins": potential_bitcoins,
            "potential_silicon": potential_silicon,
        }

