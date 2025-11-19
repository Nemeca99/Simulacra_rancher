"""
GAME STATE MANAGER
Central controller that ties all systems together
"""

import json
import random
from pathlib import Path
from typing import List, Dict, Optional, Tuple

from .jobs import JobManager, JobExperienceManager
from .combat import CombatResolver, Fighter, RaidState
from .research import ResearchManager
from .resources import ResourceManager, ResourceType
from .training import TrainingManager
from .drone import Drone
from .buildings import BuildingManager, BuildingType
from .gathering import GatheringManager
from .events import EventManager
from .pulse import PulseManager
from .hardware import HardwareManager, AssemblySize
from .consumption import ConsumptionManager
from .capture import CaptureManager
from .crafting import CraftingManager
from .equipment import create_equipment_for_size, DroneSize, Limb, DroneEquipment
from .loot_box import LootBoxManager, LootType
from .drone import DroneRarity
from .graveyard import GraveyardManager, ResourceType as GraveyardResourceType
from .storage import GameStorage
from .unique_drone import UniqueDroneManager
from .breeding import BreedingManager
from .weaver import WeaverManager
from .weaver_ecosystem import WeaverEcosystem, EfficiencyThreshold
from .alchemist import AlchemistManager
from .salvage import SalvageManager
from .research_salvagers import ResearchSalvagersManager


class GameState:
    """Main game state manager - ties all systems together"""
    
    def __init__(self):
        # Core systems
        self.job_manager = JobManager()
        self.job_xp_manager = JobExperienceManager()
        self.combat_resolver = CombatResolver()
        self.research_manager = ResearchManager()
        self.resource_manager = ResourceManager()
        self.training_manager = TrainingManager()
        self.building_manager = BuildingManager()
        self.gathering_manager = GatheringManager()
        self.event_manager = EventManager()
        self.pulse_manager = PulseManager()
        self.hardware_manager = HardwareManager()
        self.consumption_manager = ConsumptionManager()
        self.capture_manager = CaptureManager()
        self.crafting_manager = CraftingManager()
        self.loot_box_manager = LootBoxManager()
        self.graveyard_manager = GraveyardManager()
        self.unique_drone_manager = UniqueDroneManager()
        self.breeding_manager = BreedingManager()
        self.weaver_manager = WeaverManager()
        self.weaver_ecosystem = WeaverEcosystem()
        self.alchemist_manager = AlchemistManager()
        self.salvage_manager = SalvageManager()
        self.research_salvagers_manager = ResearchSalvagersManager()
        
        # Game data
        self.drones: List[Drone] = []
        self._drone_lookup: Dict[str, Drone] = {}  # O(1) lookup cache: drone_id -> Drone
        self.crafted_inventory: List[Limb] = []
        self.game_time: float = 0.0  # Total seconds played
        
        # Supply cap system
        self.supply_cap: int = 20  # Starting cap (max 1000)
        self.supply_cap_research_level: int = 0  # Number of supply cap upgrades researched
        
        # Combat tracking
        self.active_combat: Optional[RaidState] = None
        self.raid_counter: int = 0
        
        # Settings
        self.raid_interval: float = 3600.0  # Raid every 60 minutes after first
        self.last_raid_time: float = 0.0
        self.raids_enabled: bool = True  # Player can pause raids
        self.raid_queue: List = []  # Stacked raids (waiting to start)
        self.auto_save_interval: float = 60.0  # Auto-save every 60 seconds
        self.last_save_time: float = 0.0
        
        # Loot box pool system
        self.loot_box_pool: int = 0  # Available boxes to buy
        self.loot_box_timer: float = 0.0  # Timer for next box
        self.loot_box_interval: float = 300.0  # 5 minutes = 300 seconds
        self.total_cycles_sunk: float = 0.0  # Track total cycles removed from economy
        
        # Active loot box bonuses (time-based, stack!)
        self.active_loot_bonuses: Dict[str, float] = {
            "cycles_production": 0.0,      # Seconds remaining
            "bitcoins_production": 0.0,    # Seconds remaining
            "silicon_production": 0.0,     # Seconds remaining
            "research_speed": 0.0,         # Seconds remaining
            "training_speed": 0.0,         # Seconds remaining
        }
        
        # Starting resources (balanced for graveyard system)
        # Need enough cycles to last until first pulse grant (12 hours) or first graveyard harvest
        # 10 drones × 0.25 cycles/min × 60 min × 12 hours = 1800 cycles minimum
        # Plus buffer for safety = 3000 cycles
        self.resource_manager.storage.cycles = 3000.0    # Clock cycles (enough to survive until first harvest)
        self.resource_manager.storage.bitcoins = 50.0    # Starting bitcoins
        self.resource_manager.storage.silicon = 100.0    # Silicon (enough for buildings/initial loot boxes)
        
        # Set initial cycle cap to match starting cycles (so we don't lose cycles)
        initial_cycle_cap = self.pulse_manager.get_current_cycle_cap()
        if initial_cycle_cap < 3000.0:
            # Temporarily increase cap to hold starting cycles
            self.resource_manager.set_cycle_cap(3000.0)
        
        # Spawn 10 free starting drones (all merchants initially)
        self._spawn_starting_drones()
        
        # Add some initial dead drones to graveyard (so harvesting can start immediately)
        # This represents drones that died before the game started
        self._add_initial_graveyard_drones()
        
        # Storage system (v2.0 - SQLite)
        self.storage = GameStorage()
        
        # Cache for unique slot bonuses (updated each tick)
        self._cached_unique_bonuses: Dict[str, float] = {}
        
        # Cache for job-filtered drone lists (updated each tick)
        self._cached_job_drones: Dict[str, List[Drone]] = {}
    
    def get_supply_cost(self, drone_size: str) -> int:
        """Get supply cost for a drone size"""
        costs = {
            "small": 1,
            "medium": 2,
            "large": 3
        }
        return costs.get(drone_size, 1)
    
    def _get_alive_drones(self) -> List[Drone]:
        """Helper method to get alive drones (cached during update tick)"""
        # If we're in an update tick, use cached list if available
        if hasattr(self, '_cached_alive_drones'):
            return self._cached_alive_drones
        # Otherwise compute it
        return [d for d in self.drones if d.is_alive]
    
    def get_current_supply_used(self) -> int:
        """Calculate current supply usage from alive drones"""
        total = 0
        alive_drones = self._get_alive_drones()
        for drone in alive_drones:
            if drone.equipment and drone.equipment.torso:
                size = drone.equipment.torso.size.value
                total += self.get_supply_cost(size)
        return total
    
    def can_afford_supply(self, drone_size: str) -> tuple[bool, str]:
        """Check if we can afford to add a drone of this size"""
        cost = self.get_supply_cost(drone_size)
        current_used = self.get_current_supply_used()
        if current_used + cost > self.supply_cap:
            return False, f"Supply cap exceeded ({current_used + cost}/{self.supply_cap})"
        return True, ""
    
    def increase_supply_cap(self) -> bool:
        """Increase supply cap by 1 (max 1000)"""
        if self.supply_cap >= 1000:
            return False
        self.supply_cap += 1
        self.supply_cap_research_level += 1
        return True
    
    def _spawn_starting_drones(self):
        """Spawn 10 free drones with base 1 stats (50 coins/min baseline)"""
        from .equipment import create_starting_equipment
        
        for i in range(10):
            # All start with 1/1/1/1/1/1 stats (no % bonus yet)
            base_stats = {stat: 1 for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']}
            equipment = create_starting_equipment()  # Small head + torso
            
            drone = Drone(
                id=f"starter_{i}",
                name=f"Drone_{i+1}",
                stats=base_stats,
                hp=equipment.get_total_hp(),  # HP from equipment
                max_hp=equipment.get_max_hp(),
                equipment=equipment
            )
            self.drones.append(drone)
            self._drone_lookup[drone.id] = drone  # Update lookup cache
    
    def _add_initial_graveyard_drones(self):
        """Add some initial dead drones to graveyard (so harvesting can start immediately)"""
        from .equipment import create_starting_equipment
        from .drone import DroneRarity
        
        # Add 10 dead small drones to graveyard (represents pre-game deaths)
        # More corpses = more initial resources to harvest
        for i in range(10):
            base_stats = {stat: 1 for stat in ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']}
            equipment = create_starting_equipment()
            
            # Create a "dead" drone for the graveyard
            dead_drone = Drone(
                id=f"pre_game_dead_{i}",
                name=f"Corpse_{i+1}",
                stats=base_stats,
                hp=0,
                max_hp=equipment.get_max_hp(),
                equipment=equipment,
                is_alive=False,
                rarity=DroneRarity.NORMAL
            )
            
            # Calculate equipment value
            equipment_value = equipment.get_total_value()
            
            # Add to graveyard
            self.graveyard_manager.add_dead_drone(dead_drone, equipment_value)
    
    def _get_drone_by_id(self, drone_id: str) -> Optional[Drone]:
        """OPTIMIZATION: O(1) lookup using dictionary cache"""
        return self._drone_lookup.get(drone_id)
    
    def _get_unique_slot_bonuses(self) -> Dict[str, float]:
        """
        Get all active unique slot bonuses
        
        Returns:
            Dict mapping bonus type -> value (e.g., {"attack_boost": 15.0})
        """
        from .unique_drone import UniqueSlotArea, PassiveAbility, PassiveAbilityType
        
        # Build dict of unique_id -> list of PassiveAbility objects
        # Also build mapping from drone.id -> unique_id (slots store drone.id, passives keyed by unique_id)
        unique_passives: Dict[str, List[PassiveAbility]] = {}
        drone_id_to_unique_id: Dict[str, str] = {}
        for drone in self.drones:
            if drone.is_unique and drone.unique_id and drone.unique_passives:
                # Map drone.id -> unique_id for slot lookup
                drone_id_to_unique_id[drone.id] = drone.unique_id
                
                # Convert dicts back to PassiveAbility objects
                passives = []
                for p_dict in drone.unique_passives:
                    try:
                        ability_type = PassiveAbilityType(p_dict["ability_type"])
                        area = UniqueSlotArea(p_dict["area"])
                        passives.append(PassiveAbility(
                            ability_type=ability_type,
                            value=p_dict["value"],
                            area=area
                        ))
                    except (KeyError, ValueError):
                        continue  # Skip invalid passives
                unique_passives[drone.unique_id] = passives
        
        # Collect all bonuses from all slots
        all_bonuses: Dict[str, float] = {}
        for area in UniqueSlotArea:
            slot_bonuses = self.unique_drone_manager.get_slot_bonuses(area, unique_passives, drone_id_to_unique_id)
            # Merge bonuses (if multiple bonuses of same type, take max)
            for bonus_type, value in slot_bonuses.items():
                if bonus_type in all_bonuses:
                    all_bonuses[bonus_type] = max(all_bonuses[bonus_type], value)
                else:
                    all_bonuses[bonus_type] = value
        
        return all_bonuses
    
    def _get_unique_bonus(self, bonus_key: str, default: float = 0.0) -> float:
        """
        Get a specific unique slot bonus value
        
        Args:
            bonus_key: Key in unique bonuses dict (e.g., "harvest_rate_boost")
            default: Default value if bonus not found
        
        Returns:
            Bonus value (percentage, e.g., 25.0 = +25%)
        """
        if self._cached_unique_bonuses and bonus_key in self._cached_unique_bonuses:
            return self._cached_unique_bonuses[bonus_key]
        return default
    
    def _calculate_speed_multiplier(self, pulse_mult: float, job_bonus: float, 
                                    event_mult: float, unique_bonus_key: Optional[str] = None) -> float:
        """
        Calculate combined speed multiplier from all sources
        
        Args:
            pulse_mult: Pulse phase multiplier
            job_bonus: Job level bonus multiplier
            event_mult: Event multiplier
            unique_bonus_key: Optional unique slot bonus key (e.g., "harvest_rate_boost")
        
        Returns:
            Combined multiplier (all multiplied together)
        """
        multiplier = pulse_mult * job_bonus * event_mult
        
        if unique_bonus_key:
            unique_bonus = self._get_unique_bonus(unique_bonus_key, 0.0)
            if unique_bonus > 0:
                unique_mult = 1.0 + (unique_bonus / 100.0)
                multiplier *= unique_mult
        
        return multiplier
    
    def _calculate_research_multipliers(self) -> Tuple[float, float]:
        """
        Calculate combined research speed and cost multipliers
        
        Returns:
            (speed_mult, cost_mult) tuple
        """
        # Pulse modifiers
        pulse_speed = self.pulse_manager.get_research_speed_multiplier()
        pulse_cost = self.pulse_manager.get_research_cost_multiplier()
        
        # Job level bonuses
        job_speed, job_cost = self.job_xp_manager.get_research_bonuses()
        
        # Loot box bonus
        loot_speed = 2.0 if self.active_loot_bonuses.get("research_speed", 0) > 0 else 1.0
        
        # Unique slot bonuses
        unique_speed_bonus = self._get_unique_bonus("research_speed_boost", 0.0)
        unique_speed = 1.0 + (unique_speed_bonus / 100.0) if unique_speed_bonus > 0 else 1.0
        
        unique_cost_bonus = self._get_unique_bonus("research_cost_reduction", 0.0)
        unique_cost = 1.0 - (unique_cost_bonus / 100.0) if unique_cost_bonus > 0 else 1.0
        
        # Combine all
        speed_mult = pulse_speed * job_speed * loot_speed * unique_speed
        cost_mult = pulse_cost * job_cost * unique_cost
        
        return (speed_mult, cost_mult)
    
    def _update_timers_and_events(self, delta_time: float):
        """Update pulse, events, and loot box timers"""
        # Update pulse cycle (digital seasons)
        phase_changed, cycles_granted = self.pulse_manager.update(delta_time)
        if phase_changed:
            # NOTE: Pulse grants cycles, but PRIMARY resource source is GRAVEYARD HARVESTING
            # Pulse grants are a small bonus - main loop: Fight → Dead → Graveyard → Harvest
            self.resource_manager.storage.cycles += cycles_granted
            
            phase_info = self.pulse_manager.get_phase_info()
            print(f"[PULSE] Year {phase_info['pulse']} - {phase_info['phase'].upper()} phase begins!")
            print(f"   {phase_info['description']} | +{cycles_granted} clock cycles granted (bonus - main source: graveyard harvesting)")
        
        # Roll for random events (5% chance per tick)
        event_message = self.event_manager.roll_for_event()
        if event_message:
            print(event_message)
        
        # Update active events (timers)
        self.event_manager.update_events(delta_time)
        
        # Update loot box pool (1 box every 5 minutes)
        self.loot_box_timer += delta_time
        if self.loot_box_timer >= self.loot_box_interval:
            self.loot_box_pool += 1
            self.loot_box_timer = 0.0
        
        # Update active loot box bonuses (decrease timers, stack!)
        for bonus_type in self.active_loot_bonuses:
            if self.active_loot_bonuses[bonus_type] > 0:
                self.active_loot_bonuses[bonus_type] -= delta_time
                if self.active_loot_bonuses[bonus_type] < 0:
                    self.active_loot_bonuses[bonus_type] = 0.0
    
    def _process_dead_drones(self, alive_drones: List[Drone], delta_time: float):
        """
        Check for newly dead drones and send to graveyard
        
        Returns:
            True if game should continue, False if game over
        """
        # Check for newly dead drones and send to graveyard (BOTH YOURS AND ENEMIES!)
        # OPTIMIZATION: Use set for O(1) lookup instead of list comprehension
        graveyard_drone_ids = {d.drone_id for d in self.graveyard_manager.dead_drones}
        for drone in self.drones:
            if not drone.is_alive and drone.id not in graveyard_drone_ids:
                # Check if this is a Unique drone (needs special handling)
                if drone.is_unique:
                    # For now, default to recycle (UI will handle choice later)
                    # Store pending Unique death for UI to handle
                    # TODO: In UI, show recycle/memorialize choice
                    # For now, auto-recycle (10x value)
                    self._handle_unique_death_recycle(drone)
                else:
                    # Normal drone - send to graveyard
                    equipment_value = 0
                    if drone.equipment:
                        equipment_value = drone.equipment.get_total_value()
                    self.graveyard_manager.add_dead_drone(drone, equipment_value)
                graveyard_drone_ids.add(drone.id)  # Update set to avoid duplicates
        
        # Update graveyard (decay timers, remove decayed drones)
        decayed_names = self.graveyard_manager.update_graveyard(delta_time)
        if decayed_names:
            print(f"[GRAVEYARD] {len(decayed_names)} drone(s) decayed: {', '.join(decayed_names[:5])}")
        
        # Check for game over
        if len(alive_drones) == 0:
            return False
        return True
    
    def _update_resource_harvesting(self, delta_time: float, 
                                   cycle_gatherers: List[Drone],
                                   bitcoin_gatherers: List[Drone],
                                   silicon_gatherers: List[Drone]):
        """
        Update RTS-style resource extraction from graveyard
        Each dead drone can be harvested ONCE for ONE resource type - the other two are discarded
        """
        from .jobs import GatheringJob
        
        # Get multipliers (events × pulse × job level bonuses × unique slot bonuses)
        speed_multiplier = self._calculate_speed_multiplier(
            pulse_mult=self.pulse_manager.get_gathering_multiplier(),
            job_bonus=self.job_xp_manager.get_gathering_speed_bonus("gathering"),
            event_mult=self.event_manager.get_production_multiplier("cycles"),
            unique_bonus_key="harvest_rate_boost"
        )
        
        # Harvest cycles from dead drones
        if len(cycle_gatherers) > 0:
            # Apply loot box production bonuses (if active)
            bonus_time = self.active_loot_bonuses.get("cycles_production", 0)
            if bonus_time > 0:
                bonus_time = min(delta_time, bonus_time)
                cycles_bonus = self.graveyard_manager.harvest_resource(
                    bonus_time, len(cycle_gatherers), GraveyardResourceType.CYCLES, 1.0
                )
                if cycles_bonus > 0:
                    self.resource_manager.add_resource(ResourceType.CYCLES, cycles_bonus)
            
            # Normal harvesting
            cycles_extracted = self.graveyard_manager.harvest_resource(
                delta_time, len(cycle_gatherers), GraveyardResourceType.CYCLES, speed_multiplier
            )
            if cycles_extracted > 0:
                self.resource_manager.add_resource(ResourceType.CYCLES, cycles_extracted)
                # Grant XP (1 XP per 10 cycles extracted)
                xp_granted = cycles_extracted / 10.0
                if xp_granted > 0:
                    self.job_xp_manager.add_xp("gathering", xp_granted / len(cycle_gatherers))
        
        # Harvest bitcoins from dead drones
        if len(bitcoin_gatherers) > 0:
            # Apply loot box production bonuses (if active)
            bonus_time = self.active_loot_bonuses.get("bitcoins_production", 0)
            if bonus_time > 0:
                bonus_time = min(delta_time, bonus_time)
                bitcoins_bonus = self.graveyard_manager.harvest_resource(
                    bonus_time, len(bitcoin_gatherers), GraveyardResourceType.BITCOINS, 1.0
                )
                if bitcoins_bonus > 0:
                    self.resource_manager.add_resource(ResourceType.BITCOINS, bitcoins_bonus)
            
            # Normal harvesting
            bitcoins_extracted = self.graveyard_manager.harvest_resource(
                delta_time, len(bitcoin_gatherers), GraveyardResourceType.BITCOINS, speed_multiplier
            )
            if bitcoins_extracted > 0:
                self.resource_manager.add_resource(ResourceType.BITCOINS, bitcoins_extracted)
                # Grant XP (1 XP per 10 bitcoins extracted)
                xp_granted = bitcoins_extracted / 10.0
                if xp_granted > 0:
                    self.job_xp_manager.add_xp("gathering", xp_granted / len(bitcoin_gatherers))
        
        # Harvest silicon from dead drones
        if len(silicon_gatherers) > 0:
            # Apply loot box production bonuses (if active)
            bonus_time = self.active_loot_bonuses.get("silicon_production", 0)
            if bonus_time > 0:
                bonus_time = min(delta_time, bonus_time)
                silicon_bonus = self.graveyard_manager.harvest_resource(
                    bonus_time, len(silicon_gatherers), GraveyardResourceType.SILICON, 1.0
                )
                if silicon_bonus > 0:
                    self.resource_manager.add_resource(ResourceType.SILICON, silicon_bonus)
            
            # Normal harvesting
            silicon_extracted = self.graveyard_manager.harvest_resource(
                delta_time, len(silicon_gatherers), GraveyardResourceType.SILICON, speed_multiplier
            )
            if silicon_extracted > 0:
                self.resource_manager.add_resource(ResourceType.SILICON, silicon_extracted)
                # Grant XP (1 XP per 10 silicon extracted)
                xp_granted = silicon_extracted / 10.0
                if xp_granted > 0:
                    self.job_xp_manager.add_xp("gathering", xp_granted / len(silicon_gatherers))
    
    # Crafting jobs removed - resources come directly from graveyard now (RTS-style extraction)
    
    def _update_cycle_consumption(self, delta_time: float, alive_drones: List[Drone]):
        """Update cycle consumption and equipment maintenance"""
        # Calculate data broker efficiency
        broker_mult = self.job_manager.calculate_broker_multiplier(alive_drones)
        broker_event_mult = self.event_manager.get_broker_multiplier()
        total_broker_mult = broker_mult * broker_event_mult
        
        # Calculate equipment maintenance cost (3% of total equipment value per day × pulse modifier)
        pulse_maintenance_mult = self.pulse_manager.get_equipment_maintenance_multiplier()
        equipment_maintenance_cost = self._calculate_equipment_maintenance(alive_drones, delta_time, pulse_maintenance_mult)
        equipment_cost_mult = 1.0  # Still used for base consumption
        
        # Pulse consumption modifier
        pulse_consumption_mult = self.pulse_manager.get_consumption_multiplier()
        
        # Consume cycles (includes wages + food consumption unified, SIZE-BASED + RARITY-BASED!)
        self.resource_manager.consume_cycles(
            delta_time,
            alive_drones,  # Pass list of drones for size-based consumption
            total_broker_mult,
            equipment_cost_mult,
            pulse_consumption_mult,
            loot_box_manager=self.loot_box_manager  # For rarity consumption multipliers
        )
        
        # Process equipment maintenance (separate from cycle consumption)
        self._process_equipment_maintenance(alive_drones, equipment_maintenance_cost, delta_time)
    
    def _update_training(self, delta_time: float, alive_drones: List[Drone]):
        """Update training sessions"""
        # Calculate training speed multiplier
        training_speed_mult = 2.0 if self.active_loot_bonuses.get("training_speed", 0) > 0 else 1.0
        training_unique_bonus = self._get_unique_bonus("training_speed_boost", 0.0)
        if training_unique_bonus > 0:
            training_speed_mult *= (1.0 + (training_unique_bonus / 100.0))
        
        completed_ids = self.training_manager.update_training(delta_time * training_speed_mult)
        
        # Finalize completed training sessions
        training_grounds = self.building_manager.get_building_count(BuildingType.TRAINING_GROUND)
        pulse_stat_mult = self.pulse_manager.get_training_stat_multiplier()
        pulse_injury_mult = self.pulse_manager.get_training_injury_multiplier()
        
        for drone_id in completed_ids:
            drone = self._get_drone_by_id(drone_id)
            if drone:
                # Get session info before finalizing (it gets deleted)
                session_info = self.training_manager.get_training_info(drone_id)
                trained_stats = ', '.join(session_info['stats']) if session_info else 'unknown'
                hours_trained = session_info['hours_committed'] if session_info else 0
                
                gained_stats, outcome, debuff = self.training_manager.finalize_training(
                    drone_id, drone, training_grounds, pulse_stat_mult, pulse_injury_mult
                )
                
                if outcome.name == 'SUCCESS':
                    if gained_stats:
                        gains_str = ', '.join([f"+1 {s}" for s in gained_stats])
                        print(f"[TRAINING] {drone.name} gained {gains_str}! ({hours_trained}h training)")
                    else:
                        print(f"[TRAINING] {drone.name} completed {hours_trained}h training (no gains)")
                    
                    # Track training success in history (if Unique)
                    if drone.is_unique and drone.unique_id:
                        history = self.unique_drone_manager.get_history(drone.unique_id)
                        if history:
                            for stat in gained_stats:
                                history.record_training(stat, success=True, metadata={"hours": hours_trained})
                            self.unique_drone_manager._save_history_to_file(history)
                elif outcome.name == 'INJURY':
                    effective_max_hp = drone.max_hp - drone.injury_debuff
                    if gained_stats:
                        gains_str = ', '.join([f"+1 {s}" for s in gained_stats])
                        print(f"[TRAINING] {drone.name} INJURED but gained {gains_str}! Max HP debuff: -{debuff} (effective: {effective_max_hp})")
                    else:
                        print(f"[TRAINING] {drone.name} INJURED! Max HP debuff: -{debuff} (effective: {effective_max_hp})")
                    
                    # Track injury in history (if Unique)
                    if drone.is_unique and drone.unique_id:
                        history = self.unique_drone_manager.get_history(drone.unique_id)
                        if history:
                            history.record_injury("training", debuff, metadata={"hours": hours_trained, "stats_trained": trained_stats})
                            # Also record training (with success=False for injury)
                            for stat in (gained_stats if gained_stats else [trained_stats.split(',')[0] if trained_stats else "unknown"]):
                                history.record_training(stat, success=False, metadata={"hours": hours_trained, "injured": True})
                            self.unique_drone_manager._save_history_to_file(history)
                elif outcome.name == 'DEATH':
                    print(f"[TRAINING] {drone.name} DIED during training! (trained: {trained_stats})")
                    
                    # Track training death in history (if Unique) - death will be recorded in _process_dead_drones
                    if drone.is_unique and drone.unique_id:
                        history = self.unique_drone_manager.get_history(drone.unique_id)
                        if history:
                            history.record_training(trained_stats.split(',')[0] if trained_stats else "unknown", success=False, metadata={"hours": hours_trained, "died": True})
                            self.unique_drone_manager._save_history_to_file(history)
                elif outcome.name == 'NOTHING':
                    print(f"[TRAINING] {drone.name} completed {hours_trained}h training (no result)")
                    
                    # Track training completion (no gains) in history (if Unique)
                    if drone.is_unique and drone.unique_id:
                        history = self.unique_drone_manager.get_history(drone.unique_id)
                        if history:
                            history.record_training(trained_stats.split(',')[0] if trained_stats else "unknown", success=False, metadata={"hours": hours_trained, "no_gains": True})
                            self.unique_drone_manager._save_history_to_file(history)
                
                # Training complete - unassign drone (back to merchant)
                drone.current_job = None
    
    def _update_consumption(self, delta_time: float, alive_drones: List[Drone]):
        """Update predator consumption"""
        consumption_results = self.consumption_manager.update_consumption(delta_time, alive_drones)
        
        # Handle feedings
        for predator_id, victim_ids in consumption_results["fed"]:
            predator = self._get_drone_by_id(predator_id)
            if predator:
                victim_names = []
                for v in victim_ids:
                    victim = self._get_drone_by_id(v)
                    victim_names.append(victim.name if victim else 'Unknown')
                print(f"[CONSUMPTION] {predator.name} consumed {len(victim_ids)} small(s): {', '.join(victim_names)}")
        
        # Handle starvation (predators leaving)
        for predator_id in consumption_results["starved"]:
            predator = self._get_drone_by_id(predator_id)
            if predator:
                print(f"[STARVATION] {predator.name} left the colony (no small drones to consume)! Equipment lost!")
        
        # Handle warnings (throttle to once per minute to avoid spam)
        for predator_id, time_left in consumption_results["warnings"]:
            # Only warn at specific intervals
            hours_left = time_left / 3600
            if hours_left <= 1.0 and int(time_left) % 60 == 0:  # Every minute when < 1 hour
                predator = self._get_drone_by_id(predator_id)
                if predator:
                    print(f"[WARNING] {predator.name} is starving! Will leave in {time_left/60:.0f} minutes!")
    
    def _update_research(self, delta_time: float, researchers: List[Drone]):
        """Update research progress"""
        lab_count = self.building_manager.buildings.get(BuildingType.LAB, 0)
        lab_bonus = lab_count * 0.03  # 3% cost reduction per lab
        
        # Calculate combined research multipliers (helper method)
        research_speed_mult, research_cost_mult = self._calculate_research_multipliers()
        
        cycles_for_research, completed_tech = self.research_manager.update_research(
            delta_time,
            self.resource_manager.storage.cycles,
            lab_bonus,
            researchers,
            research_speed_mult,
            research_cost_mult
        )
        
        if cycles_for_research > 0:
            self.resource_manager.storage.cycles -= cycles_for_research
            
            # Researchers gain 5 XP per cycle worked (Advanced tier - Labs)
            if researchers:
                xp_per_researcher = 5.0 * len(researchers) * delta_time  # 5 XP per cycle per researcher
                self.job_xp_manager.add_xp("research", xp_per_researcher)
        
        if completed_tech:
            tech = self.research_manager.tech_tree[completed_tech]
            print(f"[RESEARCH COMPLETE] {tech.name}! {tech.description}")
            
            # Apply research effects
            if "supply_cap" in tech.effects:
                # Increase supply cap
                if self.increase_supply_cap():
                    print(f"[SUPPLY] Supply cap increased to {self.supply_cap}")
                else:
                    print(f"[SUPPLY] Supply cap already at maximum (1000)")
            
            # Phase C: Unlock Salvage Research when tech completes
            if completed_tech == "salvage_research":
                self.salvage_manager.unlock_salvage()
                self.research_salvagers_manager.unlock_salvagers()
                print(f"[SALVAGE] Salvage Research completed! Manual salvage unlocked.")
                print(f"[RESEARCH SALVAGERS] Research Salvagers job unlocked! Researchers can now auto-gather from graveyard.")
    
    def _update_system_failure(self, delta_time: float, alive_drones: List[Drone]):
        """Check for system failure (out of cycles) and apply damage"""
        if self.resource_manager.storage.cycles <= 0:
            # System failure! All drones take 2% max HP damage per SECOND (60 ticks)
            # This gives players 50 seconds to fix the issue
            damage_per_second = 0.02  # 2% per second
            damage_this_tick = (damage_per_second / 60.0)  # Spread over 60 ticks
            
            for drone in alive_drones:
                damage = drone.max_hp * damage_this_tick
                drone.hp -= int(damage)
                
                # Check if drone died from system failure
                if drone.hp <= 0:
                    drone.is_alive = False
                    drone.hp = 0
                    print(f"[SYSTEM FAILURE] {drone.name} shut down (no cycles)!")
    
    def _update_combat(self, delta_time: float):
        """Update combat resolution and raid spawning"""
        # Combat resolution
        if self.active_combat is not None and not self.active_combat.is_paused:
            result = self.combat_resolver.step_raid(
                self.active_combat,
                delta_time,
                capture_manager=self.capture_manager
            )
            
            if result is not None:
                # Combat ended
                raid_info = self.raid_queue.pop(0) if self.raid_queue else {}
                
                if result.get('victory', False):
                    # Defenders won
                    self._handle_raid_victory(raid_info, result)
                else:
                    # Raiders won
                    self._handle_raid_defeat(raid_info)
                
                # Clear active combat
                self.active_combat = None
                
                # Start next raid if any queued
                if self.raid_queue:
                    self._start_next_raid()
        
        # Raid spawning
        time_since_last_raid = self.game_time - self.last_raid_time
        
        if not self.raids_enabled:
            # Raids paused by player
            pass
        elif self.last_raid_time == 0 and time_since_last_raid >= 28800:  # 8 hours
            # First raid
            self.spawn_raid()
        elif self.last_raid_time > 0 and time_since_last_raid >= 3600:  # 60 minutes
            # Subsequent raids
            self.spawn_raid()
    
    def update(self, delta_time: float):
        """Main game tick - called every frame (60 FPS)"""
        self.game_time += delta_time
        
        # Cache unique slot bonuses for this tick (used in multiple places)
        self._cached_unique_bonuses = self._get_unique_slot_bonuses()
        
        # Update timers and events
        self._update_timers_and_events(delta_time)
        
        # Get alive drones (cached for reuse in this tick)
        alive_drones = [d for d in self.drones if d.is_alive]
        self._cached_alive_drones = alive_drones  # Cache for helper method (update() needs fresh list)
        
        # OPTIMIZATION: Cache job-filtered lists for reuse throughout this tick
        self._cached_job_drones = {
            'gatherer_cycles': [d for d in alive_drones if d.current_job == 'gatherer_cycles'],
            'gatherer_bitcoins': [d for d in alive_drones if d.current_job == 'gatherer_bitcoins'],
            'gatherer_silicon': [d for d in alive_drones if d.current_job == 'gatherer_silicon'],
            'research': [d for d in alive_drones if d.current_job == 'research'],
            'defending': [d for d in alive_drones if d.current_job == 'defending'],
        }
        
        # Process dead drones and check for game over
        if not self._process_dead_drones(alive_drones, delta_time):
            return  # GAME OVER
        
        # 1. Update cycle cap (based on current pulse phase)
        # But don't reduce it below what we currently have (to avoid losing cycles)
        new_cycle_cap = self.pulse_manager.get_current_cycle_cap()
        current_cycles = self.resource_manager.storage.cycles
        # Only update cap if new cap is higher, or if we have less cycles than new cap
        if new_cycle_cap > self.resource_manager.storage.cycle_cap or current_cycles < new_cycle_cap:
            self.resource_manager.set_cycle_cap(max(new_cycle_cap, current_cycles))
        
        # 2. RTS-style resource extraction from GRAVEYARD
        # Each dead drone can be harvested ONCE for ONE resource type - the other two are discarded
        self._update_resource_harvesting(
            delta_time,
            self._cached_job_drones['gatherer_cycles'],
            self._cached_job_drones['gatherer_bitcoins'],
            self._cached_job_drones['gatherer_silicon']
        )
        
        # 3. Cycle consumption (drones consume cycles to function)
        self._update_cycle_consumption(delta_time, alive_drones)
        
        # 4. Training tick (training sessions progress, complete when time elapsed)
        self._update_training(delta_time, alive_drones)
        
        # 4.5. Predator consumption (Medium/Large eat smalls)
        self._update_consumption(delta_time, alive_drones)
        
        # 4.6. Hardware assembly (process completed assemblies)
        self._update_hardware(delta_time, alive_drones)
        
        # 4.7. Weaver maintenance (enchantment upkeep)
        self._update_weaver(delta_time, alive_drones)
        
        # 4.8. Alchemist maintenance (overclock upkeep)
        self._update_alchemist(delta_time, alive_drones)
        
        # 5. Research (time-based cycle drain with INT bonus and pulse modifiers)
        self._update_research(delta_time, self._cached_job_drones['research'])
        
        # 5.5. Phase C: Update salvage operations
        self._update_salvage(delta_time)
        
        # 5.6. Phase D: Update Research Salvagers auto-gathering
        self._update_research_salvagers(delta_time)
        
        # 6. Passive healing (with pulse multiplier)
        pulse_healing_mult = self.pulse_manager.get_healing_multiplier()
        for drone in alive_drones:
            drone.passive_heal_tick(delta_time, pulse_mult=pulse_healing_mult)

        # 6.5 Crafting update (smiths working)
        self._update_crafting(delta_time, alive_drones)
        
        # 7. Check for system failure (out of cycles)
        self._update_system_failure(delta_time, alive_drones)
        
        # 7. Combat resolution and raid spawning
        self._update_combat(delta_time)
        
        # 8. Update Unique drone history time (track time alive)
        for drone in alive_drones:
            if drone.is_unique and drone.unique_id:
                self.unique_drone_manager.update_history_time(drone.unique_id, delta_time)
        
        # 9. Auto-save
        time_since_last_save = self.game_time - self.last_save_time
        if time_since_last_save >= self.auto_save_interval:
            self.save_game(silent=True)  # Quiet auto-saves
            self.last_save_time = self.game_time
    
    def open_loot_box(self, name: Optional[str] = None) -> Optional[Dict]:
        """
        Open a loot box (costs 100 cycles)
        
        IMPORTANT: Loot boxes are purchased from "the dev" - cycles are REMOVED from circulation!
        This is a cycle sink (money leaves the economy).
        
        Research bonuses do NOT apply to loot boxes - they're outside the "farm" system.
        Research applies to: breeding, training, gathering, combat, etc.
        
        Box Pool System:
        - 1 box added to pool every 5 minutes
        - Can save boxes or use them as they come
        - Must have boxes in pool to buy (or can buy immediately if pool > 0)
        
        Each box contains:
        - 1 drone (guaranteed, rarity-based stats)
        - 2 random items from loot pool (time-based bonuses that stack!)
        
        Args:
            name: Drone name (auto-generated if None)
        
        Returns:
            Dict with 'drone' and 'loot_items', or None if can't afford or no boxes in pool
        """
        from .equipment import create_starting_equipment
        from .resources import ResourceType
        
        # Cost check - 100 cycles per box
        BOX_COST = 100.0
        
        if self.resource_manager.storage.cycles < BOX_COST:
            return None
        
        # Check if boxes available in pool (can buy immediately if pool > 0)
        if self.loot_box_pool <= 0:
            return None  # No boxes available yet
        
        # Open the loot box (NO research bonuses - loot boxes are separate from the farm!)
        box_result = self.loot_box_manager.open_loot_box()
        
        # Generate drone name if not provided
        if name is None:
            name = f"Drone_{len(self.drones) + 1}"
        
        # Create equipment (all loot box drones are Small with head + torso)
        equipment = create_starting_equipment()
        
        # Check if this is a Unique drone
        is_unique = (box_result["rarity"] == DroneRarity.UNIQUE)
        unique_id = None
        unique_passives = None
        
        if is_unique:
            # Generate unique ID from entropy
            unique_id = self.unique_drone_manager.generate_unique_id(name)
            
            # Generate passive abilities
            from .unique_drone import PassiveAbility
            passives = self.unique_drone_manager.generate_passive_abilities(unique_id, num_passives=2)
            
            # Convert to dicts for serialization
            unique_passives = [
                {
                    "ability_type": p.ability_type.value,
                    "value": p.value,
                    "area": p.area.value
                }
                for p in passives
            ]
        
        # Create drone with rarity-based stats
        drone = Drone(
            id=f"drone_{len(self.drones)}_{random.randint(1000, 9999)}",
            name=name,
            rarity=box_result["rarity"],
            stats=box_result["base_stats"],
            hp=equipment.get_total_hp(),
            max_hp=equipment.get_max_hp(),
            equipment=equipment,
            is_unique=is_unique,
            unique_id=unique_id,
            unique_passives=unique_passives
        )
        
        # Create history file for Unique drones
        if is_unique and unique_id:
            self.unique_drone_manager.create_history(unique_id, name, box_result["base_stats"])
        
        # Process loot items (time-based bonuses stack!)
        loot_rewards = []
        for loot_item in box_result["loot_items"]:
            if loot_item.loot_type == LootType.CYCLES_PRODUCTION:
                # Add production time (STACKS!)
                self.active_loot_bonuses["cycles_production"] += loot_item.duration
                loot_rewards.append(f"{loot_item.duration:.1f}s cycle production")
            elif loot_item.loot_type == LootType.BITCOINS_PRODUCTION:
                # Add production time (STACKS!)
                self.active_loot_bonuses["bitcoins_production"] += loot_item.duration
                loot_rewards.append(f"{loot_item.duration:.1f}s bitcoin production")
            elif loot_item.loot_type == LootType.SILICON_PRODUCTION:
                # Add production time (STACKS!)
                self.active_loot_bonuses["silicon_production"] += loot_item.duration
                loot_rewards.append(f"{loot_item.duration:.1f}s silicon production")
            elif loot_item.loot_type == LootType.RESEARCH_SPEED:
                # Add research speed boost (STACKS!)
                self.active_loot_bonuses["research_speed"] += loot_item.duration
                loot_rewards.append(f"{loot_item.duration:.1f}s research speed boost")
            elif loot_item.loot_type == LootType.TRAINING_SPEED:
                # Add training speed boost (STACKS!)
                self.active_loot_bonuses["training_speed"] += loot_item.duration
                loot_rewards.append(f"{loot_item.duration:.1f}s training speed boost")
            elif loot_item.loot_type == LootType.LIMB:
                # Add limb to crafted inventory
                self.crafted_inventory.append(loot_item.limb)
                loot_rewards.append(f"{loot_item.limb.name}")
        
        # Deduct box cost (REMOVED FROM CIRCULATION - cycle sink!)
        # This money goes to "the dev" and leaves the economy
        self.resource_manager.storage.cycles -= BOX_COST
        self.total_cycles_sunk += BOX_COST  # Track for analytics
        
        # Check supply cap (small drones cost 1 supply)
        can_afford, error = self.can_afford_supply("small")
        if not can_afford:
            print(f"[SUPPLY] Cannot hatch: {error}")
            return None
        
        # Remove box from pool
        if self.loot_box_pool > 0:
            self.loot_box_pool -= 1
        
        # Add drone to list
        self.drones.append(drone)
        
        # Return result for display
        rarity_name = box_result["rarity"].value.upper()
        return {
            "drone": drone,
            "rarity": rarity_name,
            "loot_items": loot_rewards,
            "cost": BOX_COST
        }
    
    def hatch_drone(self, name: Optional[str] = None, bonus_percent: float = 0.0) -> Optional[Drone]:
        """
        DEPRECATED: Use open_loot_box() instead!
        
        Kept for backwards compatibility - redirects to open_loot_box
        """
        result = self.open_loot_box(name)
        return result["drone"] if result else None
    
    def assemble_hardware(self, head_drone_id: str, torso_limb_loot_id: Optional[str] = None,
                         arms_limb_loot_id: Optional[str] = None, legs_limb_loot_id: Optional[str] = None,
                         torso_limb: Optional[Limb] = None, arms_limb: Optional[Limb] = None,
                         legs_limb: Optional[Limb] = None) -> tuple[bool, Optional[str]]:
        """
        Start hardware assembly: Small drone (head) + body parts = Med/Large drone
        
        Args:
            head_drone_id: Small drone to use as head (stats donor, CONSUMED)
            torso_limb_loot_id: Optional - ID of torso limb from capture inventory
            arms_limb_loot_id: Optional - ID of arms limb from capture inventory
            legs_limb_loot_id: Optional - ID of legs limb from capture inventory (for large)
            torso_limb: Optional - Direct Limb object (from crafting)
            arms_limb: Optional - Direct Limb object (from crafting)
            legs_limb: Optional - Direct Limb object (from crafting)
        
        Returns:
            (success, error_message)
        
        Note: Head drone is CONSUMED when assembly completes!
        """
        import random
        from .hardware import AssemblySize
        from .capture import LimbLoot
        
        # Find head drone
        head_drone = self._get_drone_by_id(head_drone_id)
        if not head_drone or not head_drone.is_alive:
            return False, "Head drone not found or not alive"
        
        # Check head is small
        if not head_drone.equipment or not head_drone.equipment.torso:
            return False, "Head drone has no equipment"
        
        head_size = head_drone.equipment.torso.size.value
        if head_size != "small":
            return False, "Head must be a small drone"
        
        # Get limbs (from capture inventory or direct)
        torso = None
        arms = None
        legs = None
        
        # Convert LimbLoot to Limb if needed
        if torso_limb_loot_id:
            # Find in capture inventory
            torso_loot = None
            for loot in self.capture_manager.limb_inventory:
                if str(id(loot)) == torso_limb_loot_id or (hasattr(loot, 'id') and loot.id == torso_limb_loot_id):
                    torso_loot = loot
                    break
            if not torso_loot or torso_loot.limb_type != "torso":
                return False, "Torso limb not found in inventory"
            torso = self.hardware_manager.limb_loot_to_limb(torso_loot)
            # Remove from inventory
            self.capture_manager.limb_inventory.remove(torso_loot)
        elif torso_limb:
            torso = torso_limb
        else:
            return False, "Torso limb required"
        
        if arms_limb_loot_id:
            arms_loot = None
            for loot in self.capture_manager.limb_inventory:
                if str(id(loot)) == arms_limb_loot_id or (hasattr(loot, 'id') and loot.id == arms_limb_loot_id):
                    arms_loot = loot
                    break
            if not arms_loot or arms_loot.limb_type != "arms":
                return False, "Arms limb not found in inventory"
            arms = self.hardware_manager.limb_loot_to_limb(arms_loot)
            self.capture_manager.limb_inventory.remove(arms_loot)
        elif arms_limb:
            arms = arms_limb
        else:
            return False, "Arms limb required"
        
        if legs_limb_loot_id:
            legs_loot = None
            for loot in self.capture_manager.limb_inventory:
                if str(id(loot)) == legs_limb_loot_id or (hasattr(loot, 'id') and loot.id == legs_limb_loot_id):
                    legs_loot = loot
                    break
            if not legs_loot or legs_loot.limb_type != "legs":
                return False, "Legs limb not found in inventory"
            legs = self.hardware_manager.limb_loot_to_limb(legs_loot)
            self.capture_manager.limb_inventory.remove(legs_loot)
        elif legs_limb:
            legs = legs_limb
        # Legs optional (for medium drones)
        
        # Check if we can assemble
        available_cycles = self.resource_manager.storage.cycles
        available_bitcoins = self.resource_manager.storage.bitcoins
        
        can_assemble, error = self.hardware_manager.can_assemble(
            head_drone, torso, arms, legs, available_cycles, available_bitcoins
        )
        if not can_assemble:
            return False, error
        
        # Calculate costs
        costs = self.hardware_manager.calculate_assembly_cost(head_drone, torso, arms, legs)
        
        # Deduct costs
        self.resource_manager.storage.cycles -= costs['cycles']
        self.resource_manager.storage.bitcoins -= costs['bitcoins']
        
        # Start assembly
        success, error_msg, assembly = self.hardware_manager.start_assembly(
            head_drone, torso, arms, legs, available_cycles, available_bitcoins
        )
        
        if not success:
            # Refund costs
            self.resource_manager.storage.cycles += costs['cycles']
            self.resource_manager.storage.bitcoins += costs['bitcoins']
            return False, error_msg or "Failed to start assembly"
        
        print(f"[HARDWARE] Assembly started: {head_drone.name} + parts = {assembly.target_size.value} drone ({costs['time']:.1f}s)")
        return True, None
    
    def _update_hardware(self, delta_time: float, alive_drones: List[Drone]):
        """Process completed hardware assemblies"""
        import random
        from .hardware import AssemblySize
        from .equipment import DroneEquipment
        
        # Update assemblies
        completed = self.hardware_manager.update_assemblies(delta_time)
        
        for completion in completed:
            assembly = completion['assembly']
            head_drone = self._get_drone_by_id(assembly.head_drone_id)
            
            if not head_drone:
                continue  # Head drone already removed?
            
            # Create new equipment with head + body parts
            new_equipment = DroneEquipment(
                head=head_drone.equipment.head if head_drone.equipment else None,  # Use head from small drone
                torso=assembly.torso_limb,
                arms=assembly.arms_limb,
                legs=assembly.legs_limb,
            )
            
            # Calculate final stats: head base stats + part bonuses
            base_stats = head_drone.stats.copy()
            part_bonuses = new_equipment.get_stat_bonuses()
            
            final_stats = {
                'STR': base_stats.get('STR', 1) + part_bonuses.get('STR', 0),
                'DEX': base_stats.get('DEX', 1) + part_bonuses.get('DEX', 0),
                'CON': base_stats.get('CON', 1) + part_bonuses.get('CON', 0),
                'INT': base_stats.get('INT', 1) + part_bonuses.get('INT', 0),
                'WIS': base_stats.get('WIS', 1) + part_bonuses.get('WIS', 0),
                'CHA': base_stats.get('CHA', 1) + part_bonuses.get('CHA', 0),
            }
            
            # Generate name
            size_name = assembly.target_size.value.capitalize()
            name = f"{head_drone.name}_{size_name}"
            
            # Check if head is Unique - 50% chance trait inherits
            is_unique_offspring = False
            unique_id_offspring = None
            unique_passives_offspring = None
            
            if head_drone.is_unique and head_drone.unique_id:
                trait_inherited = random.random() < 0.5
                if trait_inherited:
                    is_unique_offspring = True
                    unique_id_offspring = self.unique_drone_manager.generate_unique_id(name)
                    if head_drone.unique_passives:
                        unique_passives_offspring = head_drone.unique_passives.copy()
                    self.unique_drone_manager.copy_history_for_inheritance(
                        from_unique_id=head_drone.unique_id,
                        to_unique_id=unique_id_offspring,
                        to_name=name
                    )
                    print(f"[HARDWARE] Unique trait INHERITED! {name}#{unique_id_offspring} inherited from {head_drone.name}#{head_drone.unique_id}")
            
            # Check supply cap before adding
            target_size = assembly.target_size.value
            can_afford, error = self.can_afford_supply(target_size)
            if not can_afford:
                print(f"[SUPPLY] Cannot complete assembly: {error}")
                # Refund head drone (don't consume it)
                return  # Don't remove head drone, assembly fails
            
            # Create new drone
            new_drone = Drone(
                id=f"hardware_{len(self.drones)}_{random.randint(1000, 9999)}",
                name=name,
                stats=final_stats,
                hp=new_equipment.get_total_hp(),
                max_hp=new_equipment.get_max_hp(),
                equipment=new_equipment,
                is_wild=True,
                can_rename=False,
                can_train=True,  # Assembled drones can train (they have trained heads)
                is_unique=is_unique_offspring,
                unique_id=unique_id_offspring,
                unique_passives=unique_passives_offspring
            )
            
            # Remove head drone (consumed)
            head_drone.is_alive = False
            head_drone.hp = 0
            if head_drone.id in self._drone_lookup:
                del self._drone_lookup[head_drone.id]
            
            # Add new drone
            self.drones.append(new_drone)
            self._drone_lookup[new_drone.id] = new_drone
            
            # Register with consumption manager
            self.consumption_manager.register_predator(new_drone.id, assembly.target_size.value)
            
            print(f"[HARDWARE SUCCESS] {name} assembled! (Stats: {sum(final_stats.values())}, Size: {assembly.target_size.value})")
    
    def _update_weaver(self, delta_time: float, alive_drones: List[Drone]):
        """
        Update weaver maintenance system with ecosystem effects
        
        - Count assigned weavers
        - Calculate efficiency and cascading effects
        - Update weaver strain
        - Process enchantment maintenance (prioritize by weavers needed → value → rarity)
        - Deduct cycle costs
        - Track maintained vs faded enchantments
        """
        weavers = [d for d in alive_drones if d.current_job == 'weaver']
        weaver_count = len(weavers)
        weaver_ids = [d.id for d in weavers]
        
        # Get available cycles
        available_cycles = self.resource_manager.storage.cycles
        
        # Calculate efficiency
        weaver_status = self.weaver_manager.get_maintenance_status()
        weaver_efficiency = self.weaver_manager.get_weaver_efficiency(weaver_count)
        
        # Calculate cycle income per second
        cycle_gatherers = len([d for d in alive_drones if d.current_job == 'gatherer_cycles'])
        harvest_rate_per_gatherer = 0.3  # cycles/sec per gatherer
        cycle_income_per_second = cycle_gatherers * harvest_rate_per_gatherer
        cycle_efficiency = self.weaver_manager.get_cycle_efficiency(cycle_income_per_second)
        
        # Calculate efficiency cascade effects
        efficiency_cascade = self.weaver_ecosystem.calculate_efficiency_cascade(
            weaver_efficiency, cycle_efficiency
        )
        
        # Update weaver strain
        strain_result = self.weaver_ecosystem.update_weaver_strain(
            delta_time,
            weaver_ids,
            weaver_efficiency,
            weaver_status["total_weavers_needed"]
        )
        
        # Use effective weaver count (reduced by strain)
        effective_weaver_count = strain_result["effective_weaver_count"]
        
        # Update efficiency history for adaptation
        self.weaver_ecosystem.update_efficiency_history(
            min(weaver_efficiency, cycle_efficiency),
            delta_time
        )
        
        # Get efficiency adaptation bonuses
        adaptation = self.weaver_ecosystem.get_efficiency_adaptation()
        
        # Update pulse events
        pulse_event = self.weaver_ecosystem.update_pulse_events(delta_time)
        if pulse_event:
            print(f"[WEAVER PULSE] {pulse_event} event triggered!")
        
        # Update maintenance (prioritizes enchantments, deducts cycles)
        # Apply efficiency cascade to fade rate
        maintenance_result = self.weaver_manager.update_maintenance(
            delta_time,
            effective_weaver_count,  # Use effective count (reduced by strain)
            available_cycles,
            efficiency_cascade=efficiency_cascade,
            weaver_efficiency=weaver_efficiency,
            cycle_efficiency=cycle_efficiency,
            alive_drones=alive_drones
        )
        
        # Apply efficiency cascade fade rate multiplier
        if efficiency_cascade["enchantment_drop_rate"] > 1.0:
            # Increase fade rate for unmaintained enchantments
            # (This is handled in _process_fade with the multiplier)
            pass
        
        # Deduct cycles spent (with adaptation cost reduction)
        cost_multiplier = 1.0 - adaptation["enchant_cost_reduction"]
        actual_cost = maintenance_result['cycles_spent'] * cost_multiplier
        self.resource_manager.storage.cycles -= actual_cost
        
        # Log if enchantments faded
        if maintenance_result['faded'] > 0:
            print(f"[WEAVER] {maintenance_result['faded']} enchantment(s) faded (not enough weavers/cycles)")
        
        # Log instability bursts
        if strain_result["instability_bursts"] > 0:
            print(f"[WEAVER STRAIN] {strain_result['instability_bursts']} instability burst(s) from overwork")
        
        # Log efficiency threshold warnings
        threshold = efficiency_cascade["threshold"]
        if threshold != EfficiencyThreshold.STABLE:
            print(f"[WEAVER EFFICIENCY] {threshold.name}: {min(weaver_efficiency, cycle_efficiency):.1f}%")
    
    def _update_alchemist(self, delta_time: float, alive_drones: List[Drone]):
        """
        Update alchemist maintenance system (parallel to weaver system)
        
        - Count assigned alchemists
        - Calculate efficiency and cascading effects
        - Process overclock maintenance (prioritize by alchemists needed → value → rarity)
        - Deduct cycle costs
        - Track maintained vs faded overclocks
        - Handle strain events (injuries, limb pops)
        """
        alchemists = [d for d in alive_drones if d.current_job == 'alchemist']
        alchemist_count = len(alchemists)
        
        # Get available cycles
        available_cycles = self.resource_manager.storage.cycles
        
        # Calculate efficiency
        alchemist_status = self.alchemist_manager.get_maintenance_status()
        alchemist_efficiency = self.alchemist_manager.get_alchemist_efficiency(alchemist_count)
        
        # Calculate cycle income per second
        cycle_gatherers = len([d for d in alive_drones if d.current_job == 'gatherer_cycles'])
        harvest_rate_per_gatherer = 0.3  # cycles/sec per gatherer
        cycle_income_per_second = cycle_gatherers * harvest_rate_per_gatherer
        cycle_efficiency = self.alchemist_manager.get_cycle_efficiency(cycle_income_per_second)
        
        # Calculate efficiency cascade effects (same as weaver)
        efficiency_cascade = self.weaver_ecosystem.calculate_efficiency_cascade(
            alchemist_efficiency, cycle_efficiency
        )
        
        # Update maintenance (prioritizes overclocks, deducts cycles)
        # Pass efficiency for strain accumulation calculation
        maintenance_result = self.alchemist_manager.update_maintenance(
            delta_time,
            alchemist_count,
            available_cycles,
            efficiency_cascade=efficiency_cascade,
            alchemist_efficiency=alchemist_efficiency,
            cycle_efficiency=cycle_efficiency
        )
        
        # Deduct cycles spent
        self.resource_manager.storage.cycles -= maintenance_result['cycles_spent']
        
        # Log if overclocks faded
        if maintenance_result['faded'] > 0:
            print(f"[ALCHEMIST] {maintenance_result['faded']} overclock(s) faded (not enough alchemists/cycles)")
        
        # Handle strain events (injuries, limb pops from overclocking)
        if maintenance_result['strain_events'] > 0:
            print(f"[ALCHEMIST STRAIN] {maintenance_result['strain_events']} strain event(s) - overclocks causing damage!")
            
            # Apply consequences to affected drones
            for event_detail in maintenance_result.get('strain_event_details', []):
                limb = event_detail['limb']
                overclock = event_detail['overclock']
                strain_level = event_detail['strain_level']
                event_type = event_detail['event_type']
                
                # Find drone with this limb
                affected_drone = None
                limb_slot = None
                for drone in alive_drones:
                    if not drone.equipment:
                        continue
                    if drone.equipment.head is limb:
                        affected_drone = drone
                        limb_slot = "head"
                        break
                    elif drone.equipment.torso is limb:
                        affected_drone = drone
                        limb_slot = "torso"
                        break
                    elif drone.equipment.arms is limb:
                        affected_drone = drone
                        limb_slot = "arms"
                        break
                    elif drone.equipment.legs is limb:
                        affected_drone = drone
                        limb_slot = "legs"
                        break
                
                if not affected_drone:
                    continue  # Limb not equipped (in inventory?)
                
                # Apply consequences based on event type
                if event_type == "soft":
                    # Heat damage (minor, continuous)
                    heat_damage = int(affected_drone.max_hp * 0.02)  # 2% max HP
                    affected_drone.take_damage(heat_damage)
                    print(f"[ALCHEMIST STRAIN] {affected_drone.name}'s {limb_slot} overheated! -{heat_damage} HP")
                
                elif event_type == "dangerous":
                    # Overheat (temporary stat penalties via injury)
                    debuff = int(affected_drone.max_hp * 0.05)  # 5% max HP debuff
                    affected_drone.injury_debuff += debuff
                    affected_drone.max_hp = max(1, affected_drone.max_hp - debuff)
                    affected_drone.hp = min(affected_drone.hp, affected_drone.max_hp)
                    print(f"[ALCHEMIST STRAIN] {affected_drone.name}'s {limb_slot} overclock overheated! Permanent injury: -{debuff} max HP")
                    
                    # Also apply minor heat damage
                    heat_damage = int(affected_drone.max_hp * 0.03)
                    affected_drone.take_damage(heat_damage)
                
                elif event_type == "catastrophic":
                    # Limb pop or overclock burnout
                    if random.random() < 0.3:  # 30% chance of limb pop
                        # Destroy limb
                        limb.current_hp = 0
                        print(f"[ALCHEMIST STRAIN] {affected_drone.name}'s {limb_slot} EXPLODED from overclock strain!")
                        
                        # Update drone HP
                        affected_drone.max_hp = affected_drone.equipment.get_max_hp()
                        affected_drone.hp = min(affected_drone.hp, affected_drone.max_hp)
                    else:
                        # Overclock burnout (remove overclock)
                        overclocked_limb = self.alchemist_manager._find_overclocked_limb(limb)
                        if overclocked_limb:
                            overclocked_limb.overclock = None
                            if overclocked_limb.overclock is None:
                                self.alchemist_manager.overclocked_limbs.remove(overclocked_limb)
                        print(f"[ALCHEMIST STRAIN] {affected_drone.name}'s {limb_slot} overclock BURNED OUT!")
                    
                    # Apply severe injury
                    debuff = int(affected_drone.max_hp * 0.10)  # 10% max HP debuff
                    affected_drone.injury_debuff += debuff
                    affected_drone.max_hp = max(1, affected_drone.max_hp - debuff)
                    affected_drone.hp = min(affected_drone.hp, affected_drone.max_hp)
                    
                    # Apply heat damage
                    heat_damage = int(affected_drone.max_hp * 0.05)
                    affected_drone.take_damage(heat_damage)
    
    def breed_drone(self, small_drone_id: str, template_drone_id: str) -> Optional[Drone]:
        """
        Breed a new drone: Small (stats donor) + Medium/Large (size template) = Offspring
        Small is CONSUMED regardless of success/failure.
        
        Args:
            small_drone_id: ID of small drone to sacrifice
            template_drone_id: ID of medium/large template drone
        
        Returns:
            New Drone if successful, None if failed or template died
        """
        small_drone = self._get_drone_by_id(small_drone_id)
        template_drone = self._get_drone_by_id(template_drone_id)
        
        if not small_drone or not template_drone or not small_drone.is_alive or not template_drone.is_alive:
            return None
        
        # Get research bonus and pulse multipliers
        research_bonus = 0.0  # TODO: Get from research manager
        pulse_mult = self.pulse_manager.get_breeding_multiplier()
        pulse_injury_mult = 1.0  # Default, pulse doesn't have separate injury mult for breeding
        
        # Set pulse mult for breeding manager
        self.breeding_manager.pulse_mult = pulse_mult
        
        # Attempt breeding
        success, offspring_data, injury_info = self.breeding_manager.attempt_breeding(
            small_drone, template_drone, research_bonus, pulse_injury_mult
        )
        
        # Handle template injury/death
        if injury_info.get("template_died"):
            template_drone.is_alive = False
            template_drone.hp = 0
            return None
        elif injury_info.get("template_injured"):
            template_drone.injury_debuff += injury_info.get("template_debuff", 0)
            template_drone.max_hp = max(1, template_drone.max_hp - injury_info.get("template_debuff", 0))
            template_drone.hp = min(template_drone.hp, template_drone.max_hp)
        
        if not success:
            return None
        
        # Check if offspring died during birth
        if injury_info.get("offspring_died"):
            return None
        
        # Create offspring drone
        from .equipment import create_equipment_for_size, DroneSize
        
        template_size = template_drone.equipment.get_size()
        size_enum = DroneSize[template_size.value.upper()]
        equipment = create_equipment_for_size(size_enum)
        
        # Apply injury debuff if offspring was born injured
        max_hp = equipment.get_max_hp()
        if injury_info.get("offspring_injured"):
            debuff = injury_info.get("offspring_debuff", 0)
            max_hp = max(1, max_hp - debuff)
        
        offspring = Drone(
            id=f"bred_{len(self.drones)}_{random.randint(1000, 9999)}",
            name=offspring_data.get("name", f"{small_drone.name}_Offspring"),
            stats=offspring_data.get("stats", small_drone.stats.copy()),
            hp=max_hp,
            max_hp=max_hp,
            equipment=equipment,
            is_wild=True,
            can_rename=False,
            can_train=False,
            injury_debuff=injury_info.get("offspring_debuff", 0)
        )
        
        # Check supply cap
        can_afford, error = self.can_afford_supply(template_size.value)
        if not can_afford:
            print(f"[SUPPLY] Cannot breed: {error}")
            return None
        
        # Remove small drone (consumed)
        if small_drone.id in self._drone_lookup:
            del self._drone_lookup[small_drone.id]
        if small_drone in self.drones:
            self.drones.remove(small_drone)
        
        # Add offspring
        self.drones.append(offspring)
        self._drone_lookup[offspring.id] = offspring
        
        # Register as predator if medium/large
        if template_size.value in ["medium", "large"]:
            self.consumption_manager.register_predator(offspring.id, template_size.value)
        
        return offspring
    
    def start_training_session(self, drone_id: str, stat: str, hours: int) -> bool:
        """
        Start a training session for a drone
        
        Args:
            drone_id: Drone ID
            stat: Stat to train ("STR", "DEX", "CON", "INT", "WIS", "CHA")
            hours: Duration (1-24)
        
        Returns:
            True if started successfully
        """
        from .training import TrainingStat
        
        # Find drone (O(1) lookup)
        drone = self._get_drone_by_id(drone_id)
        if not drone or not drone.is_alive:
            return False
        
        # Check if drone can train (only smalls can train)
        if not drone.can_train:
            print(f"[TRAINING BLOCKED] {drone.name} cannot train (wild drone - stats locked)")
            return False
        
        # Convert stat string to enum
        try:
            stat_enum = TrainingStat[stat.upper()]
        except:
            return False
        
        # Start training
        success = self.training_manager.start_training(drone_id, stat_enum, hours)
        
        if success:
            drone.current_job = f"train_{stat.lower()}"
        
        return bool(success)
    
    def auto_assign_jobs(self) -> Dict[str, int]:
        """
        Automatically assign all drones to optimal jobs based on:
        - Drone stats (INT for research, STR/DEX/CON for combat, etc.)
        - Resource needs (balance cycles/bitcoins/silicon)
        - Combat readiness
        - Job XP levels
        - Supply cap usage
        
        Returns:
            Dict with assignment counts for each job
        """
        alive_drones = self._get_alive_drones()
        if not alive_drones:
            return {}
        
        # Analyze current game state
        current_cycles = self.resource_manager.storage.cycles
        current_bitcoins = self.resource_manager.storage.bitcoins
        current_silicon = self.resource_manager.storage.silicon
        cycle_cap = self.resource_manager.storage.cycle_cap
        
        # Check if we need resources (below 50% of cap or low amounts)
        need_cycles = current_cycles < (cycle_cap * 0.5) or current_cycles < 1000
        need_bitcoins = current_bitcoins < 100
        need_silicon = current_silicon < 100
        
        # Check combat status
        has_active_combat = self.active_combat is not None
        has_queued_raids = len(self.raid_queue) > 0
        needs_defenders = has_active_combat or has_queued_raids or self.raids_enabled
        
        # Check research status
        has_active_research = self.research_manager.active_research is not None
        needs_researchers = has_active_research or len([t for t in self.research_manager.tech_tree.values() if not t.researched]) > 0
        
        # Calculate optimal distribution
        total_drones = len(alive_drones)
        
        # Priority 1: Essential jobs (limited slots)
        # - 1 researcher (if research needed and available)
        # - 1 smith (if crafting needed)
        researchers_needed = 1 if needs_researchers else 0
        smiths_needed = 1 if current_bitcoins > 50 else 0  # Only if we have bitcoins to craft
        
        # Priority 2: Defenders (if combat is active or enabled)
        defenders_needed = max(3, int(total_drones * 0.2)) if needs_defenders else 0  # At least 3, or 20% of drones
        
        # Priority 3: Resource gathering (balance based on needs)
        remaining_drones = total_drones - researchers_needed - smiths_needed - defenders_needed
        
        # Calculate gathering distribution
        gatherers_needed = {}
        if remaining_drones > 0:
            # Base distribution: prioritize cycles, then balance others
            if need_cycles:
                gatherers_needed['gatherer_cycles'] = max(3, int(remaining_drones * 0.5))
            else:
                gatherers_needed['gatherer_cycles'] = max(1, int(remaining_drones * 0.3))
            
            if need_bitcoins:
                gatherers_needed['gatherer_bitcoins'] = max(2, int(remaining_drones * 0.3))
            else:
                gatherers_needed['gatherer_bitcoins'] = max(1, int(remaining_drones * 0.2))
            
            if need_silicon:
                gatherers_needed['gatherer_silicon'] = max(2, int(remaining_drones * 0.2))
            else:
                gatherers_needed['gatherer_silicon'] = max(1, int(remaining_drones * 0.1))
            
            # Remaining become data brokers (optimize consumption)
            total_gatherers = sum(gatherers_needed.values())
            data_brokers_needed = max(0, remaining_drones - total_gatherers)
        else:
            gatherers_needed = {
                'gatherer_cycles': 0,
                'gatherer_bitcoins': 0,
                'gatherer_silicon': 0
            }
            data_brokers_needed = 0
        
        # Sort drones by job suitability
        # Score each drone for each job type
        drone_scores = []
        for drone in alive_drones:
            scores = {
                'research': drone.stats.get('INT', 1) + (drone.stats.get('WIS', 1) * 0.5),
                'defending': (drone.stats.get('STR', 1) + drone.stats.get('DEX', 1) + drone.stats.get('CON', 1)) / 3,
                'gatherer_cycles': drone.stats.get('DEX', 1) + (drone.stats.get('CON', 1) * 0.5),
                'gatherer_bitcoins': drone.stats.get('STR', 1) + (drone.stats.get('INT', 1) * 0.5),
                'gatherer_silicon': drone.stats.get('CON', 1) + (drone.stats.get('DEX', 1) * 0.5),
                'smith': drone.stats.get('STR', 1) + (drone.stats.get('INT', 1) * 0.5),
                'data_broker': drone.stats.get('CHA', 1) + (drone.stats.get('WIS', 1) * 0.5),
            }
            drone_scores.append((drone, scores))
        
        # Clear all current assignments
        for drone in alive_drones:
            drone.current_job = None
        
        assignments = {
            'research': 0,
            'defending': 0,
            'gatherer_cycles': 0,
            'gatherer_bitcoins': 0,
            'gatherer_silicon': 0,
            'smith': 0,
            'data_broker': 0
        }
        
        # Assign researchers (best INT/WIS)
        if researchers_needed > 0:
            sorted_for_research = sorted(drone_scores, key=lambda x: x[1]['research'], reverse=True)
            for i in range(min(researchers_needed, len(sorted_for_research))):
                drone, _ = sorted_for_research[i]
                if drone.current_job is None:
                    drone.current_job = 'research'
                    assignments['research'] += 1
                    drone_scores = [(d, s) for d, s in drone_scores if d.id != drone.id]
        
        # Assign smiths (best STR/INT)
        if smiths_needed > 0:
            sorted_for_smith = sorted(drone_scores, key=lambda x: x[1]['smith'], reverse=True)
            for i in range(min(smiths_needed, len(sorted_for_smith))):
                drone, _ = sorted_for_smith[i]
                if drone.current_job is None:
                    drone.current_job = 'smith'
                    assignments['smith'] += 1
                    drone_scores = [(d, s) for d, s in drone_scores if d.id != drone.id]
        
        # Assign defenders (best combat stats)
        if defenders_needed > 0:
            sorted_for_defense = sorted(drone_scores, key=lambda x: x[1]['defending'], reverse=True)
            for i in range(min(defenders_needed, len(sorted_for_defense))):
                drone, _ = sorted_for_defense[i]
                if drone.current_job is None:
                    drone.current_job = 'defending'
                    assignments['defending'] += 1
                    drone_scores = [(d, s) for d, s in drone_scores if d.id != drone.id]
        
        # Assign gatherers
        for job_type, needed in gatherers_needed.items():
            if needed > 0:
                sorted_for_job = sorted(drone_scores, key=lambda x: x[1][job_type], reverse=True)
                for i in range(min(needed, len(sorted_for_job))):
                    drone, _ = sorted_for_job[i]
                    if drone.current_job is None:
                        drone.current_job = job_type
                        assignments[job_type] += 1
                        drone_scores = [(d, s) for d, s in drone_scores if d.id != drone.id]
        
        # Remaining drones become data brokers (optimize consumption)
        for drone, _ in drone_scores:
            if drone.current_job is None:
                drone.current_job = None  # Data brokers are unassigned (merchants)
                assignments['data_broker'] += 1
        
        print(f"[AUTO-ASSIGN] Assigned {sum(assignments.values())} drones:")
        for job, count in assignments.items():
            if count > 0:
                print(f"  {job}: {count}")
        
        return assignments
    
    def assign_job(self, drone_id: str, job: str) -> bool:
        """
        Assign a drone to a job
        
        Args:
            drone_id: Drone's unique ID
            job: Job name (e.g., 'gatherer', 'defending', 'train_str')
        
        Returns:
            True if successful, False if job full or invalid
        """
        # Find the drone (O(1) lookup)
        drone = self._get_drone_by_id(drone_id)
        if not drone or not drone.is_alive:
            return False
        
        # Special case: unassign (set to None for merchant)
        if job is None or job.lower() == 'merchant':
            drone.current_job = None
            if drone_id in self.job_manager.assignments:
                del self.job_manager.assignments[drone_id]
            
            # Track job change in history (if Unique)
            if drone.is_unique and drone.unique_id:
                history = self.unique_drone_manager.get_history(drone.unique_id)
                if history:
                    history.record_job_assignment("merchant", is_first=False)
                    self.unique_drone_manager._save_history_to_file(history)
            return True
        
        # Update drone's current job
        drone.current_job = job.lower()
        
        # Update job manager (for wage tracking, slot limits, etc)
        drone_number = self.drones.index(drone)
        # Note: Job manager expects enum, but for Phase 1 we're just using strings
        # Will integrate proper enums later
        
        return True
    
    def purchase_building(self, building_type: BuildingType) -> bool:
        """
        Purchase a building
        
        Args:
            building_type: Type of building to buy
        
        Returns:
            True if successful, False if can't afford
        """
        available_coins = self.resource_manager.storage.cycles
        builder_cost_mult = self.job_xp_manager.get_building_cost_reduction()
        success, cost = self.building_manager.purchase_building(
            building_type, 
            available_coins, 
            self.game_time,
            cost_multiplier=builder_cost_mult
        )
        
        if success:
            # Deduct cost
            self.resource_manager.storage.cycles -= cost
            
            # Builders gain expertise equal to cycles invested
            self.job_xp_manager.add_xp("builder", float(cost))
            builder_level = self.job_xp_manager.get_level("builder")
            print(f"[BUILDING] Built {building_type.value} for {cost} cycles")
            print(f"           Builder guild level: {builder_level} (total XP: {int(self.job_xp_manager.job_xp.get('builder', 0))})")
            return True
        
        return False
    
    def start_research(self, tech_id: str, researcher_ids: Optional[List[str]] = None) -> bool:
        """
        Start researching a technology
        
        Args:
            tech_id: Technology to research
            researcher_ids: Drones to assign (optional, can use unassigned)
        
        Returns:
            True if research started
        """
        alive_drones = self._get_alive_drones()
        
        # Check if can research
        can_research, reason = self.research_manager.can_research(tech_id, len(alive_drones))
        if not can_research:
            print(f"[RESEARCH BLOCKED] Cannot research {tech_id}: {reason}")
            return False
        
        # Use provided researchers or default to one unassigned drone
        if not researcher_ids:
            unassigned = [d for d in alive_drones if d.current_job is None]
            if not unassigned:
                print(f"[RESEARCH BLOCKED] No unassigned drones available")
                return False
            researcher_ids = [unassigned[0].id]
        
        # Start research
        success = self.research_manager.start_research(tech_id, researcher_ids, self.game_time)
        
        if success:
            tech = self.research_manager.tech_tree.get(tech_id)
            if tech:
                print(f"[RESEARCH STARTED] {tech.name} ({tech.research_duration/60:.1f} minutes, {tech.cycles_per_second:.1f} cycles/sec)")
        
        return bool(success)
    
    def pause_research(self):
        """Pause active research"""
        self.research_manager.pause_research()
        print(f"[RESEARCH PAUSED]")
    
    def resume_research(self):
        """Resume paused research"""
        self.research_manager.resume_research()
        print(f"[RESEARCH RESUMED]")
    
    def cancel_research(self):
        """Cancel active research (lose all progress)"""
        self.research_manager.cancel_research()
        print(f"[RESEARCH CANCELLED]")
    
    def _update_salvage(self, delta_time: float):
        """Phase C: Update salvage operations"""
        if not self.salvage_manager.is_unlocked():
            return
        
        # Get researchers assigned to salvage
        salvage_researchers = [d for d in self._get_alive_drones() 
                              if d.current_job == "salvaging"]
        
        # Update salvage operation
        pulse_speed = self.pulse_manager.get_research_speed_multiplier()
        completed, yield_dict = self.salvage_manager.update_salvage(
            delta_time, 
            researchers=salvage_researchers,
            pulse_speed_mult=pulse_speed
        )
        
        if completed and yield_dict:
            # Salvage complete! Add resources
            self.resource_manager.storage.cycles += yield_dict.get("cycles", 0.0)
            self.resource_manager.storage.bitcoins += yield_dict.get("bitcoins", 0.0)
            self.resource_manager.storage.silicon += yield_dict.get("silicon", 0.0)
            
            # Free researchers from salvaging job
            for drone in salvage_researchers:
                if drone.current_job == "salvaging":
                    drone.current_job = None
            
            print(f"[SALVAGE] Salvage operation complete! Gained: {yield_dict.get('cycles', 0):.1f} cycles, "
                  f"{yield_dict.get('bitcoins', 0):.1f} bitcoins, {yield_dict.get('silicon', 0):.1f} silicon")
    
    def start_salvage(self, researcher_ids: List[str]) -> tuple[bool, str]:
        """
        Phase C: Start a manual salvage operation
        
        Args:
            researcher_ids: List of researcher drone IDs to assign
        
        Returns:
            (success, message) tuple
        """
        if not self.salvage_manager.is_unlocked():
            return (False, "Salvage Research not unlocked")
        
        # Get available graveyard items
        graveyard_items = self._get_graveyard_items()
        
        # Start salvage
        success, message, expected_yield = self.salvage_manager.start_salvage(
            researcher_ids, 
            graveyard_items, 
            self.game_time
        )
        
        if success:
            # Consume graveyard items (mark as harvested)
            consumed = self.salvage_manager.active_salvage.graveyard_items_consumed
            for dead_drone in self.graveyard_manager.dead_drones:
                if dead_drone.is_harvested():
                    continue
                
                # Mark as harvested based on size
                if dead_drone.size == "small" and consumed.get("drones", 0) > 0:
                    dead_drone.extracted_resource_type = GraveyardResourceType.CYCLES  # Mark as harvested
                    consumed["drones"] -= 1
                elif dead_drone.size == "medium" and consumed.get("medium_drones", 0) > 0:
                    dead_drone.extracted_resource_type = GraveyardResourceType.CYCLES
                    consumed["medium_drones"] -= 1
                elif dead_drone.size == "large" and consumed.get("large_drones", 0) > 0:
                    dead_drone.extracted_resource_type = GraveyardResourceType.CYCLES
                    consumed["large_drones"] -= 1
            
            # Assign researchers to salvaging job (temporary job)
            for drone_id in researcher_ids:
                drone = self._get_drone_by_id(drone_id)
                if drone:
                    drone.current_job = "salvaging"
                    print(f"[SALVAGE] {drone.name} assigned to salvage operation")
        
        return (success, message)
    
    def _get_graveyard_items(self) -> Dict[str, int]:
        """
        Phase C: Get available items in graveyard for salvage
        
        Returns:
            Dict with item counts: {"drones": 5, "medium_drones": 2, "arms": 3, ...}
        """
        items = {
            "drones": 0,
            "medium_drones": 0,
            "large_drones": 0,
            "arms": 0,
            "legs": 0,
            "head": 0,
            "torso": 0,
            "overclocks": 0
        }
        
        for dead_drone in self.graveyard_manager.dead_drones:
            if dead_drone.is_harvested():
                continue  # Skip already harvested
            
            # Count by size
            if dead_drone.size == "small":
                items["drones"] += 1
            elif dead_drone.size == "medium":
                items["medium_drones"] += 1
            elif dead_drone.size == "large":
                items["large_drones"] += 1
        
        # TODO: Count limbs and overclocks from graveyard (when capture system is fully integrated)
        # For now, just count drones
        
        return items
    
    def set_research_salvagers_auto_gathering(self, researcher_ids: List[str], enabled: bool) -> tuple[bool, str]:
        """
        Phase D: Enable/disable auto-gathering for Research Salvagers
        
        Args:
            researcher_ids: List of researcher drone IDs
            enabled: True = auto-gather, False = research
        
        Returns:
            (success, message) tuple
        """
        if not self.research_salvagers_manager.is_unlocked():
            return (False, "Research Salvagers not unlocked (requires Salvage Research)")
        
        self.research_salvagers_manager.set_auto_gathering(researcher_ids, enabled)
        
        mode = "auto-gathering" if enabled else "researching"
        print(f"[RESEARCH SALVAGERS] {len(researcher_ids)} researcher(s) set to {mode} mode")
        
        return (True, f"{len(researcher_ids)} researcher(s) set to {mode} mode")
    
    def _update_research_salvagers(self, delta_time: float):
        """Phase D: Update Research Salvagers auto-gathering"""
        if not self.research_salvagers_manager.is_unlocked():
            return
        
        # Get researchers
        researchers = [d for d in self._get_alive_drones() 
                      if d.current_job == "research"]
        
        # Update auto-gathering
        pulse_speed = self.pulse_manager.get_research_speed_multiplier()
        resources_gathered = self.research_salvagers_manager.update_auto_gathering(
            delta_time,
            researchers,
            self.graveyard_manager,
            self.resource_manager,
            pulse_speed_mult=pulse_speed
        )
        
        # Add gathered resources
        if resources_gathered["cycles"] > 0 or resources_gathered["bitcoins"] > 0 or resources_gathered["silicon"] > 0:
            self.resource_manager.storage.cycles += resources_gathered["cycles"]
            self.resource_manager.storage.bitcoins += resources_gathered["bitcoins"]
            self.resource_manager.storage.silicon += resources_gathered["silicon"]
    
    def spawn_raid(self):
        """Trigger a raid encounter"""
        import math
        from .equipment import DroneSize
        
        # Get alive drones
        alive_drones = self._get_alive_drones()
        
        if len(alive_drones) == 0:
            return  # No drones, no raid
        
        # Raid size: ceil(player_drones / 3)
        raid_size = math.ceil(len(alive_drones) / 3)
        
        # Wealth calculation
        total_wealth = self.calculate_player_value()
        
        # Stat bonus: floor(wealth / 10000)
        stat_bonus = int(total_wealth / 10000)
        
        # Base stats: all 1 + bonus
        base_stats = 1 + stat_bonus
        
        # Generate raid drones with random sizes
        raid_drones = []
        for i in range(raid_size):
            # Random size
            size = random.choice([DroneSize.SMALL, DroneSize.MEDIUM, DroneSize.LARGE])
            raid_drones.append({
                'size': size.value,
                'stats': base_stats,  # All stats equal
            })
        
        # Add to raid queue
        raid_id = self.raid_counter
        self.raid_counter += 1
        
        raid_info = {
            'time': self.game_time,
            'raid_id': raid_id,
            'total_wealth': total_wealth,
            'raid_size': raid_size,
            'stat_bonus': stat_bonus,
            'base_stats': base_stats,
            'drones': raid_drones,
        }
        self.raid_queue.append(raid_info)
        
        # Update last raid time
        self.last_raid_time = self.game_time
        
        print(f"[RAID SPAWNED] Time: {self.game_time:.0f}s | Wealth: {total_wealth:.0f} | Size: {raid_size} | Stats: {base_stats}/{base_stats}/{base_stats}/{base_stats}/{base_stats}/{base_stats}")
        
        # Start combat if no active combat
        if self.active_combat is None:
            self._start_next_raid()
    
    def _start_next_raid(self):
        """Start combat for the next raid in queue"""
        if not self.raid_queue:
            return
        
        # Get next raid
        raid_info = self.raid_queue[0]
        
        # Get defenders (all drones assigned to defending)
        alive_drones = self._get_alive_drones()
        defenders = [d for d in alive_drones if d.current_job == 'defending']
        
        if len(defenders) == 0:
            print(f"[COMBAT] No defenders! Raid auto-wins!")
            # Instant defeat
            self._handle_raid_defeat(raid_info)
            self.raid_queue.pop(0)
            return
        
        # Get unique slot bonuses (defense area)
        unique_bonuses = self._get_unique_slot_bonuses()  # Called outside update(), so get fresh
        defense_attack_boost = 1.0
        defense_defense_boost = 1.0
        defense_hp_boost = 1.0
        if unique_bonuses:
            if "attack_boost" in unique_bonuses:
                defense_attack_boost = 1.0 + (unique_bonuses["attack_boost"] / 100.0)
            if "defense_boost" in unique_bonuses:
                defense_defense_boost = 1.0 + (unique_bonuses["defense_boost"] / 100.0)
            if "hp_boost" in unique_bonuses:
                defense_hp_boost = 1.0 + (unique_bonuses["hp_boost"] / 100.0)
        
        # Create Fighter objects for defenders (with unique bonuses applied)
        defender_fighters = []
        for drone in defenders:
            size = drone.equipment.get_size().value if drone.equipment else "small"
            
            # Apply unique bonuses to stats (attack = STR, defense = CON, HP = max_hp)
            stats = drone.stats.copy()
            if defense_attack_boost != 1.0:
                # Boost STR for attack
                stats['STR'] = int(stats.get('STR', 1) * defense_attack_boost)
            if defense_defense_boost != 1.0:
                # Boost CON for defense
                stats['CON'] = int(stats.get('CON', 1) * defense_defense_boost)
            
            hp = drone.hp
            max_hp = drone.max_hp
            if defense_hp_boost != 1.0:
                # Boost HP
                max_hp = int(max_hp * defense_hp_boost)
                # Scale current HP proportionally
                if drone.max_hp > 0:
                    hp = int((hp / drone.max_hp) * max_hp)
            
            # Calculate limb count from equipment
            limb_count = 4  # Default (full limbs)
            if drone.equipment:
                limb_count = drone.equipment.get_limb_count()
            
            # Get enchantment bonuses from all equipped limbs
            enchantment_bonuses = {}
            if drone.equipment:
                # Combine enchantments from all equipped limbs
                all_limbs = [drone.equipment.head, drone.equipment.torso, drone.equipment.arms, drone.equipment.legs]
                for limb in all_limbs:
                    if limb:
                        # Get overclock bonuses first (for cross-system effects)
                        overclock_bonuses = self.alchemist_manager.get_overclock_bonuses(limb)
                        
                        # Get enchantment bonuses (pass overclock for cross-system effects)
                        limb_bonuses = self.weaver_manager.get_enchantment_bonuses(limb, overclock_bonuses=overclock_bonuses)
                        
                        # Merge bonuses (stacking)
                        for key, value in limb_bonuses.items():
                            if key == 'stat_bonuses':
                                # Stat bonuses are added to stats directly
                                for stat, bonus in value.items():
                                    stats[stat] = stats.get(stat, 0) + bonus
                            else:
                                # Other bonuses stack
                                enchantment_bonuses[key] = enchantment_bonuses.get(key, 0.0) + value
                        
                        # Apply overclock bonuses (percentage-based stat boosts)
                        if overclock_bonuses.get("stat_boost_percent", 0) > 0:
                            stat_type = overclock_bonuses.get("stat_type")
                            boost_percent = overclock_bonuses.get("stat_boost_percent", 0)
                            if stat_type:
                                # Apply percentage boost to base stat
                                base_stat = stats.get(stat_type, 1)
                                boost_amount = int(base_stat * boost_percent)
                                stats[stat_type] = stats.get(stat_type, 1) + boost_amount
            
            fighter = Fighter(
                name=drone.name,
                stats=stats,
                hp=hp,
                max_hp=max_hp,
                size=size,
                is_alive=True,
                is_raider=False,
                limb_count=limb_count,
                unique_passives=drone.unique_passives,  # Pass unique passives for combat perturbations
                enchantment_bonuses=enchantment_bonuses if enchantment_bonuses else None  # Pass enchantment bonuses
            )
            defender_fighters.append(fighter)
        
        # Create Fighter objects for raiders
        attacker_fighters = []
        for i, raider_data in enumerate(raid_info['drones']):
            stats = {
                'STR': raid_info['base_stats'],
                'DEX': raid_info['base_stats'],
                'CON': raid_info['base_stats'],
                'INT': raid_info['base_stats'],
                'WIS': raid_info['base_stats'],
                'CHA': raid_info['base_stats'],
            }
            hp = 10 + (stats['CON'] * 10)  # Same HP formula
            
            # Raiders have full limbs by default (no limb-loss for raiders)
            raider_size = raider_data['size']
            raider_limb_count = 4  # Full limbs
            if raider_size == "small":
                raider_limb_count = 1
            elif raider_size == "medium":
                raider_limb_count = 2
            elif raider_size == "large":
                raider_limb_count = 3
            
            fighter = Fighter(
                name=f"Raider_{i+1}",
                stats=stats,
                hp=hp,
                max_hp=hp,
                size=raider_size,
                is_alive=True,
                is_raider=True,
                limb_count=raider_limb_count
            )
            attacker_fighters.append(fighter)
        
        # Start combat
        raid_id = raid_info.get('raid_id', 0)
        self.active_combat = self.combat_resolver.start_raid(
            attacker_fighters,
            defender_fighters,
            raid_id=raid_id
        )
        
        print(f"[COMBAT STARTED] {len(defender_fighters)} defenders vs {len(attacker_fighters)} raiders")
    
    def _handle_raid_victory(self, raid_info: dict, combat_result: dict):
        """Handle successful raid defense"""
        # Send dead raiders to graveyard (they become harvestable resources!)
        raiders_killed = 0
        if self.active_combat:
            for fighter in self.active_combat.attackers:
                if not fighter.is_alive:
                    # Create a temporary drone object for graveyard
                    from .drone import Drone
                    from .equipment import create_equipment_for_size, DroneSize
                    
                    # Get size enum
                    size_enum = DroneSize.SMALL
                    if fighter.size == "medium":
                        size_enum = DroneSize.MEDIUM
                    elif fighter.size == "large":
                        size_enum = DroneSize.LARGE
                    
                    # Create equipment for yield calculation
                    equipment = create_equipment_for_size(size_enum)
                    equipment_value = equipment.get_total_value()
                    
                    # Create dead drone representation
                    dead_raider = Drone(
                        id=f"raider_{fighter.name}_{random.randint(1000, 9999)}",
                        name=fighter.name,
                        stats=fighter.stats.copy(),
                        hp=0,
                        max_hp=fighter.max_hp,
                        equipment=equipment,
                        is_alive=False
                    )
                    
                    # Add to graveyard
                    self.graveyard_manager.add_dead_drone(dead_raider, equipment_value)
                    raiders_killed += 1
        
        # Apply damage to surviving defenders (dead defenders go to graveyard automatically)
        if self.active_combat:
            alive_drones_list = [d for d in self.drones if d.is_alive]
            for fighter in self.active_combat.defenders:
                # Find matching drone by name (fighters use drone names)
                # OPTIMIZATION: Could add name->id mapping, but name lookups are rare (only combat sync)
                drone = next((d for d in alive_drones_list if d.name == fighter.name), None)
                if drone:
                    drone.hp = fighter.hp
                    
                    # Track combat victory in history (if Unique)
                    if drone.is_unique and drone.unique_id:
                        history = self.unique_drone_manager.get_history(drone.unique_id)
                        if history:
                            history.record_combat(
                                victory=True,
                                metadata={
                                    "raid_id": raid_info.get('raid_id', 0),
                                    "raiders_killed": raiders_killed,
                                    "defender_casualties": combat_result.get('defender_casualties', 0),
                                    "hp_after": fighter.hp
                                }
                            )
                            self.unique_drone_manager._save_history_to_file(history)
                    
                    if fighter.hp <= 0:
                        drone.is_alive = False
                        # Dead defender will be added to graveyard in next update tick
        
        print(f"[VICTORY] Raid defeated! {raiders_killed} raider(s) sent to graveyard. Lost {combat_result.get('defender_casualties', 0)} defenders.")
        
        self._handle_capture_rewards(raid_info)
    
    def _handle_raid_defeat(self, raid_info: dict):
        """Handle raid victory (player loses)"""
        # Kill all defenders
        alive_drones = self._get_alive_drones()
        defenders = [d for d in alive_drones if d.current_job == 'defending']
        
        # Track combat defeat in history (if Unique)
        for defender in defenders:
            if defender.is_unique and defender.unique_id:
                history = self.unique_drone_manager.get_history(defender.unique_id)
                if history:
                    history.record_combat(
                        victory=False,
                        metadata={
                            "raid_id": raid_info.get('raid_id', 0),
                            "defenders_lost": len(defenders)
                        }
                    )
                    self.unique_drone_manager._save_history_to_file(history)
            
            defender.is_alive = False
            defender.hp = 0
        
        print(f"[DEFEAT] Raid succeeded! Lost {len(defenders)} defenders.")
        
        # Check game over
        remaining = len([d for d in self.drones if d.is_alive])
        if remaining == 0:
            print(f"[GAME OVER] All drones dead!")

    def _handle_capture_rewards(self, raid_info: dict):
        """Assemble captured drones from collected limbs."""
        captured_names = []
        
        for size in ("medium", "large"):
            while True:
                capture_data = self.capture_manager.assemble_drone(size)
                if not capture_data:
                    break
                drone = self._create_captured_drone(capture_data)
                if drone:
                    captured_names.append(drone.name)
                else:
                    # Supply cap blocked capture, stop trying
                    break
        
        if captured_names:
            raid_id = raid_info.get("raid_id")
            raid_label = f"Raid {raid_id}" if raid_id is not None else "Raid"
            names_str = ", ".join(captured_names)
            print(f"[CAPTURED] {raid_label}: {names_str} joined the colony!")
    
    def _create_captured_drone(self, capture_data: dict) -> Optional[Drone]:
        """Create and register a captured medium/large drone."""
        size_value = capture_data["size"]
        
        # Check supply cap
        can_afford, error = self.can_afford_supply(size_value)
        if not can_afford:
            print(f"[SUPPLY] Cannot capture: {error}")
            return None
        
        size_enum = DroneSize[size_value.upper()]
        equipment = create_equipment_for_size(size_enum)
        
        drone = Drone(
            id=f"captured_{len(self.drones)}_{random.randint(1000, 9999)}",
            name=capture_data["name"],
            stats=capture_data["stats"],
            hp=equipment.get_total_hp(),
            max_hp=equipment.get_max_hp(),
            equipment=equipment,
            is_wild=True,
            can_rename=False,
            can_train=False
        )
        
        self.drones.append(drone)
        self.consumption_manager.register_predator(drone.id, size_value)
        return drone

    def _update_crafting(self, delta_time: float, alive_drones: List[Drone]):
        """Progress crafting queue and handle completed items."""
        smiths = [d for d in alive_drones if d.current_job == 'smith']
        smith_count = len(smiths)
        smith_level = self.job_xp_manager.get_level("smith")

        completed, xp = self.crafting_manager.update(delta_time, smith_count, smith_level)

        if xp:
            self.job_xp_manager.add_xp("smith", xp)

        if completed:
            for limb in completed:
                print(f"[CRAFTING] {limb.name} completed. Collect it from the workshop.")
    
    def pause_combat(self):
        """Pause active combat"""
        if self.active_combat:
            self.combat_resolver.pause_raid(self.active_combat)
            print(f"[COMBAT] Paused")
    
    def resume_combat(self):
        """Resume paused combat"""
        if self.active_combat:
            self.combat_resolver.resume_raid(self.active_combat)
            print(f"[COMBAT] Resumed")
    
    def toggle_raids(self):
        """Enable/disable raid spawning"""
        self.raids_enabled = not self.raids_enabled
        status = "ENABLED" if self.raids_enabled else "DISABLED"
        print(f"[RAIDS] {status}")
    
    def calculate_drone_value(self, drone: Drone) -> float:
        """
        Calculate total value of a drone for selling
        
        Formula: Base value (based on rarity) + Equipment value
        
        Base values:
        - Normal: 100 cycles (base box cost)
        - Rare: 200 cycles (2x)
        - Magical: 300 cycles (3x)
        - Legendary: 400 cycles (4x)
        - Unique: 500 cycles (5x)
        - Wild/Captured: 100 cycles (base value)
        
        Returns:
            Total drone value in cycles
        """
        # Base value based on rarity
        if drone.rarity:
            rarity_multiplier = self.loot_box_manager.get_stat_multiplier(drone.rarity)
            base_value = 100.0 * rarity_multiplier  # 100 cycles per rarity tier
        else:
            # Wild/captured drones have base value
            base_value = 100.0
        
        # Add equipment value
        equipment_value: float = 0.0
        if drone.equipment:
            equipment_value = float(drone.equipment.get_total_value())
        
        return float(base_value + equipment_value)
    
    def place_unique_in_slot(self, unique_drone_id: str, area: str) -> Dict:
        """
        Place a Unique drone in a unique slot
        
        Args:
            unique_drone_id: ID of the Unique drone
            area: Area name ("defense", "training", "graveyard", "research", "crafting", "breeding")
        
        Returns:
            Dict with success status and message
        """
        from .unique_drone import UniqueSlotArea
        
        drone = self._get_drone_by_id(unique_drone_id)
        if not drone or not drone.is_unique:
            return {"success": False, "error": "Drone not found or not a Unique drone"}
        
        try:
            area_enum = UniqueSlotArea(area.lower())
        except ValueError:
            return {"success": False, "error": f"Invalid area: {area}"}
        
        success = self.unique_drone_manager.place_unique_in_slot(unique_drone_id, area_enum)
        
        if success:
            return {
                "success": True,
                "message": f"{drone.get_display_name()} placed in {area} slot",
                "area": area
            }
        else:
            return {"success": False, "error": f"{area} slot is already occupied"}
    
    def remove_unique_from_slot(self, area: str) -> Dict:
        """
        Remove Unique drone from a slot
        
        Args:
            area: Area name ("defense", "training", "graveyard", "research", "crafting", "breeding")
        
        Returns:
            Dict with success status and removed drone info
        """
        from .unique_drone import UniqueSlotArea
        
        try:
            area_enum = UniqueSlotArea(area.lower())
        except ValueError:
            return {"success": False, "error": f"Invalid area: {area}"}
        
        removed_id = self.unique_drone_manager.remove_unique_from_slot(area_enum)
        
        if removed_id:
            drone = self._get_drone_by_id(removed_id)
            return {
                "success": True,
                "drone_id": removed_id,
                "drone_name": drone.get_display_name() if drone else "Unknown",
                "area": area
            }
        else:
            return {"success": False, "error": f"{area} slot is empty"}
    
    def handle_unique_death(self, unique_drone_id: str, choice: str, cause_of_death: str = "unknown") -> Optional[Dict]:
        """
        Handle Unique drone death - player chooses recycle or memorialize
        
        Args:
            unique_drone_id: ID of the Unique drone that died
            choice: "recycle" or "memorialize"
            cause_of_death: How they died ("combat", "training", "breeding", etc.)
        
        Returns:
            Dict with result info, or None if drone not found/not unique
        """
        drone = self._get_drone_by_id(unique_drone_id)
        
        if not drone or not drone.is_unique or drone.is_alive:
            return None  # Not a dead Unique drone
        
        if choice == "recycle":
            return self._handle_unique_death_recycle(drone)
        elif choice == "memorialize":
            return self._handle_unique_death_memorialize(drone, cause_of_death)
        else:
            return None  # Invalid choice
    
    def _handle_unique_death_recycle(self, drone: Drone) -> Dict:
        """Recycle Unique drone - gain 10x total value"""
        # Calculate total value using the same method as selling (base + equipment)
        total_value = self.calculate_drone_value(drone)
        recycle_reward = total_value * 10.0  # 10x value!
        
        # Grant cycles
        self.resource_manager.storage.cycles += recycle_reward
        
        # Remove from unique slot if placed
        from .unique_drone import UniqueSlotArea
        for area in UniqueSlotArea:
            slot = self.unique_drone_manager.unique_slots[area]
            if slot.unique_drone_id == drone.id:
                slot.unique_drone_id = None
                break
        
        # Remove from drones list
        if drone.id in self._drone_lookup:
            del self._drone_lookup[drone.id]
        if drone in self.drones:
            self.drones.remove(drone)
        
        return {
            "success": True,
            "choice": "recycle",
            "reward": recycle_reward,
            "drone_name": drone.get_display_name()
        }
    
    def _handle_unique_death_memorialize(self, drone: Drone, cause_of_death: str) -> Dict:
        """Memorialize Unique drone - permanent record, no reward"""
        # Calculate scrap value (for history)
        scrap_value = self.calculate_drone_value(drone)
        
        # Add to memorial (with history)
        self.unique_drone_manager.memorialize_unique(drone, cause_of_death, scrap_value)
        
        # Remove from unique slot if placed
        from .unique_drone import UniqueSlotArea
        for area in UniqueSlotArea:
            slot = self.unique_drone_manager.unique_slots[area]
            if slot.unique_drone_id == drone.id:
                slot.unique_drone_id = None
                break
        
        # Remove from drones list
        if drone.id in self._drone_lookup:
            del self._drone_lookup[drone.id]
        if drone in self.drones:
            self.drones.remove(drone)
        
        return {
            "success": True,
            "choice": "memorialize",
            "reward": 0.0,  # No reward
            "drone_name": drone.get_display_name(),
            "memorial_count": self.unique_drone_manager.get_memorial_count()
        }
    
    def sell_drone(self, drone_id: str) -> Optional[Dict]:
        """
        Sell a drone and get 25% of its total value
        
        Total value = Base value (rarity-based) + Equipment value
        
        Args:
            drone_id: ID of drone to sell
        
        Returns:
            Dict with 'success', 'cycles_gained', 'drone_name', or None if not found
        """
        # Find the drone (O(1) lookup)
        drone = self._get_drone_by_id(drone_id)
        if not drone:
            return {"success": False, "error": "Drone not found"}
        
        if not drone.is_alive:
            return {"success": False, "error": "Cannot sell dead drone"}
        
        # Check if drone is in combat (defending)
        if drone.current_job == 'defending' and self.active_combat:
            # Check if drone is actually in active combat
            defender_names = [f.name for f in self.active_combat.defenders if f.is_alive]
            if drone.name in defender_names:
                return {"success": False, "error": "Cannot sell drone currently in combat"}
        
        # Calculate total value
        total_value = self.calculate_drone_value(drone)
        
        # Calculate sell price (25% of total value)
        sell_price = total_value * 0.25
        
        # Remove drone from job assignments
        if drone.id in self.job_manager.assignments:
            del self.job_manager.assignments[drone.id]
        
        # Remove from gathering progress
        if drone.id in self.gathering_manager.progress:
            self.gathering_manager.stop_gathering(drone.id)
        
        # Remove from training
        if self.training_manager.is_training(drone.id):
            self.training_manager.cancel_training(drone.id)
        
        # Remove from consumption tracking (if predator)
        if drone.id in self.consumption_manager.consumption_timers:
            self.consumption_manager.unregister_predator(drone.id)
        
        # Remove from research (if researcher)
        if self.research_manager.active_research:
            if drone.id in self.research_manager.active_research.researcher_ids:
                # Remove from research team
                self.research_manager.active_research.researcher_ids.remove(drone.id)
                # If no researchers left, pause research
                if not self.research_manager.active_research.researcher_ids:
                    self.research_manager.pause_research()
        
        # Clear job
        drone.current_job = None
        
        # Get drone name for message
        drone_name = drone.name
        rarity_str = f" ({drone.rarity.value.upper()})" if drone.rarity else ""
        
        # Remove drone from list
        self.drones.remove(drone)
        if drone.id in self._drone_lookup:
            del self._drone_lookup[drone.id]  # Update lookup cache
        
        # Give player cycles (25% of total value)
        self.resource_manager.storage.cycles += sell_price
        
        return {
            "success": True,
            "drone_name": drone_name,
            "rarity": drone.rarity.value if drone.rarity else "wild",
            "total_value": total_value,
            "cycles_gained": sell_price,
        }
    
    def calculate_player_value(self) -> float:
        """
        Total wealth for raid scaling
        
        Formula: cycles + bitcoins + silicon + buildings + equipment
        Everything has 1:1 wealth value
        
        Returns:
            Total wealth
        """
        total = 0.0
        
        # Coins (1:1)
        total += self.resource_manager.storage.cycles
        
        # Digital resources - use resource manager's calculation
        total += self.resource_manager.calculate_total_value()
        
        # Equipment values
        for drone in self.drones:
            if drone.is_alive and drone.equipment:
                total += drone.equipment.get_total_value()
        
        # Building values
        total += float(self.building_manager.get_total_value())
        
        return float(total)

    # ------------------------------------------------------------------
    # Crafting controls
    # ------------------------------------------------------------------
    def list_crafting_recipes(self) -> List[Dict]:
        """Return crafting recipes for display."""
        data = []
        for recipe in self.crafting_manager.get_recipes():
            data.append({
                "id": recipe.id,
                "name": recipe.name,
                "limb_type": recipe.limb_type,
                "size": recipe.size.value,
                "tier": recipe.tier.value,
                "duration": recipe.base_duration,
                "bitcoins": recipe.bitcoins,
                "silicon": recipe.silicon,
            })
        return data

    def start_craft(self, recipe_id: str) -> Tuple[bool, str]:
        """Start crafting using assigned smiths."""
        smiths = [d for d in self.drones if d.is_alive and d.current_job == 'smith']
        success, message = self.crafting_manager.start_craft(
            recipe_id=recipe_id,
            smith_count=len(smiths),
            smith_level=self.job_xp_manager.get_level("smith"),
            resource_manager=self.resource_manager,
        )
        return success, message

    def get_crafting_status(self) -> Dict:
        """Get queue and completed item summaries."""
        return {
            "queue": self.crafting_manager.get_queue_status(),
            "completed": self.crafting_manager.get_completed_summary(),
            "inventory": [
                {
                    "index": idx,
                    "name": limb.name,
                    "limb_type": limb.limb_type,
                    "size": limb.size.value,
                    "tier": limb.tier.value,
                }
                for idx, limb in enumerate(self.crafted_inventory)
            ],
        }

    def collect_crafted_items(self) -> List[Limb]:
        """Move completed items from queue storage into inventory."""
        items: List[Limb] = self.crafting_manager.collect_completed()
        if items:
            self.crafted_inventory.extend(items)
        return items

    def equip_limb_to_drone(self, drone_index: int, inventory_index: int) -> Tuple[bool, str]:
        """Equip a crafted limb onto a drone."""
        if not (0 <= drone_index < len(self.drones)):
            return False, "Invalid drone index."
        if not (0 <= inventory_index < len(self.crafted_inventory)):
            return False, "Invalid inventory slot."

        drone = self.drones[drone_index]
        if not drone.is_alive:
            return False, f"{drone.name} is not alive."

        limb = self.crafted_inventory.pop(inventory_index)
        equipment = drone.equipment or DroneEquipment()

        replaced = None
        slot = limb.limb_type.lower()

        if slot == "head":
            replaced = equipment.head
            equipment.head = limb
        elif slot == "torso":
            replaced = equipment.torso
            equipment.torso = limb
        elif slot == "arms":
            replaced = equipment.arms
            equipment.arms = limb
        elif slot == "legs":
            replaced = equipment.legs
            equipment.legs = limb
        else:
            # Restore inventory and report error
            self.crafted_inventory.insert(inventory_index, limb)
            return False, f"Unsupported limb type '{limb.limb_type}'."

        drone.equipment = equipment
        drone.max_hp = equipment.get_max_hp()
        drone.hp = min(drone.hp, drone.max_hp)

        if replaced is not None:
            self.crafted_inventory.append(replaced)
            return True, f"{drone.name} equipped {limb.name}. Previous {replaced.name} moved to inventory."

        return True, f"{drone.name} equipped {limb.name}."
    
    def apply_enchantment(self, drone_index: int, limb_slot: str, enchantment_type: str) -> Tuple[bool, str]:
        """
        Apply an enchantment to a limb on a drone
        
        Args:
            drone_index: Index of drone
            limb_slot: "head", "torso", "arms", or "legs"
            enchantment_type: Type of enchantment (e.g., "stealth", "str_boost")
        
        Returns:
            (success, message)
        """
        from .weaver import EnchantmentType
        
        if not (0 <= drone_index < len(self.drones)):
            return False, "Invalid drone index."
        
        drone = self.drones[drone_index]
        if not drone.is_alive:
            return False, f"{drone.name} is not alive."
        
        if not drone.equipment:
            return False, f"{drone.name} has no equipment."
        
        # Get limb from slot
        limb = None
        limb_slot = limb_slot.lower()
        if limb_slot == "head":
            limb = drone.equipment.head
        elif limb_slot == "torso":
            limb = drone.equipment.torso
        elif limb_slot == "arms":
            limb = drone.equipment.arms
        elif limb_slot == "legs":
            limb = drone.equipment.legs
        else:
            return False, f"Invalid limb slot: {limb_slot}"
        
        if not limb:
            return False, f"{drone.name} has no {limb_slot} equipped."
        
        # Convert string to EnchantmentType
        try:
            enchant_type = EnchantmentType(enchantment_type.lower())
        except ValueError:
            return False, f"Unknown enchantment type: {enchantment_type}"
        
        # Apply enchantment
        success, message = self.weaver_manager.apply_enchantment(limb, enchant_type, self.game_time)
        
        if success:
            print(f"[WEAVER] {message}")
        
        return success, message
    
    def apply_overclock(self, drone_index: int, limb_slot: str, rarity: str, stat_type: str) -> Tuple[bool, str]:
        """
        Apply an overclock chip to a limb on a drone
        
        Args:
            drone_index: Index of drone
            limb_slot: "head", "torso", "arms", or "legs"
            rarity: "common", "uncommon", "rare", "epic", or "legendary"
            stat_type: Stat to boost ("STR", "DEX", "CON", "INT", "WIS", "CHA")
        
        Returns:
            (success, message)
        """
        from .alchemist import OverclockRarity
        
        if not (0 <= drone_index < len(self.drones)):
            return False, "Invalid drone index."
        
        drone = self.drones[drone_index]
        if not drone.is_alive:
            return False, f"{drone.name} is not alive."
        
        if not drone.equipment:
            return False, f"{drone.name} has no equipment."
        
        # Get limb from slot
        limb = None
        limb_slot = limb_slot.lower()
        if limb_slot == "head":
            limb = drone.equipment.head
        elif limb_slot == "torso":
            limb = drone.equipment.torso
        elif limb_slot == "arms":
            limb = drone.equipment.arms
        elif limb_slot == "legs":
            limb = drone.equipment.legs
        else:
            return False, f"Invalid limb slot: {limb_slot}"
        
        if not limb:
            return False, f"{drone.name} has no {limb_slot} equipped."
        
        # Convert string to OverclockRarity
        try:
            overclock_rarity = OverclockRarity(rarity.lower())
        except ValueError:
            return False, f"Unknown overclock rarity: {rarity}"
        
        # Validate stat type
        valid_stats = ['STR', 'DEX', 'CON', 'INT', 'WIS', 'CHA']
        if stat_type.upper() not in valid_stats:
            return False, f"Invalid stat type: {stat_type}. Must be one of {valid_stats}"
        
        # Apply overclock
        success, message = self.alchemist_manager.apply_overclock(
            limb, overclock_rarity, stat_type.upper(), self.game_time
        )
        
        if success:
            print(f"[ALCHEMIST] {message}")
        
        return success, message
    
    def _calculate_equipment_maintenance(self, alive_drones: List[Drone], delta_time: float, pulse_mult: float = 1.0) -> float:
        """
        Calculate total equipment maintenance cost
        3% of equipment value per day × pulse multiplier
        """
        total_cost = 0.0
        seconds_per_day = 86400.0  # 24 hours
        
        for drone in alive_drones:
            if drone.equipment:
                equipment_value = drone.equipment.get_total_value()
                daily_cost = equipment_value * 0.03  # 3% per day
                tick_cost = (daily_cost / seconds_per_day) * delta_time * pulse_mult
                total_cost += tick_cost
        
        return total_cost
    
    def _process_equipment_maintenance(self, alive_drones: List[Drone], maintenance_cost: float, delta_time: float):
        """
        Process equipment maintenance
        - If can afford: deduct cycles
        - If can't afford: equipment loses HP proportionally
        - If equipment HP hits 0 from neglect: 100% break chance in combat
        """
        current_cycles = self.resource_manager.storage.cycles
        
        if current_cycles >= maintenance_cost:
            # Can afford maintenance - deduct cost
            self.resource_manager.storage.cycles -= maintenance_cost
        else:
            # Can't afford full maintenance - equipment degrades
            # Distribute damage proportionally across all drones' equipment
            for drone in alive_drones:
                if drone.equipment:
                    equipment_value = drone.equipment.get_total_value()
                    if equipment_value > 0:
                        # Calculate this drone's share of unpaid maintenance
                        total_value = sum(d.equipment.get_total_value() for d in alive_drones if d.equipment)
                        if total_value > 0:
                            drone_share = equipment_value / total_value
                            unpaid = maintenance_cost - current_cycles
                            damage_to_apply = unpaid * drone_share
                            
                            # Convert unpaid cost to HP damage (1 cycle unpaid = 0.1 HP damage)
                            hp_damage = damage_to_apply * 0.1
                            
                            # Apply damage to equipment (distributed across limbs)
                            self._damage_equipment_from_neglect(drone, hp_damage)
            
            # Deduct what we can afford
            self.resource_manager.storage.cycles = 0.0
    
    def _damage_equipment_from_neglect(self, drone: Drone, total_damage: float):
        """
        Apply neglect damage to drone's equipment
        Distributes damage across all equipped limbs
        """
        if not drone.equipment:
            return
        
        limbs = []
        if drone.equipment.head: limbs.append(drone.equipment.head)
        if drone.equipment.torso: limbs.append(drone.equipment.torso)
        if drone.equipment.arms: limbs.append(drone.equipment.arms)
        if drone.equipment.legs: limbs.append(drone.equipment.legs)
        
        if limbs:
            damage_per_limb = total_damage / len(limbs)
            for limb in limbs:
                limb.current_hp = max(0.0, limb.current_hp - damage_per_limb)
                if limb.current_hp == 0.0:
                    # Mark limb as neglected (100% break chance in combat)
                    if not hasattr(limb, 'neglected'):
                        limb.neglected = True
    
    def save_game(self, filepath: str = "savegame.db", silent: bool = False):
        """
        Save game state to file (v2.0 - SQLite)
        
        Args:
            filepath: Path to save file (.db for SQLite, .json for legacy)
            silent: If True, don't print save confirmation
        """
        # Determine save format from extension
        save_path = Path(filepath)
        
        if save_path.suffix == '.json':
            # Legacy JSON format (for backwards compatibility)
            self._save_game_json(filepath, silent)
        else:
            # v2.0 SQLite format (default)
            self._save_game_sqlite(filepath, silent)
    
    def _save_game_sqlite(self, filepath: str, silent: bool = False):
        """Save to SQLite database (v2.0)"""
        try:
            # Create new storage instance for this save file
            storage = GameStorage(filepath)
            success = storage.save_game(self)
            storage.close()
            
            if success and not silent:
                print(f"[SAVED v2.0] Game saved to {filepath}")
            elif not success:
                print(f"[SAVE FAILED] Could not save to {filepath}")
        except Exception as e:
            print(f"[SAVE ERROR] {e}")
    
    def _save_game_json(self, filepath: str, silent: bool = False):
        """Save to JSON (legacy format for backwards compatibility)"""
        save_data = {
            'version': '1.0',
            'game_time': self.game_time,
            'last_raid_time': self.last_raid_time,
            'last_save_time': self.last_save_time,
            'raids_enabled': self.raids_enabled,
            'raid_queue': self.raid_queue,
            'raid_counter': self.raid_counter,
            
            # Drones
            'drones': [drone.to_dict() for drone in self.drones],
            
            # Resources
            'resources': {
                'cycles': self.resource_manager.storage.cycles,
            },
            
            # Digital resources
            'resource_storage': {
                'cycles': self.resource_manager.storage.cycles,
                'bitcoins': self.resource_manager.storage.bitcoins,
                'silicon': self.resource_manager.storage.silicon,
                'cycle_cap': self.resource_manager.storage.cycle_cap,
            },
            
            # Buildings
            'buildings': self.building_manager.to_dict(),
            
            # Research
            'research': self.research_manager.to_dict(),
            
            # Job XP
            'job_xp': self.job_xp_manager.to_dict(),

            # Crafting
            'crafting': self.crafting_manager.to_dict(),
            'crafted_inventory': [
                self.crafting_manager.serialize_limb(limb)
                for limb in self.crafted_inventory
            ],
        }
        
        save_path = Path(filepath)
        save_path.write_text(json.dumps(save_data, indent=2))
        if not silent:
            print(f"[SAVED v1.0] Game saved to {filepath} (legacy JSON format)")
    
    def load_game(self, filepath: str = "savegame.db") -> bool:
        """
        Load game state from file (v2.0 - auto-detects format)
        
        Args:
            filepath: Path to save file (.db for SQLite, .json for legacy)
        
        Returns:
            True if loaded successfully, False otherwise
        """
        save_path = Path(filepath)
        
        if not save_path.exists():
            print(f"[LOAD FAILED] Save file not found: {filepath}")
            return False
        
        # Auto-detect format from extension
        if save_path.suffix == '.json':
            # Legacy JSON format
            return self._load_game_json(filepath)
        else:
            # v2.0 SQLite format (default)
            return self._load_game_sqlite(filepath)
    
    def _load_game_sqlite(self, filepath: str) -> bool:
        """Load from SQLite database (v2.0)"""
        try:
            storage = GameStorage(filepath)
            success = storage.load_game(self)
            storage.close()
            
            if success:
                # Rebuild lookup cache after loading
                self._drone_lookup = {drone.id: drone for drone in self.drones}
                print(f"[LOADED v2.0] Game loaded from {filepath}")
                print(f"  Time: {self.game_time:.0f}s | Drones: {len(self.drones)} | Cycles: {self.resource_manager.storage.cycles:.1f}")
            else:
                print(f"[LOAD FAILED] Could not load from {filepath}")
            
            return success
        except Exception as e:
            print(f"[LOAD ERROR] {e}")
            return False
    
    def _load_game_json(self, filepath: str) -> bool:
        """Load from JSON (legacy format)"""
        try:
            save_path = Path(filepath)
            save_data = json.loads(save_path.read_text())
            
            # Load game state
            self.game_time = save_data.get('game_time', 0.0)
            self.last_raid_time = save_data.get('last_raid_time', 0.0)
            self.last_save_time = save_data.get('last_save_time', 0.0)
            self.raids_enabled = save_data.get('raids_enabled', True)
            self.raid_queue = save_data.get('raid_queue', [])
            self.raid_counter = save_data.get('raid_counter', 0)
            
            # Load drones
            self.drones = [Drone.from_dict(d) for d in save_data.get('drones', [])]
            # Rebuild lookup cache
            self._drone_lookup = {drone.id: drone for drone in self.drones}
            
            # Load resources
            resources = save_data.get('resources', {})
            self.resource_manager.storage.cycles = resources.get('cycles', resources.get('coins', 0))  # Backwards compat
            
            # Load digital resources
            resource_storage = save_data.get('resource_storage', {})
            self.resource_manager.storage.cycles = resource_storage.get('cycles', 1000.0)
            self.resource_manager.storage.bitcoins = resource_storage.get('bitcoins', 0.0)
            self.resource_manager.storage.silicon = resource_storage.get('silicon', 100.0)
            self.resource_manager.storage.cycle_cap = resource_storage.get('cycle_cap', 1000.0)
            
            # Load buildings
            buildings = save_data.get('buildings', {})
            if buildings:
                self.building_manager.from_dict(buildings)
            
            # Load research
            research = save_data.get('research', {})
            if research:
                self.research_manager.from_dict(research)
            
            # Load job XP
            job_xp = save_data.get('job_xp', {})
            if job_xp:
                self.job_xp_manager.from_dict(job_xp)

            # Load crafting
            crafting_data = save_data.get('crafting', {})
            if crafting_data:
                self.crafting_manager.from_dict(crafting_data)
            inventory_data = save_data.get('crafted_inventory', [])
            self.crafted_inventory = []
            for entry in inventory_data:
                limb = self.crafting_manager.deserialize_limb(entry)
                if limb:
                    self.crafted_inventory.append(limb)
            
            print(f"[LOADED v1.0] Game loaded from {filepath} (legacy JSON format)")
            print(f"  Time: {self.game_time:.0f}s | Drones: {len(self.drones)} | Cycles: {resources.get('cycles', 0):.1f}")
            return True
            
        except Exception as e:
            print(f"[LOAD FAILED] Error loading save: {e}")
            return False
    
    def get_game_stats(self) -> Dict:
        """Get current game statistics for display"""
        alive_drones = self._get_alive_drones()
        
        # Count job assignments (use cached job lists if available, otherwise compute)
        if hasattr(self, '_cached_job_drones') and self._cached_job_drones:
            cycle_gatherers = len(self._cached_job_drones.get('gatherer_cycles', []))
            bitcoin_gatherers = len(self._cached_job_drones.get('gatherer_bitcoins', []))
            silicon_gatherers = len(self._cached_job_drones.get('gatherer_silicon', []))
            researchers = len(self._cached_job_drones.get('research', []))
            defenders = len(self._cached_job_drones.get('defending', []))
            merchants = len([d for d in alive_drones if d.current_job is None])
            trainers = len([d for d in alive_drones if d.current_job and 'train' in d.current_job])
        else:
            # Fallback if cache not available
            merchants = len([d for d in alive_drones if d.current_job is None])
            cycle_gatherers = len([d for d in alive_drones if d.current_job == 'gatherer_cycles'])
            bitcoin_gatherers = len([d for d in alive_drones if d.current_job == 'gatherer_bitcoins'])
            silicon_gatherers = len([d for d in alive_drones if d.current_job == 'gatherer_silicon'])
            researchers = len([d for d in alive_drones if d.current_job == 'research'])
            defenders = len([d for d in alive_drones if d.current_job == 'defending'])
            trainers = len([d for d in alive_drones if d.current_job and 'train' in d.current_job])
        
        # Combat stats
        combat_active = self.active_combat is not None
        combat_turn = self.active_combat.turn if self.active_combat else 0
        combat_paused = self.active_combat.is_paused if self.active_combat else False
        
        # Pulse stats
        pulse_info = self.pulse_manager.get_phase_info()
        
        # Research stats
        research_stats = self.research_manager.get_research_stats()
        research_progress = self.research_manager.get_research_progress()
        
        # Weaver efficiency stats
        weavers = len([d for d in alive_drones if d.current_job == 'weaver'])
        weaver_status = self.weaver_manager.get_maintenance_status()
        weaver_efficiency = self.weaver_manager.get_weaver_efficiency(weavers)
        
        # Calculate cycle income per second (from gathering)
        # Harvest rate: 0.3 resource/sec per harvester (from graveyard system)
        # Conversion rate for cycles: 1.0 (1 resource yield = 1 cycle)
        # So: 0.3 cycles/sec per gatherer (when harvesting cycles)
        # Note: This is theoretical max - actual depends on graveyard availability
        harvest_rate_per_gatherer = 0.3  # cycles/sec per gatherer (when graveyard has drones)
        cycle_income_per_second = cycle_gatherers * harvest_rate_per_gatherer
        cycle_efficiency = self.weaver_manager.get_cycle_efficiency(cycle_income_per_second)
        
        return {
            "total_drones": len(self.drones),
            "alive_drones": len(alive_drones),
            "dead_drones": len(self.drones) - len(alive_drones),
            "merchants": merchants,
            "gatherer_cycles": cycle_gatherers,
            "gatherer_bitcoins": bitcoin_gatherers,
            "gatherer_silicon": silicon_gatherers,
            "researchers": researchers,
            "defenders": defenders,
            "trainers": trainers,
            "cycles": self.resource_manager.get_resource(ResourceType.CYCLES),
            "bitcoins": self.resource_manager.get_resource(ResourceType.BITCOINS),
            "silicon": self.resource_manager.get_resource(ResourceType.SILICON),
            "cycle_cap": self.resource_manager.storage.cycle_cap,
            "storage_capacity": self.building_manager.get_storage_multiplier(len(alive_drones)),
            "time_played": self.game_time,
            "raids_queued": len(self.raid_queue),
            "raids_enabled": self.raids_enabled,
            "combat_active": combat_active,
            "combat_turn": combat_turn,
            "combat_paused": combat_paused,
            "player_value": self.calculate_player_value(),
            "total_buildings": sum(self.building_manager.buildings.values()),
            "building_maintenance": self.building_manager.calculate_total_maintenance(),
            "pulse_year": pulse_info["pulse"],
            "pulse_phase": pulse_info["phase"],
            "pulse_progress": pulse_info["progress"],
            "pulse_gathering_mult": pulse_info["gathering"],
            "pulse_consumption_mult": pulse_info["consumption"],
            "pulse_defense_mult": pulse_info["defense"],
            "pulse_damage_mult": pulse_info["damage"],
            "research_total": research_stats["total_techs"],
            "research_completed": research_stats["researched"],
            "research_completion": research_stats["completion"],
            "research_active": research_stats["active"],
            "research_progress": research_progress,
            # Weaver efficiency metrics
            "weavers": weavers,
            "weaver_efficiency": weaver_efficiency,
            "weaver_required": weaver_status["total_weavers_needed"],
            "weaver_maintained": weaver_status["maintained"],
            "weaver_faded": weaver_status["faded"],
            "cycle_efficiency": cycle_efficiency,
            "enchantment_upkeep_per_sec": weaver_status["total_cost_per_second"],
            # Alchemist efficiency metrics
            "alchemists": len([d for d in alive_drones if d.current_job == 'alchemist']),
            "alchemist_efficiency": self.alchemist_manager.get_alchemist_efficiency(len([d for d in alive_drones if d.current_job == 'alchemist'])),
            "alchemist_required": self.alchemist_manager.get_maintenance_status()["total_alchemists_needed"],
            "alchemist_maintained": self.alchemist_manager.get_maintenance_status()["maintained"],
            "alchemist_faded": self.alchemist_manager.get_maintenance_status()["faded"],
            "overclock_upkeep_per_sec": self.alchemist_manager.get_maintenance_status()["total_cost_per_second"],
            # Combined efficiency (unified ecosystem health)
            "system_efficiency": min(weaver_efficiency, self.alchemist_manager.get_alchemist_efficiency(len([d for d in alive_drones if d.current_job == 'alchemist']))),
        }

