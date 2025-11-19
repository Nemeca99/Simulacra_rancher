"""
BREEDING SYSTEM
Allows sacrificing small drones to create Medium/Large offspring

Core Mechanics:
- Small (stats donor) + Medium/Large (size template) = New drone
- Small is CONSUMED in the process (permanent loss)
- Offspring inherits small's stats but medium/large body type
- Success rate based on small's total stats
- Failed attempts still consume the small
"""

from dataclasses import dataclass
from typing import Optional
import random


@dataclass
class BreedingAttempt:
    """Records a breeding attempt"""
    small_drone_id: str
    small_stats: dict  # Stats of consumed small
    template_drone_id: str
    template_size: str  # "medium" or "large"
    success: bool
    total_stat_value: int


class BreedingManager:
    """Manages drone breeding and consumption"""
    
    def __init__(self):
        self.breeding_history: list[BreedingAttempt] = []
        
        # Base success rates (modified by stats)
        self.base_success_rate = 0.5  # 50% base chance
        self.stat_bonus_per_point = 0.01  # +1% per stat point
        
        # Minimum stats for guaranteed success
        self.guaranteed_success_stats = 50  # 50 total stats = 100% success
        
        # Injury and death chances (breeding is risky!)
        self.injury_chance = 0.10  # 10% base chance of injury (for both offspring and template)
        self.death_chance = 0.005  # 0.5% base chance of death (for both offspring and template)
    
    def calculate_success_chance(self, small_total_stats: int, wis: int = 1, pulse_mult: float = 1.0, research_bonus: float = 0.0) -> float:
        """
        Calculate breeding success chance based on small's stats
        
        Formula: (base_rate + (total_stats * stat_bonus) + WIS_bonus + research_bonus) * pulse_multiplier
        Example:
        - 1/1/1/1/1/1 (6 stats) = 50% + 6% = 56%
        - 5/5/5/5/5/5 (30 stats) = 50% + 30% = 80%
        - 10/10/10/10/10/10 (60 stats) = 100% (capped)
        
        WIS bonus: +0.000001% per WIS (very tiny, stacks over time)
        Research bonus: Flat % bonus from research (e.g., +10% from Genetic Stability)
        Pulse multiplier: WARMUP = 1.15, THROTTLE = 0.8, others = 1.0
        
        Args:
            small_total_stats: Sum of all stats
            wis: WIS stat value
            pulse_mult: Pulse phase multiplier
            research_bonus: Flat % bonus from research (0.0 to 1.0, e.g., 0.1 = +10%)
        
        Returns:
            Success probability (0.0 to 1.0)
        """
        chance = self.base_success_rate + (small_total_stats * self.stat_bonus_per_point)
        
        # WIS bonus: +0.000001% per WIS = 0.00000001 multiplier
        wis_bonus = wis * 0.00000001
        chance += wis_bonus
        
        # Research bonus: Flat % increase (e.g., +10% = 0.1)
        chance += research_bonus
        
        # Pulse multiplier (WARMUP helps, THROTTLE hurts)
        chance *= pulse_mult
        
        return float(min(1.0, max(0.0, chance)))  # Clamp between 0-100%
    
    def attempt_breeding(self, small_drone, template_drone, research_bonus: float = 0.0, pulse_injury_mult: float = 1.0) -> tuple[bool, Optional[dict], dict]:
        """
        Attempt to breed a new drone
        
        Args:
            small_drone: The small drone to sacrifice (stats donor)
            template_drone: The medium/large template (size donor)
            research_bonus: Flat % bonus from research (e.g., 0.1 = +10%)
            pulse_injury_mult: Pulse modifier for injury/death chances
        
        Returns:
            (success, offspring_data, injury_death_info) tuple
            - success: Whether breeding succeeded
            - offspring_data: Stats and size for new drone (if successful)
            - injury_death_info: Dict with 'offspring_injured', 'offspring_died', 'template_injured', 'template_died', 'offspring_debuff', 'template_debuff'
        
        Note: Small is CONSUMED regardless of success/failure!
        Both offspring and template can be injured or die during breeding!
        """
        if not small_drone.is_alive:
            return (False, None, {})
        
        if template_drone.equipment is None:
            return (False, None, {})
        
        # Get template size
        template_size = template_drone.equipment.get_size()
        
        if template_size.value not in ["medium", "large"]:
            return (False, None, {})
        
        # Calculate success chance (with WIS bonus, research bonus, and pulse multiplier)
        small_total_stats = sum(small_drone.stats.values())
        small_wis = small_drone.stats.get("WIS", 1)
        pulse_mult = getattr(self, 'pulse_mult', 1.0)  # Set by game_state before calling
        success_chance = self.calculate_success_chance(small_total_stats, small_wis, pulse_mult, research_bonus)
        
        # Roll for success
        success = random.random() < success_chance
        
        # Record attempt
        attempt = BreedingAttempt(
            small_drone_id=small_drone.id,
            small_stats=small_drone.stats.copy(),
            template_drone_id=template_drone.id,
            template_size=template_size.value,
            success=success,
            total_stat_value=small_total_stats
        )
        self.breeding_history.append(attempt)
        
        # Small is consumed (killed) - ALWAYS
        small_drone.is_alive = False
        small_drone.hp = 0
        
        # Initialize injury/death tracking
        injury_death_info = {
            "offspring_injured": False,
            "offspring_died": False,
            "template_injured": False,
            "template_died": False,
            "offspring_debuff": 0,
            "template_debuff": 0,
        }
        
        if success:
            # Roll for OFFSPRING injury/death (new drone can be born injured or die!)
            injury_roll = random.random()
            death_roll = random.random()
            
            # Apply pulse modifier to injury chance
            adjusted_injury_chance = self.injury_chance * pulse_injury_mult
            adjusted_death_chance = self.death_chance * pulse_injury_mult
            
            if death_roll < adjusted_death_chance:
                # Offspring dies during birth!
                injury_death_info["offspring_died"] = True
            elif injury_roll < adjusted_injury_chance:
                # Offspring is born injured
                injury_death_info["offspring_injured"] = True
                # Calculate debuff (10-30% of max HP, based on template size)
                if template_size.value == "medium":
                    base_max_hp = 200  # Approximate medium HP
                else:  # large
                    base_max_hp = 400  # Approximate large HP
                debuff_percent = random.uniform(0.10, 0.30)
                injury_death_info["offspring_debuff"] = int(base_max_hp * debuff_percent)
            
            # Roll for TEMPLATE injury/death (template can be injured or die during breeding!)
            template_injury_roll = random.random()
            template_death_roll = random.random()
            
            if template_death_roll < adjusted_death_chance:
                # Template dies during breeding!
                injury_death_info["template_died"] = True
            elif template_injury_roll < adjusted_injury_chance:
                # Template is injured during breeding
                injury_death_info["template_injured"] = True
                # Calculate debuff (10-30% of template's max HP)
                template_max_hp = template_drone.max_hp
                debuff_percent = random.uniform(0.10, 0.30)
                injury_death_info["template_debuff"] = int(template_max_hp * debuff_percent)
            
            # Create offspring data (stats from small, size from template)
            offspring_data = {
                "stats": small_drone.stats.copy(),
                "size": template_size.value,
                "name": self._generate_wild_name(template_size.value)
            }
            return (True, offspring_data, injury_death_info)
        else:
            # Failed - small consumed, nothing gained
            return (False, None, injury_death_info)
    
    def _generate_wild_name(self, size: str) -> str:
        """Generate pre-gen name for wild-bred drones"""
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
    
    def get_breeding_stats(self) -> dict:
        """Get breeding statistics"""
        total_attempts = len(self.breeding_history)
        successes = sum(1 for a in self.breeding_history if a.success)
        
        return {
            "total_attempts": total_attempts,
            "successes": successes,
            "failures": total_attempts - successes,
            "success_rate": (successes / total_attempts * 100) if total_attempts > 0 else 0.0
        }

