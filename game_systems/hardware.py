"""
HARDWARE ASSEMBLY SYSTEM
Allows assembling Medium/Large drones from parts

Core Mechanics:
- Small drone (head) + Torso + Arms + Legs = Med/Large drone
- Head provides base stats (from small drone)
- Body parts add stat bonuses to head's base stats
- Small drone is CONSUMED (becomes the head permanently)
- Assembly costs time and resources based on tier
- Higher tier parts = more cost, more time, better stats
"""

from dataclasses import dataclass
from typing import Optional, Dict, List
from enum import Enum
import random

from .equipment import DroneSize, ItemTier, Limb, LimbStats, create_basic_limb, DroneEquipment
from .drone import Drone, DroneRarity
from .capture import LimbLoot


class AssemblySize(Enum):
    """Target size for assembly"""
    MEDIUM = "medium"
    LARGE = "large"


@dataclass
class HardwareAssembly:
    """Represents an active hardware assembly"""
    head_drone_id: str  # Small drone being used as head
    torso_limb: Limb    # Torso part
    arms_limb: Limb     # Arms part
    legs_limb: Optional[Limb] = None  # Legs part (only for large)
    target_size: AssemblySize = AssemblySize.MEDIUM
    time_remaining: float = 0.0  # Time left to complete
    total_time: float = 0.0      # Total assembly time
    cycles_cost: float = 0.0     # Cycles required
    bitcoins_cost: float = 0.0   # Bitcoins required
    is_complete: bool = False


class HardwareManager:
    """Manages hardware assembly of drones"""
    
    def __init__(self):
        self.active_assemblies: List[HardwareAssembly] = []
        
        # Base assembly time (seconds)
        self.base_time_medium = 300.0  # 5 minutes for medium
        self.base_time_large = 600.0   # 10 minutes for large
        
        # Time multiplier per tier (higher tier = longer)
        self.tier_time_multipliers = {
            ItemTier.BASIC: 1.0,
            ItemTier.STANDARD: 1.5,
            ItemTier.ADVANCED: 2.0,
            ItemTier.LEGENDARY: 3.0,
        }
        
        # Base costs (cycles and bitcoins)
        self.base_cycles_cost = 100.0
        self.base_bitcoins_cost = 10.0
        
        # Cost multipliers per tier
        self.tier_cost_multipliers = {
            ItemTier.BASIC: 1.0,
            ItemTier.STANDARD: 2.0,
            ItemTier.ADVANCED: 4.0,
            ItemTier.LEGENDARY: 8.0,
        }
    
    def calculate_assembly_cost(self, head_drone: Drone, torso_limb: Limb, 
                               arms_limb: Limb, legs_limb: Optional[Limb] = None) -> Dict[str, float]:
        """
        Calculate assembly cost and time based on parts
        
        Args:
            head_drone: Small drone being used as head
            torso_limb: Torso part
            arms_limb: Arms part
            legs_limb: Legs part (optional, for large)
        
        Returns:
            Dict with 'cycles', 'bitcoins', 'time'
        """
        # Get highest tier (determines cost/time)
        tiers = [head_drone.equipment.torso.tier if head_drone.equipment and head_drone.equipment.torso else ItemTier.BASIC,
                 torso_limb.tier, arms_limb.tier]
        if legs_limb:
            tiers.append(legs_limb.tier)
        
        max_tier = max(tiers, key=lambda t: t.value if isinstance(t, ItemTier) else ItemTier.BASIC)
        
        # Calculate time
        base_time = self.base_time_large if legs_limb else self.base_time_medium
        tier_mult = self.tier_time_multipliers.get(max_tier, 1.0)
        total_time = base_time * tier_mult
        
        # Calculate costs
        tier_cost_mult = self.tier_cost_multipliers.get(max_tier, 1.0)
        cycles_cost = self.base_cycles_cost * tier_cost_mult
        bitcoins_cost = self.base_bitcoins_cost * tier_cost_mult
        
        # Add head tier cost (head rarity/tier affects cost)
        if head_drone.rarity:
            rarity_mult = {
                DroneRarity.NORMAL: 1.0,
                DroneRarity.RARE: 1.5,
                DroneRarity.MAGICAL: 2.0,
                DroneRarity.LEGENDARY: 3.0,
                DroneRarity.UNIQUE: 5.0,
            }.get(head_drone.rarity, 1.0)
            cycles_cost *= rarity_mult
            bitcoins_cost *= rarity_mult
        
        return {
            'cycles': cycles_cost,
            'bitcoins': bitcoins_cost,
            'time': total_time,
        }
    
    def limb_loot_to_limb(self, limb_loot: LimbLoot) -> Limb:
        """Convert LimbLoot to Limb object"""
        from .equipment import ItemTier, DroneSize, LimbStats
        
        # Convert tier string to enum
        tier_map = {
            "basic": ItemTier.BASIC,
            "standard": ItemTier.STANDARD,
            "advanced": ItemTier.ADVANCED,
            "legendary": ItemTier.LEGENDARY,
        }
        tier = tier_map.get(limb_loot.tier, ItemTier.BASIC)
        
        # Convert size string to enum
        size_map = {
            "small": DroneSize.SMALL,
            "medium": DroneSize.MEDIUM,
            "large": DroneSize.LARGE,
        }
        size = size_map.get(limb_loot.size, DroneSize.SMALL)
        
        # Create limb with appropriate stats based on tier
        limb = create_basic_limb(limb_loot.limb_type, size)
        # Update tier if needed (create_basic_limb creates BASIC, so upgrade if needed)
        if tier != ItemTier.BASIC:
            # For now, just update the tier - stats are already set by create_basic_limb
            # In a full implementation, we'd recalculate stats based on tier
            limb.tier = tier
        
        return limb
    
    def can_assemble(self, head_drone: Drone, torso_limb: Limb, arms_limb: Limb,
                    legs_limb: Optional[Limb] = None, available_cycles: float = 0.0,
                    available_bitcoins: float = 0.0) -> tuple[bool, Optional[str]]:
        """
        Check if assembly is possible
        
        Returns:
            (can_assemble, error_message)
        """
        # Check head is small
        if not head_drone.equipment or not head_drone.equipment.torso:
            return False, "Head drone has no equipment"
        
        head_size = head_drone.equipment.torso.size.value
        if head_size != "small":
            return False, "Head must be a small drone"
        
        # Check head is alive
        if not head_drone.is_alive:
            return False, "Head drone must be alive"
        
        # Check size consistency
        torso_size = torso_limb.size.value
        arms_size = arms_limb.size.value
        
        if torso_size != arms_size:
            return False, "Torso and arms must be same size"
        
        if legs_limb:
            legs_size = legs_limb.size.value
            if legs_size != torso_size:
                return False, "All parts must be same size"
            
            if legs_size != "large":
                return False, "Legs can only be used for large drones"
        else:
            if torso_size != "medium":
                return False, "Medium drones don't need legs"
        
        # Check costs
        costs = self.calculate_assembly_cost(head_drone, torso_limb, arms_limb, legs_limb)
        if available_cycles < costs['cycles']:
            return False, f"Not enough cycles (need {costs['cycles']:.1f})"
        if available_bitcoins < costs['bitcoins']:
            return False, f"Not enough bitcoins (need {costs['bitcoins']:.1f})"
        
        return True, None
    
    def start_assembly(self, head_drone: Drone, torso_limb: Limb, arms_limb: Limb,
                      legs_limb: Optional[Limb] = None, available_cycles: float = 0.0,
                      available_bitcoins: float = 0.0) -> tuple[bool, Optional[str], Optional[HardwareAssembly]]:
        """
        Start a hardware assembly
        
        Returns:
            (success, error_message, assembly)
        """
        can_assemble, error = self.can_assemble(head_drone, torso_limb, arms_limb, legs_limb,
                                                available_cycles, available_bitcoins)
        if not can_assemble:
            return False, error, None
        
        # Calculate costs
        costs = self.calculate_assembly_cost(head_drone, torso_limb, arms_limb, legs_limb)
        
        # Determine target size
        target_size = AssemblySize.LARGE if legs_limb else AssemblySize.MEDIUM
        
        # Create assembly
        assembly = HardwareAssembly(
            head_drone_id=head_drone.id,
            torso_limb=torso_limb,
            arms_limb=arms_limb,
            legs_limb=legs_limb,
            target_size=target_size,
            time_remaining=costs['time'],
            total_time=costs['time'],
            cycles_cost=costs['cycles'],
            bitcoins_cost=costs['bitcoins'],
        )
        
        self.active_assemblies.append(assembly)
        
        return True, None, assembly
    
    def update_assemblies(self, delta_time: float) -> List[Dict]:
        """
        Update active assemblies
        
        Returns:
            List of completed assemblies (with drone data)
        """
        completed = []
        
        for assembly in self.active_assemblies[:]:  # Copy list to avoid modification during iteration
            if assembly.is_complete:
                continue
            
            assembly.time_remaining -= delta_time
            
            if assembly.time_remaining <= 0:
                assembly.is_complete = True
                completed.append({
                    'assembly': assembly,
                    'head_drone_id': assembly.head_drone_id,
                    'torso_limb': assembly.torso_limb,
                    'arms_limb': assembly.arms_limb,
                    'legs_limb': assembly.legs_limb,
                    'target_size': assembly.target_size,
                })
        
        # Remove completed assemblies
        self.active_assemblies = [a for a in self.active_assemblies if not a.is_complete]
        
        return completed
    
    def cancel_assembly(self, head_drone_id: str) -> bool:
        """Cancel an active assembly"""
        for i, assembly in enumerate(self.active_assemblies):
            if assembly.head_drone_id == head_drone_id:
                self.active_assemblies.pop(i)
                return True
        return False
    
    def get_assembly_by_head_id(self, head_drone_id: str) -> Optional[HardwareAssembly]:
        """Get active assembly for a head drone"""
        for assembly in self.active_assemblies:
            if assembly.head_drone_id == head_drone_id:
                return assembly
        return None

