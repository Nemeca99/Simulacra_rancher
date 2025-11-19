"""
DRONE CLASS
Core data structure for all drones in the game
"""

import random
from dataclasses import dataclass, field
from typing import Optional, Dict, List, Any
from enum import Enum


class StatType(Enum):
    """The six core stats"""
    STR = "STR"  # Strength - Melee damage, carrying capacity
    DEX = "DEX"  # Dexterity - Speed, ranged damage, dodge
    CON = "CON"  # Constitution - HP, defense, survival
    INT = "INT"  # Intelligence - Magic damage, research speed
    WIS = "WIS"  # Wisdom - Healing power, magic defense
    CHA = "CHA"  # Charisma - Support abilities, AI personality strength


class DroneRarity(Enum):
    """Drone rarity tiers - affects base starting stats"""
    NORMAL = "normal"      # Common - 80% chance, 1x base stats (1/1/1/1/1/1)
    RARE = "rare"          # Uncommon - 10% chance, 2x base stats (2/2/2/2/2/2)
    MAGICAL = "magical"    # Rare - 5% chance, 3x base stats (3/3/3/3/3/3)
    LEGENDARY = "legendary"  # Legendary - 4% chance, 4x base stats (4/4/4/4/4/4)
    UNIQUE = "unique"      # Unique - 1% chance, 5x base stats (5/5/5/5/5/5)


@dataclass
class Drone:
    """
    A drone - your worker, defender, and companion
    
    Drones can die from:
    - System failure (cycles = 0)
    - Combat (HP reduced to 0 in raids)
    - Training accidents (random chance during training)
    - Breeding complications (offspring or template can die)
    - Consumption (predators eating smalls, or starving and leaving)
    
    Drones can be permanently injured from:
    - Training accidents (10-30% max HP debuff, stacks)
    - Breeding complications (10-30% max HP debuff, stacks)
    
    All deaths and injuries are PERMANENT - no respawns, no auto-healing of injuries!
    """
    
    # Identity
    id: str
    name: str
    
    # Rarity (for loot box drones)
    rarity: Optional[DroneRarity] = None  # None = wild/captured, otherwise from loot box
    
    # Unique drone system (anomalies from real-world entropy)
    is_unique: bool = False  # True if this is a Unique drone (1% from loot boxes)
    unique_id: Optional[str] = None  # Unique identifier (like Blizzard's name#1234 system)
    unique_passives: Optional[List[Dict]] = None  # Passive abilities (stored as dicts for serialization)
    
    # Core stats
    stats: Dict[str, int] = field(default_factory=dict)
    
    # Health
    hp: int = 100
    max_hp: int = 100
    
    # Job
    current_job: Optional[str] = None
    job_experience: int = 0
    
    # Equipment
    equipment: Optional[Any] = None  # DroneEquipment object (avoiding circular import)
    
    # Gathering inventory
    inventory: Dict[str, int] = field(default_factory=dict)  # {"cycles": 5, "bitcoins": 2, "silicon": 3}
    inventory_mode: str = "WAIT"  # "WAIT" or "AUTO_SELL"
    
    # State
    is_alive: bool = True
    is_wild: bool = False  # True for captured/bred med/large (cannot rename/train)
    injury_debuff: int = 0  # Max HP reduction from training injuries (removed via rest/hospital)
    
    # Restrictions based on size
    can_rename: bool = True   # Only smalls can be renamed
    can_train: bool = True    # Only smalls can train stats
    
    # Needs (for Tamagotchi features - Phase 2+)
    hunger: float = 100.0  # 0 = starving, 100 = full
    happiness: float = 100.0  # Affects productivity
    
    # Healing (passive regeneration)
    time_since_last_heal: float = 0.0
    
    # AI personality (for later)
    personality_seed: Optional[int] = None
    
    def __post_init__(self):
        """Initialize calculated values"""
        # If stats not provided, generate random
        if not self.stats:
            self.stats = self.generate_random_stats()
        
        # Calculate HP from CON if not set
        if self.hp == 100 and self.max_hp == 100:  # Defaults
            self.max_hp = self.calculate_max_hp()
            self.hp = self.max_hp
        
        # Generate personality seed if not set
        if self.personality_seed is None:
            self.personality_seed = random.randint(0, 999999)
    
    @staticmethod
    def generate_random_stats(base_stats: Optional[Dict[str, int]] = None, 
                             bonus_chance_percent: float = 0.0) -> Dict[str, int]:
        """
        Generate stats for a new drone
        
        Args:
            base_stats: Base starting values for each stat (default all 1)
            bonus_chance_percent: % chance for each stat to get +1 bonus
                                  100% = guaranteed +1, 200% = guaranteed +2, etc
        
        Returns:
            Final stat values
        """
        if base_stats is None:
            # Default: all stats start at 1
            base_stats = {stat.value: 1 for stat in StatType}
        
        stats = {}
        
        for stat in StatType:
            # Start with base value
            value = base_stats.get(stat.value, 1)
            
            # Apply % chance bonus
            if bonus_chance_percent > 0:
                # Guaranteed bonus (every 100% = +1)
                guaranteed_bonus = int(bonus_chance_percent // 100)
                value += guaranteed_bonus
                
                # Leftover chance (the remainder after 100%s)
                leftover_chance = bonus_chance_percent % 100
                if leftover_chance > 0:
                    # Roll against leftover %
                    if random.random() * 100 < leftover_chance:
                        value += 1
            
            stats[stat.value] = value
        
        return stats
    
    def calculate_max_hp(self) -> int:
        """
        Calculate max HP based on CON
        
        Formula: 10 + (CON × 10)
        CON 1 = 20 HP, CON 5 = 60 HP, CON 10 = 110 HP
        """
        con = self.stats.get('CON', 1)
        return 10 + (con * 10)
    
    def get_stat(self, stat: StatType) -> int:
        """Get a specific stat value"""
        return self.stats.get(stat.value, 0)
    
    def modify_stat(self, stat, amount: int):
        """
        Change a stat (from training, equipment, etc)
        
        Args:
            stat: StatType enum OR string stat name (e.g., "STR")
            amount: Amount to add/remove
        """
        # Handle both StatType enum and string
        if isinstance(stat, StatType):
            stat_name = stat.value
        else:
            stat_name = stat  # Already a string
        
        current = self.stats.get(stat_name, 0)
        self.stats[stat_name] = max(0, current + amount)
        
        # If CON changed, recalculate max HP
        if stat_name == "CON":
            old_max = self.max_hp
            self.max_hp = self.calculate_max_hp()
            
            # Adjust current HP proportionally
            if old_max > 0:
                hp_percent = self.hp / old_max
                self.hp = int(self.max_hp * hp_percent)
    
    def take_damage(self, amount: int) -> bool:
        """
        Apply damage to drone
        Returns: True if drone died, False if still alive
        """
        self.hp = max(0, self.hp - amount)
        
        if self.hp <= 0:
            self.is_alive = False
            return True  # Died
        
        return False  # Still alive
    
    def get_effective_max_hp(self) -> int:
        """
        Get effective max HP accounting for permanent injuries
        
        Returns:
            max_hp - injury_debuff (permanent injuries reduce max HP)
        """
        return max(1, self.max_hp - self.injury_debuff)  # At least 1 HP
    
    def heal(self, amount: float):
        """
        Restore HP (burst healing - instant)
        
        Used by: Potions, healing magic in combat
        Not affected by job - everyone heals equally from burst sources
        
        NOTE: Healing respects permanent injuries (can't heal above effective max HP)
        """
        if not self.is_alive:
            return  # Can't heal the dead
        
        effective_max = self.get_effective_max_hp()
        self.hp = int(min(effective_max, self.hp + amount))
    
    def passive_heal_tick(self, delta_time: float, 
                         healing_amount: float = 1.0,
                         healing_interval_worker: float = 5.0,
                         healing_interval_soldier: float = 2.5,
                         pulse_mult: float = 1.0):
        """
        Passive regeneration (sustain healing)
        
        Args:
            delta_time: Time since last update
            healing_amount: Base HP restored per tick (upgradeable)
            healing_interval_worker: Seconds between heals for workers (LOCKED at 5.0)
            healing_interval_soldier: Seconds between heals for soldiers (upgradeable)
            pulse_mult: Pulse phase healing multiplier (COOLDOWN/IDLE = 1.5)
        
        Workers: Always heal every 5 seconds
        Soldiers: Heal every 2.5 seconds (upgradeable to faster)
        Pulse: COOLDOWN/IDLE = +50% healing rate!
        """
        # Get effective max HP (accounts for permanent injuries)
        effective_max = self.get_effective_max_hp()
        
        if not self.is_alive or self.hp >= effective_max:
            return  # Dead or full HP (respecting injuries)
        
        # Determine healing interval based on job
        is_soldier = (self.current_job and self.current_job.lower() in ['defending', 'soldier', 'defense'])
        healing_interval = healing_interval_soldier if is_soldier else healing_interval_worker
        
        # Apply pulse multiplier to healing amount
        effective_healing = healing_amount * pulse_mult
        
        # Accumulate time
        self.time_since_last_heal += delta_time
        
        # Check if enough time has passed
        while self.time_since_last_heal >= healing_interval:
            # Heal (with pulse multiplier applied, respecting injury debuff)
            self.hp = int(min(effective_max, self.hp + effective_healing))
            self.time_since_last_heal -= healing_interval
            
            # Stop if full HP (effective max, accounting for injuries)
            if self.hp >= effective_max:
                self.time_since_last_heal = 0.0
                break
    
    def assign_job(self, job: str):
        """Assign drone to a job"""
        self.current_job = job
        self.job_experience = 0  # Reset XP when changing jobs
    
    def clear_job(self):
        """Remove drone from current job"""
        self.current_job = None
    
    def is_assigned(self) -> bool:
        """Check if drone has a job"""
        return self.current_job is not None
    
    def get_job_efficiency(self) -> float:
        """
        Calculate how efficient this drone is at their current job
        Based on relevant stats for that job type
        
        Each relevant stat adds +1% efficiency
        Base = 100%, can go higher with good stats
        
        Returns:
            Efficiency multiplier (1.0 = 100%, 1.1 = 110%)
        """
        if not self.current_job:
            return 1.0
        
        job = self.current_job.lower()
        
        # Gathering jobs (physical labor) - RTS-style resource extraction
        if job in ['gatherer_cycles', 'gatherer_bitcoins', 'gatherer_silicon']:
            # STR + CON (physical endurance)
            relevant_stats = self.stats.get('STR', 1) + self.stats.get('CON', 1)
            return 1.0 + (relevant_stats * 0.01)  # +1% per stat point
        
        # Data Broker (optimization)
        elif job == 'data_broker':
            # INT + CHA (smart networking)
            relevant_stats = self.stats.get('INT', 1) + self.stats.get('CHA', 1)
            return 1.0 + (relevant_stats * 0.01)
        
        # Defending (combat)
        elif job == 'defending':
            # STR + DEX + CON (all combat stats)
            relevant_stats = self.stats.get('STR', 1) + self.stats.get('DEX', 1) + self.stats.get('CON', 1)
            return 1.0 + (relevant_stats * 0.01)
        
        # Research (thinking)
        elif job == 'research':
            # INT + WIS (knowledge stats)
            relevant_stats = self.stats.get('INT', 1) + self.stats.get('WIS', 1)
            return 1.0 + (relevant_stats * 0.01)
        
        # Smith/Weaver/Alchemist (crafting - Phase 2)
        elif job in ['smith', 'weaver', 'alchemist']:
            # INT + DEX (precision crafting)
            relevant_stats = self.stats.get('INT', 1) + self.stats.get('DEX', 1)
            return 1.0 + (relevant_stats * 0.01)
        
        # Doctor (healing - Phase 2)
        elif job == 'doctor':
            # WIS + INT (medical knowledge)
            relevant_stats = self.stats.get('WIS', 1) + self.stats.get('INT', 1)
            return 1.0 + (relevant_stats * 0.01)
        
        # Default
        return 1.0
    
    def get_total_stat_value(self) -> int:
        """Get sum of all stats (for player value calculation)"""
        return sum(self.stats.values())
    
    def get_inventory_capacity(self) -> int:
        """Get inventory capacity based on equipment size"""
        if self.equipment is None:
            return 5  # Default Small
        return int(self.equipment.get_inventory_capacity())
    
    def get_inventory_used(self) -> int:
        """Get current inventory usage"""
        return sum(self.inventory.values())
    
    def is_inventory_full(self) -> bool:
        """Check if inventory is full"""
        return self.get_inventory_used() >= self.get_inventory_capacity()
    
    def add_to_inventory(self, resource: str, amount: int = 1) -> bool:
        """
        Add resource to inventory
        Returns True if added, False if full
        """
        if self.get_inventory_used() >= self.get_inventory_capacity():
            return False
        
        if resource not in self.inventory:
            self.inventory[resource] = 0
        self.inventory[resource] += amount
        return True
    
    def clear_inventory(self) -> Dict[str, int]:
        """Empty inventory and return contents"""
        contents = self.inventory.copy()
        self.inventory.clear()
        return contents
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for saving/displaying"""
        return {
            "id": self.id,
            "name": self.name,
            "rarity": self.rarity.value if self.rarity else None,
            "stats": self.stats,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "current_job": self.current_job,
            "job_experience": self.job_experience,
            "is_alive": self.is_alive,
            "is_wild": self.is_wild,
            "injury_debuff": self.injury_debuff,
            "can_rename": self.can_rename,
            "can_train": self.can_train,
            "hunger": self.hunger,
            "happiness": self.happiness,
            "personality_seed": self.personality_seed,
            "equipment": self.equipment.to_dict() if self.equipment else None,
            "inventory": self.inventory,
            "inventory_mode": self.inventory_mode,
            "is_unique": self.is_unique,
            "unique_id": self.unique_id,
            "unique_passives": self.unique_passives,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Drone':
        """Create Drone from dictionary (for loading)"""
        # Avoid circular import
        from .equipment import DroneEquipment
        
        equipment_data = data.get('equipment')
        equipment = DroneEquipment.from_dict(equipment_data) if equipment_data else None
        
        # Load rarity
        rarity_value = data.get('rarity')
        rarity = DroneRarity(rarity_value) if rarity_value else None
        
        return cls(
            id=data['id'],
            name=data['name'],
            rarity=rarity,
            stats=data.get('stats', {}),
            hp=data.get('hp', 100),
            max_hp=data.get('max_hp', 100),
            current_job=data.get('current_job'),
            job_experience=data.get('job_experience', 0),
            is_alive=data.get('is_alive', True),
            is_wild=data.get('is_wild', False),
            injury_debuff=data.get('injury_debuff', 0),
            can_rename=data.get('can_rename', True),
            can_train=data.get('can_train', True),
            hunger=data.get('hunger', 100.0),
            happiness=data.get('happiness', 100.0),
            personality_seed=data.get('personality_seed'),
            equipment=equipment,
            inventory=data.get('inventory', {}),
            inventory_mode=data.get('inventory_mode', 'WAIT'),
            is_unique=data.get('is_unique', False),
            unique_id=data.get('unique_id'),
            unique_passives=data.get('unique_passives'),
        )
    
    def get_display_name(self) -> str:
        """Get display name (with unique ID if unique, like name#1234)"""
        if self.is_unique and self.unique_id:
            return f"{self.name}#{self.unique_id}"
        return self.name
    
    def __str__(self) -> str:
        """String representation for display"""
        status = "ALIVE" if self.is_alive else "DEAD"
        job = self.current_job or "IDLE"
        display_name = self.get_display_name()
        unique_tag = " [UNIQUE]" if self.is_unique else ""
        return f"{display_name}{unique_tag} [{status}] HP:{self.hp}/{self.max_hp} Job:{job}"


# Helper function for creating new drones
def create_random_drone(name: str) -> Drone:
    """Create a drone with random stats"""
    return Drone(
        id=f"drone_{random.randint(100000, 999999)}",
        name=name
    )

