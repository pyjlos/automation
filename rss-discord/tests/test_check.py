import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check import diff_new_entries  # noqa: E402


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
