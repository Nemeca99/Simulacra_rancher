"""
RESEARCH & TECH TREE SYSTEM
Phase A: Discovery-gated, sacrificial-input research with 24-hour base timer

Core Mechanics:
- Research requires discovered items (discovery-gated unlocks)
- Research costs cycles + sacrificial items (one-time cost)
- Base 24-hour research timer (all techs)
- Rarity-based speedup (higher rarity items reduce time/cost)
- Unlocks permanent upgrades (base stats, gathering bonuses, new buildings)
- Tech tree with prerequisites
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Set
from enum import Enum
import random


class TechCategory(Enum):
    """Types of research"""
    BASE_STATS = "base_stats"        # Permanent stat increases (prestige!)
    GATHERING = "gathering"          # Production bonuses
    COMBAT = "combat"                # Combat improvements
    BUILDINGS = "buildings"          # New structures
    CRAFTING = "crafting"            # New recipes
    BREEDING = "breeding"            # Breeding improvements
    AUTOMATION = "automation"        # Quality of life
    SUPPLY = "supply"                # Supply cap upgrades


class DiscoveryTracker:
    """
    Pure data object to track discovered items
    Lightweight, isolated, no coupling to other systems
    Phase B/C/D depend on this being reliable and tiny
    """
    def __init__(self):
        # Discovered items by type
        self.discovered_drones: Set[str] = set()  # "small", "medium", "large"
        self.discovered_limbs: Set[str] = set()  # "head", "torso", "arms", "legs"
        self.discovered_overclocks: Set[str] = set()  # "common", "uncommon", "rare", "epic", "legendary"
        self.discovered_enchantments: Set[str] = set()  # Enchantment type values
    
    def mark_discovered(self, item_type: str, item_id: str):
        """Mark item as discovered (pure data operation - just adds to set)"""
        if item_type == "drone":
            self.discovered_drones.add(item_id)
        elif item_type == "limb":
            self.discovered_limbs.add(item_id)
        elif item_type == "overclock":
            self.discovered_overclocks.add(item_id)
        elif item_type == "enchantment":
            self.discovered_enchantments.add(item_id)
    
    def is_discovered(self, item_type: str, item_id: str) -> bool:
        """Check if item is discovered (pure data operation - just set lookup)"""
        if item_type == "drone":
            return item_id in self.discovered_drones
        elif item_type == "limb":
            return item_id in self.discovered_limbs
        elif item_type == "overclock":
            return item_id in self.discovered_overclocks
        elif item_type == "enchantment":
            return item_id in self.discovered_enchantments
        return False
    
    def get_discoveries(self) -> Dict:
        """Get all discoveries for save/load (pure data operation - just dict conversion)"""
        return {
            "drones": list(self.discovered_drones),
            "limbs": list(self.discovered_limbs),
            "overclocks": list(self.discovered_overclocks),
            "enchantments": list(self.discovered_enchantments)
        }
    
    def from_dict(self, data: Dict):
        """Load discoveries from save data"""
        self.discovered_drones = set(data.get("drones", []))
        self.discovered_limbs = set(data.get("limbs", []))
        self.discovered_overclocks = set(data.get("overclocks", []))
        self.discovered_enchantments = set(data.get("enchantments", []))


class ResearchSpeedup:
    """
    Calculate rarity-based time/cost reduction with diminishing returns
    
    Rarity tiers: Normal=1%, Uncommon=2%, Rare=3%, Epic=4%, Unique=5%
    Diminishing returns: reduction = base_reduction + (base_reduction * 0.5 * (slot_index - 1))
    """
    RARITY_REDUCTIONS = {
        "normal": 0.01,      # 1%
        "uncommon": 0.02,    # 2%
        "rare": 0.03,        # 3%
        "epic": 0.04,        # 4%
        "unique": 0.05       # 5%
    }
    
    @staticmethod
    def get_rarity_reduction(rarity: str) -> float:
        """Get base reduction percentage for a rarity tier"""
        return ResearchSpeedup.RARITY_REDUCTIONS.get(rarity.lower(), 0.0)
    
    @staticmethod
    def calculate_speedup(sacrificed_items: List[Dict]) -> Dict[str, float]:
        """
        Calculate time/cost reduction based on sacrificed item rarities
        
        Args:
            sacrificed_items: List of dicts with "rarity" key
                Example: [{"rarity": "unique"}, {"rarity": "rare"}]
        
        Returns:
            {"time_reduction": 0.125, "cost_reduction": 0.125}
            (reductions as decimals, e.g., 0.125 = 12.5%)
        """
        if not sacrificed_items:
            return {"time_reduction": 0.0, "cost_reduction": 0.0}
        
        total_reduction = 0.0
        for slot_index, item in enumerate(sacrificed_items, start=1):
            base_reduction = ResearchSpeedup.get_rarity_reduction(item.get("rarity", "normal"))
            
            # Diminishing returns formula
            if slot_index == 1:
                slot_reduction = base_reduction
            else:
                slot_reduction = base_reduction + (base_reduction * 0.5 * (slot_index - 1))
            
            total_reduction += slot_reduction
        
        # Cap at 99% (never reaches 100%)
        total_reduction = min(total_reduction, 0.99)
        
        return {
            "time_reduction": total_reduction,
            "cost_reduction": total_reduction
        }
    
    @staticmethod
    def get_max_slots(research_efficiency_level: int = 0) -> int:
        """Get maximum research slots (starts at 1, Research Efficiency unlocks more)"""
        return 1 + research_efficiency_level  # Phase B: +1 slot per level


@dataclass
class Technology:
    """Represents a researchable tech"""
    id: str
    name: str
    description: str
    category: TechCategory
    
    # Costs (Phase A: one-time cost + 24-hour timer)
    base_cycles_cost: float  # One-time cycle cost (replaces cycles_per_second)
    base_research_duration: float = 86400.0  # 24 hours in seconds (replaces research_duration)
    
    # Discovery requirements (what must be discovered to unlock this tech)
    discovery_requirements: List[Dict[str, str]] = field(default_factory=list)
    # Example: [{"type": "limb", "id": "arms"}] for arms research
    # Example: [{"type": "drone", "id": "medium"}] for medium drone research
    
    # Sacrificial inputs (items required to sacrifice)
    sacrificial_inputs: Dict[str, int] = field(default_factory=dict)
    # Keys: "drones", "medium_drones", "large_drones", "arms", "legs", "overclocks", etc.
    # Values: Quantity required
    
    # Requirements (legacy - kept for compatibility)
    prerequisites: List[str] = field(default_factory=list)  # Other tech IDs required
    required_building: Optional[str] = None
    min_drones: int = 0  # Minimum drones to unlock
    
    # Effects (what it unlocks/improves)
    effects: Dict[str, Any] = field(default_factory=dict)
    # Example effects:
    # {"base_stat": "STR", "value": 1} = All future drones +1 STR
    # {"gathering_bonus": 0.2, "resource": "cycles"} = +20% cycle harvesting
    # {"unlock_building": "advanced_farm"} = Unlocks new building
    # {"breeding_success": 0.1} = +10% breeding success
    
    # State
    researched: bool = False
    
    # Legacy fields (for backward compatibility during migration)
    cycles_per_second: float = 0.0  # Deprecated - use base_cycles_cost
    research_duration: float = 0.0  # Deprecated - use base_research_duration


@dataclass
class ActiveResearch:
    """Research currently in progress"""
    tech_id: str
    researcher_ids: List[str]  # Multiple drones can research together
    sacrificed_items: List[Dict] = field(default_factory=list)  # Items sacrificed (for speedup calculation)
    effective_duration: float = 86400.0  # Actual duration after speedup (24h base)
    effective_cost: float = 0.0  # Actual cost after speedup
    time_remaining: float = 86400.0  # Time left (replaces time_elapsed)
    cycles_spent: float = 0.0  # Cycles already spent (one-time cost)
    is_paused: bool = False
    started_at: float = 0.0  # Game time when started
    
    # Legacy fields (for backward compatibility)
    time_elapsed: float = 0.0  # Deprecated - use time_remaining


class ResearchManager:
    """Manages tech tree and active research"""
    
    def __init__(self, discovery_tracker: Optional[DiscoveryTracker] = None):
        self.tech_tree: Dict[str, Technology] = {}
        self.active_research: Optional[ActiveResearch] = None
        self.discovery_tracker: DiscoveryTracker = discovery_tracker or DiscoveryTracker()
        
        # Research speed multipliers (for researcher count - still applies)
        self.base_speed = 1.0  # 100% speed
        self.researcher_bonus = 0.5  # +50% per additional researcher
        
        # Phase B: Research Efficiency level (unlocks additional slots)
        self.research_efficiency_level: int = 0
        
        # Initialize tech tree
        self._init_tech_tree()
    
    def _init_tech_tree(self):
        """Initialize the complete tech tree"""
        
        # ===== TIER 1: BASE STAT UPGRADES (PRESTIGE SYSTEM) =====
        # Base stats: No discovery needed (always visible), sacrifice 1 drone
        # Old: 0.5 cycles/sec * 300s = 150 cycles total
        self.tech_tree["base_str_1"] = Technology(
            id="base_str_1",
            name="Genetic Enhancement: STR I",
            description="All future drones hatch with +1 STR (permanent)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=150.0,  # One-time cost (was 0.5 * 300)
            base_research_duration=86400.0,  # 24 hours
            discovery_requirements=[],  # Always visible
            sacrificial_inputs={"drones": 1},  # Sacrifice 1 small drone
            effects={"base_stat": "STR", "value": 1},
            # Legacy fields
            cycles_per_second=0.5,
            research_duration=300.0
        )
        
        self.tech_tree["base_dex_1"] = Technology(
            id="base_dex_1",
            name="Genetic Enhancement: DEX I",
            description="All future drones hatch with +1 DEX (permanent)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=150.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"base_stat": "DEX", "value": 1},
            cycles_per_second=0.5,
            research_duration=300.0
        )
        
        self.tech_tree["base_con_1"] = Technology(
            id="base_con_1",
            name="Genetic Enhancement: CON I",
            description="All future drones hatch with +1 CON (permanent)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=150.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"base_stat": "CON", "value": 1},
            cycles_per_second=0.5,
            research_duration=300.0
        )
        
        self.tech_tree["base_int_1"] = Technology(
            id="base_int_1",
            name="Genetic Enhancement: INT I",
            description="All future drones hatch with +1 INT (permanent)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=150.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"base_stat": "INT", "value": 1},
            cycles_per_second=0.5,
            research_duration=300.0
        )
        
        self.tech_tree["base_wis_1"] = Technology(
            id="base_wis_1",
            name="Genetic Enhancement: WIS I",
            description="All future drones hatch with +1 WIS (permanent)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=150.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"base_stat": "WIS", "value": 1},
            cycles_per_second=0.5,
            research_duration=300.0
        )
        
        self.tech_tree["base_cha_1"] = Technology(
            id="base_cha_1",
            name="Genetic Enhancement: CHA I",
            description="All future drones hatch with +1 CHA (permanent)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=150.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"base_stat": "CHA", "value": 1},
            cycles_per_second=0.5,
            research_duration=300.0
        )
        
        # ===== TIER 2: GATHERING OPTIMIZATION =====
        # Gathering: No discovery needed, sacrifice 1 drone
        # Old: 1.0 cycles/sec * 120s = 120 cycles total
        self.tech_tree["cycle_opt_1"] = Technology(
            id="cycle_opt_1",
            name="Cycle Harvesting Optimization",
            description="Farmers harvest cycles 20% faster",
            category=TechCategory.GATHERING,
            base_cycles_cost=120.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"gathering_bonus": 0.2, "resource": "cycles"},
            cycles_per_second=1.0,
            research_duration=120.0
        )
        
        self.tech_tree["bitcoin_mining_1"] = Technology(
            id="bitcoin_mining_1",
            name="Bitcoin Mining Optimization",
            description="Miners mine bitcoins 20% faster",
            category=TechCategory.GATHERING,
            base_cycles_cost=120.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"gathering_bonus": 0.2, "resource": "bitcoins"},
            cycles_per_second=1.0,
            research_duration=120.0
        )
        
        self.tech_tree["silicon_harvest_1"] = Technology(
            id="silicon_harvest_1",
            name="Silicon Harvesting Optimization",
            description="Lumberjacks gather silicon 20% faster",
            category=TechCategory.GATHERING,
            base_cycles_cost=120.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"gathering_bonus": 0.2, "resource": "silicon"},
            cycles_per_second=1.0,
            research_duration=120.0
        )
        
        # ===== TIER 3: ADVANCED BASE STATS =====
        # Advanced base stats: No discovery needed, sacrifice 1 drone, requires tier 1
        # Old: 2.0 cycles/sec * 600s = 1200 cycles total
        self.tech_tree["base_str_2"] = Technology(
            id="base_str_2",
            name="Genetic Enhancement: STR II",
            description="All future drones hatch with +2 STR (stacks with STR I)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=1200.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            prerequisites=["base_str_1"],
            effects={"base_stat": "STR", "value": 1},
            cycles_per_second=2.0,
            research_duration=600.0
        )
        
        self.tech_tree["base_dex_2"] = Technology(
            id="base_dex_2",
            name="Genetic Enhancement: DEX II",
            description="All future drones hatch with +2 DEX (stacks with DEX I)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=1200.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            prerequisites=["base_dex_1"],
            effects={"base_stat": "DEX", "value": 1},
            cycles_per_second=2.0,
            research_duration=600.0
        )
        
        self.tech_tree["base_con_2"] = Technology(
            id="base_con_2",
            name="Genetic Enhancement: CON II",
            description="All future drones hatch with +2 CON (stacks with CON I)",
            category=TechCategory.BASE_STATS,
            base_cycles_cost=1200.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            prerequisites=["base_con_1"],
            effects={"base_stat": "CON", "value": 1},
            cycles_per_second=2.0,
            research_duration=600.0
        )
        
        # ===== TIER 4: COMBAT UPGRADES =====
        # Combat: No discovery needed, sacrifice 2 drones
        # Old: 1.5 cycles/sec * 240s = 360 cycles total
        self.tech_tree["combat_damage_1"] = Technology(
            id="combat_damage_1",
            name="Tactical Combat Training",
            description="All drones deal +15% damage in combat",
            category=TechCategory.COMBAT,
            base_cycles_cost=360.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 2},
            effects={"combat_damage": 0.15},
            cycles_per_second=1.5,
            research_duration=240.0
        )
        
        self.tech_tree["combat_hp_1"] = Technology(
            id="combat_hp_1",
            name="Defensive Protocols",
            description="All drones gain +20% max HP",
            category=TechCategory.COMBAT,
            base_cycles_cost=360.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 2},
            effects={"hp_multiplier": 0.20},
            cycles_per_second=1.5,
            research_duration=240.0
        )
        
        # ===== TIER 5: BREEDING IMPROVEMENTS =====
        # Breeding: Requires small drones discovered, sacrifice 3 drones
        # Old: 2.0 cycles/sec * 600s = 1200 cycles total
        self.tech_tree["breeding_success_1"] = Technology(
            id="breeding_success_1",
            name="Genetic Stability",
            description="Breeding success rate +10% (flat bonus)",
            category=TechCategory.BREEDING,
            base_cycles_cost=1200.0,
            base_research_duration=86400.0,
            discovery_requirements=[{"type": "drone", "id": "small"}],  # Need small drones
            sacrificial_inputs={"drones": 3},
            min_drones=5,  # Need population
            effects={"breeding_bonus": 0.10},
            cycles_per_second=2.0,
            research_duration=600.0
        )
        
        # Old: 3.0 cycles/sec * 900s = 2700 cycles total
        self.tech_tree["breeding_preservation"] = Technology(
            id="breeding_preservation",
            name="Genetic Preservation",
            description="Failed breeding returns small alive (50% chance)",
            category=TechCategory.BREEDING,
            base_cycles_cost=2700.0,
            base_research_duration=86400.0,
            discovery_requirements=[{"type": "drone", "id": "small"}],
            sacrificial_inputs={"drones": 3},
            prerequisites=["breeding_success_1"],
            effects={"breeding_preservation": 0.50},
            cycles_per_second=3.0,
            research_duration=900.0
        )
        
        # ===== TIER 6: BUILDING UNLOCKS =====
        # Buildings: No discovery needed, sacrifice 1 drone
        # Old: 2.0 cycles/sec * 480s = 960 cycles total
        self.tech_tree["advanced_farm"] = Technology(
            id="advanced_farm",
            name="Advanced Farm Technology",
            description="Unlocks Advanced Farm (2x efficiency, higher cost)",
            category=TechCategory.BUILDINGS,
            base_cycles_cost=960.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            prerequisites=["cycle_opt_1"],
            effects={"unlock_building": "advanced_farm"},
            cycles_per_second=2.0,
            research_duration=480.0
        )
        
        # ===== TIER 7: AUTOMATION =====
        # Automation: No discovery needed, sacrifice 1 drone
        # Old: 1.0 cycles/sec * 180s = 180 cycles total
        self.tech_tree["auto_assign"] = Technology(
            id="auto_assign",
            name="Job Automation",
            description="Auto-assign new drones to jobs based on needs",
            category=TechCategory.AUTOMATION,
            base_cycles_cost=180.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"unlock_feature": "auto_assign"},
            cycles_per_second=1.0,
            research_duration=180.0
        )
        
        # Old: 1.5 cycles/sec * 300s = 450 cycles total
        self.tech_tree["smart_broker"] = Technology(
            id="smart_broker",
            name="Smart Data Brokers",
            description="Data Brokers provide +7% efficiency (up from 5%)",
            category=TechCategory.AUTOMATION,
            base_cycles_cost=450.0,
            base_research_duration=86400.0,
            discovery_requirements=[],
            sacrificial_inputs={"drones": 1},
            effects={"broker_efficiency": 0.07},
            cycles_per_second=1.5,
            research_duration=300.0
        )
        
        # ===== TIER 8: RESEARCH EFFICIENCY (META-PRESTIGE) =====
        # Research Efficiency: Unlocks additional research slots
        # Requires: All other research categories must have at least one tech available
        # Duration: 7 days (604800 seconds)
        # Cost: Requires "one of everything" as sacrificial input
        # Each level unlocks +1 research slot
        self.tech_tree["research_efficiency_1"] = Technology(
            id="research_efficiency_1",
            name="Research Efficiency I",
            description="Unlocks 1 additional research slot (2 total). Makes all research faster and cheaper.",
            category=TechCategory.AUTOMATION,
            base_cycles_cost=5000.0,  # High cost (meta-prestige)
            base_research_duration=604800.0,  # 7 days
            discovery_requirements=[],  # Visible once all other categories have at least one tech
            sacrificial_inputs={
                "drones": 1,
                "medium_drones": 1,
                "large_drones": 1,
                "arms": 1,
                "legs": 1,
                "overclocks": 1
            },
            effects={"research_efficiency": 1},  # +1 slot
            cycles_per_second=0.0,
            research_duration=0.0
        )
        
        # Additional Research Efficiency levels (2, 3, 4, etc.)
        # Each requires the previous level
        for level in range(2, 6):  # Levels 2-5 for now (can expand)
            prev_level = level - 1
            self.tech_tree[f"research_efficiency_{level}"] = Technology(
                id=f"research_efficiency_{level}",
                name=f"Research Efficiency {level}",
                description=f"Unlocks 1 additional research slot ({level + 1} total). Makes all research faster and cheaper.",
                category=TechCategory.AUTOMATION,
                base_cycles_cost=5000.0 * level,  # Scaling cost
                base_research_duration=604800.0,  # 7 days
                discovery_requirements=[],
                sacrificial_inputs={
                    "drones": 1,
                    "medium_drones": 1,
                    "large_drones": 1,
                    "arms": 1,
                    "legs": 1,
                    "overclocks": 1
                },
                prerequisites=[f"research_efficiency_{prev_level}"],
                effects={"research_efficiency": 1},  # +1 slot
                cycles_per_second=0.0,
                research_duration=0.0
            )
        
        # ===== TIER 9: SALVAGE RESEARCH (Phase C) =====
        # Salvage Research: Unlocks after first Research Efficiency level
        # Allows manual conversion of graveyard items to resources
        # Duration: 24 hours
        # Cost: Consumes items from graveyard (no cycle cost, just time + graveyard items)
        self.tech_tree["salvage_research"] = Technology(
            id="salvage_research",
            name="Salvage Research",
            description="Unlocks ability to salvage items from graveyard for resources. Manual conversion: 24-hour timer, consumes graveyard items, converts to cycles/bitcoins/silicon.",
            category=TechCategory.AUTOMATION,
            base_cycles_cost=0.0,  # No cycle cost - uses graveyard items
            base_research_duration=86400.0,  # 24 hours
            discovery_requirements=[],
            sacrificial_inputs={},  # No sacrifices needed - just time
            prerequisites=["research_efficiency_1"],  # Requires first Research Efficiency
            effects={"unlock_feature": "salvage_research"},
            cycles_per_second=0.0,
            research_duration=0.0
        )
        
        # ===== TIER 10: SUPPLY CAP UPGRADES =====
        # Supply cap research - scales in cost
        # Cheap early (up to ~50 cap), then harder scaling
        # Each upgrade increases cap by 1, max 1000
        # We'll create multiple techs, each with increasing cost
        # Supply: No discovery needed, sacrifice 1 drone (scaling cost)
        for i in range(980):  # 20 to 1000 = 980 upgrades
            level = i + 1  # 1 to 980
            current_cap = 20 + i  # Cap after this research (21 to 1000)
            
            # Calculate cost scaling (convert to one-time cost)
            # Cheap up to ~50 (level 1-30), then exponential scaling
            if level <= 30:  # Cap 20-50: cheap
                cycles_per_sec = 0.5 + (level * 0.05)  # 0.5 to 2.0 cycles/sec
                duration = 120.0 + (level * 4.0)  # 2-3 minutes
            elif level <= 100:  # Cap 50-100: moderate
                cycles_per_sec = 2.0 + ((level - 30) * 0.1)  # 2.0 to 9.0 cycles/sec
                duration = 240.0 + ((level - 30) * 6.0)  # 4-7 minutes
            elif level <= 300:  # Cap 100-300: expensive
                cycles_per_sec = 9.0 + ((level - 100) * 0.15)  # 9.0 to 39.0 cycles/sec
                duration = 600.0 + ((level - 100) * 10.0)  # 10-30 minutes
            else:  # Cap 300-1000: very expensive
                cycles_per_sec = 39.0 + ((level - 300) * 0.25)  # 39.0 to 214.0 cycles/sec
                duration = 1800.0 + ((level - 300) * 15.0)  # 30-120 minutes
            
            # Convert to one-time cost
            base_cycles_cost = cycles_per_sec * duration
            
            tech_id = f"supply_cap_{level}"
            prev_tech_id = f"supply_cap_{level - 1}" if level > 1 else None
            
            prerequisites = [prev_tech_id] if prev_tech_id else []
            
            self.tech_tree[tech_id] = Technology(
                id=tech_id,
                name=f"Supply Expansion {level}",
                description=f"Increase maximum drone supply cap by 1 (to {current_cap + 1})",
                category=TechCategory.SUPPLY,
                base_cycles_cost=base_cycles_cost,
                base_research_duration=86400.0,  # 24 hours
                discovery_requirements=[],
                sacrificial_inputs={"drones": 1},
                prerequisites=prerequisites,
                effects={"supply_cap": 1},  # Increase by 1
                # Legacy fields
                cycles_per_second=cycles_per_sec,
                research_duration=duration
            )
    
    def is_research_visible(self, tech_id: str) -> bool:
        """
        Check if tech should be shown (discovery-gated)
        
        Phase B: Research Efficiency requires all other categories to have at least one tech available
        
        Returns:
            True if tech should be visible to player
        """
        if tech_id not in self.tech_tree:
            return False
        
        tech = self.tech_tree[tech_id]
        
        # Phase B: Research Efficiency visibility check
        if tech_id.startswith("research_efficiency_"):
            # Only visible if all other categories have at least one visible tech
            categories_with_visible = set()
            for other_tech_id, other_tech in self.tech_tree.items():
                if other_tech_id.startswith("research_efficiency_"):
                    continue  # Skip Research Efficiency techs themselves
                if other_tech.category != TechCategory.SUPPLY:  # Skip supply cap (too many)
                    # Check if this tech is visible (discovery + prerequisites)
                    if self._check_tech_visibility_basic(other_tech_id):
                        categories_with_visible.add(other_tech.category)
            
            # Need at least one tech from each major category
            required_categories = {
                TechCategory.BASE_STATS,
                TechCategory.GATHERING,
                TechCategory.COMBAT,
                TechCategory.BUILDINGS,
                TechCategory.BREEDING,
                TechCategory.AUTOMATION
            }
            
            if not required_categories.issubset(categories_with_visible):
                return False
        
        # Check discovery requirements
        for req in tech.discovery_requirements:
            item_type = req.get("type")
            item_id = req.get("id")
            if not self.discovery_tracker.is_discovered(item_type, item_id):
                return False
        
        return True
    
    def _check_tech_visibility_basic(self, tech_id: str) -> bool:
        """Basic visibility check (discovery + prerequisites, no Research Efficiency check)"""
        if tech_id not in self.tech_tree:
            return False
        
        tech = self.tech_tree[tech_id]
        
        # Check discovery requirements
        for req in tech.discovery_requirements:
            item_type = req.get("type")
            item_id = req.get("id")
            if not self.discovery_tracker.is_discovered(item_type, item_id):
                return False
        
        # Check prerequisites
        for prereq_id in tech.prerequisites:
            prereq = self.tech_tree.get(prereq_id)
            if not prereq or not prereq.researched:
                return False
        
        return True
    
    def can_afford_research(self, tech_id: str, available_items: Dict) -> tuple[bool, str]:
        """
        Check if player can afford research (has required sacrifices)
        
        Args:
            tech_id: Technology to check
            available_items: Dict of available items
                Example: {"drones": 5, "medium_drones": 2, "arms": 3, ...}
        
        Returns:
            (can_afford, reason) tuple
        """
        if tech_id not in self.tech_tree:
            return (False, "Tech not found")
        
        tech = self.tech_tree[tech_id]
        
        # Check sacrificial inputs
        for item_type, required_qty in tech.sacrificial_inputs.items():
            available_qty = available_items.get(item_type, 0)
            if available_qty < required_qty:
                return (False, f"Need {required_qty} {item_type} (have {available_qty})")
        
        return (True, "")
    
    def can_research(self, tech_id: str, current_drones: int) -> tuple[bool, str]:
        """
        Check if tech can be researched (includes visibility, prerequisites, sacrifices)
        
        Returns:
            (can_research, reason) tuple
        """
        if tech_id not in self.tech_tree:
            return (False, "Tech not found")
        
        tech = self.tech_tree[tech_id]
        
        if tech.researched:
            return (False, "Already researched")
        
        if self.active_research and not self.active_research.is_paused:
            return (False, "Already researching something else")
        
        # Check if visible (discovery-gated)
        if not self.is_research_visible(tech_id):
            return (False, "Not yet discovered")
        
        # Check prerequisites
        for prereq_id in tech.prerequisites:
            prereq = self.tech_tree.get(prereq_id)
            if not prereq or not prereq.researched:
                return (False, f"Requires: {prereq.name if prereq else prereq_id}")
        
        # Check drone count
        if current_drones < tech.min_drones:
            return (False, f"Requires {tech.min_drones} drones (have {current_drones})")
        
        return (True, "")
    
    def start_research(self, tech_id: str, researcher_ids: List[str], sacrificed_items: List[Dict], 
                      game_time: float, available_items: Optional[Dict] = None) -> tuple[bool, str]:
        """
        Start researching a technology
        
        Args:
            tech_id: Technology to research
            researcher_ids: Drone IDs assigned to research
            sacrificed_items: List of items being sacrificed (with rarity info)
                Example: [{"type": "drone", "rarity": "normal"}, {"type": "arms", "rarity": "rare"}]
            game_time: Current game time
            available_items: Dict of available items (for validation)
        
        Returns:
            (success, message) tuple
        """
        if tech_id not in self.tech_tree:
            return (False, "Tech not found")
        
        tech = self.tech_tree[tech_id]
        
        if tech.researched:
            return (False, "Already researched")
        
        if self.active_research and not self.active_research.is_paused:
            return (False, "Already researching something else")
        
        # Validate sacrifices match requirements
        if available_items:
            can_afford, reason = self.can_afford_research(tech_id, available_items)
            if not can_afford:
                return (False, reason)
        
        # Calculate speedup from sacrificed items
        speedup = ResearchSpeedup.calculate_speedup(sacrificed_items)
        time_reduction = speedup["time_reduction"]
        cost_reduction = speedup["cost_reduction"]
        
        # Calculate effective duration and cost
        effective_duration = tech.base_research_duration * (1.0 - time_reduction)
        effective_cost = tech.base_cycles_cost * (1.0 - cost_reduction)
        
        # Start research
        self.active_research = ActiveResearch(
            tech_id=tech_id,
            researcher_ids=researcher_ids.copy(),
            sacrificed_items=sacrificed_items.copy(),
            effective_duration=effective_duration,
            effective_cost=effective_cost,
            time_remaining=effective_duration,
            cycles_spent=0.0,
            is_paused=False,
            started_at=game_time,
            # Legacy fields
            time_elapsed=0.0
        )
        
        return (True, f"Research started: {tech.name}")
    
    def pause_research(self):
        """Pause active research (stops cycle consumption)"""
        if self.active_research:
            self.active_research.is_paused = True
    
    def resume_research(self):
        """Resume paused research"""
        if self.active_research:
            self.active_research.is_paused = False
    
    def cancel_research(self):
        """Cancel active research (lose all progress)"""
        self.active_research = None
    
    def update_research(self, delta_time: float, cycles_available: float, 
                       lab_bonus: float = 0.0, researchers: Optional[List[Any]] = None,
                       pulse_speed_mult: float = 1.0, pulse_cost_mult: float = 1.0) -> tuple[float, Optional[str]]:
        """
        Update active research progress (Phase A: one-time cost + 24-hour timer)
        
        Args:
            delta_time: Time since last update
            cycles_available: Current cycle pool
            lab_bonus: Bonus from Lab buildings (reduces cost) - applied at start
            researchers: List of researcher drones (for INT bonus and speed)
            pulse_speed_mult: Pulse modifier for research speed (IDLE = 1.3)
            pulse_cost_mult: Pulse modifier for research cost (IDLE = 0.7, THROTTLE = 2.0) - applied at start
        
        Returns:
            (cycles_consumed, completed_tech_id) tuple
        """
        if not self.active_research or self.active_research.is_paused:
            return (0.0, None)
        
        tech = self.tech_tree.get(self.active_research.tech_id)
        if not tech:
            return (0.0, None)
        
        # Phase A: One-time cost system
        # If cycles haven't been spent yet, deduct them now
        if self.active_research.cycles_spent == 0.0:
            # Apply lab bonus and pulse cost multiplier
            cost_mult = (1.0 - lab_bonus) * pulse_cost_mult
            effective_cost = self.active_research.effective_cost * cost_mult
            
            # Check if can afford
            if cycles_available < effective_cost:
                # Not enough cycles - research pauses automatically
                self.active_research.is_paused = True
                return (0.0, None)
            
            # Consume cycles (one-time cost)
            self.active_research.cycles_spent = effective_cost
        
        # Calculate research speed
        # Base speed + bonus per additional researcher
        num_researchers = len(self.active_research.researcher_ids)
        speed_mult = self.base_speed + ((num_researchers - 1) * self.researcher_bonus)
        
        # INT bonus: +0.001% research speed per INT (averaged across all researchers)
        if researchers:
            total_int = sum(r.stats.get("INT", 1) for r in researchers)
            avg_int = total_int / len(researchers) if researchers else 1
            int_bonus = 1.0 + (avg_int * 0.00001)  # 0.001% = 0.00001 multiplier
            speed_mult *= int_bonus
        
        # Pulse speed multiplier (IDLE = faster!)
        speed_mult *= pulse_speed_mult
        
        # Advance time (with speed multiplier) - use time_remaining
        self.active_research.time_remaining -= delta_time * speed_mult
        
        # Update legacy time_elapsed for backward compatibility
        self.active_research.time_elapsed = self.active_research.effective_duration - self.active_research.time_remaining
        
        # Check if complete
        if self.active_research.time_remaining <= 0.0:
            # Research complete!
            tech.researched = True
            completed_id = tech.id
            cycles_consumed = self.active_research.cycles_spent
            self.active_research = None
            return (cycles_consumed, completed_id)
        
        return (0.0, None)  # No cycles consumed this tick (already paid)
    
    def get_research_progress(self) -> Optional[Dict]:
        """Get current research progress"""
        if not self.active_research:
            return None
        
        tech = self.tech_tree.get(self.active_research.tech_id)
        if not tech:
            return None
        
        # Use effective_duration and time_remaining (Phase A)
        progress_percent = ((self.active_research.effective_duration - self.active_research.time_remaining) / 
                           self.active_research.effective_duration) * 100 if self.active_research.effective_duration > 0 else 0.0
        
        return {
            "tech_id": tech.id,
            "tech_name": tech.name,
            "progress": progress_percent,
            "time_remaining": self.active_research.time_remaining,
            "effective_duration": self.active_research.effective_duration,
            "cycles_spent": self.active_research.cycles_spent,
            "effective_cost": self.active_research.effective_cost,
            "is_paused": self.active_research.is_paused,
            "researchers": len(self.active_research.researcher_ids),
            # Legacy fields
            "time_elapsed": self.active_research.time_elapsed
        }
    
    def get_available_techs(self, current_drones: int) -> List[Technology]:
        """Get list of techs that can be researched (legacy method - includes visibility check)"""
        available = []
        
        for tech in self.tech_tree.values():
            can_research, _ = self.can_research(tech.id, current_drones)
            if can_research:
                available.append(tech)
        
        return available
    
    def get_visible_techs(self, current_drones: int) -> List[Technology]:
        """Get list of techs that are visible (discovery-gated)"""
        visible = []
        
        for tech in self.tech_tree.values():
            if self.is_research_visible(tech.id):
                visible.append(tech)
        
        return visible
    
    def get_researched_techs(self) -> List[Technology]:
        """Get list of completed research"""
        return [tech for tech in self.tech_tree.values() if tech.researched]
    
    def get_base_stat_bonuses(self) -> Dict[str, int]:
        """
        Get all base stat bonuses from research
        Used when hatching new drones
        
        Returns:
            {"STR": 2, "DEX": 1, ...}
        """
        bonuses: Dict[str, int] = {}
        
        for tech in self.tech_tree.values():
            if tech.researched and "base_stat" in tech.effects:
                stat = tech.effects["base_stat"]
                value = tech.effects["value"]
                bonuses[stat] = bonuses.get(stat, 0) + value
        
        return bonuses
    
    def get_gathering_bonus(self, resource_type: str) -> float:
        """Get gathering speed bonus for a resource"""
        total_bonus = 0.0
        
        for tech in self.tech_tree.values():
            if tech.researched and "gathering_bonus" in tech.effects:
                if tech.effects.get("resource") == resource_type:
                    total_bonus += tech.effects["gathering_bonus"]
        
        return total_bonus
    
    def get_combat_damage_bonus(self) -> float:
        """Get combat damage multiplier from research"""
        total_bonus = 0.0
        
        for tech in self.tech_tree.values():
            if tech.researched and "combat_damage" in tech.effects:
                total_bonus += tech.effects["combat_damage"]
        
        return total_bonus
    
    def get_hp_multiplier(self) -> float:
        """Get HP multiplier from research"""
        total_mult = 1.0
        
        for tech in self.tech_tree.values():
            if tech.researched and "hp_multiplier" in tech.effects:
                total_mult += tech.effects["hp_multiplier"]
        
        return total_mult
    
    def get_breeding_bonus(self) -> float:
        """Get breeding success bonus from research"""
        total_bonus = 0.0
        
        for tech in self.tech_tree.values():
            if tech.researched and "breeding_bonus" in tech.effects:
                total_bonus += tech.effects["breeding_bonus"]
        
        return total_bonus
    
    def get_broker_efficiency(self) -> float:
        """Get data broker efficiency from research"""
        base = 0.05  # Default 5%
        
        for tech in self.tech_tree.values():
            if tech.researched and "broker_efficiency" in tech.effects:
                return float(tech.effects["broker_efficiency"])  # Replaces base
        
        return base
    
    def has_unlocked(self, unlock_id: str) -> bool:
        """Check if a feature/building/recipe is unlocked"""
        for tech in self.tech_tree.values():
            if tech.researched:
                if tech.effects.get("unlock_building") == unlock_id:
                    return True
                if tech.effects.get("unlock_feature") == unlock_id:
                    return True
                if tech.effects.get("unlock_recipe") == unlock_id:
                    return True
    
        return False
    
    def get_research_stats(self) -> Dict:
        """Get research statistics"""
        total_techs = len(self.tech_tree)
        researched_count = sum(1 for t in self.tech_tree.values() if t.researched)
        
        by_category = {}
        for tech in self.tech_tree.values():
            cat = tech.category.value
            if cat not in by_category:
                by_category[cat] = {"total": 0, "researched": 0}
            by_category[cat]["total"] += 1
            if tech.researched:
                by_category[cat]["researched"] += 1
        
        # Phase B: Include Research Efficiency level
        max_slots = ResearchSpeedup.get_max_slots(self.research_efficiency_level)
        
        return {
            "total_techs": total_techs,
            "researched": researched_count,
            "completion": (researched_count / total_techs * 100) if total_techs > 0 else 0.0,
            "by_category": by_category,
            "active": self.active_research is not None,
            "research_efficiency_level": self.research_efficiency_level,
            "max_research_slots": max_slots,
        }
    
    def to_dict(self) -> Dict:
        """Export research state for saving"""
        # Save which techs have been researched
        researched_tech_ids = [tech_id for tech_id, tech in self.tech_tree.items() if tech.researched]
        
        # Save active research if any
        active = None
        if self.active_research:
            active = {
                "tech_id": self.active_research.tech_id,
                "researcher_ids": self.active_research.researcher_ids,
                "sacrificed_items": self.active_research.sacrificed_items,
                "effective_duration": self.active_research.effective_duration,
                "effective_cost": self.active_research.effective_cost,
                "time_remaining": self.active_research.time_remaining,
                "cycles_spent": self.active_research.cycles_spent,
                "is_paused": self.active_research.is_paused,
                "started_at": self.active_research.started_at,
                # Legacy fields
                "time_elapsed": self.active_research.time_elapsed,
            }
        
        return {
            "researched_tech_ids": researched_tech_ids,
            "active_research": active,
            "discoveries": self.discovery_tracker.get_discoveries(),
            "research_efficiency_level": self.research_efficiency_level,
        }
    
    def from_dict(self, data: Dict):
        """Import research state from save"""
        # Mark researched techs
        researched_ids = data.get("researched_tech_ids", [])
        for tech_id in researched_ids:
            if tech_id in self.tech_tree:
                self.tech_tree[tech_id].researched = True
        
        # Restore active research
        active_data = data.get("active_research")
        if active_data:
            self.active_research = ActiveResearch(
                tech_id=active_data["tech_id"],
                researcher_ids=active_data["researcher_ids"],
                sacrificed_items=active_data.get("sacrificed_items", []),
                effective_duration=active_data.get("effective_duration", 86400.0),
                effective_cost=active_data.get("effective_cost", 0.0),
                time_remaining=active_data.get("time_remaining", active_data.get("effective_duration", 86400.0)),
                cycles_spent=active_data.get("cycles_spent", 0.0),
                is_paused=active_data.get("is_paused", False),
                started_at=active_data.get("started_at", 0.0),
                # Legacy fields
                time_elapsed=active_data.get("time_elapsed", 0.0),
            )
        
        # Restore discoveries
        discoveries_data = data.get("discoveries")
        if discoveries_data:
            self.discovery_tracker.from_dict(discoveries_data)
        
        # Phase B: Restore Research Efficiency level
        self.research_efficiency_level = data.get("research_efficiency_level", 0)
