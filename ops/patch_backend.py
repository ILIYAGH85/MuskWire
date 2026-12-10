#!/usr/bin/env python3
"""Patch the embedded Muskwire backend with direct publisher RSS sources.

This runs after the compressed project archive is extracted by CI and Render.
It is idempotent and uses only the Python standard library.
"""
from __future__ import annotations

import json
import pprint
import sys
from pathlib import Path

NL = chr(10)

SOURCES = [
    ("bloomberg", "Bloomberg", "https://www.bloomberg.com/feeds/news.rss", "Business and finance", "Global", "en"),
    ("cnbc", "CNBC", "https://www.cnbc.com/id/100003114/device/rss/rss.html", "Business and finance", "US", "en"),
    ("financial-times", "Financial Times", "https://www.ft.com/?format=rss", "Business and finance", "Global", "en"),
    ("wsj-world", "The Wall Street Journal", "https://feeds.content.dowjones.io/public/rss/RSSWorldNews", "World news", "Global", "en"),
    ("wsj-markets", "The Wall Street Journal - Markets", "https://feeds.content.dowjones.io/public/rss/RSSMarketsMain", "Markets", "US", "en"),
    ("the-verge", "The Verge", "https://www.theverge.com/rss/index.xml", "Technology", "Global", "en"),
    ("techcrunch", "TechCrunch", "https://techcrunch.com/feed/", "Technology and startups", "Global", "en"),
    ("ars-technica", "Ars Technica", "https://feeds.arstechnica.com/arstechnica/index", "Technology and science", "Global", "en"),
    ("wired", "WIRED", "https://www.wired.com/feed/rss", "Technology and science", "Global", "en"),
    ("engadget", "Engadget", "https://www.engadget.com/rss.xml", "Technology", "Global", "en"),
    ("spacenews", "SpaceNews", "https://spacenews.com/feed/", "Space industry", "Global", "en"),
    ("payload-space", "Payload", "https://payloadspace.com/feed/", "Space industry", "US", "en"),
    ("spaceflight-now", "Spaceflight Now", "https://spaceflightnow.com/feed/", "Spaceflight", "Global", "en"),
    ("nasa-news", "NASA", "https://www.nasa.gov/news-release/feed/", "Official space agency", "US", "en"),
    ("electrek", "Electrek", "https://electrek.co/feed/", "Electric vehicles and energy", "Global", "en"),
    ("insideevs", "InsideEVs", "https://insideevs.com/rss/google/news/", "Electric vehicles", "Global", "en"),
    ("teslarati", "TESLARATI", "https://www.teslarati.com/feed/", "Tesla and space reporting", "Global", "en"),
    ("ieee-spectrum", "IEEE Spectrum", "https://spectrum.ieee.org/customfeeds/feed/all-topics/rss", "Engineering and technology", "Global", "en"),
]

def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit("Usage: patch_backend.py PATH_TO_MUSKWIRE_PY")
    backend_file = Path(sys.argv[1]).resolve()
    if not backend_file.is_file():
        raise SystemExit(f"Backend file not found: {backend_file}")

    source_rows = [
        {
            "id": sid,
            "name": name,
            "url": url,
            "type": "official agency RSS" if sid == "nasa-news" else "publisher RSS",
            "country": country,
            "language": language,
            "reliability": f"Direct source feed · {section}; publisher attribution and article URL retained",
            "enabled": True,
        }
        for sid, name, url, section, country, language in SOURCES
    ]

    text = backend_file.read_text(encoding="utf-8")

    start_marker = "def make_sources() -> list[dict]:"
    end_marker = NL + "DEFAULT_SOURCES = make_sources()"
    start = text.find(start_marker)
    end = text.find(end_marker, start)
    if start < 0 or end < 0:
        raise SystemExit("Could not find make_sources() block in backend")
    factory = NL.join([
        "def make_sources() -> list[dict]:",
        "    # Direct publisher and official-agency feeds. Do not route articles through Google News.",
        "    return " + pprint.pformat(source_rows, width=110, sort_dicts=False),
        "",
    ])
    text = text[:start] + factory + text[end:]

    old_signature = "def parse_feed(xml_bytes: bytes, language: str) -> list[dict]:"
    new_signature = 'def parse_feed(xml_bytes: bytes, language: str, default_publisher: str = "Unknown publisher") -> list[dict]:'
    if old_signature in text:
        text = text.replace(old_signature, new_signature, 1)
    if new_signature not in text:
        raise SystemExit("Could not add default publisher argument to parse_feed()")
    text = text.replace(
        'publisher = publisher or "Unknown publisher"',
        'publisher = publisher or default_publisher or "Unknown publisher"',
        1,
    )

    old_parse_call = 'items = parse_feed(payload, source["language"] or "en")'
    new_parse_call = 'items = parse_feed(payload, source["language"] or "en", source.get("name") or source["id"])'
    if old_parse_call in text:
        text = text.replace(old_parse_call, new_parse_call, 1)
    if new_parse_call not in text:
        raise SystemExit("Could not pass source publisher name into parse_feed()")

    old_classify = NL.join([
        '    tags = classify(item["title"], item.get("description", ""), publisher_url)',
        '    cluster = find_cluster',
    ])
    new_classify = NL.join([
        '    tags = classify(item["title"], item.get("description", ""), publisher_url)',
        '    # General publisher feeds contain many unrelated articles. Keep only the Musk ecosystem.',
        '    if not tags["companies"]:',
        '        return False',
        '    cluster = find_cluster',
    ])
    if old_classify in text:
        text = text.replace(old_classify, new_classify, 1)
    if 'if not tags["companies"]:' not in text:
        raise SystemExit("Could not add relevance filter to add_article()")

    # The original classifier returned "Musk Ecosystem" for every unmatched story.
    # Only retain that label when the actual text names Elon Musk.
    old_return = '"companies": companies or ["Musk Ecosystem"]'
    new_return = '"companies": companies'
    if old_return in text:
        text = text.replace(old_return, new_return, 1)
    elif new_return not in text:
        raise SystemExit("Could not remove the unmatched-story fallback from classify()")

    old_seed = NL.join([
        '            con.execute("INSERT OR IGNORE INTO sources(id,name,url,type,country,language,reliability,enabled) VALUES(?,?,?,?,?,?,?,1)",',
        '                        (s["id"], s["name"], s["url"], s["type"], s["country"], s["language"], s["reliability"]))',
    ])
    new_seed = NL.join([
        '            con.execute("INSERT INTO sources(id,name,url,type,country,language,reliability,enabled) VALUES(?,?,?,?,?,?,?,1) "',
        '                        "ON CONFLICT(id) DO UPDATE SET name=excluded.name,url=excluded.url,type=excluded.type,country=excluded.country,language=excluded.language,reliability=excluded.reliability",',
        '                        (s["id"], s["name"], s["url"], s["type"], s["country"], s["language"], s["reliability"]))',
        '        # Disable legacy Google News discovery feeds from earlier installations.',
        '        con.execute("UPDATE sources SET enabled=0 WHERE url LIKE \'https://news.google.com/%\'")',
    ])
    if old_seed in text:
        text = text.replace(old_seed, new_seed, 1)
    elif 'ON CONFLICT(id) DO UPDATE SET name=excluded.name,url=excluded.url' not in text:
        raise SystemExit("Could not update source seeding logic")

    backend_file.write_text(text, encoding="utf-8")
    registry_path = backend_file.with_name("source_registry.json")
    registry_path.write_text(json.dumps(source_rows, ensure_ascii=False, indent=2) + NL, encoding="utf-8")

    if "news.google.com/rss/search" in text:
        raise SystemExit("Google News feed factory still exists after patch")
    print(f"Installed {len(source_rows)} direct publisher and agency feeds in {backend_file}")
    print("Google News discovery feeds are disabled. Non-Musk stories are filtered before storage.")

if __name__ == "__main__":
    main()
