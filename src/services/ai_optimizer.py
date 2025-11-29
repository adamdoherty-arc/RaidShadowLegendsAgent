"""
AI-powered team optimization using intelligent scoring and synergy analysis.

This module uses a sophisticated scoring system that considers:
- Champion abilities and debuffs/buffs
- Team synergies and role coverage
- Content-specific requirements
- Affinity advantages
- Speed tuning requirements
"""

from typing import Optional
from dataclasses import dataclass
from itertools import combinations
import heapq

from ..models import (
    Champion,
    Team,
    TeamSlot,
    Event,
    EventType,
    ChampionRole,
    DebuffType,
    BuffType,
)


@dataclass
class ContentRequirements:
    """Requirements and priorities for specific content."""
    required_debuffs: list[DebuffType]
    required_buffs: list[BuffType]
    required_roles: list[ChampionRole]
    preferred_affinity: Optional[str]
    min_speed: int
    min_accuracy: int
    team_size: int
    needs_aoe: bool
    needs_single_target: bool
    needs_survivability: bool
    speed_tune_important: bool


# Content-specific requirements based on actual RSL meta
CONTENT_REQUIREMENTS: dict[str, ContentRequirements] = {
    # Dungeons
    "dragon": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF, DebuffType.WEAKEN, DebuffType.POISON],
        required_buffs=[BuffType.INCREASE_ATK, BuffType.INCREASE_DEF],
        required_roles=[ChampionRole.DEBUFFER, ChampionRole.NUKER, ChampionRole.SUPPORT],
        preferred_affinity="magic",  # Dragon is Spirit
        min_speed=170,
        min_accuracy=220,
        team_size=5,
        needs_aoe=True,
        needs_single_target=False,
        needs_survivability=True,
        speed_tune_important=False,
    ),
    "spider": ContentRequirements(
        required_debuffs=[DebuffType.HP_BURN, DebuffType.DECREASE_DEF, DebuffType.DECREASE_SPD],
        required_buffs=[BuffType.SHIELD, BuffType.ALLY_PROTECTION],
        required_roles=[ChampionRole.HP_BURN, ChampionRole.TANK, ChampionRole.TURN_METER_CONTROL],
        preferred_affinity=None,
        min_speed=180,
        min_accuracy=230,
        team_size=5,
        needs_aoe=True,
        needs_single_target=False,
        needs_survivability=True,
        speed_tune_important=False,
    ),
    "fire-knight": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF, DebuffType.DECREASE_SPD],
        required_buffs=[BuffType.COUNTER_ATTACK, BuffType.INCREASE_SPD],
        required_roles=[ChampionRole.TURN_METER_CONTROL, ChampionRole.DECREASE_DEF],
        preferred_affinity="spirit",  # FK is Force
        min_speed=190,
        min_accuracy=220,
        team_size=5,
        needs_aoe=False,
        needs_single_target=True,  # Multi-hit for shield
        needs_survivability=False,
        speed_tune_important=True,
    ),
    "ice-golem": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF, DebuffType.BLOCK_BUFFS],
        required_buffs=[BuffType.BLOCK_DEBUFFS, BuffType.CONTINUOUS_HEAL],
        required_roles=[ChampionRole.REVIVER, ChampionRole.CLEANSER, ChampionRole.BLOCK_REVIVE],
        preferred_affinity="force",  # IG is Magic
        min_speed=170,
        min_accuracy=200,
        team_size=5,
        needs_aoe=True,
        needs_single_target=False,
        needs_survivability=True,
        speed_tune_important=False,
    ),
    # Clan Boss
    "clan-boss": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF, DebuffType.WEAKEN, DebuffType.POISON, DebuffType.DECREASE_ATK],
        required_buffs=[BuffType.COUNTER_ATTACK, BuffType.INCREASE_DEF, BuffType.UNKILLABLE, BuffType.ALLY_PROTECTION],
        required_roles=[ChampionRole.COUNTER_ATTACK, ChampionRole.POISONER, ChampionRole.DEBUFFER, ChampionRole.ALLY_PROTECT],
        preferred_affinity=None,  # Rotates
        min_speed=171,  # Speed tune requirement
        min_accuracy=230,
        team_size=5,
        needs_aoe=False,
        needs_single_target=True,
        needs_survivability=True,
        speed_tune_important=True,  # Critical for CB
    ),
    # Arena
    "arena-classic": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF],
        required_buffs=[BuffType.INCREASE_ATK, BuffType.INCREASE_SPD],
        required_roles=[ChampionRole.SPEED_LEAD, ChampionRole.SPEED_BOOSTER, ChampionRole.NUKER, ChampionRole.DECREASE_DEF],
        preferred_affinity=None,
        min_speed=300,  # Arena speed meta
        min_accuracy=350,
        team_size=4,  # Arena is 4v4
        needs_aoe=True,
        needs_single_target=False,
        needs_survivability=False,
        speed_tune_important=True,
    ),
    # Hydra
    "hydra": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF, DebuffType.WEAKEN, DebuffType.HP_BURN, DebuffType.BLOCK_BUFFS],
        required_buffs=[BuffType.BLOCK_DEBUFFS, BuffType.INCREASE_DEF],
        required_roles=[ChampionRole.CLEANSER, ChampionRole.DEBUFFER, ChampionRole.NUKER],
        preferred_affinity=None,
        min_speed=200,
        min_accuracy=300,
        team_size=6,  # Hydra uses 6 champions
        needs_aoe=True,
        needs_single_target=True,
        needs_survivability=True,
        speed_tune_important=False,
    ),
    # Doom Tower
    "doom-tower-normal": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF, DebuffType.DECREASE_ATK],
        required_buffs=[BuffType.SHIELD, BuffType.INCREASE_DEF, BuffType.BLOCK_DEBUFFS],
        required_roles=[ChampionRole.CROWD_CONTROL, ChampionRole.SUPPORT, ChampionRole.NUKER],
        preferred_affinity=None,
        min_speed=180,
        min_accuracy=250,
        team_size=5,
        needs_aoe=True,
        needs_single_target=False,
        needs_survivability=True,
        speed_tune_important=False,
    ),
    # Faction Wars
    "faction-wars": ContentRequirements(
        required_debuffs=[DebuffType.DECREASE_DEF],
        required_buffs=[BuffType.INCREASE_DEF],
        required_roles=[ChampionRole.REVIVER, ChampionRole.HEALER, ChampionRole.NUKER],
        preferred_affinity=None,
        min_speed=170,
        min_accuracy=200,
        team_size=5,
        needs_aoe=True,
        needs_single_target=False,
        needs_survivability=True,
        speed_tune_important=False,
    ),
}


class AITeamOptimizer:
    """
    Advanced AI-powered team optimizer.

    Uses multi-factor scoring with:
    - Ability/debuff coverage analysis
    - Team synergy detection
    - Speed tuning validation
    - Role coverage optimization
    - Affinity advantage calculation
    """

    # Weights for different scoring factors
    WEIGHTS = {
        "power": 0.15,
        "debuff_coverage": 0.20,
        "buff_coverage": 0.10,
        "role_coverage": 0.20,
        "synergy": 0.15,
        "speed": 0.10,
        "affinity": 0.05,
        "survivability": 0.05,
    }

    def __init__(self, champions: list[Champion]):
        self.champions = champions
        self._build_indices()

    def _build_indices(self):
        """Build indices for fast lookups."""
        self.by_faction: dict[str, list[Champion]] = {}
        self.by_affinity: dict[str, list[Champion]] = {}
        self.by_role: dict[str, list[Champion]] = {}
        self.by_debuff: dict[str, list[Champion]] = {}
        self.by_buff: dict[str, list[Champion]] = {}

        for champ in self.champions:
            # Faction index
            faction = champ.faction if isinstance(champ.faction, str) else champ.faction.value
            self.by_faction.setdefault(faction, []).append(champ)

            # Affinity index
            affinity = champ.affinity if isinstance(champ.affinity, str) else champ.affinity.value
            self.by_affinity.setdefault(affinity, []).append(champ)

            # Role index
            for role in champ.roles:
                role_val = role if isinstance(role, str) else role.value
                self.by_role.setdefault(role_val, []).append(champ)

            # Debuff index
            for debuff in champ.get_debuffs():
                debuff_val = debuff if isinstance(debuff, str) else debuff.value
                self.by_debuff.setdefault(debuff_val, []).append(champ)

            # Buff index
            for buff in champ.get_buffs():
                buff_val = buff if isinstance(buff, str) else buff.value
                self.by_buff.setdefault(buff_val, []).append(champ)

    def suggest_team(
        self,
        content_type: str,
        exclude_ids: Optional[set[str]] = None,
        required_champion_ids: Optional[list[str]] = None,
    ) -> Team:
        """
        Suggest the optimal team for specific content.

        Args:
            content_type: Type of content (dragon, spider, clan-boss, etc.)
            exclude_ids: Champion IDs to exclude
            required_champion_ids: Champions that must be included

        Returns:
            Optimized Team composition
        """
        requirements = CONTENT_REQUIREMENTS.get(content_type)
        if not requirements:
            # Default requirements
            requirements = ContentRequirements(
                required_debuffs=[],
                required_buffs=[],
                required_roles=[],
                preferred_affinity=None,
                min_speed=170,
                min_accuracy=200,
                team_size=5,
                needs_aoe=False,
                needs_single_target=False,
                needs_survivability=True,
                speed_tune_important=False,
            )

        exclude_ids = exclude_ids or set()
        required_ids = set(required_champion_ids or [])

        # Get available champions
        available = [
            c for c in self.champions
            if c.id not in exclude_ids
        ]

        # Get required champions
        required = [c for c in self.champions if c.id in required_ids]
        remaining_slots = requirements.team_size - len(required)

        # Score all available champions
        scored_champions = [
            (self._score_champion(c, requirements), c)
            for c in available
            if c.id not in required_ids
        ]

        # Use greedy selection with synergy consideration
        selected = list(required)
        remaining = sorted(scored_champions, key=lambda x: x[0], reverse=True)

        while len(selected) < requirements.team_size and remaining:
            # Find best next champion considering team synergy
            best_score = -1
            best_idx = 0

            for i, (base_score, candidate) in enumerate(remaining[:20]):  # Check top 20
                team_score = self._evaluate_team_with_candidate(
                    selected, candidate, requirements
                )
                combined_score = base_score + team_score

                if combined_score > best_score:
                    best_score = combined_score
                    best_idx = i

            _, selected_champ = remaining.pop(best_idx)
            selected.append(selected_champ)

        # Order team by speed (fastest first)
        selected.sort(key=lambda c: c.total_stats.speed, reverse=True)

        # Create team
        slots = [
            TeamSlot(position=i + 1, champion=c)
            for i, c in enumerate(selected)
        ]

        return Team(
            id=f"ai-{content_type}",
            name=f"AI Optimized {content_type.replace('-', ' ').title()} Team",
            purpose=content_type,
            slots=slots,
            description=self._generate_team_description(selected, requirements),
        )

    def _score_champion(
        self,
        champion: Champion,
        requirements: ContentRequirements,
    ) -> float:
        """Score a champion for specific content."""
        score = 0.0

        # Power contribution (normalized)
        max_power = max(c.power for c in self.champions) or 1
        score += (champion.power / max_power) * 100 * self.WEIGHTS["power"]

        # Debuff coverage
        champ_debuffs = champion.get_debuffs()
        required_debuffs = set(requirements.required_debuffs)
        if required_debuffs:
            debuff_coverage = len(champ_debuffs & required_debuffs) / len(required_debuffs)
            score += debuff_coverage * 100 * self.WEIGHTS["debuff_coverage"]

        # Buff coverage
        champ_buffs = champion.get_buffs()
        required_buffs = set(requirements.required_buffs)
        if required_buffs:
            buff_coverage = len(champ_buffs & required_buffs) / len(required_buffs)
            score += buff_coverage * 100 * self.WEIGHTS["buff_coverage"]

        # Role coverage
        champ_roles = set(r if isinstance(r, str) else r.value for r in champion.roles)
        required_roles = set(r.value if hasattr(r, 'value') else r for r in requirements.required_roles)
        if required_roles:
            role_coverage = len(champ_roles & required_roles) / len(required_roles)
            score += role_coverage * 100 * self.WEIGHTS["role_coverage"]

        # Speed check
        speed = champion.total_stats.speed
        if speed >= requirements.min_speed:
            score += 50 * self.WEIGHTS["speed"]
        else:
            score += (speed / requirements.min_speed) * 50 * self.WEIGHTS["speed"]

        # Affinity advantage
        if requirements.preferred_affinity:
            champ_affinity = champion.affinity if isinstance(champion.affinity, str) else champion.affinity.value
            if champ_affinity == requirements.preferred_affinity:
                score += 100 * self.WEIGHTS["affinity"]
            elif champ_affinity == "void":
                score += 50 * self.WEIGHTS["affinity"]  # Void is neutral

        # Survivability
        if requirements.needs_survivability:
            ehp = champion.effective_hp
            max_ehp = max(c.effective_hp for c in self.champions) or 1
            score += (ehp / max_ehp) * 100 * self.WEIGHTS["survivability"]

        return score

    def _evaluate_team_with_candidate(
        self,
        current_team: list[Champion],
        candidate: Champion,
        requirements: ContentRequirements,
    ) -> float:
        """Evaluate how well a candidate fits with the current team."""
        score = 0.0

        # Check synergy with existing team members
        for teammate in current_team:
            if candidate.id in teammate.synergizes_with:
                score += 20
            if teammate.id in candidate.synergizes_with:
                score += 20

        # Role diversity bonus
        team_roles = set()
        for c in current_team:
            for r in c.roles:
                team_roles.add(r if isinstance(r, str) else r.value)

        candidate_roles = set(r if isinstance(r, str) else r.value for r in candidate.roles)
        new_roles = candidate_roles - team_roles
        score += len(new_roles) * 15

        # Debuff diversity
        team_debuffs = set()
        for c in current_team:
            team_debuffs.update(c.get_debuffs())

        new_debuffs = candidate.get_debuffs() - team_debuffs
        required_debuffs = set(requirements.required_debuffs)
        valuable_new_debuffs = new_debuffs & required_debuffs
        score += len(valuable_new_debuffs) * 25

        # Affinity diversity (avoid mono-affinity teams)
        team_affinities = set(
            c.affinity if isinstance(c.affinity, str) else c.affinity.value
            for c in current_team
        )
        candidate_affinity = candidate.affinity if isinstance(candidate.affinity, str) else candidate.affinity.value
        if candidate_affinity not in team_affinities:
            score += 10

        return score

    def _generate_team_description(
        self,
        team: list[Champion],
        requirements: ContentRequirements,
    ) -> str:
        """Generate a description of the team's capabilities."""
        # Collect team capabilities
        all_debuffs = set()
        all_buffs = set()
        all_roles = set()

        for c in team:
            all_debuffs.update(c.get_debuffs())
            all_buffs.update(c.get_buffs())
            for r in c.roles:
                all_roles.add(r if isinstance(r, str) else r.value)

        # Calculate coverage
        debuff_coverage = len(all_debuffs & set(requirements.required_debuffs))
        buff_coverage = len(all_buffs & set(requirements.required_buffs))

        avg_speed = sum(c.total_stats.speed for c in team) / len(team)
        total_power = sum(c.power for c in team)

        parts = [
            f"Total Power: {total_power:,}",
            f"Avg Speed: {avg_speed:.0f}",
            f"Debuff Coverage: {debuff_coverage}/{len(requirements.required_debuffs)}",
            f"Buff Coverage: {buff_coverage}/{len(requirements.required_buffs)}",
        ]

        return " | ".join(parts)

    def find_best_teams(
        self,
        content_type: str,
        top_n: int = 5,
        exclude_ids: Optional[set[str]] = None,
    ) -> list[Team]:
        """
        Find the top N best team combinations using beam search.

        This is more expensive but finds better global optima.
        """
        requirements = CONTENT_REQUIREMENTS.get(content_type)
        if not requirements:
            return [self.suggest_team(content_type, exclude_ids)]

        exclude_ids = exclude_ids or set()
        available = [c for c in self.champions if c.id not in exclude_ids]

        # Score all champions
        scored = [(self._score_champion(c, requirements), c) for c in available]
        scored.sort(key=lambda x: x[0], reverse=True)

        # Take top candidates for combinatorial search
        top_candidates = [c for _, c in scored[:15]]

        # Generate and evaluate all combinations
        team_size = min(requirements.team_size, len(top_candidates))
        all_combos = []

        for combo in combinations(top_candidates, team_size):
            team_score = self._evaluate_full_team(list(combo), requirements)
            all_combos.append((team_score, combo))

        # Get top N teams
        all_combos.sort(key=lambda x: x[0], reverse=True)
        top_teams = all_combos[:top_n]

        result = []
        for i, (score, combo) in enumerate(top_teams):
            # Sort by speed
            ordered = sorted(combo, key=lambda c: c.total_stats.speed, reverse=True)
            slots = [TeamSlot(position=j + 1, champion=c) for j, c in enumerate(ordered)]

            team = Team(
                id=f"ai-{content_type}-{i+1}",
                name=f"Option {i+1}: {content_type.replace('-', ' ').title()}",
                purpose=content_type,
                slots=slots,
                description=self._generate_team_description(list(combo), requirements),
            )
            result.append(team)

        return result

    def _evaluate_full_team(
        self,
        team: list[Champion],
        requirements: ContentRequirements,
    ) -> float:
        """Evaluate a complete team composition."""
        score = 0.0

        # Sum individual scores
        for champ in team:
            score += self._score_champion(champ, requirements) * 0.3

        # Team synergy score
        synergy_score = 0
        for i, c1 in enumerate(team):
            for c2 in team[i+1:]:
                if c1.id in c2.synergizes_with or c2.id in c1.synergizes_with:
                    synergy_score += 30

        score += synergy_score

        # Collective debuff coverage
        all_debuffs = set()
        for c in team:
            all_debuffs.update(c.get_debuffs())

        required_debuffs = set(requirements.required_debuffs)
        if required_debuffs:
            debuff_coverage = len(all_debuffs & required_debuffs) / len(required_debuffs)
            score += debuff_coverage * 150

        # Collective buff coverage
        all_buffs = set()
        for c in team:
            all_buffs.update(c.get_buffs())

        required_buffs = set(requirements.required_buffs)
        if required_buffs:
            buff_coverage = len(all_buffs & required_buffs) / len(required_buffs)
            score += buff_coverage * 100

        # Role coverage
        all_roles = set()
        for c in team:
            for r in c.roles:
                all_roles.add(r if isinstance(r, str) else r.value)

        required_roles = set(r.value if hasattr(r, 'value') else r for r in requirements.required_roles)
        if required_roles:
            role_coverage = len(all_roles & required_roles) / len(required_roles)
            score += role_coverage * 150

        # Speed tuning check
        if requirements.speed_tune_important:
            speeds = sorted([c.total_stats.speed for c in team], reverse=True)
            # Check if speeds are properly tuned (within reasonable gaps)
            well_tuned = all(
                speeds[i] - speeds[i+1] <= 15
                for i in range(len(speeds) - 1)
            )
            if well_tuned:
                score += 50

        return score

    def suggest_faction_wars_teams(self) -> dict[str, Team]:
        """Generate optimized teams for all factions."""
        teams = {}

        for faction, champs in self.by_faction.items():
            if len(champs) < 5:
                continue

            # Use the optimizer for faction wars
            requirements = CONTENT_REQUIREMENTS["faction-wars"]

            # Score and select
            scored = [(self._score_champion(c, requirements), c) for c in champs]
            scored.sort(key=lambda x: x[0], reverse=True)

            selected = [c for _, c in scored[:5]]
            selected.sort(key=lambda c: c.total_stats.speed, reverse=True)

            slots = [TeamSlot(position=i + 1, champion=c) for i, c in enumerate(selected)]

            teams[faction] = Team(
                id=f"fw-{faction}",
                name=f"{faction.replace('-', ' ').title()} FW",
                purpose="faction-wars",
                slots=slots,
            )

        return teams
