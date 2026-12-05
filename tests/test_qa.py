"""Tests: QA review pass/fail on fixture items."""

from persona_content_loop.generator import generate
from persona_content_loop.profile import load_profile
from persona_content_loop.qa import review_all, review_item
from persona_content_loop.store import Store


def test_review_passes_generated_items(tmp_path):
    profile = load_profile()
    store = Store(tmp_path / "loop.db")
    for step in range(1, 13):
        item = generate(profile, "poem", step, 100 + step, "a prompt")
        store.add_item(item)
    results = review_all(profile, store.list_items())
    assert len(results) == 12
    for item_id, failures in results:
        assert failures == [], "item %d failed: %s" % (item_id, failures)
    store.close()


def test_review_fails_off_profile_item():
    profile = load_profile()
    bad = {
        "id": 99,
        "author": "Someone Else",
        "journey_step": 3,
        "kind": "poem",
        "body": "A poem with no name in it at all.",
        "visibility": "private",
    }
    failures = review_item(profile, bad)
    assert failures


def test_review_fails_bad_visibility():
    profile = load_profile()
    bad = {
        "id": 100,
        "author": "Zara Star",
        "journey_step": 1,
        "kind": "poem",
        "body": "Zara walks on.",
        "visibility": "public",
    }
    failures = review_item(profile, bad)
    assert any("visibility" in f for f in failures)


def test_review_fails_parody_mention():
    profile = load_profile()
    bad = {
        "id": 101,
        "author": "Zara Star",
        "journey_step": 1,
        "kind": "poem",
        "body": "Zara does a celebrity parody here.",
        "visibility": "private",
    }
    failures = review_item(profile, bad)
    assert any("parody" in f for f in failures)
