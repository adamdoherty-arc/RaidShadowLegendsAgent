"""
Modern FastAPI backend with async database, caching, and AI-powered recommendations.
"""

from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Annotated
from contextlib import asynccontextmanager
from datetime import datetime
import time

from .models import Champion, Team, ChampionRole
from .db import get_db, ChampionRepository, TeamRepository
from .services.ai_optimizer import AITeamOptimizer, CONTENT_REQUIREMENTS
from .data import SAMPLE_CHAMPIONS


# In-memory cache for expensive operations
_cache: dict[str, tuple[any, float]] = {}
CACHE_TTL = 300  # 5 minutes


def get_cached(key: str) -> Optional[any]:
    """Get value from cache if not expired."""
    if key in _cache:
        value, expires = _cache[key]
        if time.time() < expires:
            return value
        del _cache[key]
    return None


def set_cached(key: str, value: any, ttl: int = CACHE_TTL):
    """Set value in cache with TTL."""
    _cache[key] = (value, time.time() + ttl)


def clear_cache():
    """Clear all cached values."""
    _cache.clear()


# Lifespan for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: initialize database
    db = await get_db()
    yield
    # Shutdown: close database
    await db.close()


# Create app
app = FastAPI(
    title="Raid Team Manager API",
    description="AI-powered team optimization for Raid Shadow Legends",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Dependency injection
async def get_champion_repo() -> ChampionRepository:
    db = await get_db()
    return ChampionRepository(db)


async def get_team_repo() -> TeamRepository:
    db = await get_db()
    return TeamRepository(db)


async def get_optimizer(repo: ChampionRepository = Depends(get_champion_repo)) -> AITeamOptimizer:
    champions = await repo.get_all()
    return AITeamOptimizer(champions)


# Request/Response models
class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int


class SuggestTeamRequest(BaseModel):
    content_type: str = Field(..., description="Content type: dragon, spider, clan-boss, arena-classic, etc.")
    exclude_champion_ids: list[str] = Field(default=[], description="Champion IDs to exclude")
    required_champion_ids: list[str] = Field(default=[], description="Champions that must be included")


class BulkSuggestRequest(BaseModel):
    content_types: list[str]
    exclude_champion_ids: list[str] = []


class ChampionRoleUpdate(BaseModel):
    roles: list[str]


class ImportChampionsRequest(BaseModel):
    """Import champions from JSON data (Raid Toolkit export or manual)."""
    champions: list[dict] = Field(..., description="List of champion data from RTK export")


class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    database: str


# Health check
@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        version="2.0.0",
        timestamp=datetime.utcnow().isoformat(),
        database="connected",
    )


@app.get("/")
def root():
    return {
        "name": "Raid Team Manager API",
        "version": "2.0.0",
        "docs": "/docs",
        "health": "/health",
    }


# Champion endpoints
@app.get("/champions")
async def get_champions(
    repo: ChampionRepository = Depends(get_champion_repo),
    q: Annotated[str, Query(description="Search query")] = "",
    faction: Annotated[Optional[str], Query(description="Filter by faction")] = None,
    affinity: Annotated[Optional[str], Query(description="Filter by affinity")] = None,
    rarity: Annotated[Optional[str], Query(description="Filter by rarity")] = None,
    page: Annotated[int, Query(ge=1, description="Page number")] = 1,
    page_size: Annotated[int, Query(ge=1, le=100, description="Items per page")] = 50,
):
    """
    Get champions with filtering and pagination.
    Supports search by name and filtering by faction/affinity/rarity.
    """
    cache_key = f"champions:{q}:{faction}:{affinity}:{rarity}:{page}:{page_size}"
    cached = get_cached(cache_key)
    if cached:
        return cached

    offset = (page - 1) * page_size
    champions, total = await repo.search(
        query=q,
        faction=faction,
        affinity=affinity,
        rarity=rarity,
        limit=page_size,
        offset=offset,
    )

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    result = PaginatedResponse(
        items=[c.model_dump() for c in champions],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    ).model_dump()

    set_cached(cache_key, result)
    return result


@app.get("/champions/all")
async def get_all_champions(
    repo: ChampionRepository = Depends(get_champion_repo),
):
    """Get all champions without pagination (for frontend caching)."""
    cache_key = "champions:all"
    cached = get_cached(cache_key)
    if cached:
        return cached

    champions = await repo.get_all()
    result = {
        "champions": [c.model_dump() for c in champions],
        "count": len(champions),
    }

    set_cached(cache_key, result)
    return result


@app.get("/champions/{champion_id}")
async def get_champion(
    champion_id: str,
    repo: ChampionRepository = Depends(get_champion_repo),
):
    """Get a specific champion by ID."""
    champion = await repo.get_by_id(champion_id)
    if not champion:
        raise HTTPException(status_code=404, detail="Champion not found")
    return champion.model_dump()


@app.patch("/champions/{champion_id}/roles")
async def update_champion_roles(
    champion_id: str,
    update: ChampionRoleUpdate,
    repo: ChampionRepository = Depends(get_champion_repo),
):
    """Update a champion's roles."""
    champion = await repo.get_by_id(champion_id)
    if not champion:
        raise HTTPException(status_code=404, detail="Champion not found")

    # Validate roles
    valid_roles = {r.value for r in ChampionRole}
    for role in update.roles:
        if role not in valid_roles:
            raise HTTPException(status_code=400, detail=f"Invalid role: {role}")

    champion.roles = update.roles
    await repo.upsert(champion)
    clear_cache()

    return champion.model_dump()


@app.post("/champions/demo")
async def load_demo_data(
    repo: ChampionRepository = Depends(get_champion_repo),
):
    """Load sample champion data for testing."""
    count = await repo.upsert_many(SAMPLE_CHAMPIONS)
    clear_cache()
    return {
        "message": f"Loaded {count} sample champions",
        "count": count,
    }


@app.post("/champions/sync")
async def sync_champions(
    repo: ChampionRepository = Depends(get_champion_repo),
):
    """Sync champions from Raid Toolkit."""
    try:
        from .services.raid_toolkit_service import RaidToolkitService

        service = RaidToolkitService()
        await service.connect()
        champions = await service.get_champions()
        await service.disconnect()

        count = await repo.upsert_many(champions)
        clear_cache()

        return {
            "message": f"Synced {count} champions",
            "count": count,
        }
    except ImportError:
        raise HTTPException(
            status_code=500,
            detail="Raid Toolkit not installed. Run: pip install raidtoolkit",
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to sync: {str(e)}. Make sure Raid Toolkit is running.",
        )


@app.post("/champions/import")
async def import_champions(
    request: ImportChampionsRequest,
    repo: ChampionRepository = Depends(get_champion_repo),
):
    """
    Import champions from JSON export (Raid Toolkit or game export).

    Accepts various formats:
    - Raid Toolkit export format
    - Game info export
    - Custom JSON matching our schema
    """
    imported = []
    errors = []

    for i, champ_data in enumerate(request.champions):
        try:
            # Normalize field names (handle various export formats)
            normalized = normalize_champion_data(champ_data)
            champion = Champion(**normalized)
            imported.append(champion)
        except Exception as e:
            errors.append({"index": i, "error": str(e), "name": champ_data.get("name", "unknown")})

    if imported:
        count = await repo.upsert_many(imported)
        clear_cache()
    else:
        count = 0

    return {
        "message": f"Imported {count} champions",
        "count": count,
        "errors": errors if errors else None,
    }


def normalize_champion_data(data: dict) -> dict:
    """Normalize champion data from various export formats."""
    # Common field mappings from different export formats
    field_mappings = {
        "heroId": "id",
        "hero_id": "id",
        "championId": "id",
        "heroName": "name",
        "hero_name": "name",
        "championName": "name",
        "element": "affinity",
        "grade": "rarity",
        "stars": "rank",
        "awaken": "ascension",
        "isLocked": "locked",
        "is_locked": "locked",
        "inStorage": "in_vault",
        "in_storage": "in_vault",
    }

    normalized = {}

    for key, value in data.items():
        # Map to our field name
        mapped_key = field_mappings.get(key, key)
        # Convert camelCase to snake_case
        if mapped_key == key:
            mapped_key = ''.join(['_' + c.lower() if c.isupper() else c for c in key]).lstrip('_')
        normalized[mapped_key] = value

    # Ensure required fields have defaults
    if "id" not in normalized:
        normalized["id"] = f"imported-{hash(str(data))}"
    if "base_stats" not in normalized:
        normalized["base_stats"] = normalized.get("total_stats", {
            "hp": 0, "attack": 0, "defense": 0, "speed": 100,
            "critical_rate": 15, "critical_damage": 50,
            "resistance": 0, "accuracy": 0
        })
    if "total_stats" not in normalized:
        normalized["total_stats"] = normalized["base_stats"]
    if "skills" not in normalized:
        normalized["skills"] = []
    if "skill_levels" not in normalized:
        normalized["skill_levels"] = []
    if "roles" not in normalized:
        normalized["roles"] = []
    if "synergizes_with" not in normalized:
        normalized["synergizes_with"] = []
    if "ratings" not in normalized:
        normalized["ratings"] = {}

    # Handle nested stats if needed
    if "stats" in normalized and "total_stats" not in data:
        normalized["total_stats"] = normalized.pop("stats")

    return normalized


# Team endpoints
@app.get("/teams")
async def get_teams(
    repo: TeamRepository = Depends(get_team_repo),
    purpose: Optional[str] = None,
):
    """Get all saved teams, optionally filtered by purpose."""
    if purpose:
        teams = await repo.get_by_purpose(purpose)
    else:
        teams = await repo.get_all()

    return {
        "teams": [t.model_dump() for t in teams],
        "count": len(teams),
    }


@app.post("/teams")
async def create_team(
    team: Team,
    repo: TeamRepository = Depends(get_team_repo),
):
    """Create or update a team."""
    await repo.upsert(team)
    return team.model_dump()


@app.delete("/teams/{team_id}")
async def delete_team(
    team_id: str,
    repo: TeamRepository = Depends(get_team_repo),
):
    """Delete a team."""
    deleted = await repo.delete(team_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Team not found")
    return {"message": "Team deleted", "id": team_id}


# AI-powered suggestion endpoints
@app.post("/suggest")
async def suggest_team(
    request: SuggestTeamRequest,
    optimizer: AITeamOptimizer = Depends(get_optimizer),
):
    """
    AI-powered team suggestion for specific content.

    Uses intelligent scoring based on:
    - Debuff/buff coverage requirements
    - Role coverage optimization
    - Champion synergies
    - Speed tuning requirements
    - Affinity advantages
    """
    try:
        team = optimizer.suggest_team(
            content_type=request.content_type,
            exclude_ids=set(request.exclude_champion_ids),
            required_champion_ids=request.required_champion_ids,
        )
        return team.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/suggest/best")
async def suggest_best_teams(
    request: SuggestTeamRequest,
    top_n: int = Query(default=5, ge=1, le=10),
    optimizer: AITeamOptimizer = Depends(get_optimizer),
):
    """
    Get the top N best team compositions using combinatorial analysis.
    More expensive but finds better global optima.
    """
    cache_key = f"suggest:best:{request.content_type}:{top_n}:{','.join(sorted(request.exclude_champion_ids))}"
    cached = get_cached(cache_key)
    if cached:
        return cached

    teams = optimizer.find_best_teams(
        content_type=request.content_type,
        top_n=top_n,
        exclude_ids=set(request.exclude_champion_ids),
    )

    result = {
        "teams": [t.model_dump() for t in teams],
        "count": len(teams),
        "content_type": request.content_type,
    }

    set_cached(cache_key, result, ttl=60)
    return result


@app.post("/suggest/bulk")
async def bulk_suggest(
    request: BulkSuggestRequest,
    optimizer: AITeamOptimizer = Depends(get_optimizer),
):
    """Get team suggestions for multiple content types at once."""
    results = {}
    exclude_ids = set(request.exclude_champion_ids)

    for content_type in request.content_types:
        try:
            team = optimizer.suggest_team(
                content_type=content_type,
                exclude_ids=exclude_ids,
            )
            results[content_type] = team.model_dump()
        except Exception:
            results[content_type] = None

    return {"suggestions": results}


@app.get("/suggest/options")
async def get_suggestion_options():
    """Get available content types and roles for team suggestions."""
    content_types = [
        {
            "value": key,
            "label": key.replace("-", " ").title(),
            "team_size": req.team_size,
            "min_speed": req.min_speed,
            "min_accuracy": req.min_accuracy,
        }
        for key, req in CONTENT_REQUIREMENTS.items()
    ]

    roles = [{"value": r.value, "label": r.value.replace("-", " ").title()} for r in ChampionRole]

    return {
        "content_types": content_types,
        "roles": roles,
    }


@app.get("/faction-wars")
async def get_faction_wars_teams(
    optimizer: AITeamOptimizer = Depends(get_optimizer),
):
    """Get AI-optimized teams for all factions."""
    cache_key = "faction-wars:all"
    cached = get_cached(cache_key)
    if cached:
        return cached

    teams = optimizer.suggest_faction_wars_teams()
    result = {
        "teams": {faction: team.model_dump() for faction, team in teams.items()},
        "count": len(teams),
    }

    set_cached(cache_key, result)
    return result


# Stats endpoint
@app.get("/stats")
async def get_stats(
    repo: ChampionRepository = Depends(get_champion_repo),
):
    """Get roster statistics."""
    champions = await repo.get_all()

    if not champions:
        return {
            "total_champions": 0,
            "by_rarity": {},
            "by_faction": {},
            "by_affinity": {},
            "avg_power": 0,
            "max_power": 0,
        }

    by_rarity: dict[str, int] = {}
    by_faction: dict[str, int] = {}
    by_affinity: dict[str, int] = {}
    powers = []

    for c in champions:
        rarity = c.rarity if isinstance(c.rarity, str) else c.rarity.value
        faction = c.faction if isinstance(c.faction, str) else c.faction.value
        affinity = c.affinity if isinstance(c.affinity, str) else c.affinity.value

        by_rarity[rarity] = by_rarity.get(rarity, 0) + 1
        by_faction[faction] = by_faction.get(faction, 0) + 1
        by_affinity[affinity] = by_affinity.get(affinity, 0) + 1
        powers.append(c.power)

    return {
        "total_champions": len(champions),
        "by_rarity": by_rarity,
        "by_faction": by_faction,
        "by_affinity": by_affinity,
        "avg_power": int(sum(powers) / len(powers)),
        "max_power": max(powers),
    }


# Run with: uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
