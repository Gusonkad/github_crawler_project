import argparse
from github_crawler.config import CrawlerConfig
from github_crawler.crawler import GithubCrawler


def main():
    parser = argparse.ArgumentParser(description="GitHub raw HTML crawler")
    parser.add_argument("--input", required=True, help="Path to input JSON")
    parser.add_argument("--output", required=True, help="Path to output JSON")
    args = parser.parse_args()
    cfg = CrawlerConfig.from_json_file(args.input)
    crawler = GithubCrawler(
        keywords=cfg.keywords,
        search_type=cfg.search_type,
        timeout=cfg.timeout,
        retries=cfg.retries,
        user_agent=cfg.user_agent,
        proxies=cfg.proxies
        )
    crawler.crawl_first_page(args)


if __name__ == "__main__":
    main()
