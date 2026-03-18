"""GitHub REST API client for fetching repository data."""

import time
import requests  # type: ignore[import]
from typing import Any, Optional


BASE_URL = "https://api.github.com"


class GitHubAPIError(Exception):
    """Custom exception for GitHub API errors."""

    def __init__(self, status_code: int, message: str):
        self.status_code = status_code
        self.message = message
        super().__init__(f"GitHub API Error ({status_code}): {message}")


class GitHubAPI:
    """Client for interacting with the GitHub REST API."""

    def __init__(self, token: Optional[str] = None):
        """
        Initialize the GitHub API client.

        Args:
            token: Optional GitHub personal access token for higher rate limits.
        """
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/vnd.github.v3+json",
            "User-Agent": "GitHub-Repo-Analyzer-CLI/1.0",
        })
        if token:
            self.session.headers["Authorization"] = f"token {token}"

    def _request(self, endpoint: str, params: Optional[dict] = None) -> Any:
        """
        Make a GET request to the GitHub API.

        Args:
            endpoint: API endpoint path (e.g., '/repos/owner/repo').
            params: Optional query parameters.

        Returns:
            Parsed JSON response.

        Raises:
            GitHubAPIError: If the API returns an error.
        """
        url = f"{BASE_URL}{endpoint}"
        try:
            response = self.session.get(url, params=params, timeout=15)
        except requests.ConnectionError:
            raise GitHubAPIError(0, "Unable to connect to GitHub API. Check your internet connection.")
        except requests.Timeout:
            raise GitHubAPIError(0, "Request timed out. Please try again.")

        if response.status_code == 404:
            raise GitHubAPIError(404, "Repository not found. Check the owner/repo format.")
        elif response.status_code == 403:
            raise GitHubAPIError(403, "API rate limit exceeded. Use a --token for higher limits.")
        elif response.status_code == 202:
            # GitHub is computing statistics asynchronously; return empty list
            return []
        elif response.status_code != 200:
            raise GitHubAPIError(response.status_code, response.json().get("message", "Unknown error"))

        return response.json()

    def get_repo_metadata(self, owner: str, repo: str) -> dict:
        """
        Fetch repository metadata.

        Args:
            owner: Repository owner (user or organization).
            repo: Repository name.

        Returns:
            Dictionary containing repository metadata.
        """
        return self._request(f"/repos/{owner}/{repo}")

    def get_contributors(self, owner: str, repo: str, limit: int = 10) -> list:
        """
        Fetch top contributors for a repository.

        Args:
            owner: Repository owner.
            repo: Repository name.
            limit: Maximum number of contributors to return.

        Returns:
            List of contributor dictionaries.
        """
        return self._request(
            f"/repos/{owner}/{repo}/contributors",
            params={"per_page": limit, "anon": "false"},
        )

    def get_commit_activity(self, owner: str, repo: str) -> list:
        """
        Fetch weekly commit activity for the last year.
        Retries up to 3 times if GitHub is still computing the stats.

        Args:
            owner: Repository owner.
            repo: Repository name.

        Returns:
            List of weekly commit activity data.
        """
        for attempt in range(3):
            result = self._request(f"/repos/{owner}/{repo}/stats/commit_activity")
            if isinstance(result, list) and len(result) > 0:
                return result
            # GitHub is still computing, wait and retry
            if attempt < 2:
                time.sleep(2)
        return result if isinstance(result, list) else []

    def get_recent_commits(self, owner: str, repo: str, limit: int = 10) -> list:
        """
        Fetch recent commits from the default branch.

        Args:
            owner: Repository owner.
            repo: Repository name.
            limit: Maximum number of commits to return.

        Returns:
            List of commit dictionaries.
        """
        return self._request(
            f"/repos/{owner}/{repo}/commits",
            params={"per_page": limit},
        )

    def get_languages(self, owner: str, repo: str) -> dict:
        """
        Fetch language breakdown for a repository.

        Args:
            owner: Repository owner.
            repo: Repository name.

        Returns:
            Dictionary mapping language names to bytes of code.
        """
        return self._request(f"/repos/{owner}/{repo}/languages")

    def get_releases(self, owner: str, repo: str, limit: int = 5) -> list:
        """
        Fetch recent releases.

        Args:
            owner: Repository owner.
            repo: Repository name.
            limit: Maximum number of releases to return.

        Returns:
            List of release dictionaries.
        """
        return self._request(
            f"/repos/{owner}/{repo}/releases",
            params={"per_page": limit},
        )

    def get_rate_limit(self) -> dict:
        """
        Check current API rate limit status.

        Returns:
            Dictionary with rate limit information.
        """
        return self._request("/rate_limit")
