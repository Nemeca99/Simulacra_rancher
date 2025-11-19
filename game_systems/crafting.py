"""
CRAFTING SYSTEM
Smiths forge new limbs using bitcoins and silicon.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import random

from .equipment import (
    ItemTier,
    Limb,
    LimbStats,
    DroneSize,
    LIMB_HP,
)
from .resources import ResourceType


@dataclass(frozen=True)
class CraftRecipe:
    """Definition of a craftable limb."""

    id: str
    name: str
    limb_type: str  # head, torso, arms, legs
    size: DroneSize
    tier: ItemTier
    base_duration: float  # seconds
    bitcoins: float
    silicon: float
    xp_reward: float


@dataclass
class ActiveCraft:
    """A craft currently in progress."""

    recipe: CraftRecipe
    time_remaining: float


class CraftingManager:
    """
    Manages the smith crafting queue and inventory of completed limbs.
    """

    def __init__(self):
        self.recipes: Dict[str, CraftRecipe] = self._build_recipes()
        self.queue: List[ActiveCraft] = []
        self.completed_items: List[Limb] = []
        self.max_queue_base: int = 2

    # ---------------------------------------------------------------------
    # Recipe initialisation
    # ---------------------------------------------------------------------
    def _build_recipes(self) -> Dict[str, CraftRecipe]:
        recipes: List[CraftRecipe] = [
            CraftRecipe(
                id="medium_head",
                name="Medium Head",
                limb_type="head",
                size=DroneSize.MEDIUM,
                tier=ItemTier.STANDARD,
                base_duration=180.0,
                bitcoins=20.0,
                silicon=15.0,
                xp_reward=40.0,
            ),
            CraftRecipe(
                id="medium_torso",
                name="Medium Torso",
                limb_type="torso",
                size=DroneSize.MEDIUM,
                tier=ItemTier.STANDARD,
                base_duration=210.0,
                bitcoins=25.0,
                silicon=20.0,
                xp_reward=45.0,
            ),
            CraftRecipe(
                id="medium_arms",
                name="Medium Arms",
                limb_type="arms",
                size=DroneSize.MEDIUM,
                tier=ItemTier.STANDARD,
                base_duration=180.0,
                bitcoins=22.0,
                silicon=18.0,
                xp_reward=42.0,
            ),
            CraftRecipe(
                id="large_head",
                name="Large Head",
                limb_type="head",
                size=DroneSize.LARGE,
                tier=ItemTier.ADVANCED,
                base_duration=300.0,
                bitcoins=40.0,
                silicon=30.0,
                xp_reward=70.0,
            ),
            CraftRecipe(
                id="large_torso",
                name="Large Torso",
                limb_type="torso",
                size=DroneSize.LARGE,
                tier=ItemTier.ADVANCED,
                base_duration=360.0,
                bitcoins=50.0,
                silicon=35.0,
                xp_reward=80.0,
            ),
            CraftRecipe(
                id="large_arms",
                name="Large Arms",
                limb_type="arms",
                size=DroneSize.LARGE,
                tier=ItemTier.ADVANCED,
                base_duration=320.0,
                bitcoins=45.0,
                silicon=30.0,
                xp_reward=75.0,
            ),
            CraftRecipe(
                id="large_legs",
                name="Large Legs",
                limb_type="legs",
                size=DroneSize.LARGE,
                tier=ItemTier.ADVANCED,
                base_duration=360.0,
                bitcoins=55.0,
                silicon=40.0,
                xp_reward=85.0,
            ),
        ]
        return {recipe.id: recipe for recipe in recipes}

    # ---------------------------------------------------------------------
    # Queue control
    # ---------------------------------------------------------------------
    def can_craft(self, smith_count: int) -> bool:
        """Check if queue has capacity for another craft."""
        limit = self.max_queue_base + max(0, smith_count - 1)
        return len(self.queue) < limit

    def start_craft(
        self,
        recipe_id: str,
        smith_count: int,
        smith_level: int,
        resource_manager,
    ) -> Tuple[bool, str]:
        """
        Attempt to start crafting a recipe.

        Returns:
            (success, message)
        """
        recipe = self.recipes.get(recipe_id)
        if recipe is None:
            return False, f"Unknown recipe '{recipe_id}'."

        if smith_count <= 0:
            return False, "No smiths assigned. Assign at least one smith before crafting."

        if not self.can_craft(smith_count):
            return False, "Crafting queue is full."

        # Check resources
        if resource_manager.get_resource(ResourceType.BITCOINS) < recipe.bitcoins:
            return False, "Not enough bitcoins."
        if resource_manager.get_resource(ResourceType.SILICON) < recipe.silicon:
            return False, "Not enough silicon."

        # Spend resources
        resource_manager.spend_resource(ResourceType.BITCOINS, recipe.bitcoins)
        resource_manager.spend_resource(ResourceType.SILICON, recipe.silicon)

        duration = self._effective_duration(recipe, smith_count, smith_level)
        self.queue.append(ActiveCraft(recipe=recipe, time_remaining=duration))
        return True, f"Started crafting {recipe.name} (ETA {duration/60:.1f} min)."

    def _effective_duration(self, recipe: CraftRecipe, smith_count: int, smith_level: int) -> float:
        """
        Calculate effective craft time based on smith count and level.
        """
        smith_speed = 1.0 + 0.2 * max(0, smith_count - 1)  # +20% per additional smith
        level_speed = 1.0 + 0.02 * max(0, smith_level - 1)  # +2% per level above 1
        return recipe.base_duration / (smith_speed * level_speed)

    # ---------------------------------------------------------------------
    # Update loop
    # ---------------------------------------------------------------------
    def update(self, delta_time: float, smith_count: int, smith_level: int) -> Tuple[List[Limb], float]:
        """
        Progress the crafting queue.

        Returns:
            (completed_items, smith_xp_gained)
        """
        if smith_count <= 0 or not self.queue:
            return [], 0.0

        speed = 1.0 + 0.2 * max(0, smith_count - 1)
        speed *= 1.0 + 0.02 * max(0, smith_level - 1)

        completed: List[Limb] = []
        xp_gained = 0.0

        remaining_time = delta_time
        while self.queue and remaining_time > 0:
            active = self.queue[0]
            time_needed = active.time_remaining / speed

            if remaining_time >= time_needed:
                crafted = self._craft_limb(active.recipe, smith_level)
                self.completed_items.append(crafted)
                completed.append(crafted)
                xp_gained += active.recipe.xp_reward
                remaining_time -= time_needed
                self.queue.pop(0)
            else:
                active.time_remaining -= remaining_time * speed
                remaining_time = 0.0
                break

        return completed, xp_gained

    def _craft_limb(self, recipe: CraftRecipe, smith_level: int) -> Limb:
        """Create the final limb, applying rarity bonuses."""
        tier = recipe.tier
        tiers = [ItemTier.BASIC, ItemTier.STANDARD, ItemTier.ADVANCED, ItemTier.LEGENDARY]

        if tier in tiers:
            rarity_bonus = min(0.5, smith_level * 0.01)  # max 50%
            if random.random() < rarity_bonus:
                index = tiers.index(tier)
                if index < len(tiers) - 1:
                    tier = tiers[index + 1]

        return self._build_limb(recipe.limb_type, recipe.size, tier)

    def _build_limb(self, limb_type: str, size: DroneSize, tier: ItemTier) -> Limb:
        """Instantiate a limb matching the recipe output."""
        base_hp = LIMB_HP.get(tier, LIMB_HP[ItemTier.BASIC]).get(limb_type, 30)
        bonus_map = {
            "head": ("int_bonus", "wis_bonus"),
            "torso": ("con_bonus", "str_bonus"),
            "arms": ("str_bonus", "dex_bonus"),
            "legs": ("dex_bonus", "cha_bonus"),
        }
        bonuses = {field: 0 for field in ["str_bonus", "dex_bonus", "con_bonus", "int_bonus", "wis_bonus", "cha_bonus"]}
        primary, secondary = bonus_map.get(limb_type, ("str_bonus", "con_bonus"))
        tier_bonus = {
            ItemTier.BASIC: 0,
            ItemTier.STANDARD: 2,
            ItemTier.ADVANCED: 4,
            ItemTier.LEGENDARY: 8,
        }[tier]
        bonuses[primary] = tier_bonus
        bonuses[secondary] = tier_bonus // 2

        stats = LimbStats(
            hp=base_hp,
            str_bonus=bonuses["str_bonus"],
            dex_bonus=bonuses["dex_bonus"],
            con_bonus=bonuses["con_bonus"],
            int_bonus=bonuses["int_bonus"],
            wis_bonus=bonuses["wis_bonus"],
            cha_bonus=bonuses["cha_bonus"],
        )

        return Limb(
            name=f"{tier.value.capitalize()} {limb_type.capitalize()} ({size.value})",
            limb_type=limb_type,
            tier=tier,
            size=size,
            stats=stats,
            current_hp=base_hp,
            max_hp=base_hp,
            value=base_hp,
        )

    # ---------------------------------------------------------------------
    # Inventory & status
    # ---------------------------------------------------------------------
    def collect_completed(self) -> List[Limb]:
        items = list(self.completed_items)
        self.completed_items.clear()
        return items

    def get_queue_status(self) -> List[Dict]:
        status = []
        for idx, craft in enumerate(self.queue, start=1):
            status.append({
                "position": idx,
                "recipe_id": craft.recipe.id,
                "name": craft.recipe.name,
                "time_remaining": craft.time_remaining,
            })
        return status

    def get_completed_summary(self) -> List[Dict]:
        summary = []
        for item in self.completed_items:
            summary.append({
                "name": item.name,
                "limb_type": item.limb_type,
                "size": item.size.value,
                "tier": item.tier.value,
            })
        return summary

    def get_recipes(self) -> List[CraftRecipe]:
        return list(self.recipes.values())

    # ---------------------------------------------------------------------
    # Persistence
    # ---------------------------------------------------------------------
    def to_dict(self) -> Dict:
        return {
            "queue": [
                {"recipe_id": craft.recipe.id, "time_remaining": craft.time_remaining}
                for craft in self.queue
            ],
            "completed": [self._limb_to_dict(item) for item in self.completed_items],
        }

    def from_dict(self, data: Dict):
        self.queue.clear()
        self.completed_items.clear()
        for entry in data.get("queue", []):
            recipe = self.recipes.get(entry["recipe_id"])
            if recipe:
                self.queue.append(ActiveCraft(recipe=recipe, time_remaining=entry["time_remaining"]))
        for entry in data.get("completed", []):
            limb = self._limb_from_dict(entry)
            if limb:
                self.completed_items.append(limb)

    # ---------------------------------------------------------------------
    # Utilities
    # ---------------------------------------------------------------------
    def serialize_limb(self, limb: Limb) -> Dict:
        return self._limb_to_dict(limb)

    def deserialize_limb(self, data: Dict) -> Optional[Limb]:
        return self._limb_from_dict(data)

    def _limb_to_dict(self, limb: Limb) -> Dict:
        return {
            "name": limb.name,
            "limb_type": limb.limb_type,
            "tier": limb.tier.value,
            "size": limb.size.value,
            "current_hp": limb.current_hp,
            "max_hp": limb.max_hp,
            "value": limb.value,
            "stats": {
                "hp": limb.stats.hp,
                "str_bonus": limb.stats.str_bonus,
                "dex_bonus": limb.stats.dex_bonus,
                "con_bonus": limb.stats.con_bonus,
                "int_bonus": limb.stats.int_bonus,
                "wis_bonus": limb.stats.wis_bonus,
                "cha_bonus": limb.stats.cha_bonus,
            },
        }

    def _limb_from_dict(self, data: Dict) -> Optional[Limb]:
        try:
            tier = ItemTier(data["tier"])
            size = DroneSize(data["size"])
            stats = data.get("stats", {})
            limb_stats = LimbStats(
                hp=stats.get("hp", 0),
                str_bonus=stats.get("str_bonus", 0),
                dex_bonus=stats.get("dex_bonus", 0),
                con_bonus=stats.get("con_bonus", 0),
                int_bonus=stats.get("int_bonus", 0),
                wis_bonus=stats.get("wis_bonus", 0),
                cha_bonus=stats.get("cha_bonus", 0),
            )
            return Limb(
                name=data.get("name", "Crafted Limb"),
                limb_type=data["limb_type"],
                tier=tier,
                size=size,
                stats=limb_stats,
                current_hp=data.get("current_hp", 0),
                max_hp=data.get("max_hp", 0),
                value=data.get("value", 0),
            )
        except Exception:
            return None

