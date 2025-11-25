import requests
from typing import Optional, Dict
from github_crawler.utils import backoff_delays, sleep_safely


class HttpClient:
    def __init__(self, timeout: float, user_agent: str, proxy: Optional[str]):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": user_agent,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            "Connection": "keep-alive",
            "Cache-Control": "no-cache",
        })
        self.proxies = self._build_proxies(proxy) if proxy else None

    @staticmethod
    def _build_proxies(proxy: str) -> Dict[str, str]:
        if "://" in proxy:
            host = proxy
        else:
            host = f"http://{proxy}"
        return {"http": host, "https": host}

    def get(self, url: str, retries: int = 3) -> requests.Response:
        last_exc = None
        for delay in backoff_delays(retries):
            try:
                resp = self.session.get(
                    url,
                    timeout=self.timeout,
                    proxies=self.proxies,
                    allow_redirects=True,
                )
                if 200 <= resp.status_code < 300:
                    return resp
                last_exc = RuntimeError(f"Bad status: {resp.status_code}")
            except requests.RequestException as e:
                last_exc = e
            sleep_safely(delay)
        if last_exc:
            raise last_exc
        raise RuntimeError("Unknown HTTP error")
