"""
UNIQUE DRONE HISTORY SYSTEM
Tracks personal history files for Unique drones - their complete life story

Each Unique drone has a personal history file containing:
- Birth timestamp
- Lifespan counter
- Total time alive
- Injuries taken
- Battles fought
- Jobs performed
- Training risks taken
- Breeding attempts
- Upgrades attempted
- Any failures
- Any trait transfers
- Cause of death
- Final scrap value

Regular drones do NOT have this - they are disposable industrial products.
Uniques are chronological artifacts.
"""

import time
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any
from enum import Enum


class HistoryEventType(Enum):
    """Types of events tracked in Unique drone history"""
    BIRTH = "birth"                    # Drone was created
    FIRST_JOB = "first_job"            # First job assignment
    JOB_CHANGE = "job_change"          # Job was changed
    COMBAT_PARTICIPATION = "combat"    # Participated in combat
    COMBAT_VICTORY = "combat_victory"  # Won a combat
    COMBAT_DEFEAT = "combat_defeat"    # Lost a combat
    INJURY = "injury"                  # Sustained an injury
    TRAINING_START = "training_start"  # Started training
    TRAINING_COMPLETE = "training_complete"  # Completed training session
    BREEDING_ATTEMPT = "breeding_attempt"  # Attempted to breed (as small)
    BREEDING_SUCCESS = "breeding_success"  # Successfully bred (as small)
    BREEDING_INHERITANCE = "breeding_inheritance"  # Inherited Unique trait (as offspring)
    UPGRADE_ATTEMPT = "upgrade_attempt"  # Attempted upgrade (breeding to Medium/Large)
    CONSUMPTION = "consumption"        # Was consumed by predator
    DEATH = "death"                    # Died


@dataclass
class HistoryEvent:
    """A single event in a Unique drone's history"""
    event_type: HistoryEventType
    timestamp: float  # Unix timestamp
    description: str  # Human-readable description
    metadata: Dict[str, Any] = field(default_factory=dict)  # Additional event data


@dataclass
class UniqueHistory:
    """
    Complete personal history file for a Unique drone
    
    This is what makes them special - regular drones don't have this.
    Uniques are chronological artifacts, not disposable products.
    """
    unique_id: str  # Unique identifier (name#1234)
    name: str  # Drone name
    
    # Birth
    birth_timestamp: float  # When the drone was created
    birth_stats: Dict[str, int]  # Stats at birth
    
    # Life tracking
    total_time_alive: float = 0.0  # Total seconds alive
    lifespan_counter: int = 0  # Number of "life events" (jobs, combats, etc.)
    
    # Major milestones
    events: List[HistoryEvent] = field(default_factory=list)
    
    # Statistics
    jobs_performed: List[str] = field(default_factory=list)  # List of job names
    combat_count: int = 0
    combat_victories: int = 0
    combat_defeats: int = 0
    injuries_taken: int = 0
    training_sessions: int = 0
    breeding_attempts: int = 0  # As small (being consumed)
    breeding_successes: int = 0  # As small (successful breeding)
    upgrade_attempts: int = 0  # Attempts to become Medium/Large
    trait_transfers: int = 0  # Times this trait was inherited from another Unique
    
    # Death
    death_timestamp: Optional[float] = None
    cause_of_death: Optional[str] = None
    final_stats: Optional[Dict[str, int]] = None
    final_scrap_value: Optional[float] = None
    
    def add_event(self, event_type: HistoryEventType, description: str, metadata: Optional[Dict[str, Any]] = None):
        """Add an event to the history"""
        event = HistoryEvent(
            event_type=event_type,
            timestamp=time.time(),
            description=description,
            metadata=metadata or {}
        )
        self.events.append(event)
        self.lifespan_counter += 1
    
    def update_time_alive(self, delta_time: float):
        """Update total time alive (called each game tick)"""
        if self.death_timestamp is None:  # Only update if still alive
            self.total_time_alive += delta_time
    
    def record_birth(self, stats: Dict[str, int]):
        """Record birth event"""
        self.birth_timestamp = time.time()
        self.birth_stats = stats.copy()
        self.add_event(
            HistoryEventType.BIRTH,
            f"Born with stats: {stats}",
            {"stats": stats.copy()}
        )
    
    def record_job_assignment(self, job_name: str, is_first: bool = False):
        """Record job assignment"""
        if is_first:
            self.add_event(
                HistoryEventType.FIRST_JOB,
                f"Assigned first job: {job_name}",
                {"job": job_name}
            )
        else:
            self.add_event(
                HistoryEventType.JOB_CHANGE,
                f"Job changed to: {job_name}",
                {"job": job_name}
            )
        
        if job_name not in self.jobs_performed:
            self.jobs_performed.append(job_name)
    
    def record_combat(self, victory: bool, metadata: Optional[Dict[str, Any]] = None):
        """Record combat participation"""
        self.combat_count += 1
        
        if victory:
            self.combat_victories += 1
            self.add_event(
                HistoryEventType.COMBAT_VICTORY,
                f"Victory in combat #{self.combat_count}",
                metadata or {}
            )
        else:
            self.combat_defeats += 1
            self.add_event(
                HistoryEventType.COMBAT_DEFEAT,
                f"Defeat in combat #{self.combat_count}",
                metadata or {}
            )
        
        # Also record general combat participation
        self.add_event(
            HistoryEventType.COMBAT_PARTICIPATION,
            f"Participated in combat #{self.combat_count}",
            {"victory": victory, **(metadata or {})}
        )
    
    def record_injury(self, injury_type: str, debuff_amount: int, metadata: Optional[Dict[str, Any]] = None):
        """Record an injury"""
        self.injuries_taken += 1
        self.add_event(
            HistoryEventType.INJURY,
            f"Injury #{self.injuries_taken}: {injury_type} (-{debuff_amount} max HP)",
            {"injury_type": injury_type, "debuff": debuff_amount, **(metadata or {})}
        )
    
    def record_training(self, stat_name: str, success: bool, metadata: Optional[Dict[str, Any]] = None):
        """Record training session"""
        if success:
            self.training_sessions += 1
            self.add_event(
                HistoryEventType.TRAINING_COMPLETE,
                f"Training session #{self.training_sessions}: {stat_name} improved",
                {"stat": stat_name, "success": True, **(metadata or {})}
            )
        else:
            self.add_event(
                HistoryEventType.TRAINING_START,
                f"Training session started: {stat_name}",
                {"stat": stat_name, "success": False, **(metadata or {})}
            )
    
    def record_breeding_attempt(self, as_small: bool, success: bool, template_size: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
        """Record breeding attempt"""
        if as_small:
            self.breeding_attempts += 1
            if success:
                self.breeding_successes += 1
                self.add_event(
                    HistoryEventType.BREEDING_SUCCESS,
                    f"Breeding attempt #{self.breeding_attempts}: Successfully bred into {template_size}",
                    {"template_size": template_size, "success": True, **(metadata or {})}
                )
            else:
                self.add_event(
                    HistoryEventType.BREEDING_ATTEMPT,
                    f"Breeding attempt #{self.breeding_attempts}: Failed to breed into {template_size}",
                    {"template_size": template_size, "success": False, **(metadata or {})}
                )
        else:
            # As template (Medium/Large) - this is an upgrade attempt
            self.upgrade_attempts += 1
            self.add_event(
                HistoryEventType.UPGRADE_ATTEMPT,
                f"Upgrade attempt #{self.upgrade_attempts}: Attempted to upgrade to {template_size}",
                {"template_size": template_size, **(metadata or {})}
            )
    
    def record_trait_inheritance(self, from_unique_id: str, from_name: str, metadata: Optional[Dict[str, Any]] = None):
        """Record that this drone inherited the Unique trait from another"""
        self.trait_transfers += 1
        self.add_event(
            HistoryEventType.BREEDING_INHERITANCE,
            f"Inherited Unique trait from {from_name}#{from_unique_id} (transfer #{self.trait_transfers})",
            {"from_unique_id": from_unique_id, "from_name": from_name, **(metadata or {})}
        )
    
    def record_consumption(self, predator_name: str, metadata: Optional[Dict[str, Any]] = None):
        """Record being consumed by a predator"""
        self.add_event(
            HistoryEventType.CONSUMPTION,
            f"Consumed by {predator_name}",
            {"predator": predator_name, **(metadata or {})}
        )
    
    def record_death(self, cause: str, final_stats: Dict[str, int], scrap_value: float):
        """Record death"""
        self.death_timestamp = time.time()
        self.cause_of_death = cause
        self.final_stats = final_stats.copy()
        self.final_scrap_value = scrap_value
        
        self.add_event(
            HistoryEventType.DEATH,
            f"Died: {cause}. Final stats: {final_stats}, Scrap value: {scrap_value:.2f}",
            {
                "cause": cause,
                "stats": final_stats.copy(),
                "scrap_value": scrap_value,
                "total_time_alive": self.total_time_alive,
                "lifespan_counter": self.lifespan_counter
            }
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert history to dictionary for serialization"""
        return {
            "unique_id": self.unique_id,
            "name": self.name,
            "birth_timestamp": self.birth_timestamp,
            "birth_stats": self.birth_stats,
            "total_time_alive": self.total_time_alive,
            "lifespan_counter": self.lifespan_counter,
            "events": [
                {
                    "event_type": event.event_type.value,
                    "timestamp": event.timestamp,
                    "description": event.description,
                    "metadata": event.metadata
                }
                for event in self.events
            ],
            "jobs_performed": self.jobs_performed,
            "combat_count": self.combat_count,
            "combat_victories": self.combat_victories,
            "combat_defeats": self.combat_defeats,
            "injuries_taken": self.injuries_taken,
            "training_sessions": self.training_sessions,
            "breeding_attempts": self.breeding_attempts,
            "breeding_successes": self.breeding_successes,
            "upgrade_attempts": self.upgrade_attempts,
            "trait_transfers": self.trait_transfers,
            "death_timestamp": self.death_timestamp,
            "cause_of_death": self.cause_of_death,
            "final_stats": self.final_stats,
            "final_scrap_value": self.final_scrap_value,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UniqueHistory":
        """Create history from dictionary"""
        history = cls(
            unique_id=data["unique_id"],
            name=data["name"],
            birth_timestamp=data["birth_timestamp"],
            birth_stats=data["birth_stats"],
            total_time_alive=data.get("total_time_alive", 0.0),
            lifespan_counter=data.get("lifespan_counter", 0),
            jobs_performed=data.get("jobs_performed", []),
            combat_count=data.get("combat_count", 0),
            combat_victories=data.get("combat_victories", 0),
            combat_defeats=data.get("combat_defeats", 0),
            injuries_taken=data.get("injuries_taken", 0),
            training_sessions=data.get("training_sessions", 0),
            breeding_attempts=data.get("breeding_attempts", 0),
            breeding_successes=data.get("breeding_successes", 0),
            upgrade_attempts=data.get("upgrade_attempts", 0),
            trait_transfers=data.get("trait_transfers", 0),
            death_timestamp=data.get("death_timestamp"),
            cause_of_death=data.get("cause_of_death"),
            final_stats=data.get("final_stats"),
            final_scrap_value=data.get("final_scrap_value"),
        )
        
        # Reconstruct events
        for event_data in data.get("events", []):
            event = HistoryEvent(
                event_type=HistoryEventType(event_data["event_type"]),
                timestamp=event_data["timestamp"],
                description=event_data["description"],
                metadata=event_data.get("metadata", {})
            )
            history.events.append(event)
        
        return history

