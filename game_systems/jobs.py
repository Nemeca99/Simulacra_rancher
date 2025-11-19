"""
JOB ASSIGNMENT SYSTEM
Drones can be assigned to different jobs that affect gameplay
"""

from enum import Enum
from dataclasses import dataclass
from typing import Dict, Optional, List, Any


class JobCategory(Enum):
    """Main job categories"""
    TRAINING = "training"
    DEFENDING = "defending"
    GATHERING = "gathering"


class TrainingJob(Enum):
    """Training jobs - one per stat"""
    TRAIN_STR = "train_str"
    TRAIN_DEX = "train_dex"
    TRAIN_CON = "train_con"
    TRAIN_INT = "train_int"
    TRAIN_WIS = "train_wis"
    TRAIN_CHA = "train_cha"


class DefendingJob(Enum):
    """Combat roles"""
    # Damage roles
    TANK = "tank"              # High HP, draws aggro
    MELEE_DPS = "melee_dps"    # Close range damage
    RANGED_DPS = "ranged_dps"  # Long range damage
    
    # Magic roles
    MAGIC_DAMAGE = "magic_damage"  # Spell damage
    MAGIC_HEALING = "magic_healing"  # Heals allies
    
    # Support roles
    SUPPORT_BATTLE = "support_battle"      # Buffs/debuffs in combat
    SUPPORT_GATHERING = "support_gathering"  # Boosts resource collection


class GatheringJob(Enum):
    """Resource gathering and crafting"""
    # RTS-style resource extraction (each dead drone = one resource node)
    # Each gatherer extracts ONE resource type from dead drones - the other two are discarded
    GATHERER_CYCLES = "gatherer_cycles"      # Extracts cycles from dead drones
    GATHERER_BITCOINS = "gatherer_bitcoins"  # Extracts bitcoins from dead drones
    GATHERER_SILICON = "gatherer_silicon"    # Extracts silicon from dead drones
    
    # Optimization
    DATA_BROKER = "data_broker"  # Optimizes clock cycles (multiplier, not production)
    
    # Building
    BUILDER = "builder"      # Required to build buildings (reduces costs, speeds up construction)
    
    # Advanced crafting (limited slots)
    SMITH = "smith"          # Forges equipment from bitcoins (soft max 1)
    WEAVER = "weaver"        # Magical enchants (max 1)
    ALCHEMIST = "alchemist"  # Makes auto-use potions (max 1)
    
    # Special
    RESEARCH = "research"    # Unlocks tech, upgrades (auto-spends cycles, chance to fail)


@dataclass
class JobAssignment:
    """Represents a drone's current job assignment"""
    drone_id: str
    category: JobCategory
    specific_job: Enum  # TrainingJob, DefendingJob, or GatheringJob
    efficiency: float = 1.0  # How good the drone is at this job (based on stats)
    experience: int = 0  # Job-specific XP
    

class JobTier(Enum):
    """Job complexity tiers"""
    BASIC = "basic"      # Gatherer, Data Broker, Builder
    ADVANCED = "advanced"  # Smith, Weaver, Research
    EXPERT = "expert"    # Soldier, Doctor, General


# Wage costs per minute (for drones 11+) - paid in CYCLES
JOB_WAGES = {
    # Basic tier - cheap (RTS-style resource extraction)
    GatheringJob.GATHERER_CYCLES: 0.5,
    GatheringJob.GATHERER_BITCOINS: 0.5,
    GatheringJob.GATHERER_SILICON: 0.5,
    GatheringJob.DATA_BROKER: 0.5,
    GatheringJob.BUILDER: 0.5,
    
    # Advanced tier - expensive
    GatheringJob.SMITH: 10.0,
    GatheringJob.WEAVER: 10.0,
    GatheringJob.RESEARCH: 10.0,
    
    # Expert tier
    DefendingJob.TANK: 1.0,  # Soldiers
    DefendingJob.MELEE_DPS: 1.0,
    DefendingJob.RANGED_DPS: 1.0,
    DefendingJob.MAGIC_DAMAGE: 1.0,
    DefendingJob.MAGIC_HEALING: 1.0,
    DefendingJob.SUPPORT_BATTLE: 1.0,
    DefendingJob.SUPPORT_GATHERING: 1.0,
    # (All soldier roles: 1 cycle/min)
    
    # Doctor and General - VERY expensive
    # (Add these when we define them)
}

# Merchant income (unassigned drones)
# DEPRECATED - Merchants are now Data Brokers (provide efficiency, not income)
# MERCHANT_INCOME_PER_MIN = 5.0


class JobManager:
    """Manages job assignments and outputs"""
    
    def __init__(self):
        self.assignments: Dict[str, JobAssignment] = {}
        self.free_drone_count = 10  # First 10 drones work for free
        
        self.job_limits = {
            GatheringJob.SMITH: 1,      # Soft cap - upgradeable
            GatheringJob.WEAVER: 1,     # Soft cap - upgradeable  
            GatheringJob.RESEARCH: 1,   # Soft cap - upgradeable
            # Doctor and General will have soft max 1 when added
        }
    
    def assign_job(self, drone_id: str, job: Enum, drone_number: int) -> bool:
        """
        Assign a drone to a job
        
        Args:
            drone_id: Unique drone ID
            job: Job enum (TrainingJob, DefendingJob, or GatheringJob)
            drone_number: Drone's index (0-9 are free, 10+ cost wages)
        
        Returns:
            True if assignment successful
        """
        # Check job slot limits for advanced jobs
        if job in self.job_limits:
            current_count = sum(1 for a in self.assignments.values() if a.specific_job == job)
            if current_count >= self.job_limits[job]:
                return False  # Job slot full
        
        # Create assignment
        self.assignments[drone_id] = JobAssignment(
            drone_id=drone_id,
            category=self._get_job_category(job),
            specific_job=job,
        )
        
        return True
    
    def _get_job_category(self, job: Enum) -> JobCategory:
        """Determine which category a job belongs to"""
        if isinstance(job, TrainingJob):
            return JobCategory.TRAINING
        elif isinstance(job, DefendingJob):
            return JobCategory.DEFENDING
        elif isinstance(job, GatheringJob):
            return JobCategory.GATHERING
        return JobCategory.GATHERING  # Default
    
    def remove_job(self, drone_id: str):
        """Remove a drone from their current job (they become merchant)"""
        if drone_id in self.assignments:
            del self.assignments[drone_id]
    
    def get_drones_in_job(self, job: Enum) -> List[str]:
        """Get all drone IDs assigned to a specific job"""
        return [drone_id for drone_id, assignment in self.assignments.items()
                if assignment.specific_job == job]
    
    def get_drones_by_category(self, category: JobCategory) -> List[str]:
        """Get all drone IDs in a job category"""
        return [drone_id for drone_id, assignment in self.assignments.items()
                if assignment.category == category]
    
    def get_merchants(self, all_drones: List) -> List:
        """Get all unassigned drones (merchants)"""
        assigned_ids = set(self.assignments.keys())
        return [d for d in all_drones if d.id not in assigned_ids and d.is_alive]
    
    def calculate_total_wages(self, all_drones: List, overclock_penalties: Optional[Dict[Any, Any]] = None) -> float:
        """
        Calculate total wage cost per minute
        
        First 10 drones (Basic tier + Soldiers) = FREE
        Drones 11+ = Pay wages based on job
        
        Args:
            all_drones: List of all drones
            overclock_penalties: Dict of job -> penalty multiplier (e.g. {'farming': 0.2})
        
        Returns:
            Total wages per minute
        """
        if overclock_penalties is None:
            overclock_penalties = {}
        
        total_wages = 0.0
        
        for drone in all_drones:
            if not drone.is_alive:
                continue
            
            # Check if this is a free drone (first 10, Basic or Soldier jobs only)
            drone_number = all_drones.index(drone)  # Position in list
            
            if drone_number < self.free_drone_count:
                # Free drone - check if assigned to allowed job
                if drone.id in self.assignments:
                    job = self.assignments[drone.id].specific_job
                    # Basic jobs and Soldiers are free
                    if isinstance(job, GatheringJob) and job in [
                        GatheringJob.GATHERER_CYCLES, GatheringJob.GATHERER_BITCOINS, GatheringJob.GATHERER_SILICON,
                        GatheringJob.DATA_BROKER, GatheringJob.BUILDER
                    ]:
                        continue  # Free
                    elif isinstance(job, DefendingJob):
                        continue  # All soldier jobs free for first 10
                    # Advanced/Expert (non-soldier) require paid drones
                    # This shouldn't happen but charge anyway
                    total_wages += JOB_WAGES.get(job, 0.0)
                # Unassigned = merchant (free)
            else:
                # Paid drone (11+)
                if drone.id in self.assignments:
                    job = self.assignments[drone.id].specific_job
                    base_wage = JOB_WAGES.get(job, 0.0)
                    
                    # Apply overclock penalty if gatherer job
                    job_name = drone.current_job if drone.current_job else ""
                    penalty = overclock_penalties.get(job_name, 0.0)
                    total_wages += base_wage * (1.0 + penalty)
                # Unassigned = merchant (earns money, doesn't cost)
        
        return total_wages
    
    def get_data_brokers(self, all_drones: List) -> List:
        """Get all drones assigned as data brokers"""
        return [d for d in all_drones if d.is_alive and d.current_job == "data_broker"]
    
    def calculate_broker_multiplier(self, all_drones: List, base_efficiency: float = 0.05) -> float:
        """
        Calculate cycle consumption multiplier from data brokers
        
        More brokers = lower consumption (optimization)
        Formula: 1.0 + (brokers * base_efficiency)
        
        Example:
        - 0 brokers: 1.0x (no optimization)
        - 5 brokers: 1.25x (25% more efficient = 20% less consumption)
        - 10 brokers: 1.50x (50% more efficient = 33% less consumption)
        
        Returns:
            Efficiency multiplier (used as 2.0 - mult in consume_cycles)
        """
        brokers = self.get_data_brokers(all_drones)
        return 1.0 + (len(brokers) * base_efficiency)


class JobExperienceManager:
    """
    Manages shared XP pools for each job type
    Jobs level up, providing passive bonuses to all drones in that job
    """
    
    def __init__(self):
        # XP pools (shared by all drones in that job)
        self.job_xp = {
            "gathering": 0,  # Gatherers harvest life material
            "crafting": 0,   # Crafters convert cycles to resources
            "research": 0,
            "smith": 0,
            "doctor": 0,
            "builder": 0,
        }
        
        # Level cache (calculated from XP)
        self.job_levels = {key: 1 for key in self.job_xp.keys()}
        
        # Base XP for level 2
        self.base_xp = 100
        self.level_scaling = 1.1  # Each level requires 10% more XP
    
    def add_xp(self, job_name: str, xp_amount: float):
        """Add XP to a job's pool"""
        if job_name not in self.job_xp:
            return  # Job doesn't have XP system
        
        self.job_xp[job_name] += xp_amount
        
        # Recalculate level
        self.job_levels[job_name] = self._calculate_level(self.job_xp[job_name])
    
    def _calculate_level(self, total_xp: float) -> int:
        """
        Calculate level from total XP
        
        Formula: 100 × 1.1^n where n = level
        Level 1→2: 100 XP
        Level 2→3: 100 × 1.1^2 = 121 XP
        Level 3→4: 100 × 1.1^3 = 133 XP
        """
        level = 1
        xp_needed = 0
        
        while xp_needed <= total_xp:
            level += 1
            xp_needed += self.base_xp * (self.level_scaling ** (level - 1))
        
        return level - 1  # Return last completed level
    
    def get_level(self, job_name: str) -> int:
        """Get current level for a job"""
        return int(self.job_levels.get(job_name, 1))
    
    def get_xp_to_next_level(self, job_name: str) -> float:
        """Get XP needed for next level"""
        current_level = self.get_level(job_name)
        current_xp = self.job_xp.get(job_name, 0)
        
        # Calculate XP needed for current level
        xp_for_current = sum(
            self.base_xp * (self.level_scaling ** n) 
            for n in range(current_level)
        )
        
        # XP needed for next level
        xp_for_next = xp_for_current + (self.base_xp * (self.level_scaling ** current_level))
        
        return float(xp_for_next - current_xp)
    
    def get_gathering_speed_bonus(self, job_name: str) -> float:
        """
        Get gathering/crafting speed bonus from job level
        
        Gathering/Crafting: -0.001% time per level
        Example: Level 100 = -0.1% time = 1.001x faster
        
        Returns:
            Speed multiplier (1.001 = 0.1% faster)
        """
        if job_name not in ["gathering", "crafting"]:
            return 1.0
        
        level = self.get_level(job_name)
        # -0.001% per level = 0.00001 multiplier per level
        bonus = level * 0.00001
        return 1.0 + bonus
    
    def get_research_bonuses(self) -> tuple[float, float]:
        """
        Get research speed and cost bonuses from researcher level
        
        Returns:
            (speed_mult, cost_mult) tuple
            Example: Level 50 = 1.05x speed, 0.95x cost
        """
        level = self.get_level("research")
        # Each level: +0.1% speed, -0.1% cost
        speed_mult = 1.0 + (level * 0.001)  # +0.1% per level
        cost_mult = 1.0 - (level * 0.001)   # -0.1% per level
        return (speed_mult, max(0.1, cost_mult))  # Cap cost at 10% minimum
    
    def get_craft_rarity_bonus(self) -> float:
        """
        Get craft rarity bonus from smith level
        
        Returns:
            Bonus chance for higher rarity (0.0 to 1.0)
        """
        level = self.get_level("smith")
        # Each level: +0.1% rarity chance
        return level * 0.001  # 0.1% per level
    
    def get_injury_removal_chance(self) -> float:
        """
        Get injury auto-removal chance from doctor level
        
        Returns:
            Chance per cycle to remove injury (0.001% per level)
        """
        level = self.get_level("doctor")
        return level * 0.00001  # 0.001% per level
    
    def get_building_cost_reduction(self) -> float:
        """
        Get building cost reduction from builder level
        
        Returns:
            Cost multiplier (0.9 = 10% cheaper)
        """
        level = self.get_level("builder")
        # Each level: -0.1% cost
        reduction = level * 0.001  # 0.1% per level
        return max(0.1, 1.0 - reduction)  # Cap at 90% reduction
    
    def get_all_levels(self) -> Dict[str, int]:
        """Get all job levels for display"""
        return {k: int(v) for k, v in self.job_levels.copy().items()}
    
    def to_dict(self) -> Dict:
        """Export for saving"""
        return {
            "job_xp": self.job_xp.copy(),
            "job_levels": self.job_levels.copy(),
        }
    
    def from_dict(self, data: Dict):
        """Import from save"""
        self.job_xp = data.get("job_xp", {key: 0 for key in self.job_xp.keys()})
        self.job_levels = data.get("job_levels", {key: 1 for key in self.job_levels.keys()})

