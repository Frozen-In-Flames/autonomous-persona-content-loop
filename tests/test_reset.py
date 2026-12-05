"""Tests: reset survival and recall."""

from persona_content_loop.generator import generate
from persona_content_loop.profile import load_profile
from persona_content_loop.qa import reset_check
from persona_content_loop.store import Store


def _factory(tmp_path):
    def make():
        return Store(tmp_path / "loop.db")

    return make


def test_reset_survival(tmp_path):
    profile = load_profile()
    factory = _factory(tmp_path)
    store = factory()
    store.set_state("journey_step", "5")
    store.set_state("cycle", "2")
    for step in range(1, 5):
        item = generate(profile, "poem", step, 100 + step, "a prompt")
        store.add_item(item)
    store.log_conversation("owner", "Keep going, my star.")
    store.close()
    result = reset_check(factory, profile)
    assert result["intact"] is True
    assert result["items_before"] == 4
    assert result["items_after"] == 4
    assert result["step_before"] == "5"
    assert result["step_after"] == "5"
    assert result["cycle_before"] == "2"
    assert result["cycle_after"] == "2"


def test_recall_after_reopen(tmp_path):
    profile = load_profile()
    factory = _factory(tmp_path)
    store = factory()
    store.set_state("journey_step", "3")
    store.set_state("cycle", "1")
    item = generate(profile, "essay", 3, 55, "a prompt")
    store.add_item(item)
    store.log_conversation("owner", "What is your mission?")
    store.close()
    reopened = factory()
    assert reopened.get_state("journey_step") == "3"
    assert reopened.count_items() == 1
    assert reopened.get_item(1)["kind"] == "essay"
    conversation = reopened.recent_conversation(5)
    assert conversation[0]["message"] == "What is your mission?"
    reopened.close()


def test_empty_store_survives_reset(tmp_path):
    profile = load_profile()
    factory = _factory(tmp_path)
    result = reset_check(factory, profile)
    assert result["intact"] is True
    assert result["items_before"] == 0
    assert result["items_after"] == 0
