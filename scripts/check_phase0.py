"""Check a Phase 0 report: every quote is in its evidence file, every URL answers.

Run: python3 scripts/check_phase0.py reports/phase0/<slice>.md [more.md ...]
Standard library only, so it runs without the project environment.
"""

import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUOTE = re.compile(r"^\s*> \[([^\]]+)\] (.+)$", re.MULTILINE)
URL = re.compile(r"https?://[^\s<>\"'`\])]+")
# Hosts answer these codes to scripts even when the page exists for a browser.
BOT_BLOCKED = {401, 403, 406, 429, 999}
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; link-check)"}


def squash(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def check_quotes(report: str) -> list[str]:
    errors = []
    for path, quote in QUOTE.findall(report):
        evidence = ROOT / path
        if not evidence.is_file():
            errors.append(f"evidence file missing: {path}")
        elif squash(quote) not in squash(evidence.read_text(errors="replace")):
            errors.append(f"quote not in {path}: {quote[:80]}")
    return errors


def fetch_status(url: str) -> int | str:
    for method in ("HEAD", "GET"):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS, method=method), timeout=30) as r:
                return r.status
        except urllib.error.HTTPError as e:
            status = e.code
        except Exception as e:
            status = type(e).__name__
    return status


def check_urls(report: str) -> tuple[list[str], list[str]]:
    urls = sorted({u.rstrip(".,;:") for u in URL.findall(report)})
    with ThreadPoolExecutor(8) as pool:
        statuses = list(pool.map(fetch_status, urls))
    errors, warnings = [], []
    for url, status in zip(urls, statuses):
        if status == 200:
            continue
        (warnings if status in BOT_BLOCKED else errors).append(f"{status} {url}")
    return errors, warnings


def main(paths: list[str]) -> int:
    failed = False
    for path in paths:
        report = Path(path).read_text()
        quotes = QUOTE.findall(report)
        errors = check_quotes(report)
        url_errors, warnings = check_urls(report)
        errors += url_errors
        print(f"{path}: {len(quotes)} quotes, {len(set(URL.findall(report)))} urls")
        for w in warnings:
            print(f"  WARN blocked for scripts, check by hand: {w}")
        for e in errors:
            print(f"  FAIL {e}")
        failed = failed or bool(errors)
    print("FAILED" if failed else "OK")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
