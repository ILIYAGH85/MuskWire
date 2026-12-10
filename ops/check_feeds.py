#!/usr/bin/env python3
"""Check that configured publisher RSS/Atom endpoints return parseable feeds."""
from __future__ import annotations

import concurrent.futures
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from xml.etree import ElementTree as ET

USER_AGENT = "Muskwire/0.2 (+https://github.com/ILIYAGH85/MuskWire; RSS reader)"


def check(source: dict) -> tuple[str, str, int]:
    request = urllib.request.Request(
        source["url"],
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/atom+xml, application/rss+xml, application/xml, text/xml",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            status = response.status
            payload = response.read(1_500_000)
        root = ET.fromstring(payload)
        count = sum(
            1 for node in root.iter()
            if node.tag.rsplit("}", 1)[-1].lower() in {"item", "entry"}
        )
        if count == 0:
            return source["name"], f"HTTP {status}, valid XML, no entries", 0
        return source["name"], f"HTTP {status}, {count} entries", count
    except urllib.error.HTTPError as exc:
        return source["name"], f"HTTP {exc.code}", 0
    except Exception as exc:
        return source["name"], f"{type(exc).__name__}: {str(exc)[:120]}", 0


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: check_feeds.py path/to/source_registry.json")
        return 2
    sources = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(check, source) for source in sources]
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())
    results.sort(key=lambda result: result[0].lower())
    for name, result, count in results:
        print(f"{'OK' if count else 'CHECK'} | {name} | {result}")
    good = sum(1 for _, _, count in results if count > 0)
    print(f"FEED CHECK: {good}/{len(results)} feeds returned at least one entry.")
    # This is an observational CI check. Publishers can rate-limit hosted runners.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
