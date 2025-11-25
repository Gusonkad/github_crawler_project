import pytest
from github_crawler.search_types import SearchType


def test_enum_values():
    assert SearchType.REPOSITORIES.value == "Repositories"
    assert SearchType.ISSUES.value == "Issues"
    assert SearchType.WIKIS.value == "Wikis"


@pytest.mark.parametrize("alias, expected", [
    ("repositories", SearchType.REPOSITORIES),
    ("repo", SearchType.REPOSITORIES),
    ("repos", SearchType.REPOSITORIES),
    ("issues", SearchType.ISSUES),
    ("issue", SearchType.ISSUES),
    ("wikis", SearchType.WIKIS),
    ("wiki", SearchType.WIKIS),
])
def test_from_str_valid_aliases(alias, expected):
    assert SearchType.from_str(alias) == expected


def test_from_str_invalid():
    with pytest.raises(ValueError) as e:
        SearchType.from_str("unknown")
    assert "Unsupported type" in str(e.value)


def test_from_str_strips_and_lowercases():
    assert SearchType.from_str("  RePoS ") == SearchType.REPOSITORIES
    assert SearchType.from_str(" Issue ") == SearchType.ISSUES
    assert SearchType.from_str(" WiKi ") == SearchType.WIKIS
