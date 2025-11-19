"""
CAPTURE SYSTEM (Phase 2)
Allows capturing Medium/Large drones from raid combat

Core Mechanics:
- During combat, dismembered limbs have a chance to drop
- Collect enough limbs to assemble a Medium/Large drone
- Captured drones come with pre-gen names (wild drones)
- They arrive with base 1/1/1/1/1/1 stats (must breed with trained smalls for power)

Dismemberment:
- Each attack has base chance to dismember
- Dismembered limbs can be:
  1. Destroyed (most common)
  2. Dropped as loot (rare, upgradeable)
- Need full set to capture (head, torso, arms, legs)
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
import random


@dataclass
class LimbLoot:
    """A limb dropped from combat"""
    limb_type: str  # "head", "torso", "arms", "legs"
    size: str       # "medium" or "large"
    tier: str       # "basic", "standard", "advanced", "legendary"
    from_raid: int  # Which raid it came from


class CaptureManager:
    """Manages limb loot and drone assembly"""
    
    def __init__(self):
        self.limb_inventory: List[LimbLoot] = []
        
        # Dismemberment chance (upgradeable via research)
        self.dismember_chance = 0.05  # 5% per hit
        self.loot_chance = 0.20       # 20% of dismemberments drop loot
        
        # Capture requirements (limbs needed for each size)
        self.medium_requirements = {"head": 1, "torso": 1, "arms": 1}
        self.large_requirements = {"head": 1, "torso": 1, "arms": 1, "legs": 1}
        # Limb drop cycling (for deterministic drops when loot_chance >= 1.0)
        self._limb_drop_cycle: Dict[str, int] = {"medium": 0, "large": 0}
    
    def roll_dismemberment(self, damage_dealt: float) -> bool:
        """
        Check if attack causes dismemberment
        
        Args:
            damage_dealt: How much damage the attack did
        
        Returns:
            True if limb was destroyed
        """
        # Higher damage = higher chance (but still rare)
        damage_factor = max(0.0, min(0.45, damage_dealt / 400.0))
        chance = min(0.95, self.dismember_chance + damage_factor)
        return bool(random.random() < chance)
    
    def roll_loot_drop(self, limb_type: str, size: str, tier: str, raid_id: int) -> bool:
        """
        Check if dismembered limb drops as loot
        
        Args:
            limb_type: Which limb
            size: Drone size
            tier: Equipment tier
            raid_id: Which raid this came from
        
        Returns:
            True if loot was added to inventory
        """
        if random.random() < self.loot_chance:
            loot = LimbLoot(
                limb_type=limb_type,
                size=size,
                tier=tier,
                from_raid=raid_id
            )
            self.limb_inventory.append(loot)
            print(f"[CAPTURE] Raid {raid_id}: salvaged {size} {limb_type}.")
            return True
        return False
    
    def can_capture(self, size: str) -> bool:
        """
        Check if player has enough limbs to capture a drone
        
        Args:
            size: "medium" or "large"
        
        Returns:
            True if have full set of limbs
        """
        requirements = self.medium_requirements if size == "medium" else self.large_requirements
        
        # Count available limbs by type
        available: Dict[str, int] = {}
        for loot in self.limb_inventory:
            if loot.size == size:
                available[loot.limb_type] = available.get(loot.limb_type, 0) + 1
        
        # Check if have all required limbs
        for limb_type, needed in requirements.items():
            if available.get(limb_type, 0) < needed:
                return False
        
        return True
    
    def assemble_drone(self, size: str) -> Optional[dict]:
        """
        Assemble a captured drone from limbs
        
        Args:
            size: "medium" or "large"
        
        Returns:
            Drone data dict or None if can't capture
        """
        if not self.can_capture(size):
            return None
        
        requirements = self.medium_requirements if size == "medium" else self.large_requirements
        
        # Consume limbs from inventory
        used_limbs: Dict[str, List[LimbLoot]] = {}
        for limb_type, needed in requirements.items():
            # Find limbs of this type
            matching = [l for l in self.limb_inventory if l.limb_type == limb_type and l.size == size]
            
            if len(matching) < needed:
                return None  # Shouldn't happen if can_capture passed
            
            # Use the limbs
            for i in range(needed):
                if limb_type not in used_limbs:
                    used_limbs[limb_type] = []
                used_limbs[limb_type].append(matching[i])
                self.limb_inventory.remove(matching[i])
        
        # Generate wild drone name
        name = self._generate_wild_name(size)
        
        # Return drone data (base 1/1/1/1/1/1 stats - wild drones are untrained)
        return {
            "name": name,
            "size": size,
            "stats": {stat: 1 for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']},
            "limbs": used_limbs,
        }
    
    def process_attack(self, attacker, defender, damage: float, raid_id: int):
        """
        Process a successful defender attack against a raider.
        """
        if attacker.is_raider:
            return  # Only harvest raiders when defenders hit them
        if not defender.is_raider:
            return
        if defender.size not in ("medium", "large"):
            return
        if damage <= 0:
            return
        
        if not self.roll_dismemberment(damage):
            return
        
        requirements = (
            self.medium_requirements if defender.size == "medium" else self.large_requirements
        )
        if self.loot_chance >= 1.0:
            # Deterministic cycling through limb types
            index = self._limb_drop_cycle[defender.size] % len(requirements)
            limb_type = list(requirements.keys())[index]
            self._limb_drop_cycle[defender.size] += 1
        else:
            limb_type = random.choice(list(requirements.keys()))
        tier = "basic"
        self.roll_loot_drop(limb_type, defender.size, tier, raid_id)
    
    def _generate_wild_name(self, size: str) -> str:
        """Generate pre-gen name for captured wild drones"""
        if size == "medium":
            names = [
                "Hunter", "Stalker", "Reaver", "Prowler", "Shadow",
                "Ghost", "Phantom", "Wraith", "Specter", "Echo",
                "Viper", "Cobra", "Python", "Asp", "Mamba",
                "Rogue", "Bandit", "Raider", "Marauder", "Corsair"
            ]
        else:  # large
            names = [
                "Titan", "Goliath", "Behemoth", "Colossus", "Juggernaut",
                "Leviathan", "Kraken", "Hydra", "Cerberus", "Chimera",
                "Warlord", "Destroyer", "Annihilator", "Devastator", "Obliterator",
                "Brute", "Crusher", "Breaker", "Ravager", "Dominator"
            ]
        
        return random.choice(names)
    
    def get_loot_summary(self) -> Dict[str, int]:
        """Get summary of limb loot"""
        summary: Dict[str, int] = {}
        
        for loot in self.limb_inventory:
            key = f"{loot.size}_{loot.limb_type}"
            summary[key] = summary.get(key, 0) + 1
        
        return summary
    
    def get_capture_status(self) -> dict:
        """Check what can be captured"""
        return {
            "can_capture_medium": self.can_capture("medium"),
            "can_capture_large": self.can_capture("large"),
            "loot_count": len(self.limb_inventory),
        }

