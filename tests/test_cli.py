import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class Tests(unittest.TestCase):
    def run_file(self, data, expected, ext="site", options=()):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ("sample input." + ext)
            path.mkdir()
            for name, value in zip(("robots.txt", "llms.txt"), data):
                (path / name).write_text(value)
            out = Path(tmp) / "outputs"
            result = subprocess.run(
                [sys.executable, str(ROOT / "check.py"), *options, str(path)],
                check=False,
                capture_output=True,
                text=True,
                env={**os.environ, "GITHUB_OUTPUT": str(out)},
            )
            self.assertEqual(
                result.returncode, int(bool(expected)), result.stdout + result.stderr
            )
            self.assertEqual(out.read_text().strip(), f"errors={expected}")

    def test_valid(self):
        self.run_file(
            (
                "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nDisallow: /internal/\n",
                "# Catalog\n\n> Public resources\n\n## Guides\n\n- [Start](https://example.org/start): Intro\n",
            ),
            0,
        )

    def test_empty(self):
        self.run_file(("", ""), 7)

    def test_agent(self):
        self.run_file(
            (
                "User-agent: *\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nDisallow: /internal/\n",
                "# Catalog\n\n> Public resources\n\n## Guides\n\n- [Start](https://example.org/start): Intro\n",
            ),
            1,
            options=[],
        )

    def test_rule(self):
        self.run_file(
            (
                "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nDisallow: bad/\n",
                "# Catalog\n\n> Public resources\n\n## Guides\n\n- [Start](https://example.org/start): Intro\n",
            ),
            5,
            options=[],
        )

    def test_summary(self):
        self.run_file(
            (
                "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nDisallow: /internal/\n",
                "# Catalog\n\nPublic resources\n\n## Guides\n\n- [Start](https://example.org/start): Intro\n",
            ),
            1,
            options=[],
        )

    def test_title(self):
        self.run_file(
            (
                "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nDisallow: /internal/\n",
                "Catalog\n\n> Public resources\n\n## Guides\n\n- [Start](https://example.org/start): Intro\n",
            ),
            1,
            options=[],
        )

    def test_url(self):
        self.run_file(
            (
                "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nDisallow: /internal/\n",
                "# Catalog\n\n> Public resources\n\n## Guides\n\n- [Start](ftp://example.org/start): Intro\n",
            ),
            2,
            options=[],
        )

    def test_section(self):
        self.run_file(
            (
                "User-agent: GPTBot\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nDisallow: /internal/\n",
                "# Catalog\n\n> Public resources\n\n Guides\n\n- [Start](https://example.org/start): Intro\n",
            ),
            2,
            options=[],
        )
