import random
import time
import requests
from bs4 import BeautifulSoup
import string


def choose_proxy(proxies):
    if not proxies:
        return get_working_proxy()
    return random.choice(proxies)


def fetch_fresh_proxies(limit: int = 20) -> list[str]:
    resp = requests.get("https://free-proxy-list.net/")
    soup = BeautifulSoup(resp.text, "lxml")
    proxies = []
    for row in soup.select("table#proxylisttable tbody tr")[:limit]:
        cols = row.find_all("td")
        ip, port, https = cols[0].text, cols[1].text, cols[6].text
        if https.lower() == "yes":
            proxies.append(f"{ip}:{port}")
    return proxies


def get_working_proxy(timeout: float = 5.0) -> str | None:
    for proxy in fetch_fresh_proxies():
        try:
            resp = requests.get(
                "https://github.com/robots.txt",
                proxies={"http": f"http://{proxy}", "https": f"http://{proxy}"},
                timeout=timeout,
            )
            if resp.status_code == 200:
                return proxy
        except requests.RequestException:
            continue
    return None


def backoff_delays(retries: int, base: float = 0.5, cap: float = 5.0):
    for i in range(retries):
        yield min(cap, base * (2 ** i))


def sleep_safely(seconds: float):
    if seconds > 0:
        time.sleep(seconds)


def get_dynamic_useragent():
    browser = random.choice(["chrome", "firefox"])
    version = random.randint(125, 142) if browser == "chrome" else random.randint(127, 140)
    ua_part, os_type = _get_ua_part()
    if browser == "chrome":
        random_ua = f"Mozilla/5.0 ({ua_part}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/{version}.0." \
                    f"{random.randint(1000, 5000)}.{random.randint(10, 200)} Safari/537.36"
    else:
        random_ua = f"Mozilla/5.0 ({ua_part}; rv:{version}.0) Gecko/20100101 Firefox/{version}.0"
    random_ua = f'{random_string()}/{random_ua}'
    return random_ua


def _get_ua_part():
    os_type = random.choice(['Windows', 'macOS'])
    if os_type == 'Linux':
        ua_part = random.choice(['X11; U; Linux i686; fa', 'X11; Linux i686'])
        return ua_part, os_type
    if os_type == 'macOS':
        return 'Macintosh; Intel Mac OS X 10_15_7', os_type
    if os_type == 'Windows':
        return 'Windows NT 10.0; Win64; x64', os_type
    raise Exception(f'No matching User agent part found for the OS {os_type}')


def random_string():
    pool = string.ascii_lowercase + string.digits
    return ''.join(random.choice(pool) for _ in range(7))
