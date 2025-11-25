from enum import Enum


class SearchType(Enum):
    REPOSITORIES = "Repositories"
    ISSUES = "Issues"
    WIKIS = "Wikis"

    @staticmethod
    def from_str(s: str) -> "SearchType":
        normalized = (s or "").strip().lower()
        if normalized in ("repositories", "repo", "repos"):
            return SearchType.REPOSITORIES
        if normalized in ("issues", "issue"):
            return SearchType.ISSUES
        if normalized in ("wikis", "wiki"):
            return SearchType.WIKIS
        raise ValueError(f"Unsupported type: {s}")
