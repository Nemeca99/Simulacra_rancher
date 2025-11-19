"""
PULSE SYSTEM
Digital "seasons" - system performance cycles
Each year = 1 pulse with 4 phases
"""

from enum import Enum
from dataclasses import dataclass
from typing import cast


class PulsePhase(Enum):
    """The 4 phases of a pulse cycle"""
    WARMUP = "warmup"          # Phase 1: Spring - System warming up
    THROTTLE = "throttle"      # Phase 2: Summer - Full power
    COOLDOWN = "cooldown"      # Phase 3: Fall - Throttling down
    IDLE = "idle"              # Phase 4: Winter - Low power


# Phase effects on game (EXPANDED!)
PHASE_EFFECTS = {
    PulsePhase.WARMUP: {
        # Production & Economy
        "gathering_mult": 1.2,        # +20% gathering speed
        "consumption_mult": 0.9,      # -10% cycle consumption
        "equipment_maintenance": 0.5, # -50% maintenance (cool systems)
        
        # Combat
        "defense_mult": 0.8,          # -20% defense (vulnerable!)
        "damage_mult": 1.0,           # Normal damage
        
        # Growth Systems
        "breeding_mult": 1.15,        # +15% breeding success (spring = rebirth)
        "training_stat_mult": 1.1,    # +10% stat gain chance
        "training_injury_mult": 1.0,  # Normal injury risk
        
        # Other
        "healing_mult": 1.0,          # Normal healing
        "research_speed": 1.0,        # Normal research
        "research_cost": 1.0,         # Normal cost
        
        "description": "System warming up - increased efficiency"
    },
    PulsePhase.THROTTLE: {
        # Production & Economy
        "gathering_mult": 1.25,       # +25% gathering (peak efficiency)
        "consumption_mult": 1.5,      # +50% consumption (running HOT!)
        "equipment_maintenance": 2.0, # +100% maintenance (wear and tear!)
        
        # Combat
        "defense_mult": 1.5,          # +50% defense (peak combat)
        "damage_mult": 1.25,          # +25% damage output
        
        # Growth Systems
        "breeding_mult": 0.8,         # -20% breeding (stress on systems)
        "training_stat_mult": 1.0,    # Normal stat gains
        "training_injury_mult": 1.0,  # Normal injury risk
        
        # Other
        "healing_mult": 1.0,          # Normal healing
        "research_speed": 1.0,        # Normal research
        "research_cost": 2.0,         # +100% ALL COSTS (brutal!)
        
        "description": "Full throttle - maximum performance!"
    },
    PulsePhase.COOLDOWN: {
        # Production & Economy
        "gathering_mult": 0.8,        # -20% gathering (slowing down)
        "consumption_mult": 0.7,      # -30% consumption (energy conservation)
        "equipment_maintenance": 1.0, # Normal maintenance
        
        # Combat
        "defense_mult": 1.0,          # Normal defense
        "damage_mult": 1.0,           # Normal damage
        
        # Growth Systems
        "breeding_mult": 1.0,         # Normal breeding
        "training_stat_mult": 1.0,    # Normal stat gains
        "training_injury_mult": 1.0,  # Normal injury risk
        
        # Other
        "healing_mult": 1.5,          # +50% healing (recovery phase)
        "research_speed": 1.15,       # +15% research speed
        "research_cost": 1.0,         # Normal cost
        
        "description": "Cooldown phase - reduced activity"
    },
    PulsePhase.IDLE: {
        # Production & Economy
        "gathering_mult": 0.5,        # -50% gathering (minimal activity)
        "consumption_mult": 0.5,      # -50% consumption (hibernation!)
        "equipment_maintenance": 0.5, # -50% maintenance (not being used)
        
        # Combat
        "defense_mult": 0.7,          # -30% defense (sluggish)
        "damage_mult": 0.9,           # -10% damage
        
        # Growth Systems
        "breeding_mult": 1.0,         # Normal breeding
        "training_stat_mult": 1.0,    # Normal stat gains
        "training_injury_mult": 0.8,  # -20% injury chance (safer training)
        
        # Other
        "healing_mult": 1.5,          # +50% healing (rest and recovery)
        "research_speed": 1.3,        # +30% research speed
        "research_cost": 0.7,         # -30% research cost (focus time!)
        
        "description": "Idle mode - minimal activity"
    },
}


class PulseManager:
    """Manages pulse cycles and clock cycle budgets"""
    
    def __init__(self):
        self.current_phase = PulsePhase.WARMUP
        self.pulse_number = 0  # Which pulse cycle (year)
        self.phase_elapsed = 0.0  # Time in current phase
        
        # Phase durations (in seconds) - HARDCODED, CANNOT CHANGE
        # Total pulse = 48 hours = 1 "year"
        self.phase_durations = {
            PulsePhase.WARMUP: 43200,     # 12 hours
            PulsePhase.THROTTLE: 43200,   # 12 hours
            PulsePhase.COOLDOWN: 43200,   # 12 hours
            PulsePhase.IDLE: 43200,       # 12 hours
        }
        # Total: 48 hours = 1 pulse = 1 "year"
        
        # Clock cycle budget per phase
        self.phase_cycle_budgets = {
            PulsePhase.WARMUP: 1000,
            PulsePhase.THROTTLE: 1000,
            PulsePhase.COOLDOWN: 1000,
            PulsePhase.IDLE: 1000,
        }
    
    def update(self, delta_time: float) -> tuple[bool, int]:
        """
        Update pulse cycle
        
        Returns:
            (phase_changed, cycles_granted) tuple
        """
        self.phase_elapsed += delta_time
        
        # Check if phase should advance
        phase_duration = self.phase_durations[self.current_phase]
        
        if self.phase_elapsed >= phase_duration:
            # Advance to next phase
            self.phase_elapsed -= phase_duration
            cycles_granted = self._advance_phase()
            return (True, cycles_granted)
        
        return (False, 0)
    
    def _advance_phase(self) -> int:
        """
        Move to next phase in cycle
        
        Returns:
            Clock cycles to grant for new phase
        """
        phases = [PulsePhase.WARMUP, PulsePhase.THROTTLE, PulsePhase.COOLDOWN, PulsePhase.IDLE]
        current_index = phases.index(self.current_phase)
        
        # Next phase (wraps around)
        next_index = (current_index + 1) % 4
        self.current_phase = phases[next_index]
        
        # If back to warmup, increment pulse number (new year)
        if self.current_phase == PulsePhase.WARMUP:
            self.pulse_number += 1
        
        # Return cycle budget for new phase
        return int(self.phase_cycle_budgets[self.current_phase])
    
    # === MULTIPLIER GETTERS (All systems query these) ===
    
    def get_gathering_multiplier(self) -> float:
        """Get current gathering speed modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["gathering_mult"])
    
    def get_consumption_multiplier(self) -> float:
        """Get current cycle consumption modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["consumption_mult"])
    
    def get_equipment_maintenance_multiplier(self) -> float:
        """Get current equipment maintenance cost modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["equipment_maintenance"])
    
    def get_defense_multiplier(self) -> float:
        """Get current defense modifier (HP in combat)"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["defense_mult"])
    
    def get_damage_multiplier(self) -> float:
        """Get current damage output modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["damage_mult"])
    
    def get_breeding_multiplier(self) -> float:
        """Get current breeding success modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["breeding_mult"])
    
    def get_training_stat_multiplier(self) -> float:
        """Get current training stat gain chance modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["training_stat_mult"])
    
    def get_training_injury_multiplier(self) -> float:
        """Get current training injury chance modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["training_injury_mult"])
    
    def get_healing_multiplier(self) -> float:
        """Get current healing rate modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["healing_mult"])
    
    def get_research_speed_multiplier(self) -> float:
        """Get current research speed modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["research_speed"])
    
    def get_research_cost_multiplier(self) -> float:
        """Get current research cost modifier"""
        return cast(float, PHASE_EFFECTS[self.current_phase]["research_cost"])
    
    def get_phase_info(self) -> dict:
        """Get current phase information"""
        effects = PHASE_EFFECTS[self.current_phase]
        duration = self.phase_durations[self.current_phase]
        
        return {
            "pulse": self.pulse_number,
            "phase": self.current_phase.value,
            "elapsed": self.phase_elapsed,
            "duration": duration,
            "progress": (self.phase_elapsed / duration) * 100,
            "description": effects["description"],
            "cycle_cap": self.phase_cycle_budgets[self.current_phase],
            
            # All multipliers (for UI display)
            "gathering": effects["gathering_mult"],
            "consumption": effects["consumption_mult"],
            "defense": effects["defense_mult"],
            "damage": effects["damage_mult"],
            "breeding": effects["breeding_mult"],
            "training_stat": effects["training_stat_mult"],
            "training_injury": effects["training_injury_mult"],
            "healing": effects["healing_mult"],
            "research_speed": effects["research_speed"],
            "research_cost": effects["research_cost"],
            "maintenance": effects["equipment_maintenance"],
        }
    
    def get_current_cycle_cap(self) -> int:
        """Get the cycle storage cap for current phase"""
        return int(self.phase_cycle_budgets[self.current_phase])
    
    def adjust_phase_pool(self, phase: PulsePhase, amount: int):
        """
        Adjust a phase's cycle pool by ±100
        
        Args:
            phase: Which phase to adjust
            amount: +100 or -100
        """
        self.phase_cycle_budgets[phase] = max(100, self.phase_cycle_budgets[phase] + amount)
    
    def reset_pools_balanced(self):
        """Reset all phase pools to 1000 (balanced)"""
        for phase in PulsePhase:
            self.phase_cycle_budgets[phase] = 1000
    
    def get_pool_config(self) -> dict:
        """Get current pool configuration"""
        return {
            "warmup": self.phase_cycle_budgets[PulsePhase.WARMUP],
            "throttle": self.phase_cycle_budgets[PulsePhase.THROTTLE],
            "cooldown": self.phase_cycle_budgets[PulsePhase.COOLDOWN],
            "idle": self.phase_cycle_budgets[PulsePhase.IDLE],
        }

