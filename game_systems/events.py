"""
RANDOM EVENTS SYSTEM
Good, neutral, and bad events that happen during gameplay
"""

import random
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class EventType(Enum):
    """Event categories"""
    GOOD = "good"
    NEUTRAL = "neutral"
    BAD = "bad"


@dataclass
class ActiveEvent:
    """An event that's currently affecting the game"""
    name: str
    event_type: EventType
    duration: float  # Seconds remaining
    effect_type: str  # "food_production", "ore_production", "wood_production", "all_production", "coin_bonus"
    multiplier: float  # 1.25 for good, 0.75 for bad


class EventManager:
    """Manages random events"""
    
    def __init__(self):
        self.active_events: list[ActiveEvent] = []
        self.event_chance = 0.0001  # 0.01% per tick (~10 events per phase)
        
        # Good events (+25% for 5 minutes)
        self.good_events = [
            {"name": "CPU Idle Time Detected", "effect": "cycles_production", "mult": 1.25, "duration": 300},
            {"name": "Memory Cache Hit", "effect": "bitcoins_production", "mult": 1.25, "duration": 300},
            {"name": "Bandwidth Surge", "effect": "silicon_production", "mult": 1.25, "duration": 300},
            {"name": "System Optimization Complete", "effect": "all_production", "mult": 1.25, "duration": 300},
            {"name": "Data Broker Efficiency Boost", "effect": "broker_bonus", "mult": 1.25, "duration": 300},
        ]
        
        # Neutral events (cosmetic)
        self.neutral_events = [
            "A drone tried to parse HTML as JSON. It failed.",
            "Two drones argued about big-endian vs little-endian. Both were wrong.",
            "A drone found a null pointer. It was just null.",
            "The optimizers had a meeting. Nothing was optimized.",
            "A drone encountered a NaN. Everyone stopped to debug.",
        ]
        
        # Bad events (-25% for 5 minutes)
        self.bad_events = [
            {"name": "Memory Leak Detected", "effect": "cycles_production", "mult": 0.75, "duration": 300},
            {"name": "Cache Miss Cascade", "effect": "bitcoins_production", "mult": 0.75, "duration": 300},
            {"name": "Network Congestion", "effect": "silicon_production", "mult": 0.75, "duration": 300},
            {"name": "System Under Load", "effect": "all_production", "mult": 0.75, "duration": 300},
            {"name": "Data Broker Lag", "effect": "broker_bonus", "mult": 0.75, "duration": 300},
        ]
    
    def roll_for_event(self) -> Optional[str]:
        """
        Roll for random event (5% chance)
        Returns event message or None
        """
        if random.random() > self.event_chance:
            return None
        
        # Pick category
        category_roll = random.random()
        
        if category_roll < 0.33:
            # Good event
            event = random.choice(self.good_events)
            self.active_events.append(ActiveEvent(
                name=event["name"],
                event_type=EventType.GOOD,
                duration=event["duration"],
                effect_type=event["effect"],
                multiplier=event["mult"]
            ))
            return f"[+] GOOD EVENT: {event['name']}! (+25% {event['effect'].replace('_', ' ')} for 5 min)"
        
        elif category_roll < 0.66:
            # Neutral event
            message = random.choice(self.neutral_events)
            return f"[~] {message}"
        
        else:
            # Bad event
            event = random.choice(self.bad_events)
            self.active_events.append(ActiveEvent(
                name=event["name"],
                event_type=EventType.BAD,
                duration=event["duration"],
                effect_type=event["effect"],
                multiplier=event["mult"]
            ))
            return f"[-] BAD EVENT: {event['name']}! (-25% {event['effect'].replace('_', ' ')} for 5 min)"
    
    def update_events(self, delta_time: float):
        """Update active events, remove expired ones"""
        for event in self.active_events[:]:
            event.duration -= delta_time
            if event.duration <= 0:
                self.active_events.remove(event)
    
    def get_production_multiplier(self, resource_type: str) -> float:
        """
        Get combined multiplier for a resource type
        Multiple events stack additively
        """
        multiplier = 1.0
        
        for event in self.active_events:
            if event.effect_type == f"{resource_type}_production" or event.effect_type == "all_production":
                # Stack additively: +25% and +25% = +50% total
                bonus = event.multiplier - 1.0
                multiplier += bonus
        
        return multiplier
    
    def get_broker_multiplier(self) -> float:
        """Get data broker efficiency multiplier from events"""
        multiplier = 1.0
        
        for event in self.active_events:
            if event.effect_type == "broker_bonus":
                bonus = event.multiplier - 1.0
                multiplier += bonus
        
        return multiplier

