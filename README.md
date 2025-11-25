# GitHub Crawler (raw HTML, unit tests)

## Overview
- Implements GitHub search over raw HTML (no API).
- Supports unicode keywords.
- Types: Repositories, Issues, Wikis.
- if no proxy list at the input, it get fresh proxies (20 max), check and use first workable one proxy from provided list and uses it for all HTTP.
- Efficient: requests.Session, keep-alive, timeouts, capped backoff retries, minimal parsing selectors.
- Input and output via JSON files.
- Unit tests with ≥90% coverage.

## Install
```bash
python -m venv .venv
. .venv/Scripts/activate  # Windows
# or: source .venv/bin/activate  # Linux/macOS

pip install -r requirements.txt
```

## Run
```bash
# For repositories
python -m github_crawler.cli --input input/repos.json --output output/repos_results.json

# For issues
python -m github_crawler.cli --input input/issues.json --output output/issues_results.json

# For wikis
python -m github_crawler.cli --input input/wikis.json --output output/wikis_results.json
```

## Coverage
```bash
coverage run -m pytest
coverage report -m
# Optional HTML report:
coverage html && start htmlcov/index.html  # Windows
```

## Architecture
```
github_crawler_project/
├── github_crawler/
│   ├── __init__.py
│   ├── cli.py          # CLI entry point
│   ├── config.py       # Configuration loader & validation
│   ├── crawler.py      # Main crawler pipeline
│   ├── http.py         # HTTPS requests, proxy, TLS, retries
│   ├── parser.py       # Raw HTML parsers
│   ├── types.py        # Typed structures (pydantic/dataclasses)
│   └── utils.py        # Helpers & shared logic
│
├── tests/
│   ├── test_cli.py
│   ├── test_config.py
│   ├── test_http.py
│   ├── test_parser.py
│   └── test_crawler.py
│
├── input/
│   ├── issues.json
│   ├── repos.json
│   └── wikis.json
│
├── README.md
├── pyproject.toml
└── requirements.txt
```

## Example Input JSON
```json
{
  "keywords": ["openstack", "nova", "css"],
  "type": "Repositories"
}
```

## Example Output JSON
```json
[
  {
    "url": "https://github.com/atuldjadhav/DropBox-Cloud-Storage"
  },
  {
    "url": "https://github.com/michealbalogun/Horizon-dashboard"
  }
]
```
