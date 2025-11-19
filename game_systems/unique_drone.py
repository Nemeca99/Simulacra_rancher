"""
UNIQUE DRONE SYSTEM
Anomalies generated from real-world entropy - truly one-of-a-kind drones

Each Unique drone:
- Has a unique ID (like Blizzard's name#1234 system)
- Has passive abilities that excel in specific areas
- Can be placed in Unique Slots to buff nearby drones
- Gets a choice on death: Recycle (10x value) or Memorialize (permanent record)
- Has a personal history file tracking their complete life story

Unique is a TRAIT, not a class - it's an anomaly flag embedded into Small drones.
All Uniques start as Small. They can inherit the trait through breeding (50% chance).
"""

import random
import time
import hashlib
import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any, TYPE_CHECKING
from enum import Enum

if TYPE_CHECKING:
    from .drone import Drone

from .unique_history import UniqueHistory, HistoryEventType


class UniqueSlotArea(Enum):
    """Areas where Unique drones can be placed"""
    DEFENSE = "defense"          # Buffs defenders (attack/defense)
    TRAINING = "training"        # Buffs trainers (training speed)
    GRAVEYARD = "graveyard"      # Buffs gatherers (harvest rate)
    RESEARCH = "research"        # Buffs researchers (research speed)
    CRAFTING = "crafting"        # Buffs crafters (crafting speed)
    BREEDING = "breeding"        # Buffs breeding (success rate)


class PassiveAbilityType(Enum):
    """Types of passive abilities Unique drones can have"""
    # Defense area passives
    DEFENSE_ATTACK_BOOST = "defense_attack_boost"      # +X% attack for defenders
    DEFENSE_DEFENSE_BOOST = "defense_defense_boost"    # +X% defense for defenders
    DEFENSE_HP_BOOST = "defense_hp_boost"              # +X% HP for defenders
    
    # Training area passives
    TRAINING_SPEED_BOOST = "training_speed_boost"      # +X% training speed
    TRAINING_SAFETY_BOOST = "training_safety_boost"    # -X% injury/death chance
    
    # Graveyard area passives
    HARVEST_RATE_BOOST = "harvest_rate_boost"          # +X% harvest rate
    HARVEST_YIELD_BOOST = "harvest_yield_boost"        # +X% life material yield
    
    # Research area passives
    RESEARCH_SPEED_BOOST = "research_speed_boost"      # +X% research speed
    RESEARCH_COST_REDUCTION = "research_cost_reduction"  # -X% research cost
    
    # Crafting area passives
    CRAFTING_SPEED_BOOST = "crafting_speed_boost"      # +X% crafting speed
    CRAFTING_QUALITY_BOOST = "crafting_quality_boost"  # +X% chance for better items
    
    # Breeding area passives
    BREEDING_SUCCESS_BOOST = "breeding_success_boost"  # +X% breeding success
    BREEDING_SAFETY_BOOST = "breeding_safety_boost"    # -X% injury/death chance


@dataclass
class PassiveAbility:
    """A single passive ability for a Unique drone"""
    ability_type: PassiveAbilityType
    value: float  # Percentage boost (e.g., 15.0 = +15%)
    area: UniqueSlotArea  # Which area this passive affects


@dataclass
class UniqueSlot:
    """A slot where a Unique drone can be placed"""
    area: UniqueSlotArea
    unique_drone_id: Optional[str] = None  # ID of Unique drone placed here (None if empty)
    
    def is_occupied(self) -> bool:
        """Check if slot has a Unique drone"""
        return self.unique_drone_id is not None


@dataclass
class MemorializedUnique:
    """Record of a memorialized Unique drone"""
    unique_id: str
    name: str
    passive_abilities: List[Dict]  # List of passive ability dicts
    stats_at_death: Dict[str, int]
    date_acquired: float  # Unix timestamp
    date_died: float  # Unix timestamp
    cause_of_death: str  # "combat", "training", "breeding", "consumption", "system_failure", etc.
    history: Optional[Dict[str, Any]] = None  # Full history file (as dict for serialization)


class UniqueDroneManager:
    """Manages Unique drone generation, passives, slots, and history"""
    
    def __init__(self, history_log_dir: str = "data/unique_history"):
        # Unique slot areas (one slot per area)
        self.unique_slots: Dict[UniqueSlotArea, UniqueSlot] = {
            area: UniqueSlot(area=area) for area in UniqueSlotArea
        }
        
        # Memorial list (permanent records)
        self.memorialized_uniques: List[MemorializedUnique] = []
        
        # History storage (in-memory cache, backed by log files)
        self.unique_histories: Dict[str, UniqueHistory] = {}  # unique_id -> UniqueHistory
        
        # History log directory (separate log file per Unique)
        self.history_log_dir = Path(history_log_dir)
        self.history_log_dir.mkdir(parents=True, exist_ok=True)
        
        # Passive ability pool (large pool, mix and match)
        # Each ability has a base value range and associated area
        self.passive_pool: List[Tuple[PassiveAbilityType, Tuple[float, float], UniqueSlotArea]] = [
            # Defense passives
            (PassiveAbilityType.DEFENSE_ATTACK_BOOST, (10.0, 25.0), UniqueSlotArea.DEFENSE),
            (PassiveAbilityType.DEFENSE_DEFENSE_BOOST, (10.0, 25.0), UniqueSlotArea.DEFENSE),
            (PassiveAbilityType.DEFENSE_HP_BOOST, (15.0, 30.0), UniqueSlotArea.DEFENSE),
            
            # Training passives
            (PassiveAbilityType.TRAINING_SPEED_BOOST, (15.0, 30.0), UniqueSlotArea.TRAINING),
            (PassiveAbilityType.TRAINING_SAFETY_BOOST, (5.0, 15.0), UniqueSlotArea.TRAINING),
            
            # Graveyard passives
            (PassiveAbilityType.HARVEST_RATE_BOOST, (15.0, 30.0), UniqueSlotArea.GRAVEYARD),
            (PassiveAbilityType.HARVEST_YIELD_BOOST, (10.0, 20.0), UniqueSlotArea.GRAVEYARD),
            
            # Research passives
            (PassiveAbilityType.RESEARCH_SPEED_BOOST, (15.0, 30.0), UniqueSlotArea.RESEARCH),
            (PassiveAbilityType.RESEARCH_COST_REDUCTION, (5.0, 15.0), UniqueSlotArea.RESEARCH),
            
            # Crafting passives
            (PassiveAbilityType.CRAFTING_SPEED_BOOST, (15.0, 30.0), UniqueSlotArea.CRAFTING),
            (PassiveAbilityType.CRAFTING_QUALITY_BOOST, (5.0, 15.0), UniqueSlotArea.CRAFTING),
            
            # Breeding passives
            (PassiveAbilityType.BREEDING_SUCCESS_BOOST, (10.0, 20.0), UniqueSlotArea.BREEDING),
            (PassiveAbilityType.BREEDING_SAFETY_BOOST, (5.0, 15.0), UniqueSlotArea.BREEDING),
        ]
    
    def generate_unique_id(self, name: str) -> str:
        """
        Generate a unique ID from real-world entropy
        
        Uses: clock time, UNIX timestamp, random bytes
        Format: 4-digit number (like Blizzard's #1234)
        """
        # Combine entropy sources
        entropy_string = f"{name}_{time.time()}_{time.perf_counter()}_{random.getrandbits(64)}"
        
        # Hash to get deterministic but unique value
        hash_obj = hashlib.sha256(entropy_string.encode())
        hash_int = int(hash_obj.hexdigest()[:8], 16)  # First 8 hex chars as int
        
        # Convert to 4-digit number (0000-9999)
        unique_num = hash_int % 10000
        
        return f"{unique_num:04d}"  # Format as 4 digits with leading zeros
    
    def generate_passive_abilities(self, unique_id: str, num_passives: int = 2) -> List[PassiveAbility]:
        """
        Generate passive abilities for a Unique drone
        
        Uses unique_id as seed for deterministic generation
        Mixes and matches from the passive pool
        
        Args:
            unique_id: The Unique's ID (used as seed)
            num_passives: Number of passives to generate (default 2)
        
        Returns:
            List of PassiveAbility objects
        """
        # Use unique_id as seed for deterministic generation
        seed = int(unique_id) if unique_id.isdigit() else hash(unique_id) % (2**32)
        rng = random.Random(seed)
        
        # Select random passives from pool
        selected = rng.sample(self.passive_pool, min(num_passives, len(self.passive_pool)))
        
        abilities = []
        for ability_type, value_range, area in selected:
            # Random value within range
            value = rng.uniform(value_range[0], value_range[1])
            abilities.append(PassiveAbility(
                ability_type=ability_type,
                value=value,
                area=area
            ))
        
        return abilities
    
    def place_unique_in_slot(self, unique_drone_id: str, area: UniqueSlotArea) -> bool:
        """
        Place a Unique drone in a slot
        
        Args:
            unique_drone_id: ID of the Unique drone
            area: Area to place in
        
        Returns:
            True if placed successfully, False if slot occupied
        """
        slot = self.unique_slots[area]
        
        if slot.is_occupied():
            return False  # Slot already occupied
        
        slot.unique_drone_id = unique_drone_id
        return True
    
    def remove_unique_from_slot(self, area: UniqueSlotArea) -> Optional[str]:
        """
        Remove Unique drone from a slot
        
        Args:
            area: Area to remove from
        
        Returns:
            ID of removed drone, or None if slot was empty
        """
        slot = self.unique_slots[area]
        drone_id = slot.unique_drone_id
        slot.unique_drone_id = None
        return drone_id
    
    def get_slot_bonuses(self, area: UniqueSlotArea, unique_drone_passives: Dict[str, List[PassiveAbility]], drone_id_to_unique_id: Optional[Dict[str, str]] = None) -> Dict[str, float]:
        """
        Get bonuses from Unique drone in a slot
        
        Args:
            area: Area to check
            unique_drone_passives: Dict mapping unique_id (name#1234) -> list of PassiveAbility
            drone_id_to_unique_id: Optional dict mapping drone.id -> unique_id (for lookup)
        
        Returns:
            Dict of bonus types -> values (e.g., {"attack_boost": 15.0})
        """
        slot = self.unique_slots[area]
        
        if not slot.is_occupied():
            return {}  # No Unique in slot
        
        # Slot stores drone.id, but passives dict is keyed by unique_id
        drone_id = slot.unique_drone_id
        if drone_id is None:
            return {}
        unique_id = drone_id_to_unique_id.get(drone_id, drone_id) if drone_id_to_unique_id else drone_id
        
        if unique_id not in unique_drone_passives:
            return {}  # No passives found
        
        # Map passive type to bonus key (O(1) lookup instead of long if/elif chain)
        PASSIVE_TO_BONUS_KEY = {
            PassiveAbilityType.DEFENSE_ATTACK_BOOST: "attack_boost",
            PassiveAbilityType.DEFENSE_DEFENSE_BOOST: "defense_boost",
            PassiveAbilityType.DEFENSE_HP_BOOST: "hp_boost",
            PassiveAbilityType.TRAINING_SPEED_BOOST: "training_speed_boost",
            PassiveAbilityType.TRAINING_SAFETY_BOOST: "training_safety_boost",
            PassiveAbilityType.HARVEST_RATE_BOOST: "harvest_rate_boost",
            PassiveAbilityType.HARVEST_YIELD_BOOST: "harvest_yield_boost",
            PassiveAbilityType.RESEARCH_SPEED_BOOST: "research_speed_boost",
            PassiveAbilityType.RESEARCH_COST_REDUCTION: "research_cost_reduction",
            PassiveAbilityType.CRAFTING_SPEED_BOOST: "crafting_speed_boost",
            PassiveAbilityType.CRAFTING_QUALITY_BOOST: "crafting_quality_boost",
            PassiveAbilityType.BREEDING_SUCCESS_BOOST: "breeding_success_boost",
            PassiveAbilityType.BREEDING_SAFETY_BOOST: "breeding_safety_boost",
        }
        
        bonuses = {}
        for passive in unique_drone_passives[unique_id]:
            if passive.area == area:
                bonus_key = PASSIVE_TO_BONUS_KEY.get(passive.ability_type)
                if bonus_key:
                    bonuses[bonus_key] = passive.value
        
        return bonuses
    
    def memorialize_unique(self, unique_drone: "Drone", cause_of_death: str, scrap_value: float) -> None:
        """
        Add a Unique drone to the memorial list
        
        Args:
            unique_drone: The Unique drone that died
            cause_of_death: How they died ("combat", "training", etc.)
            scrap_value: Final scrap value when they died
        """
        # Get passives
        passives: List[Dict[str, Any]] = []
        if unique_drone.unique_passives:
            passives = unique_drone.unique_passives
        
        if unique_drone.unique_id is None:
            return  # Can't memorialize a non-unique drone
        
        # Get history and record death
        history = self.get_history(unique_drone.unique_id)
        if history:
            history.record_death(cause_of_death, unique_drone.stats.copy(), scrap_value)
            # Save updated history
            self._save_history_to_file(history)
        
        # Get birth timestamp from history
        date_acquired = history.birth_timestamp if history else time.time()
        
        memorial = MemorializedUnique(
            unique_id=unique_drone.unique_id,
            name=unique_drone.name,
            passive_abilities=passives,
            stats_at_death=unique_drone.stats.copy(),
            date_acquired=date_acquired,
            date_died=time.time(),
            cause_of_death=cause_of_death,
            history=history.to_dict() if history else None  # Include full history
        )
        
        self.memorialized_uniques.append(memorial)
    
    def get_memorial_count(self) -> int:
        """Get number of memorialized Uniques"""
        return len(self.memorialized_uniques)
    
    # ===== HISTORY SYSTEM METHODS =====
    
    def create_history(self, unique_id: str, name: str, birth_stats: Dict[str, int]) -> UniqueHistory:
        """
        Create a new history file for a Unique drone
        
        Args:
            unique_id: Unique identifier
            name: Drone name
            birth_stats: Stats at birth
        
        Returns:
            New UniqueHistory object
        """
        history = UniqueHistory(
            unique_id=unique_id,
            name=name,
            birth_timestamp=0.0,  # Will be set by record_birth
            birth_stats={}
        )
        history.record_birth(birth_stats)
        
        # Store in cache
        self.unique_histories[unique_id] = history
        
        # Save to log file
        self._save_history_to_file(history)
        
        return history
    
    def get_history(self, unique_id: str) -> Optional[UniqueHistory]:
        """Get history for a Unique drone (loads from file if not in cache)"""
        if unique_id in self.unique_histories:
            return self.unique_histories[unique_id]
        
        # Try to load from file
        history = self._load_history_from_file(unique_id)
        if history:
            self.unique_histories[unique_id] = history
            return history
        
        return None
    
    def update_history_time(self, unique_id: str, delta_time: float):
        """Update time alive for a Unique drone (called each game tick)"""
        history = self.get_history(unique_id)
        if history:
            history.update_time_alive(delta_time)
    
    def _save_history_to_file(self, history: UniqueHistory):
        """Save history to separate log file"""
        log_file = self.history_log_dir / f"{history.unique_id}.json"
        with open(log_file, 'w') as f:
            json.dump(history.to_dict(), f, indent=2)
    
    def _load_history_from_file(self, unique_id: str) -> Optional[UniqueHistory]:
        """Load history from log file"""
        log_file = self.history_log_dir / f"{unique_id}.json"
        if not log_file.exists():
            return None
        
        try:
            with open(log_file, 'r') as f:
                data = json.load(f)
                return UniqueHistory.from_dict(data)
        except (json.JSONDecodeError, KeyError, ValueError):
            return None
    
    def copy_history_for_inheritance(self, from_unique_id: str, to_unique_id: str, to_name: str) -> Optional[UniqueHistory]:
        """
        Copy history when Unique trait is inherited through breeding
        
        Args:
            from_unique_id: ID of Unique that is being consumed (the small)
            to_unique_id: ID of new drone inheriting the trait (the offspring)
            to_name: Name of new drone
        
        Returns:
            New history with inherited trait, or None if source history not found
        """
        source_history = self.get_history(from_unique_id)
        if not source_history:
            return None
        
        # Create new history for offspring
        new_history = UniqueHistory(
            unique_id=to_unique_id,
            name=to_name,
            birth_timestamp=time.time(),
            birth_stats=source_history.birth_stats.copy(),  # Inherit birth stats
            total_time_alive=0.0,  # New drone, fresh start
            lifespan_counter=0,
            events=[],
            jobs_performed=[],
            combat_count=0,
            combat_victories=0,
            combat_defeats=0,
            injuries_taken=0,
            training_sessions=0,
            breeding_attempts=0,
            breeding_successes=0,
            upgrade_attempts=0,
            trait_transfers=source_history.trait_transfers + 1,  # Increment transfer count
        )
        
        # Record inheritance event
        new_history.record_trait_inheritance(
            from_unique_id=from_unique_id,
            from_name=source_history.name,
            metadata={
                "source_total_time_alive": source_history.total_time_alive,
                "source_lifespan_counter": source_history.lifespan_counter,
                "source_combat_count": source_history.combat_count,
                "source_training_sessions": source_history.training_sessions,
            }
        )
        
        # Store in cache and save to file
        self.unique_histories[to_unique_id] = new_history
        self._save_history_to_file(new_history)
        
        return new_history

