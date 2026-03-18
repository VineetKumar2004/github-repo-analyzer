"""Rich console formatting for GitHub repository analysis output."""

import sys
from datetime import datetime, timezone
from typing import Any, Optional
from rich.console import Console  # type: ignore[import]
from rich.table import Table  # type: ignore[import]
from rich.panel import Panel  # type: ignore[import]
from rich.text import Text  # type: ignore[import]
from rich import box  # type: ignore[import]

# Fix Windows encoding: force UTF-8 on stdout/stderr to prevent UnicodeEncodeError
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

console = Console(force_terminal=True)


def format_number(num: int) -> str:
    """Format large numbers with commas (e.g., 1,234,567)."""
    return f"{num:,}"


def format_date(date_str: Optional[str]) -> str:
    """Format an ISO 8601 date string into a human-readable format."""
    if not date_str:
        return "N/A"
    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    return dt.strftime("%b %d, %Y %H:%M UTC")


def time_ago(date_str: Optional[str]) -> str:
    """Convert an ISO 8601 date string to a 'time ago' format."""
    if not date_str:
        return "N/A"
    dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
    now = datetime.now(timezone.utc)
    diff = now - dt

    if diff.days > 365:
        years = diff.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "just now"


def print_header():
    """Print the application header banner."""
    banner = Text()
    banner.append("+================================================+\n", style="bold cyan")
    banner.append("|    ", style="bold cyan")
    banner.append("[*] GitHub Repository Analyzer [+]", style="bold white")
    banner.append("    |\n", style="bold cyan")
    banner.append("+================================================+", style="bold cyan")
    console.print(banner)
    console.print()


def print_repo_metadata(data: dict[str, Any]) -> None:
    """Display repository metadata in a formatted panel."""
    # Build info lines
    lines: list[str] = []
    lines.append(f"[bold cyan]>> Repository:[/]  {data.get('full_name', 'N/A')}")
    lines.append(f"[bold cyan]>> Description:[/] {data.get('description') or 'No description'}")
    lines.append(f"[bold cyan]>> URL:[/]         {data.get('html_url', 'N/A')}")
    lines.append(f"[bold cyan]>> Homepage:[/]    {data.get('homepage') or 'N/A'}")
    lines.append("")

    # Stats row
    stars = format_number(data.get("stargazers_count", 0))
    forks = format_number(data.get("forks_count", 0))
    watchers = format_number(data.get("subscribers_count", 0))
    issues = format_number(data.get("open_issues_count", 0))
    size_kb = data.get("size", 0)
    size_mb = size_kb / 1024

    lines.append(f"[yellow]* Stars:[/] {stars}    [green]Y Forks:[/] {forks}    "
                 f"[blue]# Watchers:[/] {watchers}    [red]! Open Issues:[/] {issues}")
    lines.append(f"[bold cyan]> Size:[/] {size_mb:.1f} MB    "
                 f"[bold cyan]> Language:[/] {data.get('language') or 'N/A'}")
    lines.append("")

    # Dates
    lines.append(f"[dim]~ Created:  {format_date(data.get('created_at'))}[/]")
    lines.append(f"[dim]~ Updated:  {format_date(data.get('updated_at'))} ({time_ago(data.get('updated_at'))})[/]")
    lines.append(f"[dim]~ Pushed:   {format_date(data.get('pushed_at'))} ({time_ago(data.get('pushed_at'))})[/]")

    # Flags
    flags: list[str] = []
    if data.get("fork"):
        flags.append("Fork")
    if data.get("archived"):
        flags.append("Archived")
    if data.get("disabled"):
        flags.append("Disabled")
    if data.get("is_template"):
        flags.append("Template")
    license_info = data.get("license")
    if license_info:
        flags.append(f"{license_info.get('spdx_id', 'License')}")
    if data.get("has_wiki"):
        flags.append("Wiki")
    if data.get("has_discussions"):
        flags.append("Discussions")

    if flags:
        lines.append("")
        lines.append(f"[bold cyan]Flags:[/] {' | '.join(flags)}")

    # Default branch
    lines.append(f"[bold cyan]> Default Branch:[/] {data.get('default_branch', 'N/A')}")

    panel_content = "\n".join(lines)
    panel = Panel(
        panel_content,
        title="[bold white]Repository Overview[/]",
        border_style="cyan",
        padding=(1, 2),
    )
    console.print(panel)


def print_contributors(contributors: list[dict[str, Any]]) -> None:
    """Display top contributors in a table."""
    if not contributors:
        console.print("[yellow]No contributor data available.[/]")
        return

    table = Table(
        title="Top Contributors",
        box=box.ROUNDED,
        border_style="green",
        title_style="bold green",
        show_lines=False,
    )

    table.add_column("#", style="dim", width=4, justify="right")
    table.add_column("Contributor", style="bold white", min_width=20)
    table.add_column("Contributions", style="cyan", justify="right", min_width=15)
    table.add_column("Profile", style="dim blue", min_width=30)

    for i, contrib in enumerate(contributors, 1):
        contributions = contrib.get("contributions", 0)
        table.add_row(
            str(i),
            contrib.get("login", "Unknown"),
            format_number(contributions),
            contrib.get("html_url", "N/A"),
        )

    console.print(table)


def print_commit_activity(activity: list[dict[str, Any]]) -> None:
    """Display weekly commit activity as a chart."""
    if not activity:
        console.print("[yellow]Commit activity data is not available yet. GitHub may still be computing stats.[/]")
        return

    console.print()
    console.print("[bold magenta]>> Commit Activity (Last 12 Weeks)[/]")
    console.print()

    # Take last 12 weeks
    recent: list[dict[str, Any]] = activity[-12:] if len(activity) >= 12 else activity  # type: ignore

    max_commits: int = int(max((int(week.get("total", 0)) for week in recent), default=1))
    if max_commits == 0:
        max_commits = 1

    bar_max_width = 40

    for week in recent:
        total: int = int(week.get("total", 0))
        timestamp: int = int(week.get("week", 0))
        week_date = datetime.fromtimestamp(timestamp, tz=timezone.utc).strftime("%b %d")

        bar_width = int((total / max_commits) * bar_max_width)  # type: ignore[operator]
        bar = "#" * bar_width + "-" * (bar_max_width - bar_width)

        color = "green" if total > 0 else "dim"
        console.print(f"  [dim]{week_date}[/]  [{color}]{bar}[/]  [bold]{total:>4}[/] commits")

    # Summary
    total_commits = sum(week.get("total", 0) for week in recent)
    avg_commits = total_commits / len(recent) if recent else 0
    console.print()
    console.print(f"  [bold cyan]Total (12 weeks):[/] {format_number(total_commits)} commits  |  "
                  f"[bold cyan]Average:[/] {avg_commits:.1f} commits/week")


def print_recent_commits(commits: list[dict[str, Any]]) -> None:
    """Display recent commits in a table."""
    if not commits:
        console.print("[yellow]No recent commits found.[/]")
        return

    table = Table(
        title="Recent Commits",
        box=box.ROUNDED,
        border_style="magenta",
        title_style="bold magenta",
        show_lines=True,
    )

    table.add_column("SHA", style="yellow", width=9)
    table.add_column("Message", style="white", min_width=40, max_width=60)
    table.add_column("Author", style="cyan", min_width=15)
    table.add_column("Date", style="dim", min_width=15)

    for commit in commits:
        sha = commit.get("sha", "")[:7]
        commit_data = commit.get("commit", {})
        message = commit_data.get("message", "No message").split("\n")[0]  # First line only
        if len(message) > 55:
            message = message[:52] + "..."

        author_data = commit_data.get("author", {})
        author = author_data.get("name", "Unknown")
        date = time_ago(author_data.get("date", ""))

        table.add_row(sha, message, author, date)

    console.print(table)


def print_languages(languages: dict[str, int]) -> None:
    """Display language breakdown with percentage bars."""
    if not languages:
        console.print("[yellow]No language data available.[/]")
        return

    console.print()
    console.print("[bold blue]>> Language Breakdown[/]")
    console.print()

    total_bytes = sum(languages.values())
    if total_bytes == 0:
        console.print("[dim]  No language data.[/]")
        return

    # Color palette for languages
    colors = ["cyan", "green", "yellow", "magenta", "red", "blue", "white"]
    bar_width = 30

    for i, (lang, bytes_count) in enumerate(languages.items()):
        percentage = (bytes_count / total_bytes) * 100
        filled = int((percentage / 100) * bar_width)
        color = colors[i % len(colors)]

        bar = f"[{color}]{'#' * filled}[/][dim]{'-' * (bar_width - filled)}[/]"
        console.print(f"  {lang:<15} {bar}  [bold]{percentage:>5.1f}%[/]")

    console.print()


def print_releases(releases: list[dict[str, Any]]) -> None:
    """Display recent releases."""
    if not releases:
        console.print("[dim]  No releases found.[/]")
        return

    table = Table(
        title="Recent Releases",
        box=box.ROUNDED,
        border_style="yellow",
        title_style="bold yellow",
    )

    table.add_column("Tag", style="bold cyan", min_width=15)
    table.add_column("Name", style="white", min_width=25)
    table.add_column("Published", style="dim", min_width=15)
    table.add_column("Type", style="green", min_width=12)

    for release in releases:
        tag = release.get("tag_name", "N/A")
        name = release.get("name", "N/A") or tag
        if len(name) > 30:
            name = name[:27] + "..."
        published = time_ago(release.get("published_at", ""))
        release_type = "[red]Pre-release[/]" if release.get("prerelease") else "[green]Stable[/]"
        if release.get("draft"):
            release_type = "[yellow]Draft[/]"

        table.add_row(tag, name, published, release_type)

    console.print(table)


def print_rate_limit(rate_data: dict[str, Any]) -> None:
    """Display API rate limit information."""
    core = rate_data.get("resources", {}).get("core", {})
    remaining = core.get("remaining", 0)
    limit = core.get("limit", 0)
    reset_ts = core.get("reset", 0)
    reset_time = datetime.fromtimestamp(reset_ts, tz=timezone.utc).strftime("%H:%M:%S UTC")

    color = "green" if remaining > 10 else "yellow" if remaining > 0 else "red"
    console.print(f"\n[dim]API Rate Limit: [{color}]{remaining}/{limit}[/] remaining  |  Resets at {reset_time}[/]")


def print_error(message: str):
    """Display an error message."""
    console.print(f"\n[bold red][X] Error:[/] {message}\n")


def print_success(message: str):
    """Display a success message."""
    console.print(f"[bold green][OK][/] {message}")


def print_separator():
    """Print a visual separator."""
    console.print()
    console.rule(style="dim")
    console.print()
