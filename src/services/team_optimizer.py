"""
Team optimization engine for finding the best champion combinations.
"""

from typing import Optional
from itertools import combinations
from ..models import Champion, Team, TeamSlot, Event, EventType


class TeamOptimizer:
    """Finds optimal team compositions for different content."""

    # Role definitions based on champion capabilities
    ROLE_PRIORITIES = {
        EventType.DRAGON: ["debuffer", "nuker", "support", "cleanser"],
        EventType.SPIDER: ["hp_burn", "tank", "nuker", "support"],
        EventType.FIRE_KNIGHT: ["multi_hit", "turn_meter", "nuker"],
        EventType.ICE_GOLEM: ["reviver", "cleanser", "nuker", "support"],
        EventType.CLAN_BOSS: ["counter_attack", "debuffer", "support", "nuker"],
        EventType.ARENA_CLASSIC: ["speed_lead", "nuker", "buffer", "control"],
        EventType.HYDRA: ["debuffer", "cleanser", "nuker", "tank"],
    }

    # Affinity advantages
    AFFINITY_ADVANTAGE = {
        "magic": "spirit",    # Magic beats Spirit
        "spirit": "force",    # Spirit beats Force
        "force": "magic",     # Force beats Magic
        "void": None,         # Void has no advantage/disadvantage
    }

    def __init__(self, champions: list[Champion]):
        self.champions = champions
        self._indexed_by_faction: dict[str, list[Champion]] = {}
        self._indexed_by_affinity: dict[str, list[Champion]] = {}
        self._index_champions()

    def _index_champions(self):
        """Index champions for faster lookups."""
        for champ in self.champions:
            # By faction
            if champ.faction not in self._indexed_by_faction:
                self._indexed_by_faction[champ.faction] = []
            self._indexed_by_faction[champ.faction].append(champ)

            # By affinity
            if champ.affinity not in self._indexed_by_affinity:
                self._indexed_by_affinity[champ.affinity] = []
            self._indexed_by_affinity[champ.affinity].append(champ)

    def suggest_team(
        self,
        event: Event,
        team_size: int = 5,
        exclude_champions: Optional[list[str]] = None,
    ) -> Team:
        """
        Suggest the best team for a given event.

        Args:
            event: The event to build a team for
            team_size: Number of champions (default 5)
            exclude_champions: Champion IDs to exclude

        Returns:
            Suggested Team composition
        """
        exclude_ids = set(exclude_champions or [])
        available = [c for c in self.champions if c.id not in exclude_ids]

        # Apply faction filter if required
        if event.requirements.required_faction:
            available = self._indexed_by_faction.get(
                event.requirements.required_faction, []
            )

        # Apply affinity filter if required
        if event.requirements.required_affinity:
            available = [
                c for c in available
                if c.affinity == event.requirements.required_affinity
            ]

        # Score and rank champions for this event
        scored = [(c, self._score_for_event(c, event)) for c in available]
        scored.sort(key=lambda x: x[1], reverse=True)

        # Build team with top champions
        selected = [c for c, _ in scored[:team_size]]

        slots = [
            TeamSlot(position=i + 1, champion=champ)
            for i, champ in enumerate(selected)
        ]

        return Team(
            id=f"suggested-{event.event_type}",
            name=f"Suggested {event.name} Team",
            purpose=event.event_type,
            slots=slots,
        )

    def _score_for_event(self, champion: Champion, event: Event) -> float:
        """Score a champion's suitability for an event."""
        score = 0.0

        # Base power contribution
        score += champion.power * 0.01

        # Rarity bonus
        rarity_bonus = {
            "legendary": 50,
            "epic": 30,
            "rare": 15,
            "uncommon": 5,
            "common": 0,
        }
        score += rarity_bonus.get(champion.rarity, 0)

        # Level and rank bonus
        score += champion.level * 0.5
        score += champion.rank * 10

        # Role match bonus
        if event.event_type in self.ROLE_PRIORITIES:
            priorities = self.ROLE_PRIORITIES[event.event_type]
            for i, role in enumerate(priorities):
                if role in champion.roles:
                    score += (len(priorities) - i) * 20

        return score

    def find_best_combinations(
        self,
        event: Event,
        team_size: int = 5,
        top_n: int = 5,
    ) -> list[Team]:
        """
        Find the top N best team combinations for an event.

        This uses combinatorial analysis to evaluate multiple team compositions.
        """
        # Get top candidates (limit to prevent explosion)
        available = self.champions[:20]  # Top 20 by power

        best_teams: list[tuple[float, Team]] = []

        # Evaluate combinations
        for combo in combinations(available, min(team_size, len(available))):
            team_score = self._evaluate_team_synergy(list(combo), event)

            slots = [
                TeamSlot(position=i + 1, champion=c)
                for i, c in enumerate(combo)
            ]

            team = Team(
                id=f"combo-{len(best_teams)}",
                name=f"Option {len(best_teams) + 1}",
                purpose=event.event_type,
                slots=slots,
            )

            best_teams.append((team_score, team))

        # Sort by score and return top N
        best_teams.sort(key=lambda x: x[0], reverse=True)
        return [team for _, team in best_teams[:top_n]]

    def _evaluate_team_synergy(
        self,
        champions: list[Champion],
        event: Event,
    ) -> float:
        """Evaluate how well a team composition works together."""
        score = 0.0

        # Sum individual scores
        for champ in champions:
            score += self._score_for_event(champ, event)

        # Affinity diversity bonus (avoid weak affinity matchups)
        affinities = set(c.affinity for c in champions)
        if len(affinities) >= 3:
            score += 25  # Diverse team bonus

        # Faction synergy (same faction gives bonuses in some content)
        factions = [c.faction for c in champions]
        faction_counts = {f: factions.count(f) for f in set(factions)}
        max_same_faction = max(faction_counts.values())
        if max_same_faction >= 3:
            score += 20  # Faction synergy bonus

        # Role coverage bonus
        if event.event_type in self.ROLE_PRIORITIES:
            needed_roles = set(self.ROLE_PRIORITIES[event.event_type])
            team_roles = set()
            for c in champions:
                team_roles.update(c.roles)

            coverage = len(needed_roles & team_roles) / len(needed_roles)
            score += coverage * 50

        return score

    def suggest_faction_wars_teams(self) -> dict[str, Team]:
        """Suggest teams for each faction in Faction Wars."""
        teams = {}

        for faction, champs in self._indexed_by_faction.items():
            if len(champs) < 5:
                continue

            # Sort by power and take top 5
            sorted_champs = sorted(champs, key=lambda c: c.power, reverse=True)
            selected = sorted_champs[:5]

            slots = [
                TeamSlot(position=i + 1, champion=c)
                for i, c in enumerate(selected)
            ]

            teams[faction] = Team(
                id=f"fw-{faction}",
                name=f"{faction.replace('-', ' ').title()} FW Team",
                purpose="faction-wars",
                slots=slots,
            )

        return teams
