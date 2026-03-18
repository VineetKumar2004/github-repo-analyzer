# 🔍 GitHub Repository Analyzer CLI

A Python-based command-line tool to analyze public GitHub repositories using the GitHub REST API. Get instant insights into any repository — including contributor statistics, commit activity, language breakdown, and more.

## ✨ Features

- **Repository Overview** — Stars, forks, watchers, issues, size, license, and dates
- **Contributor Statistics** — Top contributors ranked by number of contributions
- **Commit Activity** — Visual bar chart of weekly commit activity (last 12 weeks)
- **Recent Commits** — Latest commits with SHA, message, author, and date
- **Language Breakdown** — Percentage breakdown of programming languages used
- **Release History** — Recent releases with tags, names, and publish dates
- **Beautiful Output** — Rich terminal formatting with colors, tables, and charts

## 📦 Installation

1. **Clone the repository** (or download the files):
   ```bash
   cd github-repo-analyzer
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 Usage

### Basic Usage

```bash
# Analyze a repository using owner/repo format
python main.py facebook/react

# Analyze using a full GitHub URL
python main.py https://github.com/torvalds/linux

# Analyze using a .git URL
python main.py https://github.com/pallets/flask.git
```

### Command-Line Options

| Option | Description |
|---|---|
| `repository` | GitHub repository (`owner/repo` or full URL) |
| `-t, --token` | GitHub personal access token for higher rate limits |
| `-s, --section` | Show specific section: `all`, `overview`, `contributors`, `commits`, `languages`, `releases`, `activity` |
| `--top N` | Number of top contributors/commits to show (default: 10) |
| `--no-color` | Disable colored output |
| `-v, --version` | Show version number |

### Examples

```bash
# Show only contributors (top 20)
python main.py microsoft/vscode --section contributors --top 20

# Show only language breakdown
python main.py rust-lang/rust --section languages

# Show recent commits with a GitHub token
python main.py django/django --section commits --token ghp_your_token_here

# Use environment variable for token
export GITHUB_TOKEN=ghp_your_token_here
python main.py python/cpython
```

## 🔑 GitHub Token (Optional)

Without a token, GitHub API allows **60 requests/hour**. With a personal access token, you get **5,000 requests/hour**.

1. Go to [GitHub Settings → Tokens](https://github.com/settings/tokens)
2. Generate a new token (no special scopes needed for public repos)
3. Use it via `--token` flag or `GITHUB_TOKEN` environment variable

## 📁 Project Structure

```
github-repo-analyzer/
├── main.py                     # Entry point
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── github_analyzer/            # Main package
    ├── __init__.py             # Package config & version
    ├── api.py                  # GitHub REST API client
    ├── cli.py                  # Argument parsing & orchestration
    └── formatter.py            # Rich console output formatting
```

## 🛠️ Technologies Used

- **Python 3.10+**
- **[Requests](https://docs.python-requests.org/)** — HTTP client for GitHub API
- **[Rich](https://rich.readthedocs.io/)** — Beautiful terminal formatting
- **argparse** — Command-line argument parsing (stdlib)

## 📜 License

MIT License — feel free to use, modify, and distribute.
