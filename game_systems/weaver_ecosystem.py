"""
WEAVER ECOSYSTEM - Soft Failure Chain & Living System

Core Philosophy:
- Efficiency cascades create gradual ecosystem decay
- Weaver strain from overwork
- Resonance interference from stacking enchantments
- Enchantment drift over time
- System adaptation based on sustained efficiency

All effects are small, diegetic, and create emergent behavior.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random


class EfficiencyThreshold(Enum):
    """Efficiency thresholds that trigger cascading effects"""
    STABLE = 100.0      # >= 100%: Stable, no penalties
    DECLINE = 80.0     # < 100%: Enchantments begin dropping
    STRAIN = 60.0      # < 80%: Equipment maintenance slows, more injuries
    FATIGUE = 40.0     # < 60%: Production drops, accidents more common
    CRITICAL = 20.0   # < 40%: Catastrophic failures, limb pops, overload deaths


@dataclass
class WeaverStrain:
    """Tracks strain on individual weavers"""
    drone_id: str
    strain_level: float = 0.0  # 0.0 to 1.0 (1.0 = max strain)
    downtime_remaining: float = 0.0  # Seconds of downtime needed
    instability_bursts: int = 0  # Number of instability events
    
    def add_strain(self, amount: float):
        """Add strain (increases over time when overworked)"""
        self.strain_level = min(1.0, self.strain_level + amount)
    
    def reduce_strain(self, amount: float):
        """Reduce strain (decreases during downtime)"""
        self.strain_level = max(0.0, self.strain_level - amount)
    
    def needs_downtime(self) -> bool:
        """Check if weaver needs downtime"""
        return self.strain_level > 0.7  # 70% strain threshold


@dataclass
class EnchantmentResonance:
    """Tracks resonance between enchantments on the same limb/drone"""
    enchantment_pairs: List[Tuple[str, str]] = field(default_factory=list)  # (type1, type2)
    synergy_bonus: float = 0.0  # Small bonus from synergies
    interference_penalty: float = 0.0  # Small penalty from interference


class WeaverEcosystem:
    """Manages the living ecosystem of the weaver system"""
    
    def __init__(self):
        # Weaver strain tracking (per weaver)
        self.weaver_strains: Dict[str, WeaverStrain] = {}
        
        # Efficiency history (for adaptation)
        self.efficiency_history: List[float] = []  # Last 100 efficiency readings
        self.sustained_high_efficiency_time: float = 0.0  # Time spent at >100% efficiency
        self.sustained_low_efficiency_time: float = 0.0  # Time spent at <80% efficiency
        
        # Enchantment drift tracking (long-term evolution)
        self.enchantment_ages: Dict[str, float] = {}  # enchantment_id -> age in seconds
        
        # Resonance tracking
        self.resonance_cache: Dict[str, EnchantmentResonance] = {}  # limb_id -> resonance
        
        # Colony-wide pulse events
        self.pulse_event_timer: float = 0.0
        self.pulse_event_interval: float = 3600.0  # 1 hour base interval
        self.active_pulse_event: Optional[str] = None
        self.pulse_event_duration: float = 0.0
    
    def calculate_efficiency_cascade(self, weaver_efficiency: float, cycle_efficiency: float) -> Dict:
        """
        Calculate cascading effects based on efficiency thresholds
        
        Returns:
            {
                "threshold": EfficiencyThreshold,
                "enchantment_drop_rate": float,  # Multiplier for enchantment fade rate
                "equipment_maintenance_penalty": float,  # Multiplier for maintenance cost
                "injury_rate_multiplier": float,  # Multiplier for injury chance
                "production_multiplier": float,  # Multiplier for resource production
                "accident_rate_multiplier": float,  # Multiplier for accident chance
                "catastrophic_failure_chance": float,  # Chance of catastrophic events
            }
        """
        # Use the lower of the two efficiencies (both must be good)
        efficiency = min(weaver_efficiency, cycle_efficiency)
        
        if efficiency >= EfficiencyThreshold.STABLE.value:
            return {
                "threshold": EfficiencyThreshold.STABLE,
                "enchantment_drop_rate": 1.0,
                "equipment_maintenance_penalty": 1.0,
                "injury_rate_multiplier": 1.0,
                "production_multiplier": 1.0,
                "accident_rate_multiplier": 1.0,
                "catastrophic_failure_chance": 0.0,
            }
        elif efficiency >= EfficiencyThreshold.DECLINE.value:
            # < 100%: Enchantments begin dropping
            decline_factor = (EfficiencyThreshold.STABLE.value - efficiency) / 20.0  # 0.0 to 1.0
            return {
                "threshold": EfficiencyThreshold.DECLINE,
                "enchantment_drop_rate": 1.0 + (decline_factor * 0.5),  # Up to 1.5x fade rate
                "equipment_maintenance_penalty": 1.0,
                "injury_rate_multiplier": 1.0,
                "production_multiplier": 1.0,
                "accident_rate_multiplier": 1.0,
                "catastrophic_failure_chance": 0.0,
            }
        elif efficiency >= EfficiencyThreshold.STRAIN.value:
            # < 80%: Equipment maintenance slows, more injuries
            strain_factor = (EfficiencyThreshold.DECLINE.value - efficiency) / 20.0  # 0.0 to 1.0
            return {
                "threshold": EfficiencyThreshold.STRAIN,
                "enchantment_drop_rate": 1.5 + (strain_factor * 0.5),  # 1.5x to 2.0x
                "equipment_maintenance_penalty": 1.0 + (strain_factor * 0.3),  # Up to 1.3x cost
                "injury_rate_multiplier": 1.0 + (strain_factor * 0.5),  # Up to 1.5x injuries
                "production_multiplier": 1.0 - (strain_factor * 0.1),  # Down to 0.9x production
                "accident_rate_multiplier": 1.0,
                "catastrophic_failure_chance": 0.0,
            }
        elif efficiency >= EfficiencyThreshold.FATIGUE.value:
            # < 60%: Production drops, accidents more common
            fatigue_factor = (EfficiencyThreshold.STRAIN.value - efficiency) / 20.0  # 0.0 to 1.0
            return {
                "threshold": EfficiencyThreshold.FATIGUE,
                "enchantment_drop_rate": 2.0 + (fatigue_factor * 0.5),  # 2.0x to 2.5x
                "equipment_maintenance_penalty": 1.3 + (fatigue_factor * 0.2),  # Up to 1.5x cost
                "injury_rate_multiplier": 1.5 + (fatigue_factor * 0.5),  # Up to 2.0x injuries
                "production_multiplier": 0.9 - (fatigue_factor * 0.2),  # Down to 0.7x production
                "accident_rate_multiplier": 1.0 + (fatigue_factor * 1.0),  # Up to 2.0x accidents
                "catastrophic_failure_chance": 0.0,
            }
        else:
            # < 40%: Catastrophic failures
            critical_factor = (EfficiencyThreshold.FATIGUE.value - efficiency) / 20.0  # 0.0 to 1.0
            return {
                "threshold": EfficiencyThreshold.CRITICAL,
                "enchantment_drop_rate": 2.5 + (critical_factor * 0.5),  # 2.5x to 3.0x
                "equipment_maintenance_penalty": 1.5 + (critical_factor * 0.5),  # Up to 2.0x cost
                "injury_rate_multiplier": 2.0 + (critical_factor * 1.0),  # Up to 3.0x injuries
                "production_multiplier": 0.7 - (critical_factor * 0.3),  # Down to 0.4x production
                "accident_rate_multiplier": 2.0 + (critical_factor * 1.0),  # Up to 3.0x accidents
                "catastrophic_failure_chance": 0.01 + (critical_factor * 0.04),  # Up to 5% chance
            }
    
    def update_weaver_strain(self, delta_time: float, weaver_ids: List[str], 
                             efficiency: float, weaver_required: int) -> Dict:
        """
        Update weaver strain based on workload and efficiency
        
        Args:
            delta_time: Time elapsed
            weaver_ids: List of weaver drone IDs
            efficiency: Current weaver efficiency
            weaver_required: Total weavers needed
        
        Returns:
            {
                "strained_weavers": int,
                "instability_bursts": int,
                "effective_weaver_count": int  # Reduced by strain
            }
        """
        # Calculate strain per weaver (based on overwork)
        if len(weaver_ids) == 0:
            return {"strained_weavers": 0, "instability_bursts": 0, "effective_weaver_count": 0}
        
        weavers_per_requirement = len(weaver_ids) / max(1, weaver_required)
        
        # If efficiency < 100%, weavers are overworked
        if efficiency < 100.0:
            overwork_factor = (100.0 - efficiency) / 100.0  # 0.0 to 1.0
            strain_per_second = overwork_factor * 0.01  # Up to 0.01 strain/sec when at 0% efficiency
        else:
            strain_per_second = -0.02  # Recover 0.02 strain/sec when not overworked
        
        strained_count = 0
        total_instability = 0
        effective_weavers = 0
        
        for weaver_id in weaver_ids:
            # Get or create strain tracker
            if weaver_id not in self.weaver_strains:
                self.weaver_strains[weaver_id] = WeaverStrain(drone_id=weaver_id)
            
            strain = self.weaver_strains[weaver_id]
            
            # Update strain
            if strain.downtime_remaining > 0:
                # In downtime - reduce strain
                strain.downtime_remaining -= delta_time
                strain.reduce_strain(0.05 * delta_time)  # Recover faster during downtime
            else:
                # Working - accumulate or recover strain
                if strain_per_second > 0:
                    strain.add_strain(strain_per_second * delta_time)
                else:
                    strain.reduce_strain(abs(strain_per_second) * delta_time)
            
            # Check for instability bursts (random flickers)
            if strain.strain_level > 0.5 and random.random() < (strain.strain_level * 0.001 * delta_time):
                strain.instability_bursts += 1
                total_instability += 1
            
            # Effective weaver count (reduced by strain)
            if strain.strain_level > 0.7:
                strained_count += 1
                # Severely strained weavers are less effective
                effectiveness = 1.0 - (strain.strain_level * 0.5)  # 30% to 100% effectiveness
                effective_weavers += effectiveness
            else:
                effective_weavers += 1.0
        
        return {
            "strained_weavers": strained_count,
            "instability_bursts": total_instability,
            "effective_weaver_count": int(effective_weavers)
        }
    
    def calculate_resonance_interference(self, enchantment_types: List[str]) -> Dict[str, float]:
        """
        Calculate synergy/interference from stacking enchantments
        
        Args:
            enchantment_types: List of enchantment type names on same limb/drone
        
        Returns:
            {
                "signature_mod": float,  # Combined modifier
                "evasion_mod": float,
                "tracking_mod": float,
                "stability_mod": float,
            }
        """
        if len(enchantment_types) < 2:
            return {"signature_mod": 0.0, "evasion_mod": 0.0, "tracking_mod": 0.0, "stability_mod": 0.0}
        
        # Synergy pairs (small bonuses)
        synergies = {
            ("stealth", "streamlined"): {"signature_mod": -0.05, "evasion_mod": 0.05},  # Better together
            ("stability", "momentum_brakes"): {"stability_mod": 0.05},  # Slight boost
        }
        
        # Interference pairs (small penalties)
        interferences = {
            ("momentum_brakes", "stability"): {"tracking_mod": -0.05, "stability_mod": -0.02},  # Slight conflict
        }
        
        modifiers = {"signature_mod": 0.0, "evasion_mod": 0.0, "tracking_mod": 0.0, "stability_mod": 0.0}
        
        # Check all pairs for synergies/interferences
        for i, type1 in enumerate(enchantment_types):
            for type2 in enchantment_types[i+1:]:
                pair = tuple(sorted([type1, type2]))
                
                # Check synergies
                if pair in synergies:
                    for key, value in synergies[pair].items():
                        modifiers[key] = modifiers.get(key, 0.0) + value
                
                # Check interferences
                if pair in interferences:
                    for key, value in interferences[pair].items():
                        modifiers[key] = modifiers.get(key, 0.0) + value
        
        return modifiers
    
    def update_efficiency_history(self, efficiency: float, delta_time: float):
        """Track efficiency history for adaptation"""
        self.efficiency_history.append(efficiency)
        if len(self.efficiency_history) > 100:
            self.efficiency_history.pop(0)
        
        # Track sustained efficiency
        if efficiency >= 100.0:
            self.sustained_high_efficiency_time += delta_time
            self.sustained_low_efficiency_time = 0.0
        elif efficiency < 80.0:
            self.sustained_low_efficiency_time += delta_time
            self.sustained_high_efficiency_time = 0.0
        else:
            # Reset both (in middle zone)
            self.sustained_high_efficiency_time = 0.0
            self.sustained_low_efficiency_time = 0.0
    
    def get_efficiency_adaptation(self) -> Dict[str, float]:
        """
        Get adaptation bonuses/penalties based on sustained efficiency
        
        Returns:
            {
                "weaver_sync_bonus": float,  # Better coordination
                "enchant_cost_reduction": float,  # Slightly cheaper
                "failure_rate_reduction": float,  # Fewer failures
                "instability_increase": float,  # More instability if low
                "injury_rate_increase": float,  # More injuries if low
            }
        """
        # High efficiency rewards (after 5 minutes sustained)
        if self.sustained_high_efficiency_time > 300.0:
            bonus_factor = min(1.0, (self.sustained_high_efficiency_time - 300.0) / 600.0)  # Max at 15 min
            return {
                "weaver_sync_bonus": 0.1 * bonus_factor,  # Up to 10% better coordination
                "enchant_cost_reduction": 0.05 * bonus_factor,  # Up to 5% cheaper
                "failure_rate_reduction": 0.1 * bonus_factor,  # Up to 10% fewer failures
                "instability_increase": 0.0,
                "injury_rate_increase": 0.0,
            }
        
        # Low efficiency penalties (after 2 minutes sustained)
        elif self.sustained_low_efficiency_time > 120.0:
            penalty_factor = min(1.0, (self.sustained_low_efficiency_time - 120.0) / 300.0)  # Max at 7 min
            return {
                "weaver_sync_bonus": 0.0,
                "enchant_cost_reduction": 0.0,
                "failure_rate_reduction": 0.0,
                "instability_increase": 0.2 * penalty_factor,  # Up to 20% more instability
                "injury_rate_increase": 0.15 * penalty_factor,  # Up to 15% more injuries
            }
        
        # Neutral (no sustained state)
        return {
            "weaver_sync_bonus": 0.0,
            "enchant_cost_reduction": 0.0,
            "failure_rate_reduction": 0.0,
            "instability_increase": 0.0,
            "injury_rate_increase": 0.0,
        }
    
    def update_pulse_events(self, delta_time: float) -> Optional[str]:
        """
        Update colony-wide weaver pulse events
        
        Returns:
            Event name if one occurred, None otherwise
        """
        self.pulse_event_timer += delta_time
        
        # Check if event should trigger (rare, 1% chance per hour)
        if self.pulse_event_timer >= self.pulse_event_interval:
            if random.random() < 0.01:  # 1% chance
                # Trigger random event
                events = ["weaver_surge", "weaver_collapse", "resonance_storm"]
                event = random.choice(events)
                self.active_pulse_event = event
                self.pulse_event_duration = 10.0  # 10 seconds
                self.pulse_event_timer = 0.0
                return event
        
        # Update active event duration
        if self.active_pulse_event:
            self.pulse_event_duration -= delta_time
            if self.pulse_event_duration <= 0:
                self.active_pulse_event = None
        
        return None
    
    def get_pulse_event_effect(self) -> Dict[str, float]:
        """
        Get current pulse event effects
        
        Returns:
            {
                "enchantment_strength_mult": float,  # Multiplier for enchantment bonuses
                "enchantment_flicker_chance": float,  # Chance of flicker
                "resonance_shift": bool,  # Whether enchantments should shift
            }
        """
        if not self.active_pulse_event:
            return {"enchantment_strength_mult": 1.0, "enchantment_flicker_chance": 0.0, "resonance_shift": False}
        
        if self.active_pulse_event == "weaver_surge":
            return {"enchantment_strength_mult": 1.2, "enchantment_flicker_chance": 0.0, "resonance_shift": False}
        elif self.active_pulse_event == "weaver_collapse":
            return {"enchantment_strength_mult": 0.8, "enchantment_flicker_chance": 0.1, "resonance_shift": False}
        elif self.active_pulse_event == "resonance_storm":
            return {"enchantment_strength_mult": 1.0, "enchantment_flicker_chance": 0.05, "resonance_shift": True}
        
        return {"enchantment_strength_mult": 1.0, "enchantment_flicker_chance": 0.0, "resonance_shift": False}

