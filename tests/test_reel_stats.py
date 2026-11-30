import pytest

import reel_stats as RS


def test_engagement():
    assert RS.engagement({"views": 1000, "likes": 40, "comments": 10}) == pytest.approx(0.05)
    # Bido's rule (2026-10-19): likes + comments + shares + saves, on every campaign
    assert RS.engagement({"views": 1000, "likes": 40, "comments": 10,
                          "shares": 30, "saves": 20}) == pytest.approx(0.10)
    # hidden likes still count the rest
    assert RS.engagement({"views": 1000, "likes": None, "comments": 10,
                          "shares": 5}) == pytest.approx(0.015)
    assert RS.engagement({"views": 0, "likes": 40, "comments": 10}) is None
    assert RS.engagement({"views": None, "likes": 40, "comments": 10}) is None


def test_totals_skips_missing():
    stats = {
        "a": {"views": 1000, "likes": 50, "comments": 10},
        "b": {"views": 3000, "likes": 100, "comments": 40},
        "c": {"views": None, "likes": 999, "comments": 99},
    }
    creators = {"a": "x", "b": "y", "c": "z"}
    t = RS.totals(stats, ["a", "b", "c"], creators)
    assert t["posts"] == 2
    assert t["views"] == 4000
    assert t["creators"] == 2
    assert t["engagement"] == pytest.approx(200 / 4000)


def test_totals_counts_distinct_handles():
    stats = {"a": {"views": 10, "likes": 1, "comments": 0},
             "b": {"views": 10, "likes": 1, "comments": 0}}
    t = RS.totals(stats, ["a", "b"], {"a": "same", "b": "same"})
    assert t["creators"] == 1


def test_load_missing_file(tmp_path):
    assert RS.load(tmp_path / "nope.json") == {}


def test_parse_item_reads_actor_fields():
    it = {"code": "X1", "play_count": 11485, "like_count": 121, "comment_count": 8,
          "share_count": 40, "save_count": 63}
    assert RS.parse_item(it) == ("X1", {"views": 11485, "likes": 121, "comments": 8,
                                        "shares": 40, "saves": 63})
    hidden = RS.parse_item({"code": "X2", "play_count": 5, "comment_count": 1})
    assert hidden[1]["likes"] is None
