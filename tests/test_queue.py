"""Tests: queue rules (default private, explicit flip, feed/private lists)."""

import pytest

from persona_content_loop.generator import generate
from persona_content_loop.profile import load_profile
from persona_content_loop.store import Store


@pytest.fixture
def store(tmp_path):
    s = Store(tmp_path / "loop.db")
    yield s
    s.close()


def _make_item(store, step=1, kind="poem", seed=1):
    profile = load_profile()
    item = generate(profile, kind, step, seed, "a prompt")
    return store.add_item(item)


def test_default_visibility_is_private(store):
    item_id = _make_item(store)
    row = store.get_item(item_id)
    assert row["visibility"] == "private"


def test_feed_lists_shared_only(store):
    first = _make_item(store, step=1, seed=1)
    second = _make_item(store, step=2, seed=2)
    store.set_visibility(first, "shared")
    feed = store.list_items("shared")
    assert [row["id"] for row in feed] == [first]
    assert second not in [row["id"] for row in feed]


def test_private_lists_private_only(store):
    first = _make_item(store, step=1, seed=1)
    second = _make_item(store, step=2, seed=2)
    store.set_visibility(first, "shared")
    private = store.list_items("private")
    assert [row["id"] for row in private] == [second]


def test_explicit_flip_to_shared(store):
    item_id = _make_item(store)
    assert store.set_visibility(item_id, "shared") == 1
    assert store.get_item(item_id)["visibility"] == "shared"


def test_items_record_seed_step_profile_version(store):
    profile = load_profile()
    item_id = _make_item(store, step=4, seed=77)
    row = store.get_item(item_id)
    assert row["seed"] == 77
    assert row["journey_step"] == 4
    assert row["profile_version"] == profile["format_version"]
    assert row["author"] == "Zara Star"
