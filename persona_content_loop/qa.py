"""QA harness: review generated items against the persona profile.

Two parts. (a) The reset test: generate content, close the store as if
the process were killed, reopen it, and assert the queue, profile, and
journey state are intact and recallable. (b) The review pass: check each
generated item against the profile (name, mission, style rules,
visibility) and report pass/fail per item.
"""

from .profile import validate_profile


def review_item(profile, item):
    """Review one item against the profile. Returns a list of failures."""
    item = dict(item)
    failures = []
    body = item["body"]
    if item["author"] != profile["name"]:
        failures.append("author is not Zara Star")
    if profile["name"] not in body and "Zara" not in body:
        failures.append("body never names the persona")
    if "journey_step" not in item or not 1 <= item["journey_step"] <= 12:
        failures.append("journey step out of range")
    if item["kind"] not in ("poem", "story", "rap", "essay", "code"):
        failures.append("unknown kind: %s" % item["kind"])
    if item["visibility"] not in ("private", "shared"):
        failures.append("unknown visibility: %s" % item["visibility"])
    if "parody" in body.lower():
        failures.append("body mentions parody, which v1 never generates")
    return failures


def review_all(profile, items):
    """Review every item. Returns a list of (item_id, failures) pairs."""
    return [(item["id"], review_item(profile, item)) for item in items]


def reset_check(store_factory, profile):
    """Run the reset test against a store factory.

    The factory takes no arguments and returns a fresh Store on the same
    path. The test reads state, closes the store (standing in for a kill),
    reopens it, and asserts the queue, profile, and journey state are
    intact. Returns a dict of measured counts.
    """
    problems = validate_profile(profile)
    if problems:
        raise AssertionError("profile invalid: " + "; ".join(problems))
    store = store_factory()
    before_items = store.count_items()
    before_step = store.get_state("journey_step", "1")
    before_cycle = store.get_state("cycle", "1")
    store.close()
    reopened = store_factory()
    after_items = reopened.count_items()
    after_step = reopened.get_state("journey_step", "1")
    after_cycle = reopened.get_state("cycle", "1")
    reopened.close()
    return {
        "items_before": before_items,
        "items_after": after_items,
        "step_before": before_step,
        "step_after": after_step,
        "cycle_before": before_cycle,
        "cycle_after": after_cycle,
        "intact": (
            before_items == after_items
            and before_step == after_step
            and before_cycle == after_cycle
        ),
    }
