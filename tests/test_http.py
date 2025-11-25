import pytest
from github_crawler.http_client import HttpClient


def test_init_sets_headers_and_proxy(monkeypatch):
    client = HttpClient(timeout=1, user_agent="ua", proxy="127.0.0.1:8080")
    assert client.session.headers["User-Agent"] == "ua"
    assert "http" in client.proxies and "https" in client.proxies


def test_build_proxies_with_scheme():
    proxies = HttpClient._build_proxies("http://1.2.3.4:8080")
    assert proxies["http"] == "http://1.2.3.4:8080"
    assert proxies["https"] == "http://1.2.3.4:8080"


def test_build_proxies_without_scheme():
    proxies = HttpClient._build_proxies("1.2.3.4:8080")
    assert proxies["http"].startswith("http://")
    assert proxies["https"].startswith("http://")


def test_get_success(monkeypatch):
    client = HttpClient(timeout=1, user_agent="ua", proxy=None)
    class FakeResp: status_code = 200; text = "ok"
    monkeypatch.setattr(client.session, "get", lambda *a, **kw: FakeResp())
    resp = client.get("http://example.com")
    assert resp.text == "ok"


def test_get_non_2xx(monkeypatch):
    client = HttpClient(timeout=1, user_agent="ua", proxy=None)
    class FakeResp: status_code = 500
    monkeypatch.setattr(client.session, "get", lambda *a, **kw: FakeResp())
    with pytest.raises(RuntimeError) as e:
        client.get("http://example.com", retries=1)
    assert "Bad status" in str(e.value)


def test_get_request_exception(monkeypatch):
    client = HttpClient(timeout=1, user_agent="ua", proxy=None)
    def fake_get(*a, **kw): raise client.session.RequestException("fail")
    monkeypatch.setattr(client.session, "get", fake_get)
    # Patch sleep_safely to avoid delay
    monkeypatch.setattr("github_crawler.utils.sleep_safely", lambda s: None)
    with pytest.raises(Exception):
        client.get("http://example.com", retries=1)


def test_get_exhausts_retries(monkeypatch):
    client = HttpClient(timeout=1, user_agent="ua", proxy=None)
    class FakeResp: status_code = 400
    monkeypatch.setattr(client.session, "get", lambda *a, **kw: FakeResp())
    with pytest.raises(RuntimeError):
        client.get("http://example.com", retries=2)


def test_get_unknown_error(monkeypatch):
    client = HttpClient(timeout=1, user_agent="ua", proxy=None)
    # Force loop to exit with last_exc = None
    def fake_backoff_delays(retries): return []
    monkeypatch.setattr("github_crawler.utils.backoff_delays", fake_backoff_delays)
    monkeypatch.setattr(client.session, "get", lambda *a, **kw: (_ for _ in ()).throw(Exception("boom")))
    with pytest.raises(RuntimeError) as e:
        client.get("http://example.com", retries=0)
    assert "Unknown HTTP error" in str(e.value)
