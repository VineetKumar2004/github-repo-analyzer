"""Command-line interface for GitHub Repository Analyzer."""

import argparse
import sys
import os

from github_analyzer import __version__  # type: ignore[import]
from github_analyzer.api import GitHubAPI, GitHubAPIError  # type: ignore[import]
from github_analyzer.formatter import (  # type: ignore[import]
    console,
    print_header,
    print_repo_metadata,
    print_contributors,
    print_commit_activity,
    print_recent_commits,
    print_languages,
    print_releases,
    print_rate_limit,
    print_error,
    print_separator,
)


def parse_repo_arg(repo_arg: str) -> tuple[str, str]:
    """
    Parse a repository argument into owner and repo name.

    Accepts formats:
        - owner/repo
        - https://github.com/owner/repo
        - github.com/owner/repo

    Args:
        repo_arg: The repository identifier string.

    Returns:
        A tuple of (owner, repo).

    Raises:
        argparse.ArgumentTypeError: If the format is invalid.
    """
    # Strip trailing slashes and .git suffix
    repo_arg = repo_arg.rstrip("/")
    repo_arg = repo_arg.removesuffix(".git")

    # Handle URL formats
    if "github.com" in repo_arg:
        parts = repo_arg.split("github.com/")
        if len(parts) == 2:
            repo_arg = parts[1]

    # Split into owner/repo
    parts = repo_arg.split("/")
    if len(parts) != 2 or not parts[0] or not parts[1]:
        raise argparse.ArgumentTypeError(
            f"Invalid repository format: '{repo_arg}'. "
            "Use 'owner/repo' or 'https://github.com/owner/repo'."
        )

    return parts[0], parts[1]


def build_parser() -> argparse.ArgumentParser:
    """Build and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="github-analyzer",
        description="🔍 Analyze GitHub repositories — view stats, contributors, commits, and more.",
        epilog=(
            "Examples:\n"
            "  python main.py facebook/react\n"
            "  python main.py https://github.com/torvalds/linux --top 20\n"
            "  python main.py pallets/flask --section contributors\n"
            "  python main.py microsoft/vscode --token ghp_xxxx\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "repository",
        type=str,
        help="GitHub repository in 'owner/repo' format or full GitHub URL",
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "-t", "--token",
        type=str,
        default=os.environ.get("GITHUB_TOKEN"),
        help="GitHub personal access token (or set GITHUB_TOKEN env var)",
    )

    parser.add_argument(
        "-s", "--section",
        type=str,
        choices=["all", "overview", "contributors", "commits", "languages", "releases", "activity"],
        default="all",
        help="Which section to display (default: all)",
    )

    parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="Number of top contributors/recent commits to show (default: 10)",
    )

    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )

    return parser


def run_analysis(owner: str, repo: str, api: GitHubAPI, section: str, top: int):
    """
    Run the full or partial analysis and print results.

    Args:
        owner: Repository owner.
        repo: Repository name.
        api: Initialized GitHubAPI instance.
        section: Which section(s) to display.
        top: Number of items to show in lists.
    """
    show_all = section == "all"

    # --- Repository Overview ---
    if show_all or section == "overview":
        try:
            with console.status("[cyan]Fetching repository metadata...[/]", spinner="dots"):
                metadata = api.get_repo_metadata(owner, repo)
            print_repo_metadata(metadata)
        except GitHubAPIError as e:
            print_error(str(e))
            return  # Can't continue without basic repo info
        print_separator()

    # --- Languages ---
    if show_all or section == "languages":
        try:
            with console.status("[cyan]Fetching language breakdown...[/]", spinner="dots"):
                languages = api.get_languages(owner, repo)
            print_languages(languages)
        except GitHubAPIError as e:
            print_error(f"Could not fetch languages: {e.message}")
        print_separator()

    # --- Contributors ---
    if show_all or section == "contributors":
        try:
            with console.status("[cyan]Fetching contributors...[/]", spinner="dots"):
                contributors = api.get_contributors(owner, repo, limit=top)
            print_contributors(contributors)
        except GitHubAPIError as e:
            print_error(f"Could not fetch contributors: {e.message}")
        print_separator()

    # --- Commit Activity ---
    if show_all or section == "activity":
        try:
            with console.status("[cyan]Fetching commit activity...[/]", spinner="dots"):
                activity = api.get_commit_activity(owner, repo)
            print_commit_activity(activity)
        except GitHubAPIError as e:
            print_error(f"Could not fetch commit activity: {e.message}")
        print_separator()

    # --- Recent Commits ---
    if show_all or section == "commits":
        try:
            with console.status("[cyan]Fetching recent commits...[/]", spinner="dots"):
                commits = api.get_recent_commits(owner, repo, limit=top)
            print_recent_commits(commits)
        except GitHubAPIError as e:
            print_error(f"Could not fetch commits: {e.message}")
        print_separator()

    # --- Releases ---
    if show_all or section == "releases":
        try:
            with console.status("[cyan]Fetching releases...[/]", spinner="dots"):
                releases = api.get_releases(owner, repo, limit=5)
            print_releases(releases)
        except GitHubAPIError as e:
            print_error(f"Could not fetch releases: {e.message}")
        print_separator()

    # --- Rate Limit ---
    try:
        rate_data = api.get_rate_limit()
        print_rate_limit(rate_data)
    except GitHubAPIError:
        pass  # Silently skip rate limit display


def main():
    """Main entry point for the CLI."""
    parser = build_parser()
    args = parser.parse_args()

    # Parse repository argument
    try:
        owner, repo = parse_repo_arg(args.repository)
    except argparse.ArgumentTypeError as e:
        print_error(str(e))
        sys.exit(1)

    # Handle no-color mode
    if args.no_color:
        console.no_color = True

    # Print header
    print_header()
    console.print(f"[dim]Analyzing [bold]{owner}/{repo}[/bold]...[/]\n")

    # Initialize API client
    api = GitHubAPI(token=args.token)

    # Run analysis
    try:
        run_analysis(owner, repo, api, args.section, args.top)
    except KeyboardInterrupt:
        console.print("\n[yellow]Analysis cancelled.[/]")
        sys.exit(0)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)

    console.print()
