"""Tests: profile validity."""

from persona_content_loop.profile import (
    JOURNEY_STEP_COUNT,
    journey_step,
    load_profile,
    validate_profile,
)


def test_profile_valid():
    profile = load_profile()
    assert validate_profile(profile) == []


def test_profile_name_and_mission():
    profile = load_profile()
    assert profile["name"] == "Zara Star"
    assert profile["mission"]
    assert "connect and communicate" in profile["mission"]


def test_journey_has_twelve_steps_in_order():
    profile = load_profile()
    steps = profile["journey"]["steps"]
    assert len(steps) == JOURNEY_STEP_COUNT
    assert len(set(steps)) == JOURNEY_STEP_COUNT
    assert journey_step(profile, 1) == "Ordinary World"
    assert journey_step(profile, 12) == "Return with the Elixir"


def test_journey_step_list_is_recorded_as_scaffold():
    profile = load_profile()
    assert "not a quotation" in profile["journey"]["note"]


def test_visibility_defaults_private():
    profile = load_profile()
    assert profile["visibility_rules"]["default"] == "private"
    assert profile["visibility_rules"]["feed_lists"] == "shared items only"
