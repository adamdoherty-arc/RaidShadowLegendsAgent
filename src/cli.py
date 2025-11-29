"""
Command-line interface for Raid Team Manager.
"""

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from typing import Optional

from .models import Champion, Event, EventType, EventRequirement
from .services import TeamOptimizer

app = typer.Typer(
    name="raid",
    help="Raid Shadow Legends Team Manager - Optimize your teams!",
)
console = Console()


@app.command()
def sync():
    """
    Sync champions from Raid Shadow Legends via Raid Toolkit.

    Requires:
    - Raid Toolkit desktop app running
    - Raid Shadow Legends game open
    """
    console.print("[bold blue]Connecting to Raid Toolkit...[/bold blue]")

    try:
        from .services.raid_toolkit_service import SyncRaidToolkit

        rtk = SyncRaidToolkit()
        champions = rtk.get_champions()

        console.print(f"[green]Successfully synced {len(champions)} champions![/green]")

        # Save to local storage
        _save_champions(champions)

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        console.print("\n[yellow]Make sure:[/yellow]")
        console.print("  1. Raid Toolkit app is installed and running")
        console.print("  2. Raid Shadow Legends is open")
        console.print("  3. You've installed raidtoolkit: pip install raidtoolkit")
        raise typer.Exit(1)


@app.command()
def roster():
    """Display your champion roster."""
    champions = _load_champions()

    if not champions:
        console.print("[yellow]No champions found. Run 'raid sync' first.[/yellow]")
        raise typer.Exit(1)

    table = Table(title="Your Champion Roster")
    table.add_column("Name", style="cyan")
    table.add_column("Rarity", style="magenta")
    table.add_column("Affinity")
    table.add_column("Faction")
    table.add_column("Level")
    table.add_column("Rank")
    table.add_column("Power", justify="right")

    # Sort by power
    champions.sort(key=lambda c: c.power, reverse=True)

    for champ in champions[:50]:  # Show top 50
        affinity_colors = {
            "magic": "blue",
            "spirit": "green",
            "force": "red",
            "void": "magenta",
        }
        affinity_color = affinity_colors.get(champ.affinity, "white")

        table.add_row(
            champ.name,
            champ.rarity.title(),
            f"[{affinity_color}]{champ.affinity.title()}[/{affinity_color}]",
            champ.faction.replace("-", " ").title(),
            str(champ.level),
            "⭐" * champ.rank,
            str(champ.power),
        )

    console.print(table)
    console.print(f"\n[dim]Showing top 50 of {len(champions)} champions[/dim]")


@app.command()
def suggest(
    content: str = typer.Argument(
        ...,
        help="Content type: dragon, spider, fire-knight, ice-golem, clan-boss, arena, hydra",
    ),
    difficulty: Optional[int] = typer.Option(
        None, "--level", "-l", help="Difficulty level (e.g., 25 for Dragon 25)"
    ),
):
    """Suggest the best team for specific content."""
    champions = _load_champions()

    if not champions:
        console.print("[yellow]No champions found. Run 'raid sync' first.[/yellow]")
        raise typer.Exit(1)

    # Map content string to event type
    content_map = {
        "dragon": EventType.DRAGON,
        "spider": EventType.SPIDER,
        "fire-knight": EventType.FIRE_KNIGHT,
        "fk": EventType.FIRE_KNIGHT,
        "ice-golem": EventType.ICE_GOLEM,
        "ig": EventType.ICE_GOLEM,
        "clan-boss": EventType.CLAN_BOSS,
        "cb": EventType.CLAN_BOSS,
        "arena": EventType.ARENA_CLASSIC,
        "hydra": EventType.HYDRA,
    }

    event_type = content_map.get(content.lower())
    if not event_type:
        console.print(f"[red]Unknown content type: {content}[/red]")
        console.print(f"Valid options: {', '.join(content_map.keys())}")
        raise typer.Exit(1)

    event = Event(
        id=f"{event_type}-{difficulty or 'any'}",
        name=f"{content.title()}{f' {difficulty}' if difficulty else ''}",
        event_type=event_type,
        difficulty=difficulty,
        requirements=EventRequirement(),
    )

    optimizer = TeamOptimizer(champions)
    team = optimizer.suggest_team(event)

    # Display suggested team
    console.print(Panel(f"[bold]Suggested Team for {event.name}[/bold]"))

    table = Table()
    table.add_column("Pos", justify="center")
    table.add_column("Champion", style="cyan")
    table.add_column("Stats")
    table.add_column("Power", justify="right")

    for slot in team.slots:
        if slot.champion:
            c = slot.champion
            stats = f"SPD:{c.total_stats.speed} | ACC:{c.total_stats.accuracy}"
            table.add_row(
                str(slot.position),
                f"{c.name} ({c.rarity.title()})",
                stats,
                str(c.power),
            )

    console.print(table)
    console.print(f"\n[bold]Total Team Power:[/bold] {team.total_power}")


@app.command()
def faction_wars():
    """Suggest teams for all Faction Wars."""
    champions = _load_champions()

    if not champions:
        console.print("[yellow]No champions found. Run 'raid sync' first.[/yellow]")
        raise typer.Exit(1)

    optimizer = TeamOptimizer(champions)
    teams = optimizer.suggest_faction_wars_teams()

    console.print(Panel("[bold]Faction Wars Teams[/bold]"))

    for faction, team in sorted(teams.items()):
        console.print(f"\n[bold cyan]{faction.replace('-', ' ').title()}[/bold cyan]")

        names = [s.champion.name for s in team.slots if s.champion]
        console.print(f"  {', '.join(names)}")
        console.print(f"  [dim]Total Power: {team.total_power}[/dim]")


@app.command()
def demo():
    """Load sample champion data for testing (no Raid Toolkit needed)."""
    from .data import SAMPLE_CHAMPIONS

    _save_champions(SAMPLE_CHAMPIONS)
    console.print(f"[green]Loaded {len(SAMPLE_CHAMPIONS)} sample champions![/green]")
    console.print("[dim]You can now use 'raid roster', 'raid suggest dragon', etc.[/dim]")


@app.command()
def compare(
    champ1: str = typer.Argument(..., help="First champion name"),
    champ2: str = typer.Argument(..., help="Second champion name"),
):
    """Compare two champions side by side."""
    champions = _load_champions()

    # Find champions by name (case-insensitive partial match)
    def find_champ(name: str) -> Optional[Champion]:
        name_lower = name.lower()
        for c in champions:
            if name_lower in c.name.lower():
                return c
        return None

    c1 = find_champ(champ1)
    c2 = find_champ(champ2)

    if not c1:
        console.print(f"[red]Champion not found: {champ1}[/red]")
        raise typer.Exit(1)
    if not c2:
        console.print(f"[red]Champion not found: {champ2}[/red]")
        raise typer.Exit(1)

    table = Table(title="Champion Comparison")
    table.add_column("Stat")
    table.add_column(c1.name, style="cyan")
    table.add_column(c2.name, style="magenta")

    comparisons = [
        ("Rarity", c1.rarity.title(), c2.rarity.title()),
        ("Affinity", c1.affinity.title(), c2.affinity.title()),
        ("Level", str(c1.level), str(c2.level)),
        ("Rank", "⭐" * c1.rank, "⭐" * c2.rank),
        ("HP", str(c1.total_stats.hp), str(c2.total_stats.hp)),
        ("ATK", str(c1.total_stats.attack), str(c2.total_stats.attack)),
        ("DEF", str(c1.total_stats.defense), str(c2.total_stats.defense)),
        ("SPD", str(c1.total_stats.speed), str(c2.total_stats.speed)),
        ("C.RATE", f"{c1.total_stats.critical_rate:.0f}%", f"{c2.total_stats.critical_rate:.0f}%"),
        ("C.DMG", f"{c1.total_stats.critical_damage:.0f}%", f"{c2.total_stats.critical_damage:.0f}%"),
        ("RES", str(c1.total_stats.resistance), str(c2.total_stats.resistance)),
        ("ACC", str(c1.total_stats.accuracy), str(c2.total_stats.accuracy)),
        ("Power", str(c1.power), str(c2.power)),
    ]

    for stat, v1, v2 in comparisons:
        table.add_row(stat, v1, v2)

    console.print(table)


# Storage helpers (simple JSON file storage)
import json
from pathlib import Path

DATA_DIR = Path.home() / ".raid-team-manager"
CHAMPIONS_FILE = DATA_DIR / "champions.json"


def _save_champions(champions: list[Champion]):
    """Save champions to local storage."""
    DATA_DIR.mkdir(exist_ok=True)
    data = [c.model_dump() for c in champions]
    CHAMPIONS_FILE.write_text(json.dumps(data, indent=2))
    console.print(f"[dim]Saved to {CHAMPIONS_FILE}[/dim]")


def _load_champions() -> list[Champion]:
    """Load champions from local storage."""
    if not CHAMPIONS_FILE.exists():
        return []
    try:
        data = json.loads(CHAMPIONS_FILE.read_text())
        return [Champion(**c) for c in data]
    except Exception:
        return []


if __name__ == "__main__":
    app()
