"""
Comprehensive sample champion data with skills, synergies, and roles.
Based on actual RSL meta champions for realistic team building.
"""

from ..models import (
    Champion,
    ChampionStats,
    Affinity,
    Rarity,
    Faction,
    ChampionRole,
    Skill,
    SkillType,
    DebuffType,
    BuffType,
    AuraInfo,
)

SAMPLE_CHAMPIONS = [
    # === LEGENDARY CHAMPIONS ===
    Champion(
        id="1",
        name="Arbiter",
        affinity=Affinity.VOID,
        rarity=Rarity.LEGENDARY,
        faction=Faction.HIGH_ELVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=18000, attack=1200, defense=1100, speed=110,
            critical_rate=30, critical_damage=80, resistance=100, accuracy=200
        ),
        aura=AuraInfo(stat="speed", value=30, area="arena"),
        skills=[
            Skill(name="Bolts of Justice", description="AoE attack", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.DECREASE_ATK], debuff_chance=0.5),
            Skill(name="Enforced Humility", description="Turn meter boost", skill_type=SkillType.BUFF,
                  targets="all_allies", turn_meter_fill=0.3, applies_buffs=[BuffType.INCREASE_ATK], buff_duration=2, cooldown=4),
            Skill(name="Mentor of Light", description="Revive all allies", skill_type=SkillType.REVIVE,
                  targets="all_allies", cooldown=7),
        ],
        roles=[ChampionRole.SPEED_LEAD, ChampionRole.REVIVER, ChampionRole.BUFFER, ChampionRole.SPEED_BOOSTER],
        synergizes_with=["3", "6", "15"],  # Works well with nukers
        ratings={"arena-classic": 9.5, "dragon": 7.0, "clan-boss": 5.0},
    ),
    Champion(
        id="2",
        name="Duchess Lilitu",
        affinity=Affinity.VOID,
        rarity=Rarity.LEGENDARY,
        faction=Faction.DEMONSPAWN,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=22000, attack=900, defense=1300, speed=105,
            critical_rate=25, critical_damage=70, resistance=250, accuracy=100
        ),
        aura=AuraInfo(stat="resistance", value=70, area="all-battles"),
        skills=[
            Skill(name="Dark Bolts", description="Single target attack", skill_type=SkillType.ATTACK),
            Skill(name="Shroud of Souls", description="Veil and block debuffs", skill_type=SkillType.BUFF,
                  targets="all_allies", applies_buffs=[BuffType.PERFECT_VEIL, BuffType.BLOCK_DEBUFFS], buff_duration=2, cooldown=4),
            Skill(name="Spectral Rebirth", description="Revive with continuous heal", skill_type=SkillType.REVIVE,
                  targets="all_allies", applies_buffs=[BuffType.CONTINUOUS_HEAL], cooldown=6),
        ],
        roles=[ChampionRole.REVIVER, ChampionRole.SUPPORT, ChampionRole.CLEANSER, ChampionRole.TANK],
        synergizes_with=["1", "4", "5"],
        ratings={"arena-classic": 9.8, "doom-tower-hard": 9.5, "hydra": 8.0},
    ),
    Champion(
        id="3",
        name="Trunda Giltmallet",
        affinity=Affinity.MAGIC,
        rarity=Rarity.LEGENDARY,
        faction=Faction.DWARVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=16000, attack=1800, defense=1000, speed=95,
            critical_rate=100, critical_damage=250, resistance=50, accuracy=50
        ),
        skills=[
            Skill(name="Forge Rhythm", description="High damage single hit", skill_type=SkillType.ATTACK,
                  multiplier=4.5),
            Skill(name="Oathbreaker", description="AoE nuke", skill_type=SkillType.ATTACK,
                  targets="all_enemies", multiplier=4.0, applies_debuffs=[DebuffType.STUN], debuff_chance=0.5, cooldown=4),
            Skill(name="Divine Smithing", description="Massive AoE", skill_type=SkillType.ATTACK,
                  targets="all_enemies", multiplier=5.5, cooldown=5),
        ],
        roles=[ChampionRole.NUKER, ChampionRole.AOE_NUKER, ChampionRole.CROWD_CONTROL],
        synergizes_with=["1", "6", "9"],  # Needs def down setup
        ratings={"arena-classic": 10.0, "dragon": 8.0, "faction-wars": 9.0},
    ),
    Champion(
        id="4",
        name="Krisk the Ageless",
        affinity=Affinity.VOID,
        rarity=Rarity.LEGENDARY,
        faction=Faction.LIZARDMEN,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=25000, attack=800, defense=1500, speed=100,
            critical_rate=20, critical_damage=60, resistance=300, accuracy=250
        ),
        aura=AuraInfo(stat="defense", value=33, area="all-battles"),
        skills=[
            Skill(name="Resounding Blow", description="AoE provoke", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.PROVOKE, DebuffType.DECREASE_SPD], debuff_chance=0.75),
            Skill(name="Centurion's Wrath", description="Shield and ally protect", skill_type=SkillType.BUFF,
                  targets="all_allies", applies_buffs=[BuffType.SHIELD, BuffType.ALLY_PROTECTION, BuffType.COUNTER_ATTACK], buff_duration=2, cooldown=4),
            Skill(name="Foul Pestilence", description="AoE def down", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.DECREASE_DEF, DebuffType.DECREASE_ATK, DebuffType.POISON],
                  debuff_chance=1.0, cooldown=5),
        ],
        roles=[ChampionRole.TANK, ChampionRole.DEBUFFER, ChampionRole.SUPPORT, ChampionRole.ALLY_PROTECT,
               ChampionRole.DECREASE_DEF, ChampionRole.COUNTER_ATTACK, ChampionRole.PROVOKER, ChampionRole.POISONER],
        synergizes_with=["11", "12", "14"],  # CB team synergy
        ratings={"clan-boss": 10.0, "arena-classic": 9.5, "hydra": 9.0, "dragon": 9.0},
    ),
    Champion(
        id="5",
        name="Wythir the Crowned",
        affinity=Affinity.MAGIC,
        rarity=Rarity.LEGENDARY,
        faction=Faction.SYLVAN_WATCHERS,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=20000, attack=900, defense=1200, speed=108,
            critical_rate=25, critical_damage=65, resistance=280, accuracy=120
        ),
        skills=[
            Skill(name="Piercing Judgement", description="Single attack", skill_type=SkillType.ATTACK),
            Skill(name="Cleansing Ritual", description="Cleanse and heal", skill_type=SkillType.HEAL,
                  targets="all_allies", cooldown=4),
            Skill(name="Royal Restoration", description="Strong heal with buffs", skill_type=SkillType.HEAL,
                  targets="all_allies", applies_buffs=[BuffType.INCREASE_DEF, BuffType.CONTINUOUS_HEAL], buff_duration=2, cooldown=5),
        ],
        roles=[ChampionRole.SUPPORT, ChampionRole.CLEANSER, ChampionRole.HEALER],
        synergizes_with=["2", "4"],
        ratings={"hydra": 9.5, "doom-tower-hard": 9.0, "clan-boss": 7.0},
    ),

    # === EPIC CHAMPIONS ===
    Champion(
        id="6",
        name="Madame Serris",
        affinity=Affinity.VOID,
        rarity=Rarity.EPIC,
        faction=Faction.DARK_ELVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=17000, attack=1100, defense=1000, speed=104,
            critical_rate=30, critical_damage=80, resistance=60, accuracy=250
        ),
        skills=[
            Skill(name="Gaze of Longing", description="Single target attack", skill_type=SkillType.ATTACK),
            Skill(name="Wave of Temptation", description="AoE buff strip", skill_type=SkillType.DEBUFF,
                  targets="all_enemies", cooldown=4),
            Skill(name="Twilight Ritual", description="AoE def down + atk down", skill_type=SkillType.DEBUFF,
                  targets="all_enemies", applies_debuffs=[DebuffType.DECREASE_DEF, DebuffType.DECREASE_ATK],
                  debuff_chance=1.0, cooldown=4),
        ],
        roles=[ChampionRole.DEBUFFER, ChampionRole.DECREASE_DEF, ChampionRole.SUPPORT],
        synergizes_with=["1", "3", "15"],
        ratings={"arena-classic": 9.5, "dragon": 8.5, "ice-golem": 8.0},
    ),
    Champion(
        id="7",
        name="Vogoth",
        affinity=Affinity.VOID,
        rarity=Rarity.EPIC,
        faction=Faction.UNDEAD_HORDES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=21000, attack=950, defense=1150, speed=98,
            critical_rate=25, critical_damage=70, resistance=180, accuracy=150
        ),
        skills=[
            Skill(name="Dread Gaze", description="Single attack with leech", skill_type=SkillType.ATTACK,
                  applies_debuffs=[DebuffType.LEECH], debuff_chance=0.5),
            Skill(name="Crushing Fear", description="AoE provoke", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.PROVOKE], debuff_chance=0.75, cooldown=4),
            Skill(name="Life Infusion", description="Passive healing", skill_type=SkillType.PASSIVE),
        ],
        roles=[ChampionRole.HEALER, ChampionRole.PROVOKER, ChampionRole.TANK, ChampionRole.SUPPORT],
        synergizes_with=["4", "5"],
        ratings={"doom-tower-normal": 9.0, "faction-wars": 9.5, "dragon": 7.5},
    ),
    Champion(
        id="8",
        name="Royal Guard",
        affinity=Affinity.FORCE,
        rarity=Rarity.EPIC,
        faction=Faction.HIGH_ELVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=14000, attack=1500, defense=850, speed=97,
            critical_rate=95, critical_damage=200, resistance=40, accuracy=180
        ),
        skills=[
            Skill(name="Deadly Gambit", description="Single target attack", skill_type=SkillType.ATTACK),
            Skill(name="Takedown", description="Enemy MAX HP nuke", skill_type=SkillType.ATTACK,
                  targets="all_enemies", cooldown=4),
            Skill(name="Crippling Barrage", description="Enemy MAX HP single target", skill_type=SkillType.ATTACK,
                  turn_meter_deplete=1.0, cooldown=5),
        ],
        roles=[ChampionRole.NUKER, ChampionRole.ENEMY_MAX_HP, ChampionRole.TURN_METER_CONTROL],
        synergizes_with=["10", "6"],
        ratings={"spider": 10.0, "dragon": 9.0, "fire-knight": 8.0},
    ),
    Champion(
        id="9",
        name="Stag Knight",
        affinity=Affinity.SPIRIT,
        rarity=Rarity.EPIC,
        faction=Faction.KNIGHT_REVENANT,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=17000, attack=1000, defense=1100, speed=102,
            critical_rate=40, critical_damage=90, resistance=80, accuracy=230
        ),
        skills=[
            Skill(name="Marrow Cutter", description="Single target attack", skill_type=SkillType.ATTACK,
                  applies_debuffs=[DebuffType.DECREASE_SPD], debuff_chance=0.5),
            Skill(name="Battering Ram", description="AoE decrease def + atk", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.DECREASE_DEF, DebuffType.DECREASE_ATK],
                  debuff_chance=1.0, cooldown=4),
        ],
        roles=[ChampionRole.DEBUFFER, ChampionRole.DECREASE_DEF, ChampionRole.SUPPORT],
        synergizes_with=["3", "8", "15"],
        ratings={"dragon": 9.0, "ice-golem": 9.0, "clan-boss": 7.0, "arena-classic": 8.0},
    ),
    Champion(
        id="10",
        name="Armiger",
        affinity=Affinity.FORCE,
        rarity=Rarity.UNCOMMON,
        faction=Faction.SACRED_ORDER,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=11000, attack=900, defense=700, speed=96,
            critical_rate=100, critical_damage=180, resistance=30, accuracy=220
        ),
        skills=[
            Skill(name="Humbling Blow", description="Turn meter reduction", skill_type=SkillType.ATTACK,
                  turn_meter_deplete=0.3),
            Skill(name="Reckless Assault", description="Enemy MAX HP damage", skill_type=SkillType.ATTACK,
                  turn_meter_deplete=0.3, cooldown=3),
        ],
        roles=[ChampionRole.TURN_METER_CONTROL, ChampionRole.ENEMY_MAX_HP],
        synergizes_with=["8", "7"],
        ratings={"spider": 9.0, "fire-knight": 9.5, "dragon": 7.0},
    ),

    # === RARE CHAMPIONS ===
    Champion(
        id="11",
        name="Frozen Banshee",
        affinity=Affinity.VOID,
        rarity=Rarity.RARE,
        faction=Faction.DARK_ELVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=13000, attack=1100, defense=900, speed=100,
            critical_rate=30, critical_damage=70, resistance=30, accuracy=230
        ),
        skills=[
            Skill(name="Frozen Claw", description="Place poison sensitivity", skill_type=SkillType.ATTACK),
            Skill(name="Howl of the Damned", description="4x poison", skill_type=SkillType.DEBUFF,
                  applies_debuffs=[DebuffType.POISON, DebuffType.POISON, DebuffType.POISON, DebuffType.POISON],
                  debuff_chance=0.7, cooldown=3),
        ],
        roles=[ChampionRole.POISONER, ChampionRole.DEBUFFER],
        synergizes_with=["4", "12", "14"],
        ratings={"clan-boss": 10.0, "dragon": 8.0},
    ),
    Champion(
        id="12",
        name="Kael",
        affinity=Affinity.MAGIC,
        rarity=Rarity.RARE,
        faction=Faction.DARK_ELVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=13500, attack=1200, defense=850, speed=103,
            critical_rate=85, critical_damage=170, resistance=30, accuracy=150
        ),
        aura=AuraInfo(stat="critical_rate", value=25, area="arena"),
        skills=[
            Skill(name="Dark Bolt", description="Single attack", skill_type=SkillType.ATTACK),
            Skill(name="Acid Rain", description="AoE poison", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.POISON, DebuffType.POISON], debuff_chance=0.4, cooldown=4),
            Skill(name="Disintegrate", description="High damage single", skill_type=SkillType.ATTACK,
                  multiplier=5.5, cooldown=5),
        ],
        roles=[ChampionRole.NUKER, ChampionRole.POISONER],
        synergizes_with=["11", "9"],
        ratings={"dragon": 8.5, "campaign": 9.0, "clan-boss": 7.0},
    ),
    Champion(
        id="13",
        name="Coldheart",
        affinity=Affinity.VOID,
        rarity=Rarity.RARE,
        faction=Faction.DARK_ELVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=12000, attack=1400, defense=700, speed=95,
            critical_rate=100, critical_damage=220, resistance=30, accuracy=250
        ),
        skills=[
            Skill(name="Calculated Shot", description="Single attack", skill_type=SkillType.ATTACK),
            Skill(name="Evil Eye", description="Enemy MAX HP + TM deplete", skill_type=SkillType.ATTACK,
                  turn_meter_deplete=1.0, cooldown=4),
            Skill(name="Heartseeker", description="4-hit attack with TM", skill_type=SkillType.ATTACK,
                  hits=4, turn_meter_deplete=0.25, cooldown=5),
        ],
        roles=[ChampionRole.NUKER, ChampionRole.TURN_METER_CONTROL, ChampionRole.ENEMY_MAX_HP],
        synergizes_with=["8", "10"],
        ratings={"spider": 10.0, "fire-knight": 10.0, "dragon": 8.5},
    ),
    Champion(
        id="14",
        name="Apothecary",
        affinity=Affinity.FORCE,
        rarity=Rarity.RARE,
        faction=Faction.HIGH_ELVES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=16000, attack=700, defense=900, speed=115,
            critical_rate=30, critical_damage=70, resistance=100, accuracy=50
        ),
        skills=[
            Skill(name="Staff Strike", description="Single attack", skill_type=SkillType.ATTACK),
            Skill(name="Boon of Speed", description="Speed buff + TM fill", skill_type=SkillType.BUFF,
                  targets="all_allies", turn_meter_fill=0.15, applies_buffs=[BuffType.INCREASE_SPD], buff_duration=2, cooldown=3),
            Skill(name="Soothing Chant", description="Heal + continuous heal", skill_type=SkillType.HEAL,
                  targets="single", applies_buffs=[BuffType.CONTINUOUS_HEAL], buff_duration=2, cooldown=3),
        ],
        roles=[ChampionRole.SUPPORT, ChampionRole.HEALER, ChampionRole.SPEED_BOOSTER],
        synergizes_with=["11", "4"],
        ratings={"clan-boss": 8.5, "dragon": 8.0, "spider": 7.5, "faction-wars": 9.0},
    ),
    Champion(
        id="15",
        name="Warmaiden",
        affinity=Affinity.FORCE,
        rarity=Rarity.RARE,
        faction=Faction.BARBARIANS,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=14000, attack=1100, defense=800, speed=100,
            critical_rate=80, critical_damage=150, resistance=50, accuracy=220
        ),
        skills=[
            Skill(name="Ferocious Charge", description="Single attack", skill_type=SkillType.ATTACK),
            Skill(name="Opportunity Strike", description="AoE + stun", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.STUN], debuff_chance=0.15, cooldown=4),
            Skill(name="Crumbling Blast", description="AoE decrease def", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.DECREASE_DEF], debuff_chance=1.0, cooldown=4),
        ],
        roles=[ChampionRole.DEBUFFER, ChampionRole.DECREASE_DEF, ChampionRole.NUKER],
        synergizes_with=["1", "3", "12"],
        ratings={"arena-classic": 8.5, "dragon": 8.0, "campaign": 8.5},
    ),

    # === MORE CHAMPIONS FOR TESTING ===
    Champion(
        id="16",
        name="Ultimate Deathknight",
        affinity=Affinity.MAGIC,
        rarity=Rarity.LEGENDARY,
        faction=Faction.UNDEAD_HORDES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=24000, attack=850, defense=1400, speed=95,
            critical_rate=20, critical_damage=60, resistance=200, accuracy=150
        ),
        skills=[
            Skill(name="Soul Harvest", description="AoE attack", skill_type=SkillType.ATTACK,
                  targets="all_enemies"),
            Skill(name="Eternal Protection", description="Unkillable buff", skill_type=SkillType.BUFF,
                  targets="all_allies", applies_buffs=[BuffType.UNKILLABLE, BuffType.BLOCK_DEBUFFS], buff_duration=1, cooldown=6),
        ],
        roles=[ChampionRole.TANK, ChampionRole.SUPPORT],
        synergizes_with=["4", "11"],
        ratings={"clan-boss": 9.5, "hydra": 8.0},
    ),
    Champion(
        id="17",
        name="Sicia Flametongue",
        affinity=Affinity.MAGIC,
        rarity=Rarity.LEGENDARY,
        faction=Faction.DEMONSPAWN,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=17000, attack=1300, defense=1000, speed=102,
            critical_rate=90, critical_damage=180, resistance=80, accuracy=200
        ),
        skills=[
            Skill(name="Searing Brand", description="HP burn attack", skill_type=SkillType.ATTACK,
                  applies_debuffs=[DebuffType.HP_BURN], debuff_chance=0.6),
            Skill(name="Immolation", description="AoE HP burn", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.HP_BURN], debuff_chance=1.0, cooldown=4),
            Skill(name="Hellfire", description="Detonate HP burns", skill_type=SkillType.ATTACK,
                  targets="all_enemies", cooldown=4),
        ],
        roles=[ChampionRole.HP_BURN, ChampionRole.NUKER, ChampionRole.AOE_NUKER],
        synergizes_with=["18"],
        ratings={"spider": 10.0, "hydra": 9.0, "doom-tower-hard": 8.5},
    ),
    Champion(
        id="18",
        name="Achak the Wendarin",
        affinity=Affinity.FORCE,
        rarity=Rarity.LEGENDARY,
        faction=Faction.OGRYN_TRIBES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=20000, attack=1100, defense=1150, speed=100,
            critical_rate=30, critical_damage=70, resistance=120, accuracy=200
        ),
        skills=[
            Skill(name="Frozen Swipe", description="Freeze attack", skill_type=SkillType.ATTACK,
                  applies_debuffs=[DebuffType.FREEZE], debuff_chance=0.3),
            Skill(name="Blizzard", description="AoE freeze", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.FREEZE, DebuffType.HP_BURN], debuff_chance=0.5, cooldown=4),
            Skill(name="Ice Fortress", description="Shield + freeze", skill_type=SkillType.BUFF,
                  targets="all_allies", applies_buffs=[BuffType.SHIELD], buff_duration=2, cooldown=5),
        ],
        roles=[ChampionRole.CROWD_CONTROL, ChampionRole.HP_BURN, ChampionRole.SHIELDER],
        synergizes_with=["17"],
        ratings={"spider": 9.5, "doom-tower-normal": 8.5},
    ),
    Champion(
        id="19",
        name="Deacon Armstrong",
        affinity=Affinity.VOID,
        rarity=Rarity.EPIC,
        faction=Faction.SACRED_ORDER,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=17500, attack=1050, defense=1100, speed=108,
            critical_rate=35, critical_damage=80, resistance=100, accuracy=230
        ),
        aura=AuraInfo(stat="speed", value=19, area="all-battles"),
        skills=[
            Skill(name="Censure", description="Decrease def attack", skill_type=SkillType.ATTACK,
                  applies_debuffs=[DebuffType.DECREASE_DEF], debuff_chance=0.6),
            Skill(name="Sermon of War", description="TM fill + decrease def", skill_type=SkillType.BUFF,
                  targets="all_allies", turn_meter_fill=0.2, cooldown=4),
            Skill(name="Preach of Humility", description="AoE decrease def", skill_type=SkillType.ATTACK,
                  targets="all_enemies", applies_debuffs=[DebuffType.DECREASE_DEF], debuff_chance=1.0, cooldown=4),
        ],
        roles=[ChampionRole.DEBUFFER, ChampionRole.DECREASE_DEF, ChampionRole.SPEED_BOOSTER, ChampionRole.SPEED_LEAD],
        synergizes_with=["1", "3"],
        ratings={"arena-classic": 9.0, "dragon": 8.5, "doom-tower-normal": 8.0},
    ),
    Champion(
        id="20",
        name="Skullcrusher",
        affinity=Affinity.FORCE,
        rarity=Rarity.EPIC,
        faction=Faction.OGRYN_TRIBES,
        level=60,
        rank=6,
        total_stats=ChampionStats(
            hp=19000, attack=950, defense=1250, speed=96,
            critical_rate=30, critical_damage=70, resistance=150, accuracy=100
        ),
        skills=[
            Skill(name="Commanding Presence", description="Single attack", skill_type=SkillType.ATTACK),
            Skill(name="Unyielding Rage", description="Counterattack buff", skill_type=SkillType.BUFF,
                  targets="all_allies", applies_buffs=[BuffType.COUNTER_ATTACK, BuffType.ALLY_PROTECTION], buff_duration=2, cooldown=4),
        ],
        roles=[ChampionRole.COUNTER_ATTACK, ChampionRole.ALLY_PROTECT, ChampionRole.TANK],
        synergizes_with=["4", "11", "14"],
        ratings={"clan-boss": 10.0, "faction-wars": 8.5},
    ),
]
