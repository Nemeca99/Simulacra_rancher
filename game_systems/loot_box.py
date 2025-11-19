"""
LOOT BOX SYSTEM
Replaces direct drone purchase with gacha-style loot boxes

Each loot box costs 100 cycles and contains:
- 1 drone (guaranteed, rarity-based stats)
- 2 random items from loot pool (silicon, bitcoins, items, etc.)
"""

import random
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple, TYPE_CHECKING
from enum import Enum

from .drone import DroneRarity
from .equipment import Limb, ItemTier

if TYPE_CHECKING:
    from .drone import Drone


class LootType(Enum):
    """Types of loot that can drop from boxes"""
    CYCLES_PRODUCTION = "cycles_production"  # 10-15s of cycle production
    BITCOINS_PRODUCTION = "bitcoins_production"  # 10-15s of bitcoin production
    SILICON_PRODUCTION = "silicon_production"  # 10-15s of silicon production
    RESEARCH_SPEED = "research_speed"  # Research speed boost (10-15s)
    TRAINING_SPEED = "training_speed"  # Training speed boost (10-15s)
    LIMB = "limb"  # Crafted equipment item


@dataclass
class LootItem:
    """A single item from a loot box"""
    loot_type: LootType
    duration: float = 10.0  # Duration in seconds (for time-based bonuses)
    limb: Optional[Limb] = None  # For equipment items
    rarity: Optional[str] = None  # For display purposes


@dataclass
class LootBoxResult:
    """Result of opening a loot box"""
    drone: "Drone"  # The guaranteed drone
    loot_items: List[LootItem]  # The 2 random items
    box_cost: float = 100.0


class LootBoxManager:
    """Manages loot box opening and loot pools"""
    
    def __init__(self):
        # Rarity drop rates (must sum to 100%)
        self.rarity_rates = {
            DroneRarity.NORMAL: 80.0,      # 80%
            DroneRarity.RARE: 10.0,        # 10%
            DroneRarity.MAGICAL: 5.0,      # 5%
            DroneRarity.LEGENDARY: 4.0,    # 4%
            DroneRarity.UNIQUE: 1.0,       # 1%
        }
        
        # Rarity stat multipliers (base stats multiplier)
        self.rarity_stat_multipliers = {
            DroneRarity.NORMAL: 1,      # 1x = 1/1/1/1/1/1
            DroneRarity.RARE: 2,        # 2x = 2/2/2/2/2/2
            DroneRarity.MAGICAL: 3,     # 3x = 3/3/3/3/3/3
            DroneRarity.LEGENDARY: 4,   # 4x = 4/4/4/4/4/4
            DroneRarity.UNIQUE: 5,      # 5x = 5/5/5/5/5/5
        }
        
        # Rarity consumption multipliers (DOWNSIDE - higher rarity = higher cost!)
        # Normal: 1.0x (base cost)
        # Rare: 1.2x (+20% cycles)
        # Magical: 1.5x (+50% cycles)
        # Legendary: 2.0x (+100% cycles)
        # Unique: 3.0x (+200% cycles - VERY expensive!)
        self.rarity_consumption_multipliers = {
            DroneRarity.NORMAL: 1.0,      # Base cost
            DroneRarity.RARE: 1.2,        # +20% cycles
            DroneRarity.MAGICAL: 1.5,     # +50% cycles
            DroneRarity.LEGENDARY: 2.0,   # +100% cycles
            DroneRarity.UNIQUE: 3.0,      # +200% cycles (TRIPLE cost!)
        }
        
        # Loot pool weights (relative chances)
        self.loot_pool_weights = {
            LootType.CYCLES_PRODUCTION: 25.0,      # 25% chance
            LootType.BITCOINS_PRODUCTION: 20.0,    # 20% chance
            LootType.SILICON_PRODUCTION: 20.0,     # 20% chance
            LootType.RESEARCH_SPEED: 15.0,         # 15% chance
            LootType.TRAINING_SPEED: 15.0,         # 15% chance
            LootType.LIMB: 5.0,                    # 5% chance (equipment - rarer!)
        }
        
        # Loot durations (ranges in seconds)
        self.loot_durations = {
            LootType.CYCLES_PRODUCTION: (10.0, 15.0),      # 10-15s of production
            LootType.BITCOINS_PRODUCTION: (10.0, 15.0),    # 10-15s of production
            LootType.SILICON_PRODUCTION: (10.0, 15.0),     # 10-15s of production
            LootType.RESEARCH_SPEED: (10.0, 15.0),         # 10-15s speed boost
            LootType.TRAINING_SPEED: (10.0, 15.0),         # 10-15s speed boost
            LootType.LIMB: (0.0, 0.0),                     # Not applicable
        }
    
    def roll_rarity(self) -> DroneRarity:
        """
        Roll for drone rarity based on drop rates
        
        Returns:
            The rolled rarity tier
        """
        roll = random.random() * 100.0
        cumulative = 0.0
        
        for rarity, rate in self.rarity_rates.items():
            cumulative += rate
            if roll <= cumulative:
                return DroneRarity(rarity.value) if isinstance(rarity, DroneRarity) else rarity
        
        # Fallback (should never happen if rates sum to 100)
        return DroneRarity.NORMAL
    
    def get_stat_multiplier(self, rarity: DroneRarity) -> int:
        """Get base stat multiplier for a rarity tier"""
        return int(self.rarity_stat_multipliers.get(rarity, 1))
    
    def get_consumption_multiplier(self, rarity: Optional[DroneRarity]) -> float:
        """
        Get cycle consumption multiplier for a rarity tier (DOWNSIDE!)
        
        Higher rarity = stronger stats BUT higher maintenance cost
        
        Args:
            rarity: Drone rarity (None = wild/captured = 1.0x)
        
        Returns:
            Consumption multiplier (1.0 = normal, 3.0 = triple cost)
        """
        if rarity is None:
            return 1.0  # Wild/captured drones have normal consumption
        return float(self.rarity_consumption_multipliers.get(rarity, 1.0))
    
    def roll_loot_item(self) -> LootItem:
        """
        Roll for a single random loot item from the pool
        
        Returns:
            A LootItem with type and duration (for time-based bonuses)
        """
        # Weighted random selection
        total_weight = sum(self.loot_pool_weights.values())
        roll = random.random() * total_weight
        
        cumulative = 0.0
        selected_type = LootType.CYCLES_PRODUCTION  # Default
        
        for loot_type, weight in self.loot_pool_weights.items():
            cumulative += weight
            if roll <= cumulative:
                selected_type = loot_type
                break
        
        # Determine duration/limb
        if selected_type == LootType.LIMB:
            # Generate a random basic limb (for now - can expand later)
            from .equipment import create_basic_limb, DroneSize, ItemTier
            
            # Random limb type and size
            limb_types = ["head", "torso", "arms", "legs"]
            sizes = [DroneSize.SMALL, DroneSize.MEDIUM, DroneSize.LARGE]
            
            limb_type = random.choice(limb_types)
            size = random.choice(sizes)
            limb = create_basic_limb(limb_type, size)
            
            return LootItem(
                loot_type=selected_type,
                duration=0.0,  # Not applicable for limbs
                limb=limb,
                rarity="basic"
            )
        else:
            # Time-based bonus loot
            min_duration, max_duration = self.loot_durations[selected_type]
            duration = random.uniform(min_duration, max_duration)
            
            return LootItem(
                loot_type=selected_type,
                duration=duration
            )
    
    def open_loot_box(self) -> Dict:
        """
        Open a loot box and generate contents
        
        NOTE: Research bonuses do NOT apply to loot box drones!
        Loot boxes are separate from the prestige system.
        
        Returns:
            Dict with 'rarity', 'base_stats', and 'loot_items'
        """
        # Roll rarity
        rarity = self.roll_rarity()
        
        # Calculate base stats (rarity multiplier ONLY - no research bonuses!)
        stat_multiplier = self.get_stat_multiplier(rarity)
        base_stats = {
            stat: stat_multiplier for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']
        }
        
        # Roll 2 random loot items
        loot_items = [self.roll_loot_item() for _ in range(2)]
        
        # Create drone (will be created by game_state with these stats)
        # We return the stats and rarity, game_state creates the drone
        return {
            "rarity": rarity,
            "base_stats": base_stats,
            "loot_items": loot_items,
        }

