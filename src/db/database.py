"""
SQLite database with async support and connection pooling.
"""

import aiosqlite
import json
from pathlib import Path
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional
import asyncio
from functools import lru_cache


class Database:
    """Async SQLite database manager with connection pooling."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or (Path.home() / ".raid-team-manager" / "raid.db")
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection: Optional[aiosqlite.Connection] = None
        self._lock = asyncio.Lock()

    async def connect(self) -> aiosqlite.Connection:
        """Get or create database connection."""
        if self._connection is None:
            async with self._lock:
                if self._connection is None:
                    self._connection = await aiosqlite.connect(
                        str(self.db_path),
                        isolation_level=None,  # Autocommit mode for better perf
                    )
                    self._connection.row_factory = aiosqlite.Row
                    # Enable WAL mode for better concurrent read performance
                    await self._connection.execute("PRAGMA journal_mode=WAL")
                    await self._connection.execute("PRAGMA synchronous=NORMAL")
                    await self._connection.execute("PRAGMA cache_size=10000")
                    await self._connection.execute("PRAGMA temp_store=MEMORY")
                    await self.init_schema()
        return self._connection

    async def close(self):
        """Close database connection."""
        if self._connection:
            await self._connection.close()
            self._connection = None

    async def init_schema(self):
        """Initialize database schema."""
        conn = self._connection
        if not conn:
            return

        await conn.executescript("""
            -- Champions table
            CREATE TABLE IF NOT EXISTS champions (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                affinity TEXT NOT NULL,
                rarity TEXT NOT NULL,
                faction TEXT NOT NULL,
                level INTEGER DEFAULT 1,
                rank INTEGER DEFAULT 1,
                ascension INTEGER DEFAULT 0,
                base_stats TEXT DEFAULT '{}',
                total_stats TEXT DEFAULT '{}',
                skills TEXT DEFAULT '[]',
                skill_levels TEXT DEFAULT '[]',
                aura TEXT,
                in_vault INTEGER DEFAULT 0,
                locked INTEGER DEFAULT 0,
                roles TEXT DEFAULT '[]',
                synergizes_with TEXT DEFAULT '[]',
                ratings TEXT DEFAULT '{}',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            -- Index for common queries
            CREATE INDEX IF NOT EXISTS idx_champions_faction ON champions(faction);
            CREATE INDEX IF NOT EXISTS idx_champions_affinity ON champions(affinity);
            CREATE INDEX IF NOT EXISTS idx_champions_rarity ON champions(rarity);
            CREATE INDEX IF NOT EXISTS idx_champions_name ON champions(name);

            -- Teams table
            CREATE TABLE IF NOT EXISTS teams (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                purpose TEXT NOT NULL,
                slots TEXT DEFAULT '[]',
                win_rate REAL,
                avg_time_seconds REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_teams_purpose ON teams(purpose);

            -- Champion synergies table (for AI recommendations)
            CREATE TABLE IF NOT EXISTS champion_synergies (
                champion_id TEXT NOT NULL,
                synergy_champion_id TEXT NOT NULL,
                synergy_score REAL NOT NULL,
                synergy_type TEXT,
                notes TEXT,
                PRIMARY KEY (champion_id, synergy_champion_id)
            );

            -- Content ratings cache (AI-generated ratings)
            CREATE TABLE IF NOT EXISTS content_ratings (
                champion_id TEXT NOT NULL,
                content_type TEXT NOT NULL,
                rating REAL NOT NULL,
                confidence REAL DEFAULT 0.5,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (champion_id, content_type)
            );

            CREATE INDEX IF NOT EXISTS idx_ratings_content ON content_ratings(content_type);

            -- Query cache for expensive operations
            CREATE TABLE IF NOT EXISTS query_cache (
                cache_key TEXT PRIMARY KEY,
                result TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL
            );
        """)

    @asynccontextmanager
    async def transaction(self):
        """Context manager for database transactions."""
        conn = await self.connect()
        await conn.execute("BEGIN")
        try:
            yield conn
            await conn.execute("COMMIT")
        except Exception:
            await conn.execute("ROLLBACK")
            raise


# Singleton instance
_db_instance: Optional[Database] = None


async def get_db() -> Database:
    """Get the singleton database instance."""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    await _db_instance.connect()
    return _db_instance
