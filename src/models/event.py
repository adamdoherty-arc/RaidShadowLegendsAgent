from enum import Enum
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class EventType(str, Enum):
    # Dungeons
    DRAGON = "dragon"
    ICE_GOLEM = "ice-golem"
    FIRE_KNIGHT = "fire-knight"
    SPIDER = "spider"
    MINOTAUR = "minotaur"

    # Faction Wars
    FACTION_WARS = "faction-wars"

    # Doom Tower
    DOOM_TOWER_NORMAL = "doom-tower-normal"
    DOOM_TOWER_HARD = "doom-tower-hard"

    # Clan Boss
    CLAN_BOSS = "clan-boss"

    # Hydra
    HYDRA = "hydra"

    # Arena
    ARENA_CLASSIC = "arena-classic"
    ARENA_TAG = "arena-tag"
    ARENA_LIVE = "arena-live"

    # Campaign
    CAMPAIGN = "campaign"

    # Special Events
    CHAMPION_TRAINING = "champion-training"
    ARTIFACT_ENHANCEMENT = "artifact-enhancement"
    DUNGEON_DIVERS = "dungeon-divers"
    SUMMON_RUSH = "summon-rush"
    FUSION = "fusion"


class EventRequirement(BaseModel):
    """Requirements or constraints for an event."""
    min_champions: int = 1
    max_champions: int = 5
    required_faction: Optional[str] = None
    required_affinity: Optional[str] = None
    min_power: Optional[int] = None
    banned_champions: list[str] = []


class Event(BaseModel):
    """Represents a game event or content type."""
    id: str
    name: str
    event_type: EventType
    description: str = ""

    # Event timing
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    # Requirements
    requirements: EventRequirement = EventRequirement()

    # Difficulty level (e.g., dragon-20, dragon-25)
    difficulty: Optional[int] = None

    # Strategy notes
    recommended_roles: list[str] = []
    strategy_notes: str = ""

    class Config:
        use_enum_values = True

    @property
    def is_active(self) -> bool:
        """Check if event is currently active."""
        if not self.start_time or not self.end_time:
            return True  # Permanent content
        now = datetime.now()
        return self.start_time <= now <= self.end_time
