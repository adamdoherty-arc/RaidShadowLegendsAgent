"""
Champion data models with comprehensive RSL data structures.
"""

from enum import Enum
from pydantic import BaseModel, Field, computed_field
from typing import Optional


class Affinity(str, Enum):
    """Champion affinities with their combat relationships."""
    MAGIC = "magic"      # Blue - Strong vs Spirit, Weak vs Force
    SPIRIT = "spirit"    # Green - Strong vs Force, Weak vs Magic
    FORCE = "force"      # Red - Strong vs Magic, Weak vs Spirit
    VOID = "void"        # Purple - No strengths/weaknesses

    @property
    def strong_against(self) -> Optional["Affinity"]:
        return {
            Affinity.MAGIC: Affinity.SPIRIT,
            Affinity.SPIRIT: Affinity.FORCE,
            Affinity.FORCE: Affinity.MAGIC,
            Affinity.VOID: None,
        }.get(self)

    @property
    def weak_against(self) -> Optional["Affinity"]:
        return {
            Affinity.MAGIC: Affinity.FORCE,
            Affinity.SPIRIT: Affinity.MAGIC,
            Affinity.FORCE: Affinity.SPIRIT,
            Affinity.VOID: None,
        }.get(self)


class Rarity(str, Enum):
    """Champion rarities with book costs."""
    COMMON = "common"
    UNCOMMON = "uncommon"
    RARE = "rare"
    EPIC = "epic"
    LEGENDARY = "legendary"

    @property
    def max_skill_levels(self) -> int:
        return {"common": 9, "uncommon": 12, "rare": 13, "epic": 14, "legendary": 15}.get(self.value, 12)


class Faction(str, Enum):
    """All 24 RSL factions grouped by alliance."""
    # Telerians
    BANNER_LORDS = "banner-lords"
    HIGH_ELVES = "high-elves"
    SACRED_ORDER = "sacred-order"
    BARBARIANS = "barbarians"
    # Gaellen Pact
    OGRYN_TRIBES = "ogryn-tribes"
    LIZARDMEN = "lizardmen"
    SKINWALKERS = "skinwalkers"
    ORCS = "orcs"
    # Corrupted
    DEMONSPAWN = "demonspawn"
    UNDEAD_HORDES = "undead-hordes"
    DARK_ELVES = "dark-elves"
    KNIGHT_REVENANT = "knight-revenant"
    # Nyresan Union
    DWARVES = "dwarves"
    SHADOWKIN = "shadowkin"
    SYLVAN_WATCHERS = "sylvan-watchers"
    # Additional Factions
    KNIGHTS_OF_MAGNAR = "knights-of-magnar"


class SkillType(str, Enum):
    """Types of champion skills."""
    ATTACK = "attack"
    BUFF = "buff"
    DEBUFF = "debuff"
    HEAL = "heal"
    REVIVE = "revive"
    PASSIVE = "passive"
    AURA = "aura"


class DebuffType(str, Enum):
    """All debuff types in RSL."""
    DECREASE_DEF = "decrease-def"
    DECREASE_ATK = "decrease-atk"
    DECREASE_SPD = "decrease-spd"
    DECREASE_ACC = "decrease-acc"
    DECREASE_CRIT_RATE = "decrease-crit-rate"
    DECREASE_CRIT_DMG = "decrease-crit-dmg"
    WEAKEN = "weaken"
    POISON = "poison"
    HP_BURN = "hp-burn"
    FREEZE = "freeze"
    STUN = "stun"
    SLEEP = "sleep"
    PROVOKE = "provoke"
    FEAR = "fear"
    TRUE_FEAR = "true-fear"
    BLOCK_BUFFS = "block-buffs"
    BLOCK_ACTIVE_SKILLS = "block-active-skills"
    BLOCK_PASSIVE_SKILLS = "block-passive-skills"
    HEAL_REDUCTION = "heal-reduction"
    LEECH = "leech"
    BOMB = "bomb"
    STONE_SKIN = "stone-skin"  # Technically a debuff when placed by enemy


class BuffType(str, Enum):
    """All buff types in RSL."""
    INCREASE_ATK = "increase-atk"
    INCREASE_DEF = "increase-def"
    INCREASE_SPD = "increase-spd"
    INCREASE_CRIT_RATE = "increase-crit-rate"
    INCREASE_CRIT_DMG = "increase-crit-dmg"
    INCREASE_ACC = "increase-acc"
    CONTINUOUS_HEAL = "continuous-heal"
    SHIELD = "shield"
    BLOCK_DEBUFFS = "block-debuffs"
    BLOCK_DAMAGE = "block-damage"
    UNKILLABLE = "unkillable"
    REVIVE_ON_DEATH = "revive-on-death"
    COUNTER_ATTACK = "counter-attack"
    REFLECT_DAMAGE = "reflect-damage"
    ALLY_PROTECTION = "ally-protection"
    VEIL = "veil"
    PERFECT_VEIL = "perfect-veil"
    STRENGTHEN = "strengthen"
    STONE_SKIN = "stone-skin"


class ChampionRole(str, Enum):
    """Standardized champion roles for team building."""
    # Damage Dealers
    NUKER = "nuker"
    AOE_NUKER = "aoe-nuker"
    SINGLE_TARGET = "single-target"

    # Debuffers
    DEBUFFER = "debuffer"
    DECREASE_DEF = "decrease-def"
    WEAKEN = "weaken"
    POISONER = "poisoner"
    HP_BURN = "hp-burn"

    # Control
    CROWD_CONTROL = "crowd-control"
    TURN_METER_CONTROL = "turn-meter-control"
    PROVOKER = "provoker"

    # Support
    SUPPORT = "support"
    HEALER = "healer"
    REVIVER = "reviver"
    CLEANSER = "cleanser"
    BUFFER = "buffer"
    SHIELDER = "shielder"

    # Specialized
    SPEED_BOOSTER = "speed-booster"
    SPEED_LEAD = "speed-lead"
    COUNTER_ATTACK = "counter-attack"
    ALLY_PROTECT = "ally-protect"
    TANK = "tank"

    # Content Specific
    BLOCK_REVIVE = "block-revive"
    ENEMY_MAX_HP = "enemy-max-hp"


class Skill(BaseModel):
    """Champion skill definition."""
    name: str
    description: str
    skill_type: SkillType
    cooldown: int = 0

    # Effects
    multiplier: Optional[float] = None  # Damage multiplier
    hits: int = 1
    targets: str = "single"  # single, all_enemies, random, all_allies

    # Debuffs/Buffs this skill applies
    applies_debuffs: list[DebuffType] = []
    applies_buffs: list[BuffType] = []
    debuff_chance: float = 0.0
    buff_duration: int = 0

    # Special effects
    ignores_defense: bool = False
    ignores_block_damage: bool = False
    turn_meter_fill: float = 0.0
    turn_meter_deplete: float = 0.0
    places_extra_hit: bool = False


class ChampionStats(BaseModel):
    """Champion base and current stats."""
    hp: int = 0
    attack: int = 0
    defense: int = 0
    speed: int = 0
    critical_rate: float = 15.0  # Base is 15%
    critical_damage: float = 50.0  # Base is 50%
    resistance: int = 30
    accuracy: int = 0


class AuraInfo(BaseModel):
    """Champion aura (leader skill) information."""
    stat: str  # e.g., "speed", "hp", "attack"
    value: float  # Percentage increase
    area: str  # "all-battles", "arena", "dungeons", "clan-boss", "doom-tower", "faction-wars"


class Champion(BaseModel):
    """Represents a champion with full game data."""
    model_config = {"use_enum_values": True}

    id: str
    name: str
    affinity: Affinity
    rarity: Rarity
    faction: Faction

    # Progression
    level: int = Field(default=1, ge=1, le=60)
    rank: int = Field(default=1, ge=1, le=6)  # Stars
    ascension: int = Field(default=0, ge=0, le=6)

    # Stats
    base_stats: ChampionStats = Field(default_factory=ChampionStats)
    total_stats: ChampionStats = Field(default_factory=ChampionStats)

    # Skills
    skills: list[Skill] = []
    skill_levels: list[int] = []

    # Aura/Leader skill
    aura: Optional[AuraInfo] = None

    # Metadata
    in_vault: bool = False
    locked: bool = False

    # Role tags for team building (can have multiple)
    roles: list[ChampionRole] = []

    # Synergy data (champion IDs this champion works well with)
    synergizes_with: list[str] = []

    # Content ratings (0-10 scale, AI-generated)
    ratings: dict[str, float] = Field(default_factory=dict)

    @computed_field
    @property
    def power(self) -> int:
        """Calculate champion power rating using RSL formula approximation."""
        stats = self.total_stats
        base = (
            stats.hp * 0.0625 +
            stats.attack * 0.85 +
            stats.defense * 0.85 +
            stats.speed * 4.5
        )
        secondary = (
            stats.critical_rate * 3.5 +
            stats.critical_damage * 2.0 +
            stats.resistance * 1.2 +
            stats.accuracy * 1.2
        )
        rank_multiplier = 1 + (self.rank - 1) * 0.15
        return int((base + secondary) * rank_multiplier)

    @computed_field
    @property
    def effective_hp(self) -> int:
        """Calculate effective HP considering defense."""
        defense_mult = 1 + (self.total_stats.defense / 300)
        return int(self.total_stats.hp * defense_mult)

    def get_debuffs(self) -> set[DebuffType]:
        """Get all debuffs this champion can apply."""
        debuffs = set()
        for skill in self.skills:
            debuffs.update(skill.applies_debuffs)
        return debuffs

    def get_buffs(self) -> set[BuffType]:
        """Get all buffs this champion can apply."""
        buffs = set()
        for skill in self.skills:
            buffs.update(skill.applies_buffs)
        return buffs

    def has_aura_for(self, area: str) -> bool:
        """Check if champion has aura for specific content."""
        if not self.aura:
            return False
        return self.aura.area == "all-battles" or self.aura.area == area

    def __str__(self) -> str:
        stars = "★" * self.rank
        return f"{self.name} ({self.rarity} {self.affinity}) {stars}"
