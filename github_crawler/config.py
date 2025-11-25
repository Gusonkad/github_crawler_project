import json
from dataclasses import dataclass
from typing import List
from github_crawler.search_types import SearchType
from github_crawler.utils import get_dynamic_useragent


@dataclass(frozen=True)
class CrawlerConfig:
    keywords: List[str]
    proxies: List[str]
    search_type: SearchType
    timeout: float = 10.0
    retries: int = 3
    user_agent: str = get_dynamic_useragent()

    @staticmethod
    def from_json_file(path: str) -> "CrawlerConfig":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        keywords = data.get("keywords") or []
        proxies = data.get("proxies") or []
        stype = SearchType.from_str(data.get("type", ""))
        keywords = [str(k) for k in keywords]
        proxies = [str(p) for p in proxies]
        return CrawlerConfig(
            keywords=keywords,
            proxies=proxies,
            search_type=stype,
            timeout=float(data.get("timeout", 10.0)),
            retries=int(data.get("retries", 3)),
            user_agent=str(data.get("user_agent") or CrawlerConfig.user_agent)
        )
