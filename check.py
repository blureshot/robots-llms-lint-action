"""Check explicit crawler rules and a structured llms.txt link directory."""

import argparse
import csv
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


def check(path):
    required = {"gptbot", "claudebot", "perplexitybot", "google-extended"}
    group = set()
    ruled = False
    for n, line in enumerate(
        (path / "robots.txt").read_text(encoding="utf-8-sig").splitlines(), 1
    ):
        line = line.split("#")[0].strip()
        if not line:
            continue
        key, sep, value = line.partition(":")
        key, value = key.strip().lower(), value.strip()
        if not sep:
            yield f"robots.txt:{n}: missing colon"
        elif key == "user-agent":
            if ruled:
                group.clear()
            ruled = False
            if value:
                group.add(value.lower())
            else:
                yield f"robots.txt:{n}: empty agent"
        elif key in ("allow", "disallow"):
            if not group or (value and not value.startswith("/")):
                yield f"robots.txt:{n}: invalid rule"
            else:
                ruled = True
                required -= group
    for agent in sorted(required):
        yield f"Missing explicit rule for {agent}"
    lines = [
        s.strip()
        for s in (path / "llms.txt").read_text(encoding="utf-8-sig").splitlines()
        if s.strip()
    ]
    if (
        not lines
        or not lines[0].startswith("# ")
        or sum(s.startswith("# ") for s in lines) != 1
    ):
        yield "Expected one leading H1"
    if len(lines) < 2 or not lines[1].startswith("> "):
        yield "Missing summary blockquote"
    section = linked = False
    for line in lines:
        if line.startswith("## "):
            if section and not linked:
                yield "Empty section"
            section, linked = True, False
        elif line.startswith(("- ", "* ", "+ ")):
            match = re.fullmatch(
                r"[-*+] \[([^\]]+)\]\((https?://[^()\s]+)\)(?:: .+)?", line
            )
            if not section or not match or not match[1].strip():
                yield "Expected Markdown link under H2"
            else:
                url = urlsplit(match[2])
                if not url.hostname or url.port == 0:
                    yield "Invalid URL"
                linked = True
        elif section:
            yield "Expected list item"
    if not section or not linked:
        yield "Missing linked H2 section"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)

    args = parser.parse_args()
    errors = 0
    try:
        for issue in check(args.path):
            errors += 1
            print("Error:", issue)
    except ValueError as error:
        print(
            "Invalid input:",
            str(error)
            if str(error)
            in ("Missing or duplicate CSV columns", "Row width", "Missing rows", "SLA")
            else "check format and limits",
        )
        errors += 1
    except (OSError, csv.Error, KeyError, RecursionError) as error:
        print("Cannot process input:", type(error).__name__)
        errors += 1
    print(f"Findings: {errors}")
    if os.getenv("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print(f"errors={errors}", file=output)
    sys.exit(int(bool(errors)))
