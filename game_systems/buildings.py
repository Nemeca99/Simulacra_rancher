"""
BUILDING SYSTEM
Buildings provide passive bonuses and stack additively
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict


class BuildingTier(Enum):
    """Building complexity tiers"""
    BASIC = "basic"      # Base cost: 1 cycle
    ADVANCED = "advanced"  # Base cost: 100 cycles
    EXPERT = "expert"    # Base cost: 1000 cycles


class BuildingType(Enum):
    """All building types in the game"""
    
    # BASIC TIER (production boosters)
    FARM = "farm"           # +0.05% cycle harvesting efficiency per farm
    MINE = "mine"           # +0.05% bitcoin mining efficiency per mine
    SAWMILL = "sawmill"     # +0.05% silicon gathering efficiency per sawmill
    
    # ADVANCED TIER (storage & crafting)
    WAREHOUSE = "warehouse"  # +10% to base storage multiplier per warehouse
    SMELTER = "smelter"     # +0.001% to smith-crafted item stats per smelter
    LAB = "lab"             # +0.001% base stats per lab, -0.03% research cost per lab
    
    # EXPERT TIER (training & defense)
    TRAINING_GROUND = "training_ground"  # -injury risk, +1hr training soft cap per ground
    HOSPITAL = "hospital"   # +1% healing rate per hospital, enables limb regrowth
    ROAD = "road"           # -0.01% raid size per road, costs 0.10 cycles/min maintenance


# Base costs for first building of each type
BUILDING_BASE_COSTS = {
    # Basic tier
    BuildingType.FARM: 1,
    BuildingType.MINE: 1,
    BuildingType.SAWMILL: 1,
    
    # Advanced tier
    BuildingType.WAREHOUSE: 100,
    BuildingType.SMELTER: 100,
    BuildingType.LAB: 100,
    
    # Expert tier
    BuildingType.TRAINING_GROUND: 1000,
    BuildingType.HOSPITAL: 1000,
    BuildingType.ROAD: 1,  # Roads are cheap BUT have maintenance
}


# Maintenance costs (cycles per minute)
BUILDING_MAINTENANCE = {
    BuildingType.ROAD: 0.10,  # Each road costs 0.10 cycles/min
    # All other buildings have 0 maintenance
}


@dataclass
class Building:
    """A constructed building"""
    type: BuildingType
    built_at: float = 0.0  # Game time when built
    
    def get_tier(self) -> BuildingTier:
        """Get this building's tier"""
        if self.type in [BuildingType.FARM, BuildingType.MINE, BuildingType.SAWMILL]:
            return BuildingTier.BASIC
        elif self.type in [BuildingType.WAREHOUSE, BuildingType.SMELTER, BuildingType.LAB]:
            return BuildingTier.ADVANCED
        else:
            return BuildingTier.EXPERT


class BuildingManager:
    """Manages all buildings and their bonuses"""
    
    def __init__(self):
        self.buildings: Dict[BuildingType, int] = {
            building_type: 0 for building_type in BuildingType
        }
    
    def get_building_count(self, building_type: BuildingType) -> int:
        """Get number of a specific building type"""
        return self.buildings.get(building_type, 0)
    
    def calculate_cost(self, building_type: BuildingType, cost_multiplier: float = 1.0) -> int:
        """
        Calculate cost for next building of this type
        
        Formula: base_cost × 2^(current_count)
        Exception: Roads always cost 1 (flat)
        """
        base_cost = BUILDING_BASE_COSTS[building_type]
        current_count = self.get_building_count(building_type)
        
        # Roads have flat cost
        if building_type == BuildingType.ROAD:
            return max(1, int(base_cost * cost_multiplier))
        
        # Exponential scaling for all others
        raw_cost = base_cost * (2 ** current_count)
        return max(1, int(raw_cost * cost_multiplier))
    
    def can_afford(self, building_type: BuildingType, available_coins: float, cost_multiplier: float = 1.0) -> bool:
        """Check if player can afford next building"""
        cost = self.calculate_cost(building_type, cost_multiplier)
        return available_coins >= cost
    
    def purchase_building(self, building_type: BuildingType, available_coins: float, 
                         _game_time: float, cost_multiplier: float = 1.0) -> tuple[bool, int]:
        """
        Attempt to purchase a building
        
        Returns:
            (success, cost_paid)
        """
        cost = self.calculate_cost(building_type, cost_multiplier)
        
        if available_coins < cost:
            return False, 0
        
        # Purchase successful
        self.buildings[building_type] = self.buildings.get(building_type, 0) + 1
        
        return True, cost
    
    def calculate_total_maintenance(self) -> float:
        """Calculate total maintenance cost per minute"""
        total = 0.0
        
        for building_type, count in self.buildings.items():
            maintenance = BUILDING_MAINTENANCE.get(building_type, 0.0)
            total += maintenance * count
        
        return total
    
    def get_total_value(self) -> int:
        """Calculate total value of all buildings (for wealth calculation)"""
        total = 0
        for building_type, count in self.buildings.items():
            # Sum the cost of all buildings of this type
            for i in range(count):
                if building_type == BuildingType.ROAD:
                    total += BUILDING_BASE_COSTS[building_type]  # Roads don't scale
                else:
                    total += BUILDING_BASE_COSTS[building_type] * (2 ** i)
        return total
    
    # === BONUS CALCULATIONS ===
    
    def get_production_bonus(self, resource_type: str) -> float:
        """
        Get production efficiency bonus for a resource type
        
        Args:
            resource_type: 'food', 'ore', or 'wood'
        
        Returns:
            Multiplier (1.0 = no bonus, 1.05 = +5%)
        """
        bonus_percent = 0.0
        
        if resource_type == 'food':
            # Each farm adds 0.05% efficiency
            farms = self.get_building_count(BuildingType.FARM)
            bonus_percent = farms * 0.05
        
        elif resource_type == 'ore':
            # Each mine adds 0.05% efficiency
            mines = self.get_building_count(BuildingType.MINE)
            bonus_percent = mines * 0.05
        
        elif resource_type == 'wood':
            # Each sawmill adds 0.05% efficiency
            sawmills = self.get_building_count(BuildingType.SAWMILL)
            bonus_percent = sawmills * 0.05
        
        # Convert percent to multiplier
        return 1.0 + (bonus_percent / 100.0)
    
    def get_storage_multiplier(self, drone_count: int) -> float:
        """
        Calculate storage capacity
        
        Formula: drones × (2 + warehouses × 0.1)
        
        Base storage per drone: 2
        Each warehouse adds: +0.1 per drone (10% increase)
        """
        warehouses = self.get_building_count(BuildingType.WAREHOUSE)
        base_multiplier = 2.0
        warehouse_bonus = warehouses * 0.1
        
        total_capacity = drone_count * (base_multiplier + warehouse_bonus)
        return total_capacity
    
    def get_smith_bonus(self) -> float:
        """
        Get crafting quality bonus for smith
        
        Each smelter adds 0.001% to crafted item stats
        
        Returns:
            Multiplier (1.0 = no bonus)
        """
        smelters = self.get_building_count(BuildingType.SMELTER)
        bonus_percent = smelters * 0.001
        return 1.0 + (bonus_percent / 100.0)
    
    def get_base_stat_bonus(self) -> float:
        """
        Get base stat bonus for new drones
        
        Each lab adds 0.001% to base stats
        
        Returns:
            Flat bonus to add to each stat
        """
        labs = self.get_building_count(BuildingType.LAB)
        bonus_percent = labs * 0.001
        # For now, return percent (will apply to base stats)
        return bonus_percent / 100.0
    
    def get_research_cost_reduction(self) -> float:
        """
        Get research cost reduction
        
        Each lab reduces research cost by 0.03%
        
        Returns:
            Multiplier (1.0 = no reduction, 0.97 = 3% cheaper)
        """
        labs = self.get_building_count(BuildingType.LAB)
        reduction_percent = labs * 0.03
        return 1.0 - (reduction_percent / 100.0)
    
    def get_training_soft_cap_hours(self) -> float:
        """
        Get training soft cap in hours
        
        Base: 24 hours
        Each training ground adds: +1 hour
        
        Returns:
            Hours before diminishing returns kick in
        """
        grounds = self.get_building_count(BuildingType.TRAINING_GROUND)
        return 24.0 + grounds
    
    def get_training_injury_reduction(self) -> float:
        """
        Get training injury risk reduction
        
        Each training ground reduces injury risk
        
        Returns:
            Multiplier (1.0 = no reduction, 0.9 = 10% less risk)
        """
        grounds = self.get_building_count(BuildingType.TRAINING_GROUND)
        # Training Grounds reduce injury chance by 5% per ground (implemented in training.py)
        reduction_percent = grounds * 5.0
        return 1.0 - min(0.9, reduction_percent / 100.0)  # Cap at 90% reduction
    
    def get_healing_rate_bonus(self) -> float:
        """
        Get healing rate multiplier
        
        Each hospital adds 1% to healing rate
        
        Returns:
            Multiplier (1.0 = base, 1.05 = +5%)
        """
        hospitals = self.get_building_count(BuildingType.HOSPITAL)
        bonus_percent = hospitals * 1.0
        return 1.0 + (bonus_percent / 100.0)
    
    def get_raid_size_reduction(self) -> float:
        """
        Get raid size reduction (fewer enemies, same power)
        
        Each road reduces raid size by 0.01%
        
        Returns:
            Multiplier (1.0 = no reduction, 0.95 = 5% fewer enemies)
        """
        roads = self.get_building_count(BuildingType.ROAD)
        reduction_percent = roads * 0.01
        return 1.0 - (reduction_percent / 100.0)
    
    def to_dict(self) -> Dict:
        """Serialize for saving"""
        return {
            building_type.value: count 
            for building_type, count in self.buildings.items()
        }
    
    def from_dict(self, data: Dict):
        """Load from save data"""
        for building_name, count in data.items():
            try:
                building_type = BuildingType(building_name)
                self.buildings[building_type] = count
            except ValueError:
                # Unknown building type (from future version?)
                pass



