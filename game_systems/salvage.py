"""
SALVAGE SYSTEM (Phase C)
Manual resource conversion from graveyard

Core Mechanics:
- Unlocks after Salvage Research tech
- Manual salvage: 24-hour timer, locks researchers
- Consumes items from graveyard
- Converts to cycles, bitcoins, silicon (50% efficiency each)
- No cycle cost - only time and graveyard items
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


@dataclass
class SalvageOperation:
    """A manual salvage operation in progress"""
    operation_id: str
    researcher_ids: List[str]  # Researchers locked in this operation
    time_remaining: float = 86400.0  # 24 hours
    started_at: float = 0.0
    is_paused: bool = False
    graveyard_items_consumed: Dict[str, int] = field(default_factory=dict)  # What was consumed
    expected_yield: Dict[str, float] = field(default_factory=dict)  # What will be produced


class SalvageManager:
    """Manages salvage operations (Phase C)"""
    
    def __init__(self):
        self.salvage_unlocked: bool = False  # Unlocked by Salvage Research tech
        self.active_salvage: Optional[SalvageOperation] = None
        
        # Salvage efficiency (50% for each resource type)
        self.resource_efficiency = 0.5  # 50% efficiency
    
    def unlock_salvage(self):
        """Unlock salvage system (called when Salvage Research completes)"""
        self.salvage_unlocked = True
    
    def is_unlocked(self) -> bool:
        """Check if salvage is unlocked"""
        return self.salvage_unlocked
    
    def can_start_salvage(self, researcher_ids: List[str], graveyard_items: Dict[str, int]) -> tuple[bool, str]:
        """
        Check if salvage can be started
        
        Args:
            researcher_ids: Researchers to assign
            graveyard_items: Available items in graveyard
                Format: {"drones": 5, "medium_drones": 2, "arms": 3, ...}
        
        Returns:
            (can_start, reason) tuple
        """
        if not self.salvage_unlocked:
            return (False, "Salvage Research not unlocked")
        
        if self.active_salvage and not self.active_salvage.is_paused:
            return (False, "Salvage operation already in progress")
        
        if not researcher_ids:
            return (False, "No researchers assigned")
        
        # Check if graveyard has items
        total_items = sum(graveyard_items.values())
        if total_items == 0:
            return (False, "Graveyard is empty")
        
        return (True, "")
    
    def start_salvage(self, researcher_ids: List[str], graveyard_items: Dict[str, int], 
                     game_time: float) -> tuple[bool, str, Dict[str, float]]:
        """
        Start a manual salvage operation
        
        Args:
            researcher_ids: Researchers to assign (will be locked for 24 hours)
            graveyard_items: Items available in graveyard
            game_time: Current game time
        
        Returns:
            (success, message, expected_yield) tuple
            expected_yield: {"cycles": 100.0, "bitcoins": 50.0, "silicon": 25.0}
        """
        can_start, reason = self.can_start_salvage(researcher_ids, graveyard_items)
        if not can_start:
            return (False, reason, {})
        
        # Calculate expected yield (50% efficiency for each resource)
        # Each item type yields different resources
        expected_yield = {"cycles": 0.0, "bitcoins": 0.0, "silicon": 0.0}
        consumed_items = {}
        
        # Convert graveyard items to resources
        # Drones: cycles + bitcoins + silicon
        if "drones" in graveyard_items and graveyard_items["drones"] > 0:
            qty = graveyard_items["drones"]
            consumed_items["drones"] = qty
            # Each drone yields: 50 cycles, 20 bitcoins, 10 silicon (at 50% efficiency)
            expected_yield["cycles"] += qty * 50.0 * self.resource_efficiency
            expected_yield["bitcoins"] += qty * 20.0 * self.resource_efficiency
            expected_yield["silicon"] += qty * 10.0 * self.resource_efficiency
        
        # Medium/Large drones: higher yields
        if "medium_drones" in graveyard_items and graveyard_items["medium_drones"] > 0:
            qty = graveyard_items["medium_drones"]
            consumed_items["medium_drones"] = qty
            expected_yield["cycles"] += qty * 100.0 * self.resource_efficiency
            expected_yield["bitcoins"] += qty * 40.0 * self.resource_efficiency
            expected_yield["silicon"] += qty * 20.0 * self.resource_efficiency
        
        if "large_drones" in graveyard_items and graveyard_items["large_drones"] > 0:
            qty = graveyard_items["large_drones"]
            consumed_items["large_drones"] = qty
            expected_yield["cycles"] += qty * 200.0 * self.resource_efficiency
            expected_yield["bitcoins"] += qty * 80.0 * self.resource_efficiency
            expected_yield["silicon"] += qty * 40.0 * self.resource_efficiency
        
        # Limbs: primarily bitcoins and silicon
        for limb_type in ["arms", "legs", "head", "torso"]:
            if limb_type in graveyard_items and graveyard_items[limb_type] > 0:
                qty = graveyard_items[limb_type]
                consumed_items[limb_type] = qty
                expected_yield["bitcoins"] += qty * 15.0 * self.resource_efficiency
                expected_yield["silicon"] += qty * 8.0 * self.resource_efficiency
        
        # Overclocks: primarily cycles
        if "overclocks" in graveyard_items and graveyard_items["overclocks"] > 0:
            qty = graveyard_items["overclocks"]
            consumed_items["overclocks"] = qty
            expected_yield["cycles"] += qty * 30.0 * self.resource_efficiency
        
        # Start salvage operation
        self.active_salvage = SalvageOperation(
            operation_id=f"salvage_{game_time}",
            researcher_ids=researcher_ids.copy(),
            time_remaining=86400.0,  # 24 hours
            started_at=game_time,
            is_paused=False,
            graveyard_items_consumed=consumed_items,
            expected_yield=expected_yield
        )
        
        return (True, f"Salvage operation started. Expected yield: {expected_yield}", expected_yield)
    
    def update_salvage(self, delta_time: float, researchers: Optional[List] = None,
                      pulse_speed_mult: float = 1.0) -> tuple[bool, Optional[Dict[str, float]]]:
        """
        Update salvage operation progress
        
        Args:
            delta_time: Time since last update
            researchers: List of researcher drones (for speed bonus)
            pulse_speed_mult: Pulse speed multiplier
        
        Returns:
            (completed, yield_dict) tuple
            yield_dict: Resources produced when complete, None if not complete
        """
        if not self.active_salvage or self.active_salvage.is_paused:
            return (False, None)
        
        # Calculate speed (multiple researchers = faster)
        num_researchers = len(self.active_salvage.researcher_ids)
        speed_mult = 1.0 + ((num_researchers - 1) * 0.5)  # +50% per additional researcher
        
        # INT bonus
        if researchers:
            total_int = sum(r.stats.get("INT", 1) for r in researchers)
            avg_int = total_int / len(researchers) if researchers else 1
            int_bonus = 1.0 + (avg_int * 0.00001)
            speed_mult *= int_bonus
        
        # Pulse speed multiplier
        speed_mult *= pulse_speed_mult
        
        # Advance time
        self.active_salvage.time_remaining -= delta_time * speed_mult
        
        # Check if complete
        if self.active_salvage.time_remaining <= 0.0:
            # Salvage complete!
            yield_dict = self.active_salvage.expected_yield.copy()
            self.active_salvage = None
            return (True, yield_dict)
        
        return (False, None)
    
    def pause_salvage(self):
        """Pause active salvage operation"""
        if self.active_salvage:
            self.active_salvage.is_paused = True
    
    def resume_salvage(self):
        """Resume paused salvage operation"""
        if self.active_salvage:
            self.active_salvage.is_paused = False
    
    def cancel_salvage(self):
        """Cancel active salvage operation (lose progress, researchers freed)"""
        self.active_salvage = None
    
    def get_salvage_status(self) -> Optional[Dict]:
        """Get current salvage operation status"""
        if not self.active_salvage:
            return None
        
        hours_remaining = self.active_salvage.time_remaining / 3600.0
        progress = ((86400.0 - self.active_salvage.time_remaining) / 86400.0) * 100.0
        
        return {
            "operation_id": self.active_salvage.operation_id,
            "researcher_count": len(self.active_salvage.researcher_ids),
            "time_remaining": self.active_salvage.time_remaining,
            "hours_remaining": hours_remaining,
            "progress": progress,
            "is_paused": self.active_salvage.is_paused,
            "expected_yield": self.active_salvage.expected_yield,
            "items_consumed": self.active_salvage.graveyard_items_consumed
        }
    
    def to_dict(self) -> Dict:
        """Export salvage state for saving"""
        if not self.active_salvage:
            return {
                "salvage_unlocked": self.salvage_unlocked,
                "active_salvage": None
            }
        
        return {
            "salvage_unlocked": self.salvage_unlocked,
            "active_salvage": {
                "operation_id": self.active_salvage.operation_id,
                "researcher_ids": self.active_salvage.researcher_ids,
                "time_remaining": self.active_salvage.time_remaining,
                "started_at": self.active_salvage.started_at,
                "is_paused": self.active_salvage.is_paused,
                "graveyard_items_consumed": self.active_salvage.graveyard_items_consumed,
                "expected_yield": self.active_salvage.expected_yield
            }
        }
    
    def from_dict(self, data: Dict):
        """Import salvage state from save"""
        self.salvage_unlocked = data.get("salvage_unlocked", False)
        
        active_data = data.get("active_salvage")
        if active_data:
            self.active_salvage = SalvageOperation(
                operation_id=active_data["operation_id"],
                researcher_ids=active_data["researcher_ids"],
                time_remaining=active_data.get("time_remaining", 86400.0),
                started_at=active_data.get("started_at", 0.0),
                is_paused=active_data.get("is_paused", False),
                graveyard_items_consumed=active_data.get("graveyard_items_consumed", {}),
                expected_yield=active_data.get("expected_yield", {})
            )

