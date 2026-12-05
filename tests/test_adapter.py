"""Tests: Wix adapter payload validation and live-call refusal."""

import pytest

from persona_content_loop import adapter
from persona_content_loop.generator import generate
from persona_content_loop.profile import load_profile
from persona_content_loop.store import Store


@pytest.fixture
def shared_row(tmp_path):
    store = Store(tmp_path / "loop.db")
    profile = load_profile()
    item = generate(profile, "poem", 1, 1, "a prompt")
    item_id = store.add_item(item)
    store.set_visibility(item_id, "shared")
    row = store.get_item(item_id)
    store.close()
    return row


def test_every_shared_item_serializes_to_schema(shared_row):
    ok, payload, problems = adapter.dry_run(shared_row)
    assert ok, problems
    assert set(payload) == set(adapter.PAYLOAD_FIELDS)
    assert payload["author"] == "Zara Star"
    assert payload["visibility"] == "shared"


def test_payload_json_round_trips(shared_row):
    import json

    text = adapter.payload_json(shared_row)
    parsed = json.loads(text)
    assert parsed["kind"] == "poem"
    assert parsed["journey_step"] == 1


def test_payload_validation_rejects_bad_author(shared_row):
    payload = adapter.build_payload(shared_row)
    payload["author"] = "Someone Else"
    assert adapter.validate_payload(payload)


def test_live_upload_refused_without_configuration(shared_row):
    with pytest.raises(adapter.AdapterError):
        adapter.upload(shared_row)


def test_live_upload_refused_even_with_endpoint(shared_row):
    with pytest.raises(adapter.AdapterError):
        adapter.upload(shared_row, endpoint="https://example.invalid", api_key="x")
