"""
COMBAT SYSTEM
Turn-based combat with full stat mechanics and raid pause system
"""

import random
import time
from typing import List, Tuple, Optional, TYPE_CHECKING, Dict
from dataclasses import dataclass, field

if TYPE_CHECKING:
    pass  # Forward reference for Fighter type


@dataclass
class Fighter:
    """Combat participant"""
    name: str
    stats: dict  # STR, DEX, CON, INT, WIS, CHA
    hp: int
    max_hp: int
    size: str = "small"  # "small", "medium", "large"
    is_alive: bool = True
    is_raider: bool = False  # Track if this is a raider (for stat scaling)
    orientation_disruption_turns: int = 0  # Soft state: tracking penalty after being hit
    limb_count: int = 4  # 1=head, 2=head+arms, 3=head+arms+torso, 4=head+arms+torso+legs
    grappled_by: Optional['Fighter'] = None  # Stateful: who is grappling this fighter
    grappling: Optional['Fighter'] = None  # Stateful: who this fighter is grappling
    range_bracket: str = "close"  # "close", "medium", "long" - current range to target
    momentum: float = 0.0  # Movement momentum (0.0 to 1.0)
    unique_passives: Optional[List[Dict]] = None  # Unique passive abilities (from Drone)
    enchantment_bonuses: Optional[Dict[str, float]] = None  # Enchantment bonuses (signature_mod, evasion_mod, tracking_mod, stability_mod, stat_bonuses)
    
    def get_level(self) -> int:
        """Calculate level from total stats"""
        total = sum(self.stats.values())
        return max(1, int(total - 5))
    
    def get_base_damage(self) -> float:
        """Base damage per second"""
        return self.get_level() * 1.6
    
    def take_damage(self, amount: float) -> bool:
        """
        Apply damage, return True if died
        """
        self.hp -= int(amount)
        if self.hp <= 0:
            self.hp = 0
            self.is_alive = False
            return True
        return False
    
    def scale_raider_stat(self):
        """
        Raiders gain +1 to a random stat
        Called once per minute during raid
        """
        if not self.is_raider:
            return
        
        stat_keys = list(self.stats.keys())
        random_stat = random.choice(stat_keys)
        self.stats[random_stat] += 1
        
        # Recalculate HP if CON increased
        if random_stat == 'CON':
            old_max_hp = self.max_hp
            self.max_hp = 10 + (self.stats['CON'] * 10)
            hp_gain = self.max_hp - old_max_hp
            self.hp += hp_gain  # Heal by the HP increase


@dataclass
class RaidState:
    """
    Tracks raid combat state for pause/resume functionality
    """
    attackers: List[Fighter]
    defenders: List[Fighter]
    is_paused: bool = False
    is_active: bool = True
    turn: int = 0
    raid_start_time: float = field(default_factory=time.time)
    total_combat_time: float = 0.0  # Excludes paused time
    last_scale_time: float = 0.0  # Last time raiders scaled
    combat_log: List[dict] = field(default_factory=list)
    raid_id: int = 0
    
    def get_alive_attackers(self) -> List[Fighter]:
        return [f for f in self.attackers if f.is_alive]
    
    def get_alive_defenders(self) -> List[Fighter]:
        return [f for f in self.defenders if f.is_alive]
    
    def scale_raiders(self):
        """
        Scale all living raiders by +1 random stat
        Called every 60 seconds of combat time
        """
        for raider in self.get_alive_attackers():
            if raider.is_raider:
                raider.scale_raider_stat()


class CombatResolver:
    """Resolves turn-based combat with pause/resume support"""
    
    def __init__(self):
        self.active_raids: List[RaidState] = []
        self.current_raid: Optional[RaidState] = None
    
    def _get_signature_radius(self, size: str, limb_count: int = 4) -> float:
        """
        Get grabbable surface area (signature radius) based on body parts
        
        Physical logic:
        - Small (head only): Minimal surface = tiny signature
        - Medium (head + arms): Moderate surface = medium signature
        - Large (head + arms + legs): Maximum surface = huge signature
        
        Limb-loss effects (monotonic drift):
        - Large missing legs → signature down, evasion up (becomes "large-ish medium that floats")
        - Medium missing arms → signature down, evasion up (becomes "fat small")
        - Small → nothing to lose (baseline form, hard-locked)
        """
        size = size.lower()
        base_signature = 0.0
        if size == "small":
            base_signature = 0.5  # Tiny signature - hard to grab
        elif size == "medium":
            base_signature = 1.0  # Medium signature
        elif size == "large":
            base_signature = 2.0  # Huge signature - easy to grab
        else:
            base_signature = 1.0  # Default
        
        # Limb-loss penalty: fewer limbs = smaller signature (monotonic drift)
        # 4 limbs = full, 3 limbs = -0.1, 2 limbs = -0.2, 1 limb = -0.3
        limb_penalty = (4 - limb_count) * 0.1
        signature = max(0.1, base_signature - limb_penalty)
        
        return signature
    
    def _get_tracking_ability(self, size: str) -> float:
        """
        Get tracking ability based on attacker size (physical affordances)
        
        Physical logic:
        - Small attackers: High tracking vs Large (can track huge targets), but struggles vs Medium
        - Medium attackers: Good tracking - optimized for Small targets
        - Large attackers: Moderate tracking - struggles with Small, good vs Medium
        """
        size = size.lower()
        if size == "small":
            return 1.8  # High tracking - very agile, but Medium can evade better
        elif size == "medium":
            return 1.5  # Good tracking - can catch smalls
        elif size == "large":
            return 1.0  # Moderate tracking - can track Medium well
        return 1.0  # Default
    
    def _get_base_evasion(self, size: str, limb_count: int = 4) -> float:
        """
        Get base evasion based on target size (mobility type)
        
        Physical logic:
        - Small: High base evasion - floating, erratic
        - Medium: Moderate evasion - floating, can evade Small's attacks but not Large's
        - Large: Low evasion - walking, high inertia
        
        Limb-loss effects (monotonic drift):
        - Large missing legs → becomes floaty (evasion up)
        - Medium missing arms → becomes more slippery (evasion up)
        - Small → nothing to lose (baseline form, hard-locked)
        """
        size = size.lower()
        base_evasion = 0.0
        if size == "small":
            base_evasion = 0.7  # High evasion - floating, erratic
        elif size == "medium":
            base_evasion = 0.5  # Moderate evasion - floating, can evade Small but Large can grab
        elif size == "large":
            base_evasion = 0.1  # Low evasion - walking, high inertia
        else:
            base_evasion = 0.4  # Default
        
        # Limb-loss bonus: fewer limbs = more evasion (monotonic drift toward simpler form)
        # Large missing legs → becomes floaty like Medium
        # Medium missing arms → becomes slippery like Small
        # 4 limbs = base, 3 limbs = +0.05, 2 limbs = +0.1, 1 limb = +0.15
        limb_bonus = (4 - limb_count) * 0.05
        evasion = min(0.9, base_evasion + limb_bonus)  # Cap at 0.9
        
        return evasion
    
    def _get_stability(self, size: str, limb_count: int = 4) -> float:
        """
        Get stability - how easy it is for body to stay in control after impact
        
        Physical logic:
        - Small: Very low stability (gets knocked around, tumbles)
        - Medium: Moderate stability
        - Large: High stability (heavy, planted, can resist shove/grab effects)
        - Fewer limbs = less stability (monotonic drift)
        """
        size = size.lower()
        base_stability = 0.0
        if size == "small":
            base_stability = 0.2  # Very low - gets knocked around
        elif size == "medium":
            base_stability = 0.5  # Moderate
        elif size == "large":
            base_stability = 0.8  # High - heavy, planted
        
        # Limb-loss penalty: fewer limbs = less stability
        # 4 limbs = full, 3 limbs = -0.1, 2 limbs = -0.2, 1 limb = -0.3
        limb_penalty = (4 - limb_count) * 0.1
        stability = max(0.0, base_stability - limb_penalty)
        
        return stability
    
    def _get_mass(self, size: str) -> float:
        """
        Get mass for mass ratio calculations
        
        Physical logic:
        - Small: Low mass (0.5)
        - Medium: Moderate mass (1.0)
        - Large: High mass (2.0)
        """
        size = size.lower()
        if size == "small":
            return 0.5
        elif size == "medium":
            return 1.0
        elif size == "large":
            return 2.0
        return 1.0  # Default
    
    def _calculate_mass_ratio(self, attacker: Fighter, defender: Fighter) -> float:
        """
        Calculate mass ratio for grappling effectiveness
        
        Formula: attacker_mass / defender_mass
        
        Physical logic:
        - Two Mediums can pin a Large (combined mass ratio beats it)
        - Large can't pin Small for long (Small wiggles out)
        - Small + Small can't pin a Medium
        - One Medium can briefly pin Large, but not hold it
        """
        attacker_mass = self._get_mass(attacker.size)
        defender_mass = self._get_mass(defender.size)
        
        if defender_mass == 0:
            return 1.0  # Avoid division by zero
        
        return attacker_mass / defender_mass
    
    def calculate_hit_chance(self, attacker: Fighter, defender: Fighter) -> float:
        """
        Calculate chance to hit using physical grabbability system
        
        Formula: (attacker_tracking × target_signature) / (1.0 + target_evasion)
        
        Physical logic:
        - Small vs Large: Small's high tracking × Large's huge signature = Small wins
        - Medium vs Small: Medium's good tracking × Small's tiny signature = Medium can grab
        - Large vs Medium: Large's tracking × Medium's signature = Large wins
        - Small vs Medium: Small struggles (Medium can evade Small's attacks)
        
        Clamped between 5% and 95% (as percentage)
        """
        # Update range bracket (dynamic positioning)
        self._update_range_bracket(attacker, defender)
        
        # Get physical properties (with limb-loss effects)
        attacker_tracking = self._get_tracking_ability(attacker.size)
        target_signature = self._get_signature_radius(defender.size, defender.limb_count)
        base_evasion = self._get_base_evasion(defender.size, defender.limb_count)
        
        # Range bracket tracking penalty
        range_penalty = self._get_range_tracking_penalty(attacker, defender)
        attacker_tracking *= range_penalty
        
        # Apply unique passives as perturbations (small magnitudes, flavor pressure)
        # Stealth Systems: −0.1 signature
        # Streamlined Body: −0.1 signature, +0.1 evasion
        # Momentum Brakes: +0.2 tracking for Large
        unique_signature_mod = self._get_unique_signature_modifier(defender)
        unique_evasion_mod = self._get_unique_evasion_modifier(defender)
        unique_tracking_mod = self._get_unique_tracking_modifier(attacker)
        
        # Apply enchantment bonuses (from Weaver system)
        enchant_signature_mod = 0.0
        enchant_evasion_mod = 0.0
        enchant_tracking_mod = 0.0
        if defender.enchantment_bonuses:
            enchant_signature_mod = defender.enchantment_bonuses.get('signature_mod', 0.0)
            enchant_evasion_mod = defender.enchantment_bonuses.get('evasion_mod', 0.0)
        if attacker.enchantment_bonuses:
            enchant_tracking_mod = attacker.enchantment_bonuses.get('tracking_mod', 0.0)
            # Momentum Brakes only applies to Large
            if attacker.size.lower() == "large":
                enchant_tracking_mod = attacker.enchantment_bonuses.get('tracking_mod', 0.0)
        
        target_signature += unique_signature_mod + enchant_signature_mod
        base_evasion += unique_evasion_mod + enchant_evasion_mod
        attacker_tracking += unique_tracking_mod + enchant_tracking_mod
        
        # Momentum affects tracking (high momentum = lower tracking)
        momentum_penalty = 1.0 - (attacker.momentum * 0.3)  # Up to 30% tracking penalty
        attacker_tracking *= momentum_penalty
        
        # Momentum affects defender evasion (high momentum = harder to dodge)
        # High momentum attacker = defender has harder time evading (momentum = force)
        momentum_evasion_penalty = defender.momentum * 0.2  # Up to 20% evasion penalty when moving fast
        
        # Grapple effects: grappled target has reduced evasion and increased signature
        if defender.grappled_by is not None:
            # Grappled = easier to hit (signature up, evasion down)
            target_signature *= 1.5  # 50% larger signature when grappled
            base_evasion *= 0.5  # 50% evasion penalty when grappled
        
        # Add stat-based evasion bonus (DEX + WIS contribute to dodging)
        stat_evasion = (defender.stats.get('DEX', 1) + defender.stats.get('WIS', 1)) * 0.01
        total_evasion = base_evasion + stat_evasion - momentum_evasion_penalty
        total_evasion = max(0.0, total_evasion)  # Can't go negative
        
        # Orientation disruption penalty (soft state tracking penalty)
        # Defender gets jostled/disoriented after being hit
        # Stability reduces disruption penalty (higher stability = less jostled)
        orientation_penalty = 0.0
        if defender.orientation_disruption_turns > 0:
            # Size difference affects disruption severity
            size_diff = self._get_size_difference(attacker.size, defender.size)
            base_orientation_penalty = size_diff * 0.1  # Up to 0.3 tracking penalty
            
            # Stability reduces disruption (higher stability = less penalty)
            base_stability = self._get_stability(defender.size, defender.limb_count)
            stability_mod = 0.0
            if defender.enchantment_bonuses:
                stability_mod = defender.enchantment_bonuses.get('stability_mod', 0.0)
            defender_stability = base_stability + stability_mod
            
            # Stability reduces orientation penalty (0.0 to 0.8 stability = 0% to 50% reduction)
            stability_resistance = defender_stability * 0.625  # Up to 50% reduction at max stability
            orientation_penalty = base_orientation_penalty * (1.0 - stability_resistance)
            
            attacker_tracking *= (1.0 - orientation_penalty)
        
        # RPS matchup penalties (disadvantage matchups)
        # These represent the physical disadvantages in the RPS triangle
        matchup_penalty = 1.0
        if attacker.size.lower() == "small" and defender.size.lower() == "medium":
            # Medium beats Small - Medium can evade/block Small's attacks
            matchup_penalty = 0.35  # Small has 65% penalty vs Medium
        elif attacker.size.lower() == "medium" and defender.size.lower() == "large":
            # Large beats Medium - Large can grab and control Medium
            matchup_penalty = 0.22  # Medium has 78% penalty vs Large
        elif attacker.size.lower() == "large" and defender.size.lower() == "small":
            # Small beats Large - Large can't catch Small
            matchup_penalty = 0.5  # Large has 50% penalty vs Small (already low due to tracking)
        
        # Calculate hit chance using physical formula
        base_hit = (attacker_tracking * target_signature * matchup_penalty) / (1.0 + total_evasion)
        
        # Convert to percentage and clamp between 5% and 95%
        hit_chance_percent = base_hit * 100.0
        hit_chance_percent = max(5.0, min(95.0, hit_chance_percent))
        
        return float(hit_chance_percent)
    
    def _get_size_difference(self, size1: str, size2: str) -> float:
        """
        Get size difference factor for orientation disruption
        
        Returns: 0.0 (same size) to 1.0 (maximum difference)
        """
        size_order = {"small": 0, "medium": 1, "large": 2}
        s1 = size_order.get(size1.lower(), 1)
        s2 = size_order.get(size2.lower(), 1)
        return abs(s1 - s2) / 2.0  # Normalize to 0.0-1.0
    
    def _get_range_tracking_penalty(self, attacker: Fighter, defender: Fighter) -> float:
        """
        Get tracking penalty based on range bracket
        
        Physical logic:
        - Close range: full tracking (no penalty)
        - Medium range: tracking penalty (size-based)
        - Long range: significant tracking penalty (size-based)
        
        Size-based range preferences:
        - Small = close range preference (high tracking at close)
        - Medium = medium range preference
        - Large = medium range preference (can't get too close)
        """
        range_bracket = attacker.range_bracket.lower()
        
        if range_bracket == "close":
            return 1.0  # Full tracking at close range
        elif range_bracket == "medium":
            # Medium range penalty based on attacker size
            if attacker.size.lower() == "small":
                return 0.7  # Small loses tracking at medium range
            elif attacker.size.lower() == "medium":
                return 0.9  # Medium maintains good tracking
            elif attacker.size.lower() == "large":
                return 0.85  # Large maintains decent tracking
        elif range_bracket == "long":
            # Long range penalty (significant)
            if attacker.size.lower() == "small":
                return 0.3  # Small struggles at long range
            elif attacker.size.lower() == "medium":
                return 0.5  # Medium can track at long range
            elif attacker.size.lower() == "large":
                return 0.6  # Large maintains better tracking at long range
        
        return 1.0  # Default (close range)
    
    def _get_unique_signature_modifier(self, fighter: Fighter) -> float:
        """
        Get signature modifier from unique passives
        
        Physical passives:
        - Stealth Systems: −0.1 signature
        - Streamlined Body: −0.1 signature
        
        Returns: Modifier to add to signature (negative = smaller signature)
        """
        if fighter.unique_passives is None:
            return 0.0
        
        modifier = 0.0
        for passive in fighter.unique_passives:
            passive_type = passive.get('type', '')
            if passive_type == 'stealth_systems':
                modifier -= 0.1  # −0.1 signature
            elif passive_type == 'streamlined_body':
                modifier -= 0.1  # −0.1 signature
        
        return modifier
    
    def _get_unique_evasion_modifier(self, fighter: Fighter) -> float:
        """
        Get evasion modifier from unique passives
        
        Physical passives:
        - Streamlined Body: +0.1 evasion
        
        Returns: Modifier to add to evasion
        """
        if fighter.unique_passives is None:
            return 0.0
        
        modifier = 0.0
        for passive in fighter.unique_passives:
            passive_type = passive.get('type', '')
            if passive_type == 'streamlined_body':
                modifier += 0.1  # +0.1 evasion
        
        return modifier
    
    def _get_unique_tracking_modifier(self, fighter: Fighter) -> float:
        """
        Get tracking modifier from unique passives
        
        Physical passives:
        - Momentum Brakes: +0.2 tracking for Large
        
        Returns: Modifier to add to tracking
        """
        if fighter.unique_passives is None:
            return 0.0
        
        # Momentum Brakes only applies to Large
        if fighter.size.lower() != "large":
            return 0.0
        
        modifier = 0.0
        for passive in fighter.unique_passives:
            passive_type = passive.get('type', '')
            if passive_type == 'momentum_brakes':
                modifier += 0.2  # +0.2 tracking for Large
        
        return modifier
    
    def _update_range_bracket(self, attacker: Fighter, defender: Fighter):
        """
        Update range bracket based on size preferences and combat state
        
        Physical logic:
        - Small tries to get close (high tracking at close)
        - Medium maintains medium range
        - Large prefers medium range (can't get too close to small targets)
        - Grappled = close range (forced)
        """
        # If grappled, always close range
        if attacker.grappling is not None or defender.grappled_by is not None:
            attacker.range_bracket = "close"
            return
        
        # Size-based range preferences
        attacker_size = attacker.size.lower()
        defender_size = defender.size.lower()
        
        # Small vs Large: Small tries to get close
        if attacker_size == "small" and defender_size == "large":
            attacker.range_bracket = "close"
        # Large vs Small: Large can't get close, stays medium
        elif attacker_size == "large" and defender_size == "small":
            attacker.range_bracket = "medium"
        # Medium vs anything: Medium maintains medium range
        elif attacker_size == "medium":
            attacker.range_bracket = "medium"
        # Same size: close range
        elif attacker_size == defender_size:
            attacker.range_bracket = "close"
        # Default: medium range
        else:
            attacker.range_bracket = "medium"
    
    def calculate_crit_chance(self, attacker: Fighter, defender: Fighter) -> float:
        """
        Calculate critical hit chance
        
        Formula: (AttackerLevel - DefenderLevel) / 5% × (CHA - 1×n)
        Where n = defender's current HP
        Floored at 0%, capped at 100%
        """
        level_diff = attacker.get_level() - defender.get_level()
        attacker_cha = attacker.stats.get('CHA', 1)
        defender_hp = defender.hp
        
        # Base 5% = 0.05
        crit_base = level_diff / 0.05
        cha_modifier = attacker_cha - (1 * defender_hp)
        
        crit_chance = crit_base * cha_modifier
        
        # Floor at 0, cap at 100
        return float(max(0.0, min(100.0, crit_chance)))
    
    def calculate_damage(self, attacker: Fighter, defender: Fighter, is_crit: bool = False, hit_chance: Optional[float] = None) -> float:
        """
        Calculate damage per second if attack hits
        
        Formula: (AttackSTR - DefendSTR) × (AttackerLevel × 1.6)
        With INT/WIS modifiers, CON resistance, RPS size bonuses, and application multiplier
        
        Args:
            hit_chance: Hit chance percentage (0-100). If provided, used for application multiplier.
                       If None, calculated from physical system.
        """
        # Effective STR = STR + INT
        attack_str = attacker.stats.get('STR', 1) + attacker.stats.get('INT', 1)
        defend_str = defender.stats.get('STR', 1) + defender.stats.get('INT', 1)
        
        str_diff = attack_str - defend_str
        
        if str_diff <= 0:
            return 0.0  # Can't damage stronger opponents
        
        # Base damage
        base_damage = attacker.get_base_damage()
        raw_damage = str_diff * base_damage
        
        # RPS SIZE MULTIPLIER (2x = 1.5 attacker × 1.5 defender)
        # This represents the physical advantage in the matchup
        size_multiplier = self._get_rps_multiplier(attacker.size, defender.size)
        raw_damage *= size_multiplier
        
        # Application multiplier based on hit chance (did you actually grab/connect?)
        # Higher hit chance = better application of force
        if hit_chance is None:
            hit_chance = self.calculate_hit_chance(attacker, defender)
        
        # Convert hit chance percentage to application multiplier (0.5 to 1.0)
        # 5% hit chance = 0.5x application, 95% hit chance = 1.0x application
        application_mult = 0.5 + (hit_chance / 100.0) * 0.5
        raw_damage *= application_mult
        
        # Crit multiplier (2x damage)
        if is_crit:
            raw_damage *= 2.0
        
        # Apply CON damage reduction
        defender_con = defender.stats.get('CON', 1)
        damage_reduction = min(0.25, defender_con * 0.001)  # 0.1% per CON, cap 25%
        
        final_damage = raw_damage * (1.0 - damage_reduction)
        
        return float(final_damage)
    
    def _get_rps_multiplier(self, attacker_size: str, defender_size: str) -> float:
        """
        Calculate Rock-Paper-Scissors size advantage
        
        Small > Large (2x)
        Large > Medium (2x)
        Medium > Small (2x)
        
        2x = 1.5 (attacker bonus) × 1.5 (defender penalty) = 2.25 total
        We'll use 2.0 for simplicity
        """
        attacker_size = attacker_size.lower()
        defender_size = defender_size.lower()
        
        if attacker_size == defender_size:
            return 1.0  # No bonus
        
        # Small > Large
        if attacker_size == "small" and defender_size == "large":
            return 2.0
        
        # Large > Medium
        if attacker_size == "large" and defender_size == "medium":
            return 2.0
        
        # Medium > Small
        if attacker_size == "medium" and defender_size == "small":
            return 2.0
        
        # Reverse matchups (disadvantage)
        if attacker_size == "large" and defender_size == "small":
            return 0.5
        
        if attacker_size == "medium" and defender_size == "large":
            return 0.5
        
        if attacker_size == "small" and defender_size == "medium":
            return 0.5
        
        return 1.0  # Default
    
    def _attempt_grapple(self, attacker: Fighter, defender: Fighter) -> bool:
        """
        Attempt to grapple defender
        
        Physical logic:
        - Mass ratio determines grapple success
        - Large can grapple Medium (mass ratio > 1.0)
        - Medium can grapple Small (mass ratio > 1.0)
        - Small can't grapple Large (mass ratio < 1.0)
        - Two Mediums can pin a Large (combined mass ratio)
        
        Returns: True if grapple succeeds
        """
        # Can't grapple if already grappling someone else
        if attacker.grappling is not None:
            return False
        
        # Can't grapple if defender is already grappled
        if defender.grappled_by is not None:
            return False
        
        # Calculate mass ratio
        mass_ratio = self._calculate_mass_ratio(attacker, defender)
        
        # Grapple chance based on mass ratio and STR
        # Mass ratio > 1.0 = can grapple, but still need to succeed
        if mass_ratio < 0.8:
            return False  # Too small to grapple
        
        # Get defender stability (resists grapple)
        base_stability = self._get_stability(defender.size, defender.limb_count)
        stability_mod = 0.0
        if defender.enchantment_bonuses:
            stability_mod = defender.enchantment_bonuses.get('stability_mod', 0.0)
        defender_stability = base_stability + stability_mod
        
        # Grapple success = mass_ratio × STR bonus - stability resistance
        attacker_str = attacker.stats.get('STR', 1)
        defender_str = defender.stats.get('STR', 1)
        str_diff = attacker_str - defender_str
        
        # Base grapple chance = mass_ratio (0.8 to 2.0) × STR advantage
        grapple_chance = mass_ratio * (1.0 + str_diff * 0.1)
        
        # Stability resistance: higher stability = harder to grapple
        # Stability reduces grapple chance (0.0 to 0.8 stability = 0% to 40% reduction)
        stability_resistance = defender_stability * 0.5  # Up to 40% reduction at max stability
        grapple_chance *= (1.0 - stability_resistance)
        
        grapple_chance = min(0.95, max(0.1, grapple_chance))  # Clamp 10%-95%
        
        return random.random() < grapple_chance
    
    def _break_grapple(self, grappled: Fighter) -> bool:
        """
        Attempt to break free from grapple
        
        Physical logic:
        - DEX + WIS check against grappler's STR
        - Mass ratio affects difficulty (Small vs Large = very hard)
        - Stability helps break free (higher stability = easier to escape)
        
        Returns: True if break free succeeds
        """
        if grappled.grappled_by is None:
            return False
        
        grappler = grappled.grappled_by
        
        # Break free chance = (DEX + WIS) vs grappler's STR
        escape_stat = grappled.stats.get('DEX', 1) + grappled.stats.get('WIS', 1)
        grappler_str = grappler.stats.get('STR', 1)
        
        # Mass ratio penalty: smaller = harder to break free
        mass_ratio = self._calculate_mass_ratio(grappler, grappled)
        mass_penalty = 1.0 / max(0.5, mass_ratio)  # Inverse: smaller mass ratio = harder escape
        
        # Get stability bonus (helps break free)
        base_stability = self._get_stability(grappled.size, grappled.limb_count)
        stability_mod = 0.0
        if grappled.enchantment_bonuses:
            stability_mod = grappled.enchantment_bonuses.get('stability_mod', 0.0)
        stability = base_stability + stability_mod
        
        # Stability bonus: higher stability = easier to break free
        # Stability adds to escape chance (0.0 to 0.8 stability = 0% to 20% bonus)
        stability_bonus = stability * 0.25  # Up to 20% bonus at max stability
        
        # Break free chance
        escape_chance = (escape_stat / max(1, grappler_str)) * mass_penalty
        escape_chance = escape_chance * (1.0 + stability_bonus)  # Apply stability bonus
        escape_chance = min(0.5, max(0.05, escape_chance))  # Clamp 5%-50%
        
        return random.random() < escape_chance
    
    def execute_turn(self, attacker: Fighter, defender: Fighter) -> dict:
        """
        Execute one combat turn
        
        Returns: {"hit": bool, "crit": bool, "damage": float, "killed": bool, "grappled": bool, "broke_free": bool}
        """
        # Update momentum (decay over time, or increase for charge attacks)
        # Momentum decays naturally (braking)
        attacker.momentum = max(0.0, attacker.momentum - 0.1)
        
        # Decrement orientation disruption (soft state tracking penalty)
        if defender.orientation_disruption_turns > 0:
            defender.orientation_disruption_turns -= 1
        
        # Break free attempt (grappled fighters try to escape)
        broke_free = False
        if defender.grappled_by is not None:
            if self._break_grapple(defender):
                # Break free successful
                defender.grappled_by.grappling = None
                defender.grappled_by = None
                broke_free = True
        
        # Charge attack decision (build momentum for high damage, low tracking)
        # Large and Medium can charge (Small is too agile, always at optimal range)
        is_charge_attack = False
        if attacker.size.lower() in ["medium", "large"] and attacker.momentum < 0.5:
            # Decide to charge (30% chance if not already at high momentum)
            if random.random() < 0.3:
                attacker.momentum = min(1.0, attacker.momentum + 0.5)  # Build momentum
                is_charge_attack = True
        
        # Grapple attempt (before attack)
        grappled = False
        if not broke_free and defender.grappled_by is None:
            if self._attempt_grapple(attacker, defender):
                # Grapple successful
                attacker.grappling = defender
                defender.grappled_by = attacker
                grappled = True
                # Grappling reduces momentum (braking)
                attacker.momentum = max(0.0, attacker.momentum - 0.3)
        
        # Roll to hit
        hit_chance = self.calculate_hit_chance(attacker, defender)
        hit_roll = random.random() * 100
        
        if hit_roll < hit_chance:
            # HIT! Now check for crit
            crit_chance = self.calculate_crit_chance(attacker, defender)
            crit_roll = random.random() * 100
            is_crit = crit_roll < crit_chance
            
            # Calculate damage (with crit if applicable, pass hit_chance for application multiplier)
            damage = self.calculate_damage(attacker, defender, is_crit, hit_chance=hit_chance)
            
            # Charge attack bonus: high momentum = higher damage, but lower tracking (already applied)
            if is_charge_attack and attacker.momentum > 0.5:
                momentum_damage_bonus = 1.0 + (attacker.momentum * 0.5)  # Up to 1.5x damage
                damage *= momentum_damage_bonus
            
            killed = defender.take_damage(damage)
            
            # Charge attack reduces momentum after impact (braking)
            if is_charge_attack:
                attacker.momentum = max(0.0, attacker.momentum - 0.4)
            
            # Clear grapple if defender died
            if killed:
                if defender.grappled_by:
                    defender.grappled_by.grappling = None
                    defender.grappled_by = None
                if defender.grappling:
                    defender.grappling.grappled_by = None
                    defender.grappling = None
            
            # Apply orientation disruption (soft state)
            # Large hits Medium → Medium gets jostled
            # Medium hits Small → Small gets disoriented
            # Small hits Large → barely affects orientation
            # Stability reduces disruption duration (higher stability = less disruption)
            if not killed:
                size_diff = self._get_size_difference(attacker.size, defender.size)
                if size_diff > 0:
                    # Base disruption: proportional to size difference
                    base_disruption_turns = max(1, int(size_diff * 2))
                    
                    # Stability reduces disruption duration
                    base_stability = self._get_stability(defender.size, defender.limb_count)
                    stability_mod = 0.0
                    if defender.enchantment_bonuses:
                        stability_mod = defender.enchantment_bonuses.get('stability_mod', 0.0)
                    defender_stability = base_stability + stability_mod
                    
                    # Stability reduces disruption turns (0.0 to 0.8 stability = 0% to 50% reduction)
                    stability_resistance = defender_stability * 0.625  # Up to 50% reduction at max stability
                    disruption_turns = max(1, int(base_disruption_turns * (1.0 - stability_resistance)))
                    defender.orientation_disruption_turns = disruption_turns
            
            return {
                "hit": True,
                "crit": is_crit,
                "damage": damage,
                "killed": killed,
                "hit_chance": hit_chance,
                "crit_chance": crit_chance,
                "grappled": grappled,
                "broke_free": broke_free,
            }
        else:
            # MISS!
            return {
                "hit": False,
                "crit": False,
                "damage": 0,
                "killed": False,
                "hit_chance": hit_chance,
                "crit_chance": 0,
                "grappled": grappled,
                "broke_free": broke_free,
            }
    
    def start_raid(self, attackers: List[Fighter], defenders: List[Fighter], raid_id: int = 0) -> RaidState:
        """
        Start a new raid encounter
        Returns: RaidState object for pause/resume control
        """
        # Mark all attackers as raiders
        for attacker in attackers:
            attacker.is_raider = True
        
        raid = RaidState(
            attackers=attackers,
            defenders=defenders,
            raid_start_time=time.time(),
            last_scale_time=0.0,
            raid_id=raid_id
        )
        
        self.active_raids.append(raid)
        self.current_raid = raid
        return raid
    
    def pause_raid(self, raid: RaidState):
        """
        Pause raid - complete time freeze
        """
        if not raid.is_paused:
            raid.is_paused = True
    
    def resume_raid(self, raid: RaidState):
        """
        Resume raid - continue from exact state
        """
        if raid.is_paused:
            raid.is_paused = False
    
    def step_raid(
        self,
        raid: RaidState,
        delta_time: float = 1.0,
        capture_manager=None,
    ) -> Optional[dict]:
        """
        Execute one step of raid combat
        
        Args:
            raid: Active raid state
            delta_time: Time elapsed (in seconds) since last step
        
        Returns:
            None if combat continues
            dict with victory status if combat ended
        """
        if raid.is_paused or not raid.is_active:
            return None
        
        # Update combat time
        raid.total_combat_time += delta_time
        
        # Check for raider scaling (every 60 seconds)
        if raid.total_combat_time - raid.last_scale_time >= 60.0:
            raid.scale_raiders()
            raid.last_scale_time = raid.total_combat_time
        
        # Increment turn
        raid.turn += 1
        
        # Get alive combatants
        alive_attackers = raid.get_alive_attackers()
        alive_defenders = raid.get_alive_defenders()
        
        # Check victory conditions
        if not alive_attackers:
            raid.is_active = False
            return {
                "victory": True,  # Defenders won
                "turns": raid.turn,
                "attacker_casualties": len([f for f in raid.attackers if not f.is_alive]),
                "defender_casualties": len([f for f in raid.defenders if not f.is_alive]),
                "combat_time": raid.total_combat_time,
            }
        
        if not alive_defenders:
            raid.is_active = False
            return {
                "victory": False,  # Attackers won
                "turns": raid.turn,
                "attacker_casualties": len([f for f in raid.attackers if not f.is_alive]),
                "defender_casualties": len([f for f in raid.defenders if not f.is_alive]),
                "combat_time": raid.total_combat_time,
            }
        
        # PHASE 1: Attackers attack
        for attacker in alive_attackers:
            if not alive_defenders:
                break
            
            # Pick random defender
            target = random.choice(alive_defenders)
            result = self.execute_turn(attacker, target)
            
            raid.combat_log.append({
                "turn": raid.turn,
                "phase": "attack",
                "attacker": attacker.name,
                "defender": target.name,
                "result": result
            })
            
            if capture_manager is not None:
                capture_manager.process_attack(attacker, target, result["damage"], raid.raid_id)
            
            # Update alive list
            alive_defenders = raid.get_alive_defenders()
        
        # Check if defenders wiped mid-turn
        if not alive_defenders:
            return None
        
        # PHASE 2: Defenders counter-attack
        for defender in alive_defenders:
            if not alive_attackers:
                break
            
            # Pick random attacker
            target = random.choice(alive_attackers)
            result = self.execute_turn(defender, target)
            
            raid.combat_log.append({
                "turn": raid.turn,
                "phase": "defend",
                "attacker": defender.name,
                "defender": target.name,
                "result": result
            })
            
            if capture_manager is not None:
                capture_manager.process_attack(defender, target, result["damage"], raid.raid_id)
            
            # Update alive list
            alive_attackers = raid.get_alive_attackers()
        
        # Safety: Cap at 1000 turns (prevent infinite loop)
        if raid.turn >= 1000:
            raid.is_active = False
            return {
                "victory": False,  # Timeout = defenders lose
                "turns": raid.turn,
                "attacker_casualties": len([f for f in raid.attackers if not f.is_alive]),
                "defender_casualties": len([f for f in raid.defenders if not f.is_alive]),
                "combat_time": raid.total_combat_time,
                "timeout": True
            }
        
        return None  # Combat continues
    
    def resolve_raid_full(self, raid: RaidState, capture_manager=None) -> dict:
        """
        Run raid to completion (no pause, for testing/simulation)
        
        Returns: Combat summary
        """
        while raid.is_active:
            result = self.step_raid(raid, delta_time=1.0, capture_manager=capture_manager)
            if result is not None:
                return result
        
        # Should never reach here
        return {"error": "Raid ended without result"}

