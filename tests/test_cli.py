import sys
import json
import tempfile
import pytest
from github_crawler import cli


def test_cli_runs(monkeypatch, tmp_path):
    input_file = tmp_path / "in.json"
    output_file = tmp_path / "out.json"
    input_file.write_text(json.dumps({"keywords": ["foo"], "type": "Repositories"}))

    monkeypatch.setattr(sys, "argv", ["cli", "--input", str(input_file), "--output", str(output_file)])

    class TestCrawler:
        def __init__(self, **kw): pass

        @staticmethod
        def crawl_first_page(args):
            with open(args.output, "w") as f:
                json.dump([{"url": "https://github.com/test"}], f)

    monkeypatch.setattr(cli, "GithubCrawler", lambda **kw: TestCrawler())

    cli.main()
    assert json.loads(output_file.read_text())[0]["url"] == "https://github.com/test"
