import json
import os
import pytest
from github_crawler.crawler import GithubCrawler
from github_crawler.search_types import SearchType


def test_init_with_proxy_and_user_agent(monkeypatch):
    crawler = GithubCrawler(["kw"], ["proxy"], SearchType.REPOSITORIES, user_agent="UA")
    assert crawler.proxy == "proxy"
    assert crawler.client.session.headers["User-Agent"] == "UA"


def test_build_url_multiple_keywords():
    crawler = GithubCrawler(["foo", "bar baz"], [], SearchType.ISSUES)
    url = crawler.build_url()
    assert "foo" in url and "bar+baz" in url
    assert "type=Issues" in url


def test_crawl_first_page_repositories(monkeypatch, tmp_path):
    crawler = GithubCrawler(["foo"], [], SearchType.REPOSITORIES)

    class FakeResp:
        def __init__(self, text="html", status_code=200):
            self.text = text
            self.status_code = status_code

    def fake_get(url, retries=3):
        if "search" in url:
            return FakeResp("<html>search results</html>")
        else:
            return FakeResp("<html>repo page</html>")

    crawler.client.get = fake_get

    monkeypatch.setattr("github_crawler.parser.GithubSearchParser.parse_urls",
                        lambda html, st: [{"url": "https://github.com/owner/repo"}])
    monkeypatch.setattr("github_crawler.parser.GithubExtraParser.get_repositories_extra",
                        lambda html: {"owner": "owner", "language_stats": {"Python": "100%"}})
    args = type("Args", (), {"output": str(tmp_path / "out.json")})
    crawler.crawl_first_page(args)
    data = json.loads((tmp_path / "out.json").read_text())
    assert data[0]["extra"]["owner"] == "owner"


def test_crawl_first_page_non_repositories(monkeypatch, tmp_path):
    crawler = GithubCrawler(["foo"], [], SearchType.ISSUES)

    class FakeResp:
        def __init__(self, text="html", status_code=200):
            self.text = text
            self.status_code = status_code

    crawler.client.get = lambda url, retries=3: FakeResp("<html>issues</html>")

    monkeypatch.setattr("github_crawler.parser.GithubSearchParser.parse_urls",
                        lambda html, st: [{"url": "https://github.com/owner/repo/issues/1"}])

    args = type("Args", (), {"output": str(tmp_path / "out.json")})
    crawler.crawl_first_page(args)
    data = json.loads((tmp_path / "out.json").read_text())
    assert "issues" in data[0]["url"]


def test_fill_results_creates_directory(tmp_path):
    subdir = tmp_path / "nested"
    args = type("Args", (), {"output": str(subdir / "out.json")})
    urls = [{"url": "https://github.com/test"}]
    GithubCrawler._fill_results(args, urls)
    assert os.path.exists(subdir / "out.json")
