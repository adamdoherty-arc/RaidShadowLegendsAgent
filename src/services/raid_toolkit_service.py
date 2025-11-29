"""
Service for integrating with Raid Toolkit to extract account data.

IMPORTANT: Raid Toolkit requires:
1. The RTK desktop app to be installed and running on Windows
2. Raid Shadow Legends game client to be running
3. RTK captures data from the running game

For setup instructions, visit: https://raidtoolkit.com/
"""

from typing import Optional
from ..models import Champion, ChampionStats, Affinity, Rarity, Faction


class RaidToolkitService:
    """Service to extract champion data from Raid via Raid Toolkit."""

    def __init__(self):
        self._client = None
        self._connected = False

    async def connect(self) -> bool:
        """
        Connect to Raid Toolkit.

        Returns True if connection successful.
        """
        try:
            from raidtoolkit import RaidToolkitClient

            self._client = RaidToolkitClient()
            await self._client.connect()
            self._connected = True
            return True
        except ImportError:
            print("Raid Toolkit not installed. Run: pip install raidtoolkit")
            return False
        except Exception as e:
            print(f"Failed to connect to Raid Toolkit: {e}")
            print("Make sure RTK app is running and game is open.")
            return False

    async def disconnect(self):
        """Disconnect from Raid Toolkit."""
        if self._client:
            await self._client.close()
        self._connected = False

    async def get_accounts(self) -> list[dict]:
        """Get all connected game accounts."""
        if not self._connected:
            raise RuntimeError("Not connected to Raid Toolkit")

        accounts = await self._client.get_accounts()
        return accounts

    async def get_champions(self, account_id: Optional[str] = None) -> list[Champion]:
        """
        Get all champions from your Raid account.

        Args:
            account_id: Specific account ID, or None for first account

        Returns:
            List of Champion objects from your roster
        """
        if not self._connected:
            raise RuntimeError("Not connected to Raid Toolkit")

        # Get account if not specified
        if not account_id:
            accounts = await self.get_accounts()
            if not accounts:
                raise RuntimeError("No Raid accounts found")
            account_id = accounts[0]["id"]

        # Fetch heroes from RTK
        raw_heroes = await self._client.get_heroes(account_id)

        champions = []
        for hero in raw_heroes:
            champ = self._convert_hero(hero)
            if champ:
                champions.append(champ)

        return champions

    def _convert_hero(self, hero: dict) -> Optional[Champion]:
        """Convert RTK hero data to our Champion model."""
        try:
            # Map RTK affinity to our enum
            affinity_map = {
                "Magic": Affinity.MAGIC,
                "Spirit": Affinity.SPIRIT,
                "Force": Affinity.FORCE,
                "Void": Affinity.VOID,
            }

            # Map RTK rarity to our enum
            rarity_map = {
                "Common": Rarity.COMMON,
                "Uncommon": Rarity.UNCOMMON,
                "Rare": Rarity.RARE,
                "Epic": Rarity.EPIC,
                "Legendary": Rarity.LEGENDARY,
            }

            # Extract stats
            stats_data = hero.get("stats", {})
            base_stats = ChampionStats(
                hp=stats_data.get("Health", 0),
                attack=stats_data.get("Attack", 0),
                defense=stats_data.get("Defense", 0),
                speed=stats_data.get("Speed", 0),
                critical_rate=stats_data.get("CriticalChance", 0) * 100,
                critical_damage=stats_data.get("CriticalDamage", 0) * 100,
                resistance=stats_data.get("Resistance", 0),
                accuracy=stats_data.get("Accuracy", 0),
            )

            return Champion(
                id=str(hero.get("id", "")),
                name=hero.get("name", "Unknown"),
                affinity=affinity_map.get(hero.get("affinity"), Affinity.VOID),
                rarity=rarity_map.get(hero.get("rarity"), Rarity.RARE),
                faction=self._parse_faction(hero.get("faction", "")),
                level=hero.get("level", 1),
                rank=hero.get("rank", 1),
                ascension=hero.get("ascension", 0),
                base_stats=base_stats,
                total_stats=base_stats,  # TODO: Calculate with gear
                in_vault=hero.get("inVault", False),
                locked=hero.get("locked", False),
            )
        except Exception as e:
            print(f"Failed to convert hero: {e}")
            return None

    def _parse_faction(self, faction_str: str) -> Faction:
        """Parse faction string to enum."""
        faction_map = {
            "BannerLords": Faction.BANNER_LORDS,
            "HighElves": Faction.HIGH_ELVES,
            "SacredOrder": Faction.SACRED_ORDER,
            "Barbarians": Faction.BARBARIANS,
            "OgrynTribes": Faction.OGRYN_TRIBES,
            "Lizardmen": Faction.LIZARDMEN,
            "Skinwalkers": Faction.SKINWALKERS,
            "Orcs": Faction.ORCS,
            "Demonspawn": Faction.DEMONSPAWN,
            "UndeadHordes": Faction.UNDEAD_HORDES,
            "DarkElves": Faction.DARK_ELVES,
            "KnightRevenant": Faction.KNIGHT_REVENANT,
            "Dwarves": Faction.DWARVES,
            "Shadowkin": Faction.SHADOWKIN,
            "SylvanWatchers": Faction.SYLVAN_WATCHERS,
        }
        return faction_map.get(faction_str, Faction.BARBARIANS)


# Synchronous wrapper for easier CLI usage
class SyncRaidToolkit:
    """Synchronous wrapper around RaidToolkitService."""

    def __init__(self):
        self._async_service = RaidToolkitService()

    def get_champions(self) -> list[Champion]:
        """Get champions synchronously."""
        import asyncio

        async def _fetch():
            await self._async_service.connect()
            try:
                return await self._async_service.get_champions()
            finally:
                await self._async_service.disconnect()

        return asyncio.run(_fetch())
