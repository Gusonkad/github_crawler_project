from bs4 import BeautifulSoup
from github_crawler.search_types import SearchType


class GithubSearchParser:
    @staticmethod
    def parse_urls(html: str, search_type: SearchType):
        soup = BeautifulSoup(html, "lxml")
        if search_type == SearchType.REPOSITORIES:
            return GithubSearchParser._parse_repositories(soup)
        if search_type == SearchType.ISSUES:
            return GithubSearchParser._parse_issues(soup)
        if search_type == SearchType.WIKIS:
            return GithubSearchParser._parse_wikis(soup)
        return []

    @staticmethod
    def _parse_repositories(soup: BeautifulSoup):
        urls = GithubSearchParser._get_repositories_urls(soup)
        return GithubSearchParser.remove_duplicates(urls)

    @staticmethod
    def _get_repositories_urls(soup):
        urls = []
        for h3 in soup.select("div.search-title, h3 a"):
            a = h3 if h3.name == "a" else h3.find("a", href=True)
            if a and a.get("href"):
                href = a["href"]
                if href.startswith("/") and href.count("/") == 2:
                    urls.append(f"https://github.com{href}")
        for a in soup.select("a.v-align-middle[href*='/']"):
            href = a.get("href")
            if href and href.startswith("/") and href.count("/") == 2:
                urls.append(f"https://github.com{href}")
        return urls

    @staticmethod
    def _parse_issues(soup: BeautifulSoup):
        urls = []
        for a in soup.select("a.Link--primary[href*='/issues/']"):
            href = a.get("href")
            if href and href.startswith("https://github.com/"):
                urls.append(href)
            elif href and href.startswith("/"):
                urls.append(f"https://github.com{href}")
        for a in soup.select("a[href*='/issues/']"):
            href = a.get("href")
            if href:
                if href.startswith("http"):
                    urls.append(href)
                elif href.startswith("/"):
                    urls.append(f"https://github.com{href}")
        return GithubSearchParser.remove_duplicates(urls)

    @staticmethod
    def _parse_wikis(soup: BeautifulSoup):
        urls = []
        for a in soup.select("a[href$='/wiki'], a[href*='/wiki']"):
            href = a.get("href")
            if href:
                if href.startswith("http"):
                    urls.append(href)
                elif href.startswith("/"):
                    urls.append(f"https://github.com{href}")
        urls = [u for u in urls if "/wiki" in u and u.count("/") >= 5]
        return GithubSearchParser.remove_duplicates(urls)

    @staticmethod
    def remove_duplicates(urls):
        seen = set()
        out = []
        for u in urls:
            if u not in seen:
                out.append({"url": u})
                seen.add(u)
        return out


class GithubExtraParser:
    @staticmethod
    def get_repositories_extra(html: str):
        soup = BeautifulSoup(html, "lxml")
        owner_tag = soup.select_one('.author, a[rel="author"]')
        owner = owner_tag.get_text(strip=True) if owner_tag else None
        extra = {"owner": owner, "language_stats": {}}
        lang_list = soup.select(".Layout-sidebar .BorderGrid-cell ul.list-style-none li")
        for lang in lang_list:
            spans = lang.select("span")
            lang_name = spans[0].get_text(strip=True)
            lang_persent = spans[1].get_text(strip=True)
            extra["language_stats"].update({lang_name: lang_persent})
        return extra
