"""
Repository pattern for database operations.
Provides efficient, cached access to champions and teams.
"""

import json
from typing import Optional
from datetime import datetime, timedelta
from functools import lru_cache

from .database import Database
from ..models import Champion, ChampionStats, Team, TeamSlot, AuraInfo


class ChampionRepository:
    """Repository for champion data with caching."""

    def __init__(self, db: Database):
        self.db = db
        self._cache: dict[str, Champion] = {}
        self._cache_valid = False

    async def get_all(self, use_cache: bool = True) -> list[Champion]:
        """Get all champions with optional caching."""
        if use_cache and self._cache_valid and self._cache:
            return list(self._cache.values())

        conn = await self.db.connect()
        cursor = await conn.execute(
            "SELECT * FROM champions ORDER BY name"
        )
        rows = await cursor.fetchall()

        champions = [self._row_to_champion(dict(row)) for row in rows]

        # Update cache
        self._cache = {c.id: c for c in champions}
        self._cache_valid = True

        return champions

    async def get_by_id(self, champion_id: str) -> Optional[Champion]:
        """Get a champion by ID."""
        if self._cache_valid and champion_id in self._cache:
            return self._cache[champion_id]

        conn = await self.db.connect()
        cursor = await conn.execute(
            "SELECT * FROM champions WHERE id = ?",
            (champion_id,)
        )
        row = await cursor.fetchone()

        if row:
            return self._row_to_champion(dict(row))
        return None

    async def get_by_faction(self, faction: str) -> list[Champion]:
        """Get all champions in a faction."""
        conn = await self.db.connect()
        cursor = await conn.execute(
            "SELECT * FROM champions WHERE faction = ? ORDER BY name",
            (faction,)
        )
        rows = await cursor.fetchall()
        return [self._row_to_champion(dict(row)) for row in rows]

    async def get_by_affinity(self, affinity: str) -> list[Champion]:
        """Get all champions with a specific affinity."""
        conn = await self.db.connect()
        cursor = await conn.execute(
            "SELECT * FROM champions WHERE affinity = ? ORDER BY name",
            (affinity,)
        )
        rows = await cursor.fetchall()
        return [self._row_to_champion(dict(row)) for row in rows]

    async def search(
        self,
        query: str = "",
        faction: Optional[str] = None,
        affinity: Optional[str] = None,
        rarity: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[Champion], int]:
        """Search champions with filters and pagination."""
        conn = await self.db.connect()

        conditions = []
        params = []

        if query:
            conditions.append("name LIKE ?")
            params.append(f"%{query}%")
        if faction:
            conditions.append("faction = ?")
            params.append(faction)
        if affinity:
            conditions.append("affinity = ?")
            params.append(affinity)
        if rarity:
            conditions.append("rarity = ?")
            params.append(rarity)

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        # Get total count
        count_cursor = await conn.execute(
            f"SELECT COUNT(*) FROM champions WHERE {where_clause}",
            params
        )
        total = (await count_cursor.fetchone())[0]

        # Get paginated results
        cursor = await conn.execute(
            f"""SELECT * FROM champions
                WHERE {where_clause}
                ORDER BY name
                LIMIT ? OFFSET ?""",
            params + [limit, offset]
        )
        rows = await cursor.fetchall()

        champions = [self._row_to_champion(dict(row)) for row in rows]
        return champions, total

    async def upsert(self, champion: Champion) -> Champion:
        """Insert or update a champion."""
        conn = await self.db.connect()

        await conn.execute("""
            INSERT OR REPLACE INTO champions
            (id, name, affinity, rarity, faction, level, rank, ascension,
             base_stats, total_stats, skills, skill_levels, aura,
             in_vault, locked, roles, synergizes_with, ratings, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            champion.id,
            champion.name,
            champion.affinity if isinstance(champion.affinity, str) else champion.affinity.value,
            champion.rarity if isinstance(champion.rarity, str) else champion.rarity.value,
            champion.faction if isinstance(champion.faction, str) else champion.faction.value,
            champion.level,
            champion.rank,
            champion.ascension,
            champion.base_stats.model_dump_json(),
            champion.total_stats.model_dump_json(),
            json.dumps([s.model_dump() for s in champion.skills]),
            json.dumps(champion.skill_levels),
            champion.aura.model_dump_json() if champion.aura else None,
            1 if champion.in_vault else 0,
            1 if champion.locked else 0,
            json.dumps([r if isinstance(r, str) else r.value for r in champion.roles]),
            json.dumps(champion.synergizes_with),
            json.dumps(champion.ratings),
        ))

        # Invalidate cache
        self._cache_valid = False
        return champion

    async def upsert_many(self, champions: list[Champion]) -> int:
        """Bulk insert/update champions."""
        async with self.db.transaction():
            conn = await self.db.connect()
            for champion in champions:
                await self.upsert(champion)

        self._cache_valid = False
        return len(champions)

    async def delete(self, champion_id: str) -> bool:
        """Delete a champion."""
        conn = await self.db.connect()
        cursor = await conn.execute(
            "DELETE FROM champions WHERE id = ?",
            (champion_id,)
        )
        self._cache_valid = False
        return cursor.rowcount > 0

    async def get_count(self) -> int:
        """Get total champion count."""
        conn = await self.db.connect()
        cursor = await conn.execute("SELECT COUNT(*) FROM champions")
        return (await cursor.fetchone())[0]

    def _row_to_champion(self, row: dict) -> Champion:
        """Convert database row to Champion model."""
        return Champion(
            id=row["id"],
            name=row["name"],
            affinity=row["affinity"],
            rarity=row["rarity"],
            faction=row["faction"],
            level=row["level"],
            rank=row["rank"],
            ascension=row["ascension"],
            base_stats=ChampionStats(**json.loads(row["base_stats"])),
            total_stats=ChampionStats(**json.loads(row["total_stats"])),
            skills=json.loads(row["skills"]) if row["skills"] else [],
            skill_levels=json.loads(row["skill_levels"]) if row["skill_levels"] else [],
            aura=AuraInfo(**json.loads(row["aura"])) if row["aura"] else None,
            in_vault=bool(row["in_vault"]),
            locked=bool(row["locked"]),
            roles=json.loads(row["roles"]) if row["roles"] else [],
            synergizes_with=json.loads(row["synergizes_with"]) if row["synergizes_with"] else [],
            ratings=json.loads(row["ratings"]) if row["ratings"] else {},
        )


class TeamRepository:
    """Repository for team data."""

    def __init__(self, db: Database):
        self.db = db

    async def get_all(self) -> list[Team]:
        """Get all teams."""
        conn = await self.db.connect()
        cursor = await conn.execute("SELECT * FROM teams ORDER BY name")
        rows = await cursor.fetchall()
        return [self._row_to_team(dict(row)) for row in rows]

    async def get_by_id(self, team_id: str) -> Optional[Team]:
        """Get a team by ID."""
        conn = await self.db.connect()
        cursor = await conn.execute(
            "SELECT * FROM teams WHERE id = ?",
            (team_id,)
        )
        row = await cursor.fetchone()
        if row:
            return self._row_to_team(dict(row))
        return None

    async def get_by_purpose(self, purpose: str) -> list[Team]:
        """Get all teams for a specific purpose."""
        conn = await self.db.connect()
        cursor = await conn.execute(
            "SELECT * FROM teams WHERE purpose = ? ORDER BY name",
            (purpose,)
        )
        rows = await cursor.fetchall()
        return [self._row_to_team(dict(row)) for row in rows]

    async def upsert(self, team: Team) -> Team:
        """Insert or update a team."""
        conn = await self.db.connect()

        await conn.execute("""
            INSERT OR REPLACE INTO teams
            (id, name, description, purpose, slots, win_rate, avg_time_seconds, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            team.id,
            team.name,
            team.description,
            team.purpose,
            json.dumps([s.model_dump() for s in team.slots]),
            team.win_rate,
            team.avg_time_seconds,
        ))

        return team

    async def delete(self, team_id: str) -> bool:
        """Delete a team."""
        conn = await self.db.connect()
        cursor = await conn.execute(
            "DELETE FROM teams WHERE id = ?",
            (team_id,)
        )
        return cursor.rowcount > 0

    def _row_to_team(self, row: dict) -> Team:
        """Convert database row to Team model."""
        slots_data = json.loads(row["slots"]) if row["slots"] else []
        slots = [TeamSlot(**s) for s in slots_data]

        return Team(
            id=row["id"],
            name=row["name"],
            description=row["description"] or "",
            purpose=row["purpose"],
            slots=slots,
            win_rate=row["win_rate"],
            avg_time_seconds=row["avg_time_seconds"],
        )


class SynergyRepository:
    """Repository for champion synergy data."""

    def __init__(self, db: Database):
        self.db = db

    async def get_synergies(self, champion_id: str) -> list[dict]:
        """Get all synergies for a champion."""
        conn = await self.db.connect()
        cursor = await conn.execute("""
            SELECT synergy_champion_id, synergy_score, synergy_type, notes
            FROM champion_synergies
            WHERE champion_id = ?
            ORDER BY synergy_score DESC
        """, (champion_id,))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]

    async def upsert_synergy(
        self,
        champion_id: str,
        synergy_champion_id: str,
        score: float,
        synergy_type: str = "",
        notes: str = "",
    ):
        """Add or update a synergy relationship."""
        conn = await self.db.connect()
        await conn.execute("""
            INSERT OR REPLACE INTO champion_synergies
            (champion_id, synergy_champion_id, synergy_score, synergy_type, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (champion_id, synergy_champion_id, score, synergy_type, notes))


class ContentRatingRepository:
    """Repository for AI-generated content ratings."""

    def __init__(self, db: Database):
        self.db = db

    async def get_ratings(self, champion_id: str) -> dict[str, float]:
        """Get all content ratings for a champion."""
        conn = await self.db.connect()
        cursor = await conn.execute("""
            SELECT content_type, rating
            FROM content_ratings
            WHERE champion_id = ?
        """, (champion_id,))
        rows = await cursor.fetchall()
        return {row["content_type"]: row["rating"] for row in rows}

    async def get_top_for_content(
        self,
        content_type: str,
        limit: int = 20,
    ) -> list[tuple[str, float]]:
        """Get top-rated champions for specific content."""
        conn = await self.db.connect()
        cursor = await conn.execute("""
            SELECT champion_id, rating
            FROM content_ratings
            WHERE content_type = ?
            ORDER BY rating DESC
            LIMIT ?
        """, (content_type, limit))
        rows = await cursor.fetchall()
        return [(row["champion_id"], row["rating"]) for row in rows]

    async def upsert_rating(
        self,
        champion_id: str,
        content_type: str,
        rating: float,
        confidence: float = 0.5,
    ):
        """Add or update a content rating."""
        conn = await self.db.connect()
        await conn.execute("""
            INSERT OR REPLACE INTO content_ratings
            (champion_id, content_type, rating, confidence, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (champion_id, content_type, rating, confidence))
