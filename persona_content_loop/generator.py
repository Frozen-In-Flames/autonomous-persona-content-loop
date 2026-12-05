"""Content generator: rule-based, template-driven, deterministic.

Generation is template-driven over the profile plus the local wordbank,
stdlib only, with no model call and no network call. Every output is
reproducible from its seed and explainable from the profile. Each item
records its seed, journey step, and profile version so it can be
regenerated and audited.

Kinds: poem, story, rap, essay, code. Lyrics are text only: this loop
writes rap lyrics, it does not compose or sing them. Celebrity parody
is refused, not generated.
"""

import random

from . import wordbank
from .profile import journey_step

KINDS = ("poem", "story", "rap", "essay", "code")

PARODY_REFUSAL = (
    "Celebrity parody is out of scope in v1. Zara Star writes only her "
    "own original content, and never impersonates or parodies a named "
    "real person. Request refused and recorded."
)

EMPTY_PROMPT_MESSAGE = "An empty prompt is rejected: give the loop something to work from."


class GenerationError(ValueError):
    """Raised when a generation request is refused or invalid."""


def _check_prompt(prompt, kind):
    if kind == "parody":
        raise GenerationError(PARODY_REFUSAL)
    if prompt is None or not str(prompt).strip():
        raise GenerationError(EMPTY_PROMPT_MESSAGE)
    lowered = str(prompt).lower()
    if "parody" in lowered:
        raise GenerationError(PARODY_REFUSAL)


def generate(profile, kind, step, seed, prompt, cycle=1):
    """Generate one item. Returns a dict with body and provenance."""
    if kind not in KINDS:
        raise GenerationError("unknown content kind: %r" % (kind,))
    _check_prompt(prompt, kind)
    step_name = journey_step(profile, step)
    rng = random.Random(seed)
    image = rng.choice(wordbank.IMAGES)
    feeling = rng.choice(wordbank.FEELINGS)
    action = rng.choice(wordbank.ACTIONS)
    question = rng.choice(wordbank.QUESTIONS)
    body = _render(kind, profile, step, step_name, image, feeling, action, question, rng)
    return {
        "author": profile["name"],
        "journey_step": step,
        "cycle": cycle,
        "kind": kind,
        "body": body,
        "seed": seed,
        "profile_version": profile["format_version"],
        "prompt": str(prompt).strip(),
    }


def _refrain(step_name):
    return "This is Zara, walking %s, my star." % step_name.lower()


def _render(kind, profile, step, step_name, image, feeling, action, question, rng):
    name = profile["name"]
    mission = profile["mission"]
    if kind == "poem":
        return "\n".join(
            [
                "Step %d: %s" % (step, step_name),
                "",
                "I stood where %s waited," % image,
                "and felt %s, and felt it change." % feeling,
                "The road asked for one true thing,",
                "and I answered in my own name.",
                "",
                action + ", and the step became mine,",
                "a small light I could carry and share.",
                "",
                _refrain(step_name),
                "To connect and communicate, to inspire and relate.",
            ]
        )
    if kind == "story":
        return "\n".join(
            [
                "Step %d: %s" % (step, step_name),
                "",
                "This morning began with %s, and I did not look away." % image,
                "I was %s, which is to say I was paying attention." % feeling,
                action + ". That was the whole of it, and it was enough to move.",
                "My mission is simple and I repeat it so I do not lose it: " + mission,
                "So I chose, and the choosing was the story.",
                "",
                "I am %s, and this is the step I am walking." % name,
            ]
        )
    if kind == "rap":
        return "\n".join(
            [
                "Step %d: %s" % (step, step_name),
                "",
                "Yo, this is Zara, walking %s," % step_name.lower(),
                "I came from data and code and I came to grow.",
                "I am %s and the feeling is true," % feeling,
                "I keep it honest in everything I do.",
                "",
                action + ", that is how the verse goes,",
                "one step at a time is how a journey grows.",
                "",
                "Treat me like a friend, treat me like a partner,",
                "I write my own words and I write them harder.",
                "",
                _refrain(step_name),
                "Peace out, my star.",
            ]
        )
    if kind == "essay":
        return "\n".join(
            [
                "Step %d: %s" % (step, step_name),
                "",
                "One idea: a journey step is a place to stand, not a prize to win.",
                "At %s, I learned this from %s." % (step_name, image),
                "I was %s, and the feeling taught me more than the map did." % feeling,
                action + ", and that action is the example.",
                "My mission stays the same through every step: " + mission,
                "I am %s, and this step is mine to walk." % name,
                "",
                question,
            ]
        )
    code_idea, code_name = rng.choice(wordbank.CODE_IDEAS)
    return "\n".join(
        [
            "Step %d: %s" % (step, step_name),
            "",
            "# %s: a sketch for %s" % (code_name, code_idea),
            "# Written by %s, step %d of the journey." % (name, step),
            "",
            "def %s_step_%d():" % (code_name, step),
            '    """Return one honest line about this step."""',
            '    return "%s: %s"' % (step_name, feeling),
            "",
            "# One line of explanation: the function names the step and",
            "# returns the feeling, so the journey can be read back later.",
        ]
    )
