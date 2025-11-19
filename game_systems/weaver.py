"""
WEAVER SYSTEM
Enchantments require ongoing maintenance by weavers

Core Mechanics:
- Enchantments are applied to limbs (equipped or in inventory)
- Each enchantment requires N weavers to maintain (1, 2, 3, 5, etc.)
- Each enchantment costs cycles per weaver per second
- If not enough weavers: prioritize by (fewest weavers needed) → (lowest value/rarity)
- Unmaintained enchantments fade/break over time
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from enum import Enum
import random

from .equipment import Limb, ItemTier


class EnchantmentType(Enum):
    """Types of enchantments that can be applied"""
    # Combat perturbations (small magnitudes)
    STEALTH = "stealth"                    # −0.1 signature (1 weaver, 0.1 cycles/sec)
    STREAMLINED = "streamlined"            # −0.1 signature, +0.1 evasion (2 weavers, 0.2 cycles/sec)
    MOMENTUM_BRAKES = "momentum_brakes"    # +0.2 tracking for Large (1 weaver, 0.15 cycles/sec)
    STABILITY = "stability"                # +0.1 stability (reduces orientation disruption) (1 weaver, 0.1 cycles/sec)
    
    # Stat boosts (small bonuses)
    STR_BOOST = "str_boost"                # +1 STR (2 weavers, 0.2 cycles/sec)
    DEX_BOOST = "dex_boost"                # +1 DEX (2 weavers, 0.2 cycles/sec)
    CON_BOOST = "con_boost"                # +1 CON (2 weavers, 0.2 cycles/sec)
    INT_BOOST = "int_boost"                # +1 INT (2 weavers, 0.2 cycles/sec)
    WIS_BOOST = "wis_boost"                # +1 WIS (2 weavers, 0.2 cycles/sec)
    CHA_BOOST = "cha_boost"                # +1 CHA (2 weavers, 0.2 cycles/sec)
    
    # Advanced enchantments (expensive)
    DUAL_STAT = "dual_stat"               # +1 to two stats (3 weavers, 0.3 cycles/sec)
    TRIPLE_STAT = "triple_stat"           # +1 to three stats (5 weavers, 0.5 cycles/sec)
    MASTERWORK = "masterwork"             # +2 to all stats (10 weavers, 1.0 cycles/sec)


@dataclass
class Enchantment:
    """An enchantment on a limb"""
    enchantment_type: EnchantmentType
    weavers_required: int  # How many weavers needed to maintain
    cycles_per_second: float  # Cost per second per weaver
    applied_time: float  # When enchantment was applied (for fade tracking)
    is_maintained: bool = True  # Whether currently maintained by weavers
    
    # Drift system (long-term evolution)
    drift_level: float = 0.0  # 0.0 to 1.0 (1.0 = fully drifted)
    drift_effect: Optional[str] = None  # "potency", "cost_reduction", "weaver_reduction", "entropy_resistance", "bonus_effect"
    stable_maintenance_time: float = 0.0  # Time maintained at ≥120% efficiency
    
    # Entropy system (slow decay)
    entropy_level: float = 0.0  # 0.0 to 1.0 (1.0 = fully entropic)
    age: float = 0.0  # Total age of enchantment in seconds
    
    def get_total_cost_per_second(self) -> float:
        """Get total cycle cost per second (weavers × cost per weaver)"""
        if not self.is_maintained:
            return 0.0
        base_cost = self.weavers_required * self.cycles_per_second
        # Apply drift cost reduction
        if self.drift_effect == "cost_reduction" and self.drift_level >= 1.0:
            base_cost *= 0.9  # -10% upkeep cost
        return base_cost
    
    def get_effective_weavers_required(self) -> int:
        """Get effective weavers required (after drift reduction)"""
        base = self.weavers_required
        if self.drift_effect == "weaver_reduction" and self.drift_level >= 1.0:
            base = max(1, base - 1)  # Reduce by 1, minimum 1
        return base


@dataclass
class EnchantedLimb:
    """A limb with enchantments (wrapper around Limb)"""
    limb: Limb
    enchantments: List[Enchantment] = field(default_factory=list)
    
    def get_total_weavers_needed(self) -> int:
        """Get total weavers needed to maintain all enchantments"""
        return sum(e.weavers_required for e in self.enchantments if e.is_maintained)
    
    def get_total_cost_per_second(self) -> float:
        """Get total cycle cost per second for all maintained enchantments"""
        return sum(e.get_total_cost_per_second() for e in self.enchantments)
    
    def get_limb_value(self) -> int:
        """Get base limb value for prioritization"""
        return self.limb.value
    
    def get_limb_rarity(self) -> ItemTier:
        """Get limb tier for prioritization"""
        return self.limb.tier


class WeaverManager:
    """Manages enchantments and weaver maintenance"""
    
    def __init__(self):
        # Weaver specialization tracking (drone_id → specialization type)
        self.weaver_specializations: Dict[str, str] = {}  # "anchor", "flicker", "harmonic", "frugal", "flux"
        self.weaver_work_history: Dict[str, Dict[str, float]] = {}  # drone_id → {enchant_type: time_spent}
        
        # Enchantment definitions (type → weavers required, cost per weaver)
        self.enchantment_definitions: Dict[EnchantmentType, Tuple[int, float]] = {
            # Combat perturbations
            EnchantmentType.STEALTH: (1, 0.1),  # 1 weaver, 0.1 cycles/sec per weaver
            EnchantmentType.STREAMLINED: (2, 0.1),  # 2 weavers, 0.1 cycles/sec per weaver
            EnchantmentType.MOMENTUM_BRAKES: (1, 0.15),  # 1 weaver, 0.15 cycles/sec
            EnchantmentType.STABILITY: (1, 0.1),  # 1 weaver, 0.1 cycles/sec
            
            # Stat boosts
            EnchantmentType.STR_BOOST: (2, 0.1),  # 2 weavers, 0.1 cycles/sec per weaver
            EnchantmentType.DEX_BOOST: (2, 0.1),
            EnchantmentType.CON_BOOST: (2, 0.1),
            EnchantmentType.INT_BOOST: (2, 0.1),
            EnchantmentType.WIS_BOOST: (2, 0.1),
            EnchantmentType.CHA_BOOST: (2, 0.1),
            
            # Advanced
            EnchantmentType.DUAL_STAT: (3, 0.1),  # 3 weavers, 0.1 cycles/sec per weaver
            EnchantmentType.TRIPLE_STAT: (5, 0.1),  # 5 weavers, 0.1 cycles/sec per weaver
            EnchantmentType.MASTERWORK: (10, 0.1),  # 10 weavers, 0.1 cycles/sec per weaver
        }
        
        # Track all enchanted limbs (equipped and in inventory)
        self.enchanted_limbs: List[EnchantedLimb] = []
    
    def apply_enchantment(self, limb: Limb, enchantment_type: EnchantmentType, current_time: float) -> Tuple[bool, str]:
        """
        Apply an enchantment to a limb
        
        Args:
            limb: The limb to enchant
            enchantment_type: Type of enchantment
            current_time: Current game time (for tracking)
        
        Returns:
            (success, message)
        """
        # Check if limb already has this enchantment
        enchanted_limb = self._find_enchanted_limb(limb)
        if enchanted_limb:
            for existing in enchanted_limb.enchantments:
                if existing.enchantment_type == enchantment_type:
                    return False, f"{limb.name} already has {enchantment_type.value} enchantment"
        else:
            # Create new EnchantedLimb wrapper
            enchanted_limb = EnchantedLimb(limb=limb)
            self.enchanted_limbs.append(enchanted_limb)
        
        # Get enchantment definition
        weavers_required, cycles_per_weaver = self.enchantment_definitions[enchantment_type]
        
        # Create enchantment
        enchantment = Enchantment(
            enchantment_type=enchantment_type,
            weavers_required=weavers_required,
            cycles_per_second=cycles_per_weaver,
            applied_time=current_time,
            is_maintained=True
        )
        
        enchanted_limb.enchantments.append(enchantment)
        return True, f"Applied {enchantment_type.value} to {limb.name} (requires {weavers_required} weaver(s))"
    
    def _find_enchanted_limb(self, limb: Limb) -> Optional[EnchantedLimb]:
        """Find EnchantedLimb wrapper for a given limb"""
        for enchanted in self.enchanted_limbs:
            if enchanted.limb is limb:  # Reference equality
                return enchanted
        return None
    
    def update_maintenance(self, delta_time: float, weaver_count: int, available_cycles: float, 
                          efficiency_cascade: Optional[Dict] = None, 
                          weaver_efficiency: float = 100.0, cycle_efficiency: float = 100.0,
                          alive_drones: Optional[List] = None) -> Dict:
        """
        Update enchantment maintenance
        
        Prioritization:
        1. Sort by weavers_required (fewest first)
        2. Then by value (lowest first)
        3. Then by rarity (lowest first - BASIC < STANDARD < ADVANCED < LEGENDARY)
        
        Args:
            delta_time: Time elapsed
            weaver_count: Number of weavers assigned
            available_cycles: Available cycles for maintenance
        
        Returns:
            {
                "maintained": int,
                "faded": int,
                "total_cost": float,
                "cycles_spent": float
            }
        """
        # Get all enchantments that need maintenance
        all_enchantments: List[Tuple[Enchantment, EnchantedLimb]] = []
        for enchanted_limb in self.enchanted_limbs:
            for enchantment in enchanted_limb.enchantments:
                if enchantment.is_maintained:
                    all_enchantments.append((enchantment, enchanted_limb))
        
        # Sort by prioritization: (weavers_required, value, rarity)
        # Lower = higher priority
        def get_priority(enchant_data: Tuple[Enchantment, EnchantedLimb]) -> Tuple[int, int, int]:
            enchant, enchanted_limb = enchant_data
            # Rarity order: BASIC=0, STANDARD=1, ADVANCED=2, LEGENDARY=3
            rarity_order = {
                ItemTier.BASIC: 0,
                ItemTier.STANDARD: 1,
                ItemTier.ADVANCED: 2,
                ItemTier.LEGENDARY: 3
            }
            return (
                enchant.weavers_required,  # Fewest weavers first
                enchanted_limb.get_limb_value(),  # Lowest value first
                rarity_order.get(enchanted_limb.get_limb_rarity(), 0)  # Lowest rarity first
            )
        
        all_enchantments.sort(key=get_priority)
        
        # Allocate weavers and cycles
        weavers_remaining = weaver_count
        cycles_remaining = available_cycles
        maintained_count = 0
        faded_count = 0
        total_cost = 0.0
        
        # Track weaver work history for specialization
        weaver_ids = []
        if alive_drones:
            weaver_ids = [d.id for d in alive_drones if d.current_job == 'weaver']
        
        for enchantment, enchanted_limb in all_enchantments:
            # Use effective weavers required (after drift reduction)
            effective_weavers_needed = enchantment.get_effective_weavers_required()
            
            if weavers_remaining >= effective_weavers_needed:
                # Can maintain this enchantment
                cost_per_second = enchantment.get_total_cost_per_second()
                cost_this_tick = cost_per_second * delta_time
                
                if cycles_remaining >= cost_this_tick:
                    # Can afford maintenance
                    cycles_remaining -= cost_this_tick
                    total_cost += cost_this_tick
                    weavers_remaining -= effective_weavers_needed
                    enchantment.is_maintained = True
                    maintained_count += 1
                    
                    # Update enchantment age
                    enchantment.age += delta_time
                    
                    # Process drift (efficiency ≥ 120% for long periods)
                    efficiency = min(weaver_efficiency, cycle_efficiency)
                    if efficiency >= 120.0:
                        enchantment.stable_maintenance_time += delta_time
                        # Drift threshold: 10-20 minutes (600-1200 seconds)
                        drift_threshold = 900.0  # 15 minutes
                        if enchantment.stable_maintenance_time >= drift_threshold and enchantment.drift_level < 1.0:
                            # Enchantment drifts (settles into limb)
                            drift_progress = delta_time / 300.0  # 5 minutes to fully drift
                            enchantment.drift_level = min(1.0, enchantment.drift_level + drift_progress)
                            
                            # Assign drift effect on first drift (randomly pick one)
                            if enchantment.drift_effect is None and enchantment.drift_level >= 0.1:
                                import random
                                drift_options = ["potency", "cost_reduction", "weaver_reduction", "entropy_resistance", "bonus_effect"]
                                enchantment.drift_effect = random.choice(drift_options)
                    else:
                        # Reset stable time if efficiency drops
                        enchantment.stable_maintenance_time = 0.0
                    
                    # Process entropy (slow decay when efficiency < 100%)
                    if efficiency < 100.0:
                        # Entropy accumulates faster with lower efficiency
                        entropy_rate = (100.0 - efficiency) / 100.0 * 0.0001 * delta_time  # Up to 0.0001/sec at 0% efficiency
                        # Apply entropy resistance from drift
                        if enchantment.drift_effect == "entropy_resistance" and enchantment.drift_level >= 1.0:
                            entropy_rate *= 0.75  # 25% entropy resistance
                        enchantment.entropy_level = min(1.0, enchantment.entropy_level + entropy_rate)
                    elif efficiency >= 120.0:
                        # High efficiency cleans entropy
                        entropy_cleanup = 0.0002 * delta_time  # Slow cleanup
                        enchantment.entropy_level = max(0.0, enchantment.entropy_level - entropy_cleanup)
                    
                    # Entropy effects (apply penalties)
                    if enchantment.entropy_level > 0.3:
                        # Entropy causes instability flickers (very rare)
                        flicker_chance = (enchantment.entropy_level - 0.3) * 0.00001 * delta_time
                        if random.random() < flicker_chance:
                            # Temporary disable (flicker)
                            enchantment.is_maintained = False
                            # Will be restored next tick if weavers available
                else:
                    # Can't afford cycles - fade enchantment
                    enchantment.is_maintained = False
                    faded_count += 1
            else:
                # Not enough weavers - fade enchantment
                enchantment.is_maintained = False
                faded_count += 1
        
        # Process fade (unmaintained enchantments degrade over time)
        fade_rate_mult = 1.0
        if efficiency_cascade:
            fade_rate_mult = efficiency_cascade.get("enchantment_drop_rate", 1.0)
        self._process_fade(delta_time, fade_rate_mult)
        
        return {
            "maintained": maintained_count,
            "faded": faded_count,
            "total_cost": total_cost,
            "cycles_spent": total_cost
        }
    
    def _process_fade(self, delta_time: float, fade_rate_multiplier: float = 1.0):
        """
        Process enchantment fade for unmaintained enchantments
        
        Unmaintained enchantments fade over time (30 seconds to fully fade)
        
        Args:
            delta_time: Time elapsed
            fade_rate_multiplier: Multiplier from efficiency cascade (1.0 = normal, >1.0 = faster fade)
        """
        base_fade_time = 30.0  # 30 seconds to fully fade
        fade_time = base_fade_time / fade_rate_multiplier  # Faster fade when efficiency is low
        fade_rate = delta_time / fade_time
        
        for enchanted_limb in self.enchanted_limbs:
            for enchantment in list(enchanted_limb.enchantments):  # Copy list for safe removal
                if not enchantment.is_maintained:
                    # Track fade progress (0.0 to 1.0)
                    if not hasattr(enchantment, 'fade_progress'):
                        enchantment.fade_progress = 0.0
                    
                    enchantment.fade_progress += fade_rate
                    
                    # Remove when fully faded
                    if enchantment.fade_progress >= 1.0:
                        enchanted_limb.enchantments.remove(enchantment)
                        if len(enchanted_limb.enchantments) == 0:
                            # Remove EnchantedLimb if no enchantments left
                            self.enchanted_limbs.remove(enchanted_limb)
    
    def get_enchantment_bonuses(self, limb: Limb, overclock_bonuses: Optional[Dict] = None) -> Dict[str, float]:
        """
        Get combat bonuses from enchantments on a limb
        
        Args:
            limb: The limb to check
            overclock_bonuses: Optional overclock bonuses from same limb (for cross-system effects)
        
        Returns:
            {
                "signature_mod": float,
                "evasion_mod": float,
                "tracking_mod": float,
                "stability_mod": float,
                "stat_bonuses": Dict[str, int]
            }
        """
        enchanted_limb = self._find_enchanted_limb(limb)
        if not enchanted_limb:
            return {
                "signature_mod": 0.0,
                "evasion_mod": 0.0,
                "tracking_mod": 0.0,
                "stability_mod": 0.0,
                "stat_bonuses": {}
            }
        
        signature_mod = 0.0
        evasion_mod = 0.0
        tracking_mod = 0.0
        stability_mod = 0.0
        stat_bonuses = {}
        
        for enchantment in enchanted_limb.enchantments:
            if not enchantment.is_maintained:
                continue  # Faded enchantments don't provide bonuses
            
            # Base enchantment effect
            base_potency = 1.0
            # Apply drift potency bonus
            if enchantment.drift_effect == "potency" and enchantment.drift_level >= 1.0:
                base_potency = 1.05  # +5% potency
            
            # Apply entropy penalty (reduces effectiveness)
            entropy_penalty = 1.0 - (enchantment.entropy_level * 0.1)  # Up to 10% reduction
            effective_potency = base_potency * entropy_penalty
            
            if enchantment.enchantment_type == EnchantmentType.STEALTH:
                signature_mod -= 0.1 * effective_potency
            elif enchantment.enchantment_type == EnchantmentType.STREAMLINED:
                signature_mod -= 0.1 * effective_potency
                evasion_mod += 0.1 * effective_potency
                # Drift bonus effect: +0.02 dodge burst when hit
                if enchantment.drift_effect == "bonus_effect" and enchantment.drift_level >= 1.0:
                    evasion_mod += 0.02
            elif enchantment.enchantment_type == EnchantmentType.MOMENTUM_BRAKES:
                # Only applies to Large (checked in combat system)
                tracking_mod += 0.2 * effective_potency
            elif enchantment.enchantment_type == EnchantmentType.STABILITY:
                stability_mod += 0.1 * effective_potency
                # Entropy resistance from drift (handled in entropy accumulation)
            elif enchantment.enchantment_type == EnchantmentType.STR_BOOST:
                stat_bonuses['STR'] = stat_bonuses.get('STR', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.DEX_BOOST:
                stat_bonuses['DEX'] = stat_bonuses.get('DEX', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.CON_BOOST:
                stat_bonuses['CON'] = stat_bonuses.get('CON', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.INT_BOOST:
                stat_bonuses['INT'] = stat_bonuses.get('INT', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.WIS_BOOST:
                stat_bonuses['WIS'] = stat_bonuses.get('WIS', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.CHA_BOOST:
                stat_bonuses['CHA'] = stat_bonuses.get('CHA', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.DUAL_STAT:
                stat_bonuses['STR'] = stat_bonuses.get('STR', 0) + int(1 * effective_potency)
                stat_bonuses['DEX'] = stat_bonuses.get('DEX', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.TRIPLE_STAT:
                stat_bonuses['STR'] = stat_bonuses.get('STR', 0) + int(1 * effective_potency)
                stat_bonuses['DEX'] = stat_bonuses.get('DEX', 0) + int(1 * effective_potency)
                stat_bonuses['CON'] = stat_bonuses.get('CON', 0) + int(1 * effective_potency)
            elif enchantment.enchantment_type == EnchantmentType.MASTERWORK:
                for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']:
                    stat_bonuses[stat] = stat_bonuses.get(stat, 0) + int(2 * effective_potency)
        
        # Cross-system effects: Enchant + Overclock interactions
        if overclock_bonuses and overclock_bonuses.get("stat_boost_percent", 0) > 0:
            overclock_stat = overclock_bonuses.get("stat_type")
            overclock_boost = overclock_bonuses.get("stat_boost_percent", 0)
            
            # Check for synergies/interferences with each enchantment
            for enchantment in enchanted_limb.enchantments:
                if not enchantment.is_maintained:
                    continue
                
                # Positive synergies
                if enchantment.enchantment_type == EnchantmentType.STREAMLINED and overclock_stat == "DEX":
                    # Streamlined + speed overclock → +0.02 extra evasion
                    evasion_mod += 0.02
                elif enchantment.enchantment_type == EnchantmentType.STABILITY and overclock_stat in ["STR", "CON"]:
                    # Stability + power overclock → strain builds 10% slower (handled in alchemist system)
                    pass  # This is handled via efficiency in alchemist maintenance
                elif enchantment.enchantment_type == EnchantmentType.STEALTH and overclock_stat == "DEX":
                    # Stealth + accuracy overclock → tiny tracking bump
                    tracking_mod += 0.01
                
                # Negative interferences
                if enchantment.enchantment_type == EnchantmentType.MOMENTUM_BRAKES and overclock_stat == "DEX":
                    # Momentum Brakes + speed overclock → reduces turn rate (tracking penalty)
                    tracking_mod -= 0.05
                elif enchantment.enchantment_type == EnchantmentType.MASTERWORK and overclock_bonuses.get("strain_level", 0) > 0.5:
                    # Masterwork + high-strain overclock → +20% strain (handled in alchemist system)
                    pass  # This is handled via strain accumulation multiplier
                elif enchantment.enchantment_type == EnchantmentType.TRIPLE_STAT and overclock_boost > 0.15:
                    # Triple-stat + rare overclock → +cycle cost (handled in maintenance)
                    pass  # This is handled via cost multiplier in maintenance
        
        return {
            "signature_mod": signature_mod,
            "evasion_mod": evasion_mod,
            "tracking_mod": tracking_mod,
            "stability_mod": stability_mod,
            "stat_bonuses": stat_bonuses
        }
    
    def handle_limb_loss(self, limb: Limb, current_time: float) -> Optional[Dict]:
        """
        Handle enchantment echoes when a limb is lost
        
        Args:
            limb: The limb that was lost
            current_time: Current game time
        
        Returns:
            Echo effect dict or None if no enchantments
            {
                "echo_type": str,  # "stealth", "streamlined", "stability", etc.
                "duration": float,  # 5-10 seconds
                "effects": Dict[str, float]  # Temporary bonuses
            }
        """
        enchanted_limb = self._find_enchanted_limb(limb)
        if not enchanted_limb or not enchanted_limb.enchantments:
            return None
        
        # Find the most powerful enchantment (for echo effect)
        main_enchantment = None
        for enchantment in enchanted_limb.enchantments:
            if enchantment.is_maintained:
                if main_enchantment is None or enchantment.weavers_required > main_enchantment.weavers_required:
                    main_enchantment = enchantment
        
        if not main_enchantment:
            return None
        
        # Create echo effect (half potency, temporary)
        echo_duration = random.uniform(5.0, 10.0)  # 5-10 seconds
        echo_effects = {}
        
        if main_enchantment.enchantment_type == EnchantmentType.STEALTH:
            echo_effects["signature_mod"] = -0.05  # Half of -0.1
        elif main_enchantment.enchantment_type == EnchantmentType.STREAMLINED:
            echo_effects["signature_mod"] = -0.05
            echo_effects["evasion_mod"] = 0.05
        elif main_enchantment.enchantment_type == EnchantmentType.STABILITY:
            echo_effects["stability_mod"] = 0.05
            echo_effects["grapple_resist"] = 0.25  # Resist grapple for duration
        elif main_enchantment.enchantment_type == EnchantmentType.MOMENTUM_BRAKES:
            echo_effects["tracking_mod"] = 0.1  # Half of 0.2
        elif main_enchantment.enchantment_type in [EnchantmentType.STR_BOOST, EnchantmentType.DEX_BOOST, 
                                                    EnchantmentType.CON_BOOST, EnchantmentType.INT_BOOST,
                                                    EnchantmentType.WIS_BOOST, EnchantmentType.CHA_BOOST]:
            # Stat echo: +1 temp stat for next few attacks
            stat_name = main_enchantment.enchantment_type.value.replace("_boost", "").upper()
            echo_effects["temp_stat"] = stat_name
            echo_effects["temp_stat_value"] = 1
            echo_effects["attack_count"] = 3  # Lasts for 3 attacks
        
        # Remove enchantments from lost limb
        enchanted_limb.enchantments.clear()
        if len(enchanted_limb.enchantments) == 0:
            self.enchanted_limbs.remove(enchanted_limb)
        
        return {
            "echo_type": main_enchantment.enchantment_type.value,
            "duration": echo_duration,
            "expires_at": current_time + echo_duration,
            "effects": echo_effects
        }
    
    def _update_weaver_specializations(self, weaver_ids: List[str]):
        """
        Update weaver specializations based on work history
        
        Specializations:
        - anchor: Maintains rare/masterwork best
        - flicker: Great at re-stabilizing fading enchants
        - harmonic: Bonus to multi-stat enchants
        - frugal: Reduces upkeep on common enchants
        - flux: More efficient during pulse events
        """
        for weaver_id in weaver_ids:
            if weaver_id not in self.weaver_work_history:
                continue
            
            history = self.weaver_work_history[weaver_id]
            total_time = sum(history.values())
            if total_time < 300.0:  # Need at least 5 minutes of work
                continue
            
            # Calculate specialization scores
            anchor_score = history.get("masterwork", 0.0) + history.get("triple_stat", 0.0) * 0.5
            flicker_score = history.get("stealth", 0.0) + history.get("streamlined", 0.0)  # Common enchants
            harmonic_score = history.get("dual_stat", 0.0) + history.get("triple_stat", 0.0) + history.get("masterwork", 0.0)
            frugal_score = history.get("stealth", 0.0) + history.get("stability", 0.0)  # Low-cost enchants
            flux_score = history.get("momentum_brakes", 0.0)  # Rare enchant
            
            # Determine specialization (highest score wins)
            scores = {
                "anchor": anchor_score,
                "flicker": flicker_score,
                "harmonic": harmonic_score,
                "frugal": frugal_score,
                "flux": flux_score
            }
            
            max_specialization = max(scores.items(), key=lambda x: x[1])
            if max_specialization[1] > total_time * 0.3:  # At least 30% of work in this area
                self.weaver_specializations[weaver_id] = max_specialization[0]
            else:
                # No clear specialization yet
                self.weaver_specializations[weaver_id] = None
    
    def get_maintenance_status(self) -> Dict:
        """Get status of all enchantments and maintenance"""
        total_enchantments = 0
        total_weavers_needed = 0
        total_cost_per_second = 0.0
        maintained_count = 0
        faded_count = 0
        
        for enchanted_limb in self.enchanted_limbs:
            for enchantment in enchanted_limb.enchantments:
                total_enchantments += 1
                if enchantment.is_maintained:
                    total_weavers_needed += enchantment.weavers_required
                    total_cost_per_second += enchantment.get_total_cost_per_second()
                    maintained_count += 1
                else:
                    faded_count += 1
        
        return {
            "total_enchantments": total_enchantments,
            "total_weavers_needed": total_weavers_needed,
            "total_cost_per_second": total_cost_per_second,
            "maintained": maintained_count,
            "faded": faded_count
        }
    
    def get_weaver_efficiency(self, weaver_count: int) -> float:
        """
        Calculate weaver efficiency as a percentage
        
        Formula: (weaver_capacity / weaver_required) × 100
        
        Returns:
            Efficiency percentage (100.0 = exactly enough, >100 = surplus, <100 = deficit)
        """
        status = self.get_maintenance_status()
        total_required = status["total_weavers_needed"]
        
        if total_required == 0:
            return 100.0  # No enchantments = 100% efficiency (nothing to maintain)
        
        efficiency = (weaver_count / total_required) * 100.0
        return efficiency
    
    def get_cycle_efficiency(self, cycle_income_per_second: float) -> float:
        """
        Calculate cycle efficiency for enchantment maintenance
        
        Formula: (cycle_income / cycle_upkeep_for_enchants) × 100
        
        Args:
            cycle_income_per_second: Current cycle income rate (from gathering)
        
        Returns:
            Efficiency percentage (100.0 = exactly enough, >100 = surplus, <100 = deficit)
        """
        status = self.get_maintenance_status()
        upkeep_per_second = status["total_cost_per_second"]
        
        if upkeep_per_second == 0:
            return 100.0  # No enchantments = 100% efficiency (nothing to maintain)
        
        if cycle_income_per_second == 0:
            return 0.0  # No income = 0% efficiency
        
        efficiency = (cycle_income_per_second / upkeep_per_second) * 100.0
        return efficiency
    
    def to_dict(self) -> Dict:
        """Serialize for saving"""
        return {
            "enchanted_limbs": [
                {
                    "limb_id": id(enchanted.limb),  # Reference ID
                    "enchantments": [
                        {
                            "type": e.enchantment_type.value,
                            "weavers_required": e.weavers_required,
                            "cycles_per_second": e.cycles_per_second,
                            "applied_time": e.applied_time,
                            "is_maintained": e.is_maintained
                        }
                        for e in enchanted.enchantments
                    ]
                }
                for enchanted in self.enchanted_limbs
            ]
        }
    
    def from_dict(self, data: Dict):
        """Deserialize from save"""
        # TODO: Reconstruct EnchantedLimb objects from saved data
        # This requires limb references to be restored first
        pass

