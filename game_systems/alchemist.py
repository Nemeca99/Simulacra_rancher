"""
ALCHEMIST SYSTEM
Overclock chips require ongoing maintenance by alchemists

Core Mechanics:
- Overclocks are applied to limbs (equipped or in inventory)
- Each overclock requires N alchemists to maintain (1, 2, 3, 5, 10 based on rarity)
- Each overclock costs cycles per alchemist per second
- If not enough alchemists: prioritize by (fewest alchemists needed) → (lowest value/rarity)
- Unmaintained overclocks fade/break over time
- Overclocks = physical strain, not magic (risk/reward)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum

from .equipment import Limb, ItemTier
import random


class OverclockRarity(Enum):
    """Rarity levels for overclock chips (determines power and maintenance cost)"""
    COMMON = "common"        # 1 alchemist, +5% stat boost, low strain
    UNCOMMON = "uncommon"    # 2 alchemists, +10% stat boost, light strain
    RARE = "rare"            # 3-5 alchemists, +15% stat boost, moderate strain
    EPIC = "epic"            # 5-7 alchemists, +20% stat boost, high strain
    LEGENDARY = "legendary"  # 10 alchemists, +25% stat boost, extreme strain


@dataclass
class OverclockChip:
    """An overclock chip applied to a limb"""
    rarity: OverclockRarity
    stat_type: str  # "STR", "DEX", "CON", "INT", "WIS", "CHA"
    alchemists_required: int  # How many alchemists needed to maintain
    cycles_per_second: float  # Cost per second per alchemist
    applied_time: float  # When overclock was applied (for tracking)
    is_maintained: bool = True  # Whether currently maintained by alchemists
    strain_level: float = 0.0  # Accumulated strain (0.0 to 1.0, increases over time)
    strain_rate_per_second: float = 0.0  # Current strain accumulation rate (+X%/sec or -X%/sec)
    
    def get_total_cost_per_second(self) -> float:
        """Get total cycle cost per second (alchemists × cost per alchemist)"""
        if not self.is_maintained:
            return 0.0
        return self.alchemists_required * self.cycles_per_second
    
    def get_stat_boost(self) -> float:
        """Get stat boost percentage based on rarity"""
        boost_map = {
            OverclockRarity.COMMON: 0.05,      # +5%
            OverclockRarity.UNCOMMON: 0.10,    # +10%
            OverclockRarity.RARE: 0.15,        # +15%
            OverclockRarity.EPIC: 0.20,        # +20%
            OverclockRarity.LEGENDARY: 0.25,   # +25%
        }
        return boost_map.get(self.rarity, 0.05)
    
    def get_strain_risk(self) -> float:
        """Get strain risk multiplier (higher rarity = more dangerous)"""
        risk_map = {
            OverclockRarity.COMMON: 0.1,       # Low risk
            OverclockRarity.UNCOMMON: 0.2,     # Light risk
            OverclockRarity.RARE: 0.4,         # Moderate risk
            OverclockRarity.EPIC: 0.6,         # High risk
            OverclockRarity.LEGENDARY: 0.8,   # Extreme risk
        }
        return risk_map.get(self.rarity, 0.1)


@dataclass
class OverclockedLimb:
    """A limb with an overclock chip (wrapper around Limb)"""
    limb: Limb
    overclock: Optional[OverclockChip] = None  # Only ONE overclock per limb
    
    def get_total_alchemists_needed(self) -> int:
        """Get total alchemists needed to maintain overclock"""
        if self.overclock and self.overclock.is_maintained:
            return self.overclock.alchemists_required
        return 0
    
    def get_total_cost_per_second(self) -> float:
        """Get total cycle cost per second for overclock"""
        if self.overclock:
            return self.overclock.get_total_cost_per_second()
        return 0.0
    
    def get_limb_value(self) -> int:
        """Get base limb value for prioritization"""
        return self.limb.value
    
    def get_limb_rarity(self) -> ItemTier:
        """Get limb tier for prioritization"""
        return self.limb.tier


class AlchemistManager:
    """Manages overclock chips and alchemist maintenance"""
    
    def __init__(self):
        # Alchemist specialization tracking (drone_id → specialization type)
        self.alchemist_specializations: Dict[str, str] = {}  # "stable", "hot", "precise", "rugged", "thermal"
        self.alchemist_work_history: Dict[str, Dict[str, float]] = {}  # drone_id → {overclock_rarity: time_spent}
        
        # Overclock definitions (rarity → alchemists required, cost per alchemist)
        self.overclock_definitions: Dict[OverclockRarity, Tuple[int, float]] = {
            OverclockRarity.COMMON: (1, 0.08),      # 1 alchemist, 0.08 cycles/sec per alchemist
            OverclockRarity.UNCOMMON: (2, 0.10),    # 2 alchemists, 0.10 cycles/sec per alchemist
            OverclockRarity.RARE: (4, 0.12),        # 4 alchemists, 0.12 cycles/sec per alchemist
            OverclockRarity.EPIC: (6, 0.15),         # 6 alchemists, 0.15 cycles/sec per alchemist
            OverclockRarity.LEGENDARY: (10, 0.20),   # 10 alchemists, 0.20 cycles/sec per alchemist
        }
        
        # Track all overclocked limbs (equipped and in inventory)
        self.overclocked_limbs: List[OverclockedLimb] = []
    
    def apply_overclock(self, limb: Limb, rarity: OverclockRarity, stat_type: str, current_time: float) -> Tuple[bool, str]:
        """
        Apply an overclock chip to a limb
        
        Args:
            limb: The limb to overclock
            rarity: Rarity of the overclock chip
            stat_type: Stat to boost ("STR", "DEX", "CON", "INT", "WIS", "CHA")
            current_time: Current game time (for tracking)
        
        Returns:
            (success, message)
        """
        # Check if limb already has an overclock
        overclocked_limb = self._find_overclocked_limb(limb)
        if overclocked_limb:
            if overclocked_limb.overclock:
                return False, f"{limb.name} already has an overclock chip"
        else:
            # Create new OverclockedLimb wrapper
            overclocked_limb = OverclockedLimb(limb=limb)
            self.overclocked_limbs.append(overclocked_limb)
        
        # Get overclock definition
        alchemists_required, cycles_per_alchemist = self.overclock_definitions[rarity]
        
        # Create overclock chip
        overclock = OverclockChip(
            rarity=rarity,
            stat_type=stat_type,
            alchemists_required=alchemists_required,
            cycles_per_second=cycles_per_alchemist,
            applied_time=current_time,
            is_maintained=True,
            strain_level=0.0,
            strain_rate_per_second=0.0
        )
        
        overclocked_limb.overclock = overclock
        return True, f"Applied {rarity.value} {stat_type} overclock to {limb.name} (requires {alchemists_required} alchemist(s))"
    
    def _find_overclocked_limb(self, limb: Limb) -> Optional[OverclockedLimb]:
        """Find OverclockedLimb wrapper for a given limb"""
        for overclocked in self.overclocked_limbs:
            if overclocked.limb is limb:  # Reference equality
                return overclocked
        return None
    
    def update_maintenance(self, delta_time: float, alchemist_count: int, available_cycles: float,
                          efficiency_cascade: Optional[Dict] = None, 
                          alchemist_efficiency: float = 100.0, cycle_efficiency: float = 100.0) -> Dict:
        """
        Update overclock maintenance
        
        Prioritization:
        1. Sort by alchemists_required (fewest first)
        2. Then by value (lowest first)
        3. Then by rarity (lowest first - BASIC < STANDARD < ADVANCED < LEGENDARY)
        
        Args:
            delta_time: Time elapsed
            alchemist_count: Number of alchemists assigned
            available_cycles: Available cycles for maintenance
            efficiency_cascade: Efficiency cascade effects (from ecosystem)
        
        Returns:
            {
                "maintained": int,
                "faded": int,
                "total_cost": float,
                "cycles_spent": float,
                "strain_events": int  # Number of strain-related events (injuries, limb pops)
            }
        """
        # Get all overclocks that need maintenance
        all_overclocks: List[Tuple[OverclockChip, OverclockedLimb]] = []
        for overclocked_limb in self.overclocked_limbs:
            if overclocked_limb.overclock and overclocked_limb.overclock.is_maintained:
                all_overclocks.append((overclocked_limb.overclock, overclocked_limb))
        
        # Sort by prioritization: (alchemists_required, value, rarity)
        # Lower = higher priority
        def get_priority(overclock_data: Tuple[OverclockChip, OverclockedLimb]) -> Tuple[int, int, int]:
            overclock, overclocked_limb = overclock_data
            # Rarity order: BASIC=0, STANDARD=1, ADVANCED=2, LEGENDARY=3
            rarity_order = {
                ItemTier.BASIC: 0,
                ItemTier.STANDARD: 1,
                ItemTier.ADVANCED: 2,
                ItemTier.LEGENDARY: 3
            }
            return (
                overclock.alchemists_required,  # Fewest alchemists first
                overclocked_limb.get_limb_value(),  # Lowest value first
                rarity_order.get(overclocked_limb.get_limb_rarity(), 0)  # Lowest rarity first
            )
        
        all_overclocks.sort(key=get_priority)
        
        # Allocate alchemists and cycles
        alchemists_remaining = alchemist_count
        cycles_remaining = available_cycles
        maintained_count = 0
        faded_count = 0
        total_cost = 0.0
        strain_events = 0
        
        for overclock, overclocked_limb in all_overclocks:
            if alchemists_remaining >= overclock.alchemists_required:
                # Can maintain this overclock
                cost_per_second = overclock.get_total_cost_per_second()
                cost_this_tick = cost_per_second * delta_time
                
                if cycles_remaining >= cost_this_tick:
                    # Can afford maintenance
                    cycles_remaining -= cost_this_tick
                    total_cost += cost_this_tick
                    alchemists_remaining -= overclock.alchemists_required
                    overclock.is_maintained = True
                    maintained_count += 1
                    
                    # Accumulate strain (even when maintained, overclocks are risky)
                    # Strain accumulation rate depends on efficiency (lower efficiency = faster strain)
                    efficiency = min(alchemist_efficiency, cycle_efficiency)
                    efficiency_factor = 1.0
                    if efficiency < 100.0:
                        efficiency_factor = 1.0 + ((100.0 - efficiency) / 100.0)  # Up to 2x faster at 0% efficiency
                    
                    base_strain_rate = overclock.get_strain_risk() * 0.001  # Per second
                    strain_accumulation = base_strain_rate * delta_time * efficiency_factor
                    overclock.strain_level = min(1.0, overclock.strain_level + strain_accumulation)
                    
                    # Track strain rate for visualization
                    if efficiency < 100.0:
                        overclock.strain_rate_per_second = base_strain_rate * efficiency_factor  # Positive (accumulating)
                    else:
                        # Strain naturally reduces when efficiency is high (good maintenance)
                        strain_reduction_rate = 0.0005  # Per second
                        strain_reduction = strain_reduction_rate * delta_time
                        overclock.strain_level = max(0.0, overclock.strain_level - strain_reduction)
                        overclock.strain_rate_per_second = -strain_reduction_rate  # Negative (recovering)
                    
                    # Note: Strain events are checked after maintenance allocation (below)
                else:
                    # Can't afford cycles - fade overclock
                    overclock.is_maintained = False
                    faded_count += 1
            else:
                # Not enough alchemists - fade overclock
                overclock.is_maintained = False
                faded_count += 1
        
        # Process fade (unmaintained overclocks degrade over time)
        fade_rate_mult = 1.0
        if efficiency_cascade:
            fade_rate_mult = efficiency_cascade.get("enchantment_drop_rate", 1.0)  # Use same cascade
        self._process_fade(delta_time, fade_rate_mult)
        
        # Track which limbs had strain events (for applying consequences)
        strain_event_details: List[Dict] = []
        
        # Re-check overclocks for strain events (after maintenance update)
        for overclock, overclocked_limb in all_overclocks:
            if overclock.is_maintained and overclock.strain_level > 0.5:
                # Calculate event chance based on strain level
                if overclock.strain_level < 0.7:
                    # 50-70%: Soft failures
                    event_chance = (overclock.strain_level - 0.5) * 0.0001 * delta_time
                    event_type = "soft"
                elif overclock.strain_level < 0.9:
                    # 70-90%: Dangerous
                    event_chance = (overclock.strain_level - 0.7) * 0.0002 * delta_time
                    event_type = "dangerous"
                else:
                    # 90-100%: Catastrophic
                    event_chance = (overclock.strain_level - 0.9) * 0.0005 * delta_time
                    event_type = "catastrophic"
                
                if random.random() < event_chance:
                    strain_event_details.append({
                        "limb": overclocked_limb.limb,
                        "overclock": overclock,
                        "strain_level": overclock.strain_level,
                        "event_type": event_type
                    })
                    strain_events += 1
        
        return {
            "maintained": maintained_count,
            "faded": faded_count,
            "total_cost": total_cost,
            "cycles_spent": total_cost,
            "strain_events": strain_events,
            "strain_event_details": strain_event_details  # For applying consequences
        }
    
    def _process_fade(self, delta_time: float, fade_rate_multiplier: float = 1.0):
        """
        Process overclock fade for unmaintained overclocks
        
        Unmaintained overclocks fade over time (20 seconds to fully fade - faster than enchantments)
        """
        import random
        
        base_fade_time = 20.0  # 20 seconds to fully fade (faster than enchantments)
        fade_time = base_fade_time / fade_rate_multiplier
        fade_rate = delta_time / fade_time
        
        for overclocked_limb in list(self.overclocked_limbs):  # Copy list for safe removal
            if overclocked_limb.overclock and not overclocked_limb.overclock.is_maintained:
                # Track fade progress
                if not hasattr(overclocked_limb.overclock, 'fade_progress'):
                    overclocked_limb.overclock.fade_progress = 0.0
                
                overclocked_limb.overclock.fade_progress += fade_rate
                
                # Remove when fully faded
                if overclocked_limb.overclock.fade_progress >= 1.0:
                    overclocked_limb.overclock = None
                    # Remove OverclockedLimb if no overclock left
                    if overclocked_limb.overclock is None:
                        self.overclocked_limbs.remove(overclocked_limb)
    
    def get_overclock_bonuses(self, limb: Limb) -> Dict[str, float]:
        """
        Get stat bonuses from overclock on a limb
        
        Returns:
            {
                "stat_boost_percent": float,  # Percentage boost to stat
                "stat_type": str,  # Which stat is boosted
                "strain_level": float,  # Current strain (0.0 to 1.0)
                "strain_rate": float  # Strain rate per second (+X%/sec or -X%/sec)
            }
        """
        overclocked_limb = self._find_overclocked_limb(limb)
        if not overclocked_limb or not overclocked_limb.overclock:
            return {"stat_boost_percent": 0.0, "stat_type": None, "strain_level": 0.0, "strain_rate": 0.0}
        
        overclock = overclocked_limb.overclock
        if not overclock.is_maintained:
            return {"stat_boost_percent": 0.0, "stat_type": None, "strain_level": overclock.strain_level, "strain_rate": overclock.strain_rate_per_second}
        
        # Get base boost from rarity
        rarity_boosts = {
            OverclockRarity.COMMON: 0.05,      # 5%
            OverclockRarity.UNCOMMON: 0.10,     # 10%
            OverclockRarity.RARE: 0.15,         # 15%
            OverclockRarity.EPIC: 0.20,         # 20%
            OverclockRarity.LEGENDARY: 0.25     # 25%
        }
        
        base_boost = rarity_boosts.get(overclock.rarity, 0.05)
        
        # Apply strain penalty (high strain reduces effectiveness)
        strain_penalty = 1.0 - (overclock.strain_level * 0.3)  # Up to 30% reduction at max strain
        effective_boost = base_boost * strain_penalty
        
        return {
            "stat_boost_percent": effective_boost,
            "stat_type": overclock.stat_type,
            "strain_level": overclock.strain_level,
            "strain_rate": overclock.strain_rate_per_second
        }
    
    def _update_alchemist_specializations(self, alchemist_ids: List[str]):
        """
        Update alchemist specializations based on work history
        
        Specializations:
        - stable: Slower strain buildup
        - hot: More potency but higher strain
        - precise: Better with rare/epic chips
        - rugged: Reduces catastrophic event chance
        - thermal: Better at managing heat buildup
        """
        for alchemist_id in alchemist_ids:
            if alchemist_id not in self.alchemist_work_history:
                continue
            
            history = self.alchemist_work_history[alchemist_id]
            total_time = sum(history.values())
            if total_time < 300.0:  # Need at least 5 minutes of work
                continue
            
            # Calculate specialization scores
            stable_score = history.get("common", 0.0) + history.get("uncommon", 0.0)  # Low-risk chips
            hot_score = history.get("legendary", 0.0) + history.get("epic", 0.0)  # High-power chips
            precise_score = history.get("rare", 0.0) + history.get("epic", 0.0) + history.get("legendary", 0.0)
            rugged_score = history.get("common", 0.0)  # Safe chips
            thermal_score = history.get("uncommon", 0.0) + history.get("rare", 0.0)  # Mid-tier chips
            
            # Determine specialization (highest score wins)
            scores = {
                "stable": stable_score,
                "hot": hot_score,
                "precise": precise_score,
                "rugged": rugged_score,
                "thermal": thermal_score
            }
            
            max_specialization = max(scores.items(), key=lambda x: x[1])
            if max_specialization[1] > total_time * 0.3:  # At least 30% of work in this area
                self.alchemist_specializations[alchemist_id] = max_specialization[0]
            else:
                # No clear specialization yet
                self.alchemist_specializations[alchemist_id] = None
    
    def get_maintenance_status(self) -> Dict:
        """Get status of all overclocks and maintenance"""
        total_overclocks = 0
        total_alchemists_needed = 0
        total_cost_per_second = 0.0
        maintained_count = 0
        faded_count = 0
        
        for overclocked_limb in self.overclocked_limbs:
            if overclocked_limb.overclock:
                total_overclocks += 1
                if overclocked_limb.overclock.is_maintained:
                    total_alchemists_needed += overclocked_limb.overclock.alchemists_required
                    total_cost_per_second += overclocked_limb.overclock.get_total_cost_per_second()
                    maintained_count += 1
                else:
                    faded_count += 1
        
        return {
            "total_overclocks": total_overclocks,
            "total_alchemists_needed": total_alchemists_needed,
            "total_cost_per_second": total_cost_per_second,
            "maintained": maintained_count,
            "faded": faded_count
        }
    
    def get_alchemist_efficiency(self, alchemist_count: int) -> float:
        """
        Calculate alchemist efficiency as a percentage
        
        Formula: (alchemist_capacity / alchemist_required) × 100
        
        Returns:
            Efficiency percentage (100.0 = exactly enough, >100 = surplus, <100 = deficit)
        """
        status = self.get_maintenance_status()
        total_required = status["total_alchemists_needed"]
        
        if total_required == 0:
            return 100.0  # No overclocks = 100% efficiency
        
        efficiency = (alchemist_count / total_required) * 100.0
        return efficiency
    
    def get_cycle_efficiency(self, cycle_income_per_second: float) -> float:
        """
        Calculate cycle efficiency for overclock maintenance
        
        Formula: (cycle_income / cycle_upkeep_for_overclocks) × 100
        
        Args:
            cycle_income_per_second: Current cycle income rate (from gathering)
        
        Returns:
            Efficiency percentage (100.0 = exactly enough, >100 = surplus, <100 = deficit)
        """
        status = self.get_maintenance_status()
        upkeep_per_second = status["total_cost_per_second"]
        
        if upkeep_per_second == 0:
            return 100.0  # No overclocks = 100% efficiency
        
        if cycle_income_per_second == 0:
            return 0.0  # No income = 0% efficiency
        
        efficiency = (cycle_income_per_second / upkeep_per_second) * 100.0
        return efficiency

