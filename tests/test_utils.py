import pytest
from github_crawler import utils


def test_choose_proxy_with_list(monkeypatch):
    proxies = ["1.2.3.4:8080", "5.6.7.8:9090"]
    chosen = utils.choose_proxy(proxies)
    assert chosen in proxies


def test_choose_proxy_without_list(monkeypatch):
    monkeypatch.setattr(utils, "get_working_proxy", lambda timeout=5.0: "1.2.3.4:8080")
    chosen = utils.choose_proxy([])
    assert chosen == "1.2.3.4:8080"


def test_fetch_fresh_proxies(monkeypatch):
    html = """
    <table id="proxylisttable"><tbody>
    <tr><td>1.2.3.4</td><td>8080</td><td></td><td></td><td></td><td></td><td>yes</td></tr>
    </tbody></table>
    """

    class FakeResp: text = html

    monkeypatch.setattr(utils.requests, "get", lambda url: FakeResp())
    proxies = utils.fetch_fresh_proxies(limit=1)
    assert proxies == ["1.2.3.4:8080"]


def test_get_working_proxy_success(monkeypatch):
    monkeypatch.setattr(utils, "fetch_fresh_proxies", lambda limit=20: ["1.2.3.4:8080"])

    def fake_get(url, proxies=None, timeout=5.0):
        class R: status_code = 200
        return R()
    monkeypatch.setattr(utils.requests, "get", fake_get)
    proxy = utils.get_working_proxy()
    assert proxy == "1.2.3.4:8080"


def test_get_working_proxy_failure(monkeypatch):
    monkeypatch.setattr(utils, "fetch_fresh_proxies", lambda limit=20: ["1.2.3.4:8080"])

    def fake_get(url, proxies=None, timeout=5.0):
        raise utils.requests.RequestException()
    monkeypatch.setattr(utils.requests, "get", fake_get)
    proxy = utils.get_working_proxy()
    assert proxy is None


def test_backoff_delays_and_cap():
    delays = list(utils.backoff_delays(5, base=1, cap=3))
    assert delays[-1] == 3


def test_sleep_safely(monkeypatch):
    called = {}
    monkeypatch.setattr(utils.time, "sleep", lambda s: called.setdefault("slept", s))
    utils.sleep_safely(0)
    assert "slept" not in called
    utils.sleep_safely(0.1)
    assert called["slept"] == 0.1


def test_random_string_properties():
    s = utils.random_string()
    assert len(s) == 7
    assert all(c.islower() or c.isdigit() for c in s)


def test_dynamic_useragent_chrome(monkeypatch):
    monkeypatch.setattr(utils, "_get_ua_part", lambda: ("Windows NT 10.0; Win64; x64", "Windows"))
    monkeypatch.setattr(utils.random, "choice", lambda seq: "chrome")
    monkeypatch.setattr(utils.random, "randint", lambda a, b: a)
    ua = utils.get_dynamic_useragent()
    assert "Chrome" in ua


def test_dynamic_useragent_firefox(monkeypatch):
    monkeypatch.setattr(utils, "_get_ua_part", lambda: ("Macintosh; Intel Mac OS X 10_15_7", "macOS"))
    monkeypatch.setattr(utils.random, "choice", lambda seq: "firefox")
    monkeypatch.setattr(utils.random, "randint", lambda a, b: a)
    ua = utils.get_dynamic_useragent()
    assert "Firefox" in ua


def test_get_ua_part_windows(monkeypatch):
    monkeypatch.setattr(utils.random, "choice", lambda seq: "Windows")
    ua, os_type = utils._get_ua_part()
    assert "Windows NT" in ua


def test_get_ua_part_mac(monkeypatch):
    monkeypatch.setattr(utils.random, "choice", lambda seq: "macOS")
    ua, os_type = utils._get_ua_part()
    assert "Macintosh" in ua


def test_get_ua_part_linux(monkeypatch):
    monkeypatch.setattr(utils.random, "choice", lambda seq: "Linux")
    ua, os_type = utils._get_ua_part()
    assert "Linux" in ua
