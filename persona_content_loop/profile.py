"""Persona profile: loading and validation for the Zara Star profile.

The profile is the single source of the persona's identity. It is a
versioned JSON document shipped with the package. A test asserts that
generation never contradicts the profile's stated name, mission, and
visibility rules.
"""

import json
from pathlib import Path

PROFILE_PATH = Path(__file__).resolve().parent / "data" / "profile.json"

REQUIRED_FIELDS = (
    "name",
    "alias",
    "mission",
    "identity",
    "voice_rules",
    "style_rules",
    "visibility_rules",
    "journey",
    "format_version",
)

JOURNEY_STEP_COUNT = 12


def load_profile(path=PROFILE_PATH):
    """Load the profile JSON from disk."""
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def validate_profile(profile):
    """Return a list of problems with the profile; empty means valid."""
    problems = []
    for field in REQUIRED_FIELDS:
        if field not in profile or profile[field] in (None, "", [], {}):
            problems.append("missing or empty field: " + field)
    if profile.get("name") != "Zara Star":
        problems.append("name must be Zara Star")
    steps = profile.get("journey", {}).get("steps", [])
    if len(steps) != JOURNEY_STEP_COUNT:
        problems.append(
            "journey must have exactly 12 steps, found %d" % len(steps)
        )
    if len(set(steps)) != len(steps):
        problems.append("journey steps must be distinct")
    visibility = profile.get("visibility_rules", {})
    if visibility.get("default") != "private":
        problems.append("visibility default must be private")
    return problems


def journey_step(profile, index):
    """Return the journey step name for a 1-based step index."""
    steps = profile["journey"]["steps"]
    if not 1 <= index <= len(steps):
        raise ValueError("unknown journey step: %r" % (index,))
    return steps[index - 1]
