"""
RESEARCH SALVAGERS SYSTEM (Phase D)
Auto-gathering job that unlocks after Salvage Research

Core Mechanics:
- Unlocks after Salvage Research tech completes
- Researchers can be assigned to auto-gathering mode
- Auto-gathers all 3 resources (cycles, bitcoins, silicon) at 50% efficiency each
- Cannot research while auto-gathering (locks researchers)
- Can be toggled on/off
- Manual gathering option also available (24-hour timer, locks researchers)
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


@dataclass
class ResearchSalvagerState:
    """State for a research salvager (auto-gathering mode)"""
    researcher_id: str
    auto_gathering: bool = False  # True = auto-gathering, False = researching
    manual_salvage_id: Optional[str] = None  # If doing manual salvage, track operation ID


class ResearchSalvagersManager:
    """Manages Research Salvagers job (Phase D)"""
    
    def __init__(self):
        self.salvagers_unlocked: bool = False  # Unlocked after Salvage Research
        self.researcher_states: Dict[str, ResearchSalvagerState] = {}  # researcher_id -> state
        
        # Auto-gathering efficiency (50% for each resource type)
        self.resource_efficiency = 0.5  # 50% efficiency
    
    def unlock_salvagers(self):
        """Unlock Research Salvagers (called when Salvage Research completes)"""
        self.salvagers_unlocked = True
    
    def is_unlocked(self) -> bool:
        """Check if Research Salvagers is unlocked"""
        return self.salvagers_unlocked
    
    def set_auto_gathering(self, researcher_ids: List[str], enabled: bool):
        """
        Enable/disable auto-gathering for researchers
        
        Args:
            researcher_ids: List of researcher drone IDs
            enabled: True = auto-gather, False = research
        """
        for researcher_id in researcher_ids:
            if researcher_id not in self.researcher_states:
                self.researcher_states[researcher_id] = ResearchSalvagerState(researcher_id=researcher_id)
            
            self.researcher_states[researcher_id].auto_gathering = enabled
    
    def is_auto_gathering(self, researcher_id: str) -> bool:
        """Check if a researcher is in auto-gathering mode"""
        state = self.researcher_states.get(researcher_id)
        return state.auto_gathering if state else False
    
    def get_auto_gathering_researchers(self) -> List[str]:
        """Get list of researcher IDs that are auto-gathering"""
        return [rid for rid, state in self.researcher_states.items() 
                if state.auto_gathering]
    
    def update_auto_gathering(self, delta_time: float, researchers: List, 
                             graveyard_manager, resource_manager, pulse_speed_mult: float = 1.0) -> Dict[str, float]:
        """
        Update auto-gathering progress
        
        Args:
            delta_time: Time since last update
            researchers: List of researcher drones (for efficiency)
            graveyard_manager: GraveyardManager instance
            resource_manager: ResourceManager instance
            pulse_speed_mult: Pulse speed multiplier
        
        Returns:
            Dict with resources gathered: {"cycles": 10.0, "bitcoins": 5.0, "silicon": 2.5}
        """
        if not self.salvagers_unlocked:
            return {"cycles": 0.0, "bitcoins": 0.0, "silicon": 0.0}
        
        # Get auto-gathering researchers
        auto_gathering_ids = self.get_auto_gathering_researchers()
        if not auto_gathering_ids:
            return {"cycles": 0.0, "bitcoins": 0.0, "silicon": 0.0}
        
        # Get researcher drones
        auto_gathering_drones = [r for r in researchers if r.id in auto_gathering_ids]
        if not auto_gathering_drones:
            return {"cycles": 0.0, "bitcoins": 0.0, "silicon": 0.0}
        
        # Calculate gathering rate (50% efficiency for each resource)
        # Each researcher gathers all 3 resources simultaneously
        num_researchers = len(auto_gathering_drones)
        
        # Base gathering rate per researcher (per second)
        # Similar to regular gatherers but at 50% efficiency
        base_rate_per_second = 0.3 / 60.0  # 0.3 resource/sec = 18/min per harvester (same as regular)
        
        # Apply efficiency
        effective_rate = base_rate_per_second * self.resource_efficiency
        
        # INT bonus (small)
        total_int = sum(r.stats.get("INT", 1) for r in auto_gathering_drones)
        avg_int = total_int / len(auto_gathering_drones) if auto_gathering_drones else 1
        int_bonus = 1.0 + (avg_int * 0.00001)
        
        # Pulse speed multiplier
        speed_mult = pulse_speed_mult * int_bonus
        
        # Gather resources (all 3 types simultaneously)
        cycles_gathered = 0.0
        bitcoins_gathered = 0.0
        silicon_gathered = 0.0
        
        # Get available dead drones (not yet harvested)
        available_drones = [d for d in graveyard_manager.dead_drones if not d.is_harvested()]
        
        if available_drones:
            # Research Salvagers gather all 3 resources simultaneously from each drone
            # Each dead drone yields all 3 resources (at 50% efficiency each)
            # This is different from regular gatherers who choose ONE resource type
            
            # Calculate total gathering capacity
            total_gather_capacity = effective_rate * delta_time * num_researchers * speed_mult
            
            # Distribute gathering across available drones
            gather_per_drone = total_gather_capacity / len(available_drones) if available_drones else 0
            
            for dead_drone in available_drones:
                if dead_drone.resource_yield <= 0:
                    continue
                
                # Calculate how much we can gather from this drone
                yield_available = dead_drone.resource_yield
                yield_gathered = min(gather_per_drone, yield_available)
                
                if yield_gathered <= 0:
                    continue
                
                # Research Salvagers extract all 3 resources simultaneously
                # Each resource gets 1/3 of the yield (at 50% efficiency)
                # Convert using graveyard conversion rates
                from .graveyard import ResourceType, GraveyardManager
                
                # Calculate base yield per resource (1/3 each)
                base_yield_per_resource = yield_gathered / 3.0
                
                # Convert to actual resources using graveyard conversion rates
                # Cycles: 1 yield = 1 cycle (at 50% efficiency)
                cycles_from_drone = (base_yield_per_resource / 1.0) * self.resource_efficiency
                
                # Bitcoins: 2 yield = 1 bitcoin (at 50% efficiency)
                bitcoins_from_drone = (base_yield_per_resource / 2.0) * self.resource_efficiency
                
                # Silicon: 3 yield = 1 silicon (at 50% efficiency)
                silicon_from_drone = (base_yield_per_resource / 3.0) * self.resource_efficiency
                
                cycles_gathered += cycles_from_drone
                bitcoins_gathered += bitcoins_from_drone
                silicon_gathered += silicon_from_drone
                
                # Consume yield from drone (all 3 resources consumed)
                dead_drone.resource_yield -= yield_gathered
                
                # If drone is fully harvested, mark it
                if dead_drone.resource_yield <= 0:
                    dead_drone.extracted_resource_type = ResourceType.CYCLES  # Mark as harvested
        
        return {
            "cycles": cycles_gathered,
            "bitcoins": bitcoins_gathered,
            "silicon": silicon_gathered
        }
    
    def to_dict(self) -> Dict:
        """Export salvagers state for saving"""
        return {
            "salvagers_unlocked": self.salvagers_unlocked,
            "researcher_states": {
                rid: {
                    "researcher_id": state.researcher_id,
                    "auto_gathering": state.auto_gathering,
                    "manual_salvage_id": state.manual_salvage_id
                }
                for rid, state in self.researcher_states.items()
            }
        }
    
    def from_dict(self, data: Dict):
        """Import salvagers state from save"""
        self.salvagers_unlocked = data.get("salvagers_unlocked", False)
        
        researcher_states_data = data.get("researcher_states", {})
        for rid, state_data in researcher_states_data.items():
            self.researcher_states[rid] = ResearchSalvagerState(
                researcher_id=state_data["researcher_id"],
                auto_gathering=state_data.get("auto_gathering", False),
                manual_salvage_id=state_data.get("manual_salvage_id")
            )

