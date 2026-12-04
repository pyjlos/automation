import urllib.error
from unittest.mock import patch

from check import diff_new_entries, post_to_discord, process_feed


def test_no_new_entries_when_all_seen():
    seen_ids = {"guid-1", "guid-2"}
    entries = [{"id": "guid-1"}, {"id": "guid-2"}]

    assert diff_new_entries(seen_ids, entries) == []


def test_returns_only_unseen_entries():
    seen_ids = {"guid-1"}
    entries = [{"id": "guid-1"}, {"id": "guid-2"}, {"id": "guid-3"}]

    result = diff_new_entries(seen_ids, entries)

    assert result == [{"id": "guid-2"}, {"id": "guid-3"}]


def test_all_entries_new_when_seen_is_empty():
    entries = [{"id": "guid-1"}, {"id": "guid-2"}]

    assert diff_new_entries(set(), entries) == entries


def test_falls_back_to_link_when_no_id():
    seen_ids = {"https://example.com/a"}
    entries = [{"link": "https://example.com/a"}, {"link": "https://example.com/b"}]

    result = diff_new_entries(seen_ids, entries)

    assert result == [{"link": "https://example.com/b"}]


def test_failed_post_is_not_marked_seen_so_it_retries_next_run():
    feed = {"name": "Some Feed", "feed_url": "https://example.com/feed"}
    seen = {"Some Feed": ["guid-old"]}
    entries = [{"id": "guid-ok"}, {"id": "guid-fail"}]

    def fake_post(webhook_url, feed_name, entry):
        if entry["id"] == "guid-fail":
            raise urllib.error.URLError("boom")

    with patch("check.fetch_entries", return_value=entries), patch(
        "check.post_to_discord", side_effect=fake_post
    ):
        changed = process_feed(feed, seen, "https://discord.example/webhook")

    assert changed is True
    assert seen["Some Feed"] == ["guid-ok", "guid-old"]


def test_post_to_discord_sends_non_default_user_agent():
    captured = {}

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *exc_info):
            return False

        def read(self):
            return b""

    def fake_urlopen(request, timeout=30):
        captured["request"] = request
        return FakeResponse()

    with patch("check.urllib.request.urlopen", side_effect=fake_urlopen):
        post_to_discord(
            "https://discord.example/webhook",
            "Some Feed",
            {"title": "Title", "link": "https://example.com/a", "published": "today"},
        )

    user_agent = captured["request"].get_header("User-agent")
    assert user_agent
    assert user_agent != "Python-urllib/3.13"
    assert "Python-urllib" not in user_agent
