#!/usr/bin/env python3
"""Fetch configured RSS/Atom feeds and post new entries to Discord."""

import json
import logging
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

import feedparser

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("rss-discord")

BASE_DIR = Path(__file__).resolve().parent
FEEDS_PATH = BASE_DIR / "feeds.json"
SEEN_PATH = BASE_DIR / "seen.json"


def load_feeds(path: Path) -> list[dict]:
    with open(path) as f:
        return json.load(f)


def load_seen(path: Path) -> dict[str, list[str]]:
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)


def save_seen(path: Path, seen: dict[str, list[str]]) -> None:
    with open(path, "w") as f:
        json.dump(seen, f, indent=2, sort_keys=True)
        f.write("\n")


def entry_id(entry: dict) -> str:
    """Return the most stable identifier available for a feed entry."""
    return entry.get("id") or entry.get("link") or entry.get("title", "")


def diff_new_entries(seen_ids: set[str], entries: list[dict]) -> list[dict]:
    """Return entries whose id is not already in seen_ids."""
    return [entry for entry in entries if entry_id(entry) not in seen_ids]


def fetch_entries(feed_url: str) -> list[dict]:
    parsed = feedparser.parse(feed_url)
    if parsed.bozo and not parsed.entries:
        raise RuntimeError(f"failed to parse feed: {parsed.bozo_exception}")
    return parsed.entries


def post_to_discord(webhook_url: str, feed_name: str, entry: dict) -> None:
    published = entry.get("published", "unknown date")
    embed = {
        "title": entry.get("title", "(untitled)"),
        "url": entry.get("link", ""),
        "author": {"name": feed_name},
        "footer": {"text": published},
    }
    payload = json.dumps({"embeds": [embed]}).encode("utf-8")
    request = urllib.request.Request(
        webhook_url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "rss-discord-bot/1.0 (+https://github.com/pyjlos/automation)",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        response.read()


def process_feed(feed: dict, seen: dict[str, list[str]], webhook_url: str) -> bool:
    """Process a single feed. Returns True if seen state changed."""
    name = feed["name"]
    feed_url = feed["feed_url"]

    try:
        entries = fetch_entries(feed_url)
    except Exception as exc:
        logger.error("failed to fetch/parse feed %r (%s): %s", name, feed_url, exc)
        return False

    is_first_run = name not in seen
    seen_ids = set(seen.get(name, []))

    if is_first_run:
        logger.info("first run for feed %r, seeding seen state without posting", name)
        seen[name] = [entry_id(entry) for entry in entries]
        return True

    new_entries = diff_new_entries(seen_ids, entries)
    for entry in new_entries:
        try:
            post_to_discord(webhook_url, name, entry)
        except urllib.error.URLError as exc:
            if isinstance(exc, urllib.error.HTTPError):
                try:
                    body = exc.read().decode("utf-8", errors="replace")[:200]
                except Exception:
                    body = "<unreadable response body>"
                logger.error(
                    "failed to post entry %r for feed %r: %s (body: %s)",
                    entry.get("link"),
                    name,
                    exc,
                    body,
                )
            else:
                logger.error("failed to post entry %r for feed %r: %s", entry.get("link"), name, exc)
            continue
        seen_ids.add(entry_id(entry))

    if new_entries:
        seen[name] = sorted(seen_ids)
        return True

    return False


def main() -> int:
    webhook_url = os.environ.get("DISCORD_WEBHOOK_URL")
    if not webhook_url:
        logger.error("DISCORD_WEBHOOK_URL environment variable is not set")
        return 1

    feeds = load_feeds(FEEDS_PATH)
    seen = load_seen(SEEN_PATH)

    changed = False
    for feed in feeds:
        if process_feed(feed, seen, webhook_url):
            changed = True

    if changed:
        save_seen(SEEN_PATH, seen)

    return 0


if __name__ == "__main__":
    sys.exit(main())
