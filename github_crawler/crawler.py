from urllib.parse import quote_plus
from typing import List
from github_crawler.search_types import SearchType
from github_crawler.http_client import HttpClient
from github_crawler.parser import GithubSearchParser, GithubExtraParser
from github_crawler.utils import choose_proxy
import json
import os


class GithubCrawler:
    BASE_URL = "https://github.com/search"

    def __init__(self, keywords: List[str], proxies: List[str], search_type: SearchType, timeout: float = 10.0,
                 retries: int = 3, user_agent: str = None):
        self.keywords = [k for k in keywords if str(k).strip()]
        self.proxy = choose_proxy(proxies)
        self.search_type = search_type
        self.client = HttpClient(timeout=timeout, user_agent=user_agent or HttpClient.__name__, proxy=self.proxy)
        self.retries = retries

    def build_url(self) -> str:
        q = "+".join(quote_plus(k) for k in self.keywords)
        return f"{self.BASE_URL}?q={q}&type={self.search_type.value}"

    def crawl_first_page(self, args):
        url = self.build_url()
        resp = self.client.get(url, retries=self.retries)
        urls = GithubSearchParser.parse_urls(resp.text, self.search_type)
        if self.search_type == SearchType.REPOSITORIES:
            for url in urls:
                url_resp = self.client.get(url.get("url"), retries=self.retries)
                extra = GithubExtraParser.get_repositories_extra(url_resp.text)
                url.update({"extra": extra})
        self._fill_results(args, urls)

    @staticmethod
    def _fill_results(args, urls):
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(urls, f, ensure_ascii=False, indent=2)
