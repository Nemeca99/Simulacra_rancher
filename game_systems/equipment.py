"""
EQUIPMENT SYSTEM - Limbs and Size Classes
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Dict


class ItemTier(Enum):
    """Quality tiers for equipment (digital components)"""
    BASIC = "basic"          # Basic silicon components (was WOOD)
    STANDARD = "standard"    # Standard bitcoin-forged (was IRON)
    ADVANCED = "advanced"    # Advanced bitcoin-forged (was STEEL)
    LEGENDARY = "legendary"  # Legendary components


class DroneSize(Enum):
    """Drone size classes based on torso"""
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"


# Inventory capacity by size
SIZE_INVENTORY = {
    DroneSize.SMALL: 5,
    DroneSize.MEDIUM: 10,
    DroneSize.LARGE: 15,
}


@dataclass
class LimbStats:
    """Stats provided by a limb"""
    hp: int = 0
    str_bonus: int = 0
    dex_bonus: int = 0
    con_bonus: int = 0
    int_bonus: int = 0
    wis_bonus: int = 0
    cha_bonus: int = 0


@dataclass
class Limb:
    """
    A body part that can be equipped
    """
    name: str
    limb_type: str  # "head", "torso", "arms", "legs"
    tier: ItemTier
    size: DroneSize
    stats: LimbStats
    current_hp: int
    max_hp: int
    value: int  # Cycle value for wealth calculation
    
    def is_damaged(self) -> bool:
        """Check if limb needs repair"""
        return self.current_hp < self.max_hp
    
    def is_destroyed(self) -> bool:
        """Check if limb is destroyed"""
        return self.current_hp <= 0
    
    def repair(self, amount: int):
        """Repair limb HP"""
        self.current_hp = min(self.max_hp, self.current_hp + amount)


# Limb HP by tier
LIMB_HP = {
    ItemTier.BASIC: {
        "head": 30,
        "torso": 50,
        "arms": 10,
        "legs": 10,
    },
    ItemTier.STANDARD: {
        "head": 40,
        "torso": 60,
        "arms": 20,
        "legs": 20,
    },
    ItemTier.ADVANCED: {
        "head": 50,
        "torso": 80,
        "arms": 30,
        "legs": 30,
    },
    ItemTier.LEGENDARY: {
        "head": 80,
        "torso": 120,
        "arms": 50,
        "legs": 50,
    },
}


# Crafting costs (bitcoins + silicon)
LIMB_COSTS = {
    ItemTier.BASIC: {"bitcoins": 0, "silicon": 5},        # Free bitcoins, just silicon
    ItemTier.STANDARD: {"bitcoins": 10, "silicon": 5},    # Moderate bitcoin cost
    ItemTier.ADVANCED: {"bitcoins": 25, "silicon": 10},   # High bitcoin cost
    ItemTier.LEGENDARY: {"bitcoins": 100, "silicon": 50}, # Very expensive
}


def create_basic_limb(limb_type: str, size: DroneSize) -> Limb:
    """
    Create a basic silicon limb
    Used when hatching new drones
    """
    tier = ItemTier.BASIC
    max_hp = LIMB_HP[tier][limb_type]
    
    # Basic stats (minimal bonuses)
    stats = LimbStats(
        hp=max_hp,
        str_bonus=0,
        dex_bonus=0,
        con_bonus=0,
        int_bonus=0,
        wis_bonus=0,
        cha_bonus=0,
    )
    
    return Limb(
        name=f"{tier.value.capitalize()} {limb_type.capitalize()} ({size.value})",
        limb_type=limb_type,
        tier=tier,
        size=size,
        stats=stats,
        current_hp=max_hp,
        max_hp=max_hp,
        value=10,  # Basic limbs worth 10 coins
    )


@dataclass
class DroneEquipment:
    """
    Equipment slots for a drone
    Size determined by torso
    """
    head: Optional[Limb] = None
    torso: Optional[Limb] = None
    arms: Optional[Limb] = None  # PAIR of arms (single item)
    legs: Optional[Limb] = None  # PAIR of legs (single item)
    
    def get_size(self) -> DroneSize:
        """Size is determined by torso"""
        if self.torso is None:
            return DroneSize.SMALL  # Default if naked
        return self.torso.size
    
    def get_inventory_capacity(self) -> int:
        """Get inventory size based on torso"""
        size = self.get_size()
        return SIZE_INVENTORY[size]
    
    def get_limb_count(self) -> int:
        """
        Get functional limb count for combat calculations
        
        Physical logic:
        - Small = 1 (head only)
        - Medium = 2 (head + arms)
        - Large = 3 (head + arms + legs)
        
        Torso is always present for size determination but not counted as a functional limb.
        """
        count = 0
        if self.head and not self.head.is_destroyed():
            count += 1
        if self.arms and not self.arms.is_destroyed():
            count += 1
        if self.legs and not self.legs.is_destroyed():
            count += 1
        # Torso is structural, not a functional limb for combat purposes
        return max(1, count)  # Minimum 1 (head is always present if drone exists)
    
    def get_total_hp(self) -> int:
        """Calculate total HP from all equipped limbs"""
        total = 0
        if self.head:
            total += self.head.current_hp
        if self.torso:
            total += self.torso.current_hp
        if self.arms:
            total += self.arms.current_hp
        if self.legs:
            total += self.legs.current_hp
        return total
    
    def get_max_hp(self) -> int:
        """Calculate max HP from all equipped limbs"""
        total = 0
        if self.head:
            total += self.head.max_hp
        if self.torso:
            total += self.torso.max_hp
        if self.arms:
            total += self.arms.max_hp
        if self.legs:
            total += self.legs.max_hp
        return total
    
    def get_stat_bonuses(self) -> Dict[str, int]:
        """Get total stat bonuses from all equipment"""
        bonuses = {
            'STR': 0, 'DEX': 0, 'CON': 0,
            'INT': 0, 'WIS': 0, 'CHA': 0
        }
        
        for limb in [self.head, self.torso, self.arms, self.legs]:
            if limb is None:
                continue
            
            # Check for size mismatch penalty
            drone_size = self.get_size()
            limb_size = limb.size
            
            # If limb is smaller than drone, 50% penalty
            penalty = 1.0
            if limb_size != drone_size:
                if (limb_size == DroneSize.SMALL and drone_size in [DroneSize.MEDIUM, DroneSize.LARGE]) or \
                   (limb_size == DroneSize.MEDIUM and drone_size == DroneSize.LARGE):
                    penalty = 0.5
            
            # Apply bonuses with penalty
            bonuses['STR'] += int(limb.stats.str_bonus * penalty)
            bonuses['DEX'] += int(limb.stats.dex_bonus * penalty)
            bonuses['CON'] += int(limb.stats.con_bonus * penalty)
            bonuses['INT'] += int(limb.stats.int_bonus * penalty)
            bonuses['WIS'] += int(limb.stats.wis_bonus * penalty)
            bonuses['CHA'] += int(limb.stats.cha_bonus * penalty)
        
        return bonuses
    
    def get_total_value(self) -> int:
        """Get total cycle value of equipped items (for wealth calculation)"""
        total = 0
        if self.head:
            total += self.head.value
        if self.torso:
            total += self.torso.value
        if self.arms:
            total += self.arms.value
        if self.legs:
            total += self.legs.value
        return total
    
    def to_dict(self) -> Dict:
        """Serialize for saving"""
        return {
            "head": self._limb_to_dict(self.head),
            "torso": self._limb_to_dict(self.torso),
            "arms": self._limb_to_dict(self.arms),
            "legs": self._limb_to_dict(self.legs),
        }
    
    def _limb_to_dict(self, limb: Optional[Limb]) -> Optional[Dict]:
        """Convert limb to dict"""
        if limb is None:
            return None
        return {
            "name": limb.name,
            "limb_type": limb.limb_type,
            "tier": limb.tier.value,
            "size": limb.size.value,
            "current_hp": limb.current_hp,
            "max_hp": limb.max_hp,
            "value": limb.value,
            "stats": {
                "hp": limb.stats.hp,
                "str_bonus": limb.stats.str_bonus,
                "dex_bonus": limb.stats.dex_bonus,
                "con_bonus": limb.stats.con_bonus,
                "int_bonus": limb.stats.int_bonus,
                "wis_bonus": limb.stats.wis_bonus,
                "cha_bonus": limb.stats.cha_bonus,
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'DroneEquipment':
        """Deserialize from dict"""
        return cls(
            head=cls._limb_from_dict(data.get("head")),
            torso=cls._limb_from_dict(data.get("torso")),
            arms=cls._limb_from_dict(data.get("arms")),
            legs=cls._limb_from_dict(data.get("legs")),
        )
    
    @classmethod
    def _limb_from_dict(cls, data: Optional[Dict]) -> Optional[Limb]:
        """Convert dict to limb"""
        if data is None:
            return None
        
        stats_data = data.get("stats", {})
        stats = LimbStats(
            hp=stats_data.get("hp", 0),
            str_bonus=stats_data.get("str_bonus", 0),
            dex_bonus=stats_data.get("dex_bonus", 0),
            con_bonus=stats_data.get("con_bonus", 0),
            int_bonus=stats_data.get("int_bonus", 0),
            wis_bonus=stats_data.get("wis_bonus", 0),
            cha_bonus=stats_data.get("cha_bonus", 0),
        )
        
        return Limb(
            name=data["name"],
            limb_type=data["limb_type"],
            tier=ItemTier(data["tier"]),
            size=DroneSize(data["size"]),
            stats=stats,
            current_hp=data["current_hp"],
            max_hp=data["max_hp"],
            value=data["value"],
        )


def create_starting_equipment() -> DroneEquipment:
    """
    Create equipment for a newly hatched drone
    All drones hatch SMALL with basic silicon head + torso
    """
    return DroneEquipment(
        head=create_basic_limb("head", DroneSize.SMALL),
        torso=create_basic_limb("torso", DroneSize.SMALL),
        arms=None,  # Small drones don't have arms equipped
        legs=None,  # Small drones don't have legs equipped
    )


def create_equipment_for_size(size: DroneSize) -> DroneEquipment:
    """
    Create basic equipment for a drone of specified size
    Used for breeding/capture to match template size
    
    Small: head + torso
    Medium: head + torso + arms
    Large: head + torso + arms + legs
    """
    equipment = DroneEquipment(
        head=create_basic_limb("head", size),
        torso=create_basic_limb("torso", size),
        arms=None,
        legs=None,
    )
    
    # Medium and Large get arms
    if size in [DroneSize.MEDIUM, DroneSize.LARGE]:
        equipment.arms = create_basic_limb("arms", size)
    
    # Only Large gets legs
    if size == DroneSize.LARGE:
        equipment.legs = create_basic_limb("legs", size)
    
    return equipment

