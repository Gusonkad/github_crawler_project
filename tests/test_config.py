import json
import tempfile
from github_crawler.config import CrawlerConfig, SearchType


def test_from_json_file_defaults(tmp_path):
    data = {"keywords": ["test"], "type": "Repositories"}
    f = tmp_path / "config.json"
    f.write_text(json.dumps(data))
    cfg = CrawlerConfig.from_json_file(str(f))
    assert cfg.keywords == ["test"]
    assert cfg.search_type == SearchType.REPOSITORIES
    assert cfg.timeout == 10.0
    assert cfg.retries == 3
    assert isinstance(cfg.user_agent, str)
