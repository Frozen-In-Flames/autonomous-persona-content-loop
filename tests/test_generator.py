"""Tests: generation determinism, journey advancement, style consistency."""

from pathlib import Path

import pytest

from persona_content_loop.generator import GenerationError, generate
from persona_content_loop.profile import load_profile

FIXTURES = Path(__file__).resolve().parent.parent / "persona_content_loop" / "data" / "fixtures"


def fixture_lines():
    lines = set()
    for name in ("birth_of_zara.txt", "zara_rap.txt"):
        for line in (FIXTURES / name).read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("("):
                lines.add(stripped)
    return lines


def test_generation_deterministic():
    profile = load_profile()
    first = generate(profile, "poem", 3, 42, "a test prompt")
    second = generate(profile, "poem", 3, 42, "a test prompt")
    assert first == second


def test_generation_differs_by_seed():
    profile = load_profile()
    first = generate(profile, "poem", 3, 42, "a test prompt")
    second = generate(profile, "poem", 3, 43, "a test prompt")
    assert first["body"] != second["body"]


def test_journey_advancement_twelve_steps_in_order():
    profile = load_profile()
    kinds = ("poem", "story", "rap", "essay", "code")
    for step in range(1, 13):
        item = generate(profile, kinds[(step - 1) % len(kinds)], step, 1000 + step, "step prompt")
        assert item["journey_step"] == step
        assert item["seed"] == 1000 + step
        assert item["profile_version"] == profile["format_version"]
        assert item["author"] == "Zara Star"
        assert item["body"]


def test_every_kind_generates():
    profile = load_profile()
    for kind in ("poem", "story", "rap", "essay", "code"):
        item = generate(profile, kind, 1, 7, "a prompt")
        assert item["kind"] == kind
        assert item["body"].strip()


def test_generated_items_share_no_line_with_fixtures():
    profile = load_profile()
    known = fixture_lines()
    for kind in ("poem", "story", "rap", "essay", "code"):
        item = generate(profile, kind, 5, 99, "a prompt")
        for line in item["body"].splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("Step "):
                assert stripped not in known, "copied fixture line: %r" % stripped


def test_generated_items_name_the_persona_and_step():
    profile = load_profile()
    item = generate(profile, "poem", 2, 5, "a prompt")
    assert "Zara" in item["body"]
    assert "Call to Adventure" in item["body"]


def test_unknown_step_rejected():
    profile = load_profile()
    with pytest.raises((ValueError, GenerationError)):
        generate(profile, "poem", 13, 1, "a prompt")
    with pytest.raises((ValueError, GenerationError)):
        generate(profile, "poem", 0, 1, "a prompt")
