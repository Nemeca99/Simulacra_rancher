"""
Resource Management System

Handles the 3 digital resources:
- Clock Cycles: harvested by farmers, consumed by drones
- Bitcoins: mined by miners, used for crafting
- Silicon: gathered by lumberjacks, used for buildings/hatching
"""

from dataclasses import dataclass
from typing import Dict, Optional, Any, List
from enum import Enum


class ResourceType(Enum):
    """Types of resources in the digital world"""
    CYCLES = "cycles"      # Clock cycles - harvested by farmers, consumed by drones, universal currency
    BITCOINS = "bitcoins"  # Mined by miners, used to forge equipment
    SILICON = "silicon"    # Gathered by lumberjacks, used for buildings and hatching drones


@dataclass
class ResourceStorage:
    """
    Digital world resources
    
    - Cycles: Capped by current phase pool (upgradeable via research)
    - Bitcoins: Used for crafting, stored in warehouses
    - Silicon: Used for building/hatching, stored in warehouses
    """
    cycles: float = 0.0       # Clock cycles (capped by phase pool)
    bitcoins: float = 0.0     # Bitcoin cryptocurrency  
    silicon: float = 0.0      # Silicon for construction
    
    # Cycle cap is dynamic (set by phase pool)
    cycle_cap: float = 1000.0  # Default, updated by pulse manager


class ResourceManager:
    """Manages digital resources in the game"""
    
    def __init__(self):
        self.storage = ResourceStorage()
        
        # Consumption rates (SIZE-BASED!)
        # Small: 0.50 cycles/min = 0.50/60 per second
        # Medium: 1.00 cycles/min = 1.00/60 per second
        # Large: 2.00 cycles/min = 2.00/60 per second
        self.cycle_consumption_small = 0.50 / 60.0
        self.cycle_consumption_medium = 1.00 / 60.0
        self.cycle_consumption_large = 2.00 / 60.0
    
    def consume_cycles(self, delta_time: float, drones: List[Any], broker_mult: float = 1.0, 
                       equipment_cost_mult: float = 1.0, pulse_mult: float = 1.0,
                       loot_box_manager: Optional[Any] = None) -> float:
        """
        Drones consume clock cycles to function (SIZE-BASED + RARITY-BASED!)
        
        Args:
            delta_time: Time elapsed (seconds)
            drones: List of alive drones (to calculate size-based consumption)
            broker_mult: Data broker efficiency multiplier (reduces consumption)
            equipment_cost_mult: Extra cost for equipped items
            pulse_mult: Pulse phase consumption modifier
            loot_box_manager: LootBoxManager to get rarity consumption multipliers
        
        Returns:
            Total cycles consumed
        """
        if not drones:
            return 0.0
        
        # Calculate size-based consumption (with rarity multipliers!)
        base_consumption = 0.0
        for drone in drones:
            # Get size-based base consumption
            if drone.equipment and drone.equipment.torso:
                size = drone.equipment.torso.size.value
                if size == "small":
                    drone_base = self.cycle_consumption_small * delta_time
                elif size == "medium":
                    drone_base = self.cycle_consumption_medium * delta_time
                elif size == "large":
                    drone_base = self.cycle_consumption_large * delta_time
                else:
                    drone_base = self.cycle_consumption_small * delta_time
            else:
                # Default to small if no equipment
                drone_base = self.cycle_consumption_small * delta_time
            
            # Apply rarity multiplier (DOWNSIDE - higher rarity = more expensive!)
            if loot_box_manager and hasattr(drone, 'rarity'):
                rarity_mult = loot_box_manager.get_consumption_multiplier(drone.rarity)
                drone_base *= rarity_mult
            
            base_consumption += drone_base
        
        # Apply modifiers
        # Brokers REDUCE consumption (optimization)
        # Equipment INCREASES consumption (maintenance)
        # Pulse can increase OR decrease consumption
        total_consumption = base_consumption * (2.0 - broker_mult) * equipment_cost_mult * pulse_mult
        
        # Deduct from storage
        actual_consumed = float(min(total_consumption, self.storage.cycles))
        self.storage.cycles -= actual_consumed
        
        return actual_consumed
    
    def add_resource(self, resource_type: ResourceType, amount: float):
        """Add resources (from gathering)"""
        if resource_type == ResourceType.CYCLES:
            # Cap at cycle_cap
            self.storage.cycles = min(self.storage.cycles + amount, self.storage.cycle_cap)
        elif resource_type == ResourceType.BITCOINS:
            self.storage.bitcoins += amount
        elif resource_type == ResourceType.SILICON:
            self.storage.silicon += amount
    
    def spend_resource(self, resource_type: ResourceType, amount: float) -> bool:
        """Attempt to spend a resource"""
        current = self.get_resource(resource_type)
        
        if current < amount:
            return False
        
        # Deduct
        if resource_type == ResourceType.CYCLES:
            self.storage.cycles -= amount
        elif resource_type == ResourceType.BITCOINS:
            self.storage.bitcoins -= amount
        elif resource_type == ResourceType.SILICON:
            self.storage.silicon -= amount
        
        return True
    
    def get_resource(self, resource_type: ResourceType) -> float:
        """Get current amount of a resource"""
        if resource_type == ResourceType.CYCLES:
            return float(self.storage.cycles)
        elif resource_type == ResourceType.BITCOINS:
            return float(self.storage.bitcoins)
        elif resource_type == ResourceType.SILICON:
            return float(self.storage.silicon)
        return 0.0
    
    def set_cycle_cap(self, new_cap: float):
        """Update cycle storage cap (called by pulse manager)"""
        self.storage.cycle_cap = new_cap
        # Cap current cycles if over limit
        if self.storage.cycles > new_cap:
            self.storage.cycles = new_cap
    
    def calculate_total_value(self) -> float:
        """Calculate total resource wealth"""
        return float(
            self.storage.cycles +
            self.storage.bitcoins * 10 +  # Bitcoins worth more
            self.storage.silicon * 5      # Silicon worth medium
        )
