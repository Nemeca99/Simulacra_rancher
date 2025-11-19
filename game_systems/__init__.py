"""
Game Systems Package
All new game mechanics for Simulacra Rancher
"""

from .jobs import JobManager, JobCategory, TrainingJob, DefendingJob, GatheringJob
from .combat import CombatResolver, Fighter, RaidState
from .research import ResearchManager, Technology, TechCategory
from .resources import ResourceManager, ResourceType, ResourceStorage
from .crafting import CraftingManager
from .game_state import GameState, Drone

__all__ = [
    # Jobs
    'JobManager', 'JobCategory', 'TrainingJob', 'DefendingJob', 'GatheringJob',
    
    # Combat
    'CombatResolver', 'Fighter', 'RaidState',
    
    # Research
    'ResearchManager', 'Technology', 'TechCategory',
    
    # Resources
    'ResourceManager', 'ResourceType', 'ResourceStorage',

    # Crafting
    'CraftingManager',
    
    # Game State
    'GameState', 'Drone',
]

