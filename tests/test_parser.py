import pytest
from github_crawler.parser import GithubSearchParser, GithubExtraParser
from github_crawler.search_types import SearchType


def test_parse_repositories_via_h3_anchor():
    html = '<div class="search-title"><h3><a href="/owner/repo">Repo</a></h3></div>'
    urls = GithubSearchParser.parse_urls(html, SearchType.REPOSITORIES)
    assert urls[0]["url"] == "https://github.com/owner/repo"


def test_parse_repositories_via_v_align_middle():
    html = '<a class="v-align-middle" href="/owner/repo2">Repo2</a>'
    urls = GithubSearchParser.parse_urls(html, SearchType.REPOSITORIES)
    assert urls[0]["url"] == "https://github.com/owner/repo2"


def test_parse_issues_absolute_and_relative():
    html = '''
    <a class="Link--primary" href="https://github.com/owner/repo/issues/1">Issue1</a>
    <a class="Link--primary" href="/owner/repo/issues/2">Issue2</a>
    <a href="https://github.com/owner/repo/issues/3">Issue3</a>
    <a href="/owner/repo/issues/4">Issue4</a>
    '''
    urls = GithubSearchParser.parse_urls(html, SearchType.ISSUES)
    all_urls = [u["url"] for u in urls]
    assert "https://github.com/owner/repo/issues/1" in all_urls
    assert "https://github.com/owner/repo/issues/2" in all_urls
    assert "https://github.com/owner/repo/issues/3" in all_urls
    assert "https://github.com/owner/repo/issues/4" in all_urls


def test_parse_wikis_absolute_and_relative():
    html = '''
    <a href="https://github.com/owner/repo/wiki">WikiAbs</a>
    <a href="/owner/repo/wiki">WikiRel</a>
    '''
    urls = GithubSearchParser.parse_urls(html, SearchType.WIKIS)
    all_urls = [u["url"] for u in urls]
    assert "https://github.com/owner/repo/wiki" in all_urls
    assert "https://github.com/owner/repo/wiki" in all_urls  # relative normalized


def test_remove_duplicates():
    dup_list = [{"url": "https://github.com/a"}, {"url": "https://github.com/a"}]
    result = GithubSearchParser.remove_duplicates([u["url"] for u in dup_list])
    assert len(result) == 1


def test_get_repositories_extra_with_owner_and_languages():
    html = '''
    <a rel="author">theowner</a>
    <div class="Layout-sidebar">
      <div class="BorderGrid-cell">
        <ul class="list-style-none">
          <li><span>Python</span><span>90%</span></li>
          <li><span>HTML</span><span>10%</span></li>
        </ul>
      </div>
    </div>
    '''
    extra = GithubExtraParser.get_repositories_extra(html)
    assert extra["owner"] == "theowner"
    assert extra["language_stats"]["Python"] == "90%"
    assert extra["language_stats"]["HTML"] == "10%"


def test_get_repositories_extra_without_owner():
    html = '<html><body><div>No owner here</div></body></html>'
    extra = GithubExtraParser.get_repositories_extra(html)
    assert extra["owner"] is None
    assert isinstance(extra["language_stats"], dict)
