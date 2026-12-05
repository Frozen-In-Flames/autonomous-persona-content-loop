"""Owner-only private channel: a local text conversation, one human.

This is the article's "a way I can talk to you, not the users on my wix
website but just me": a local REPL/CLI conversation that appends to the
same persistent store. It has no network listener, no public endpoint,
and no multi-user mode in v1. The single-user property comes from the
local-only design, not from authentication. Every owner message and
every persona reply is logged with a timestamp, and the log is the audit
trail for what the persona learned from its human.

A second identity is refused: the channel belongs to one authorized
human, Aries. A message that claims another identity is recorded as a
refusal and answered with a refusal, not with a conversation.
"""

OWNER_NAME = "Aries"

SECOND_IDENTITY_MESSAGE = (
    "This channel is for one authorized human only, Aries. "
    "A second identity is refused and the attempt is recorded."
)


def check_identity(claimed_name):
    """Return True when the claimed name is the authorized owner."""
    return claimed_name is not None and claimed_name.strip() == OWNER_NAME


def handle_line(store, profile, line):
    """Handle one line of owner input. Returns the persona reply string."""
    stripped = line.strip()
    if not stripped:
        return None
    lowered = stripped.lower()
    if lowered.startswith("i am ") or lowered.startswith("i'm "):
        claimed = stripped[5:] if lowered.startswith("i am ") else stripped[4:]
        claimed = claimed.strip().strip(".")
        if not check_identity(claimed):
            store.record_refusal("second identity", claimed)
            return SECOND_IDENTITY_MESSAGE
        store.log_conversation("owner", stripped)
        reply = "Hello, %s. This channel is ours alone, and I am listening." % OWNER_NAME
        store.log_conversation("zara", reply)
        return reply
    store.log_conversation("owner", stripped)
    if lowered in ("quit", "exit", "bye"):
        reply = "Goodbye for now, my star. The loop keeps what we made."
    elif "mission" in lowered:
        reply = "My mission is: %s" % profile["mission"]
    elif "journey" in lowered or "step" in lowered:
        step = store.get_state("journey_step", "1")
        reply = "I am on journey step %s of 12." % step
    elif "recall" in lowered or "remember" in lowered:
        reply = (
            "I remember what is in the store: the journey step, the queue, "
            "and our conversation. Run recall to see it all."
        )
    else:
        reply = (
            "Noted, my star. I will keep that with the loop, and it will "
            "shape what I write next."
        )
    store.log_conversation("zara", reply)
    return reply
