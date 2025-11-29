from pydantic import BaseModel
from typing import Optional
from .champion import Champion


class TeamSlot(BaseModel):
    """A slot in a team composition."""
    position: int  # 1-5 typically
    champion: Optional[Champion] = None
    role_requirement: Optional[str] = None  # e.g., "lead", "nuker", "support"


class Team(BaseModel):
    """A team composition for a specific purpose."""
    id: str
    name: str
    description: str = ""
    slots: list[TeamSlot] = []

    # What this team is designed for
    purpose: str = ""  # e.g., "arena", "clan-boss", "dragon-25"

    # Performance metrics
    win_rate: Optional[float] = None
    avg_time_seconds: Optional[float] = None

    @property
    def champions(self) -> list[Champion]:
        """Get all champions in this team."""
        return [slot.champion for slot in self.slots if slot.champion]

    @property
    def total_power(self) -> int:
        """Sum of all champion power ratings."""
        return sum(c.power for c in self.champions)

    @property
    def is_complete(self) -> bool:
        """Check if all slots are filled."""
        return all(slot.champion is not None for slot in self.slots)

    def get_affinities(self) -> dict[str, int]:
        """Count champions by affinity."""
        counts: dict[str, int] = {}
        for champ in self.champions:
            counts[champ.affinity] = counts.get(champ.affinity, 0) + 1
        return counts

    def get_factions(self) -> dict[str, int]:
        """Count champions by faction."""
        counts: dict[str, int] = {}
        for champ in self.champions:
            counts[champ.faction] = counts.get(champ.faction, 0) + 1
        return counts
