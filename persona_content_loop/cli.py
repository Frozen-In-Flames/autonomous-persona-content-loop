"""Command line interface for the Autonomous Persona Content Loop.

Usage: persona-loop [--db PATH] <command> [options]

Commands: init, generate, pass, feed, private, publish, recall, talk,
speak, qa, reset-test. The loop is local only: a SQLite store on disk,
no network listener, no live call. Visibility defaults to private and
an item becomes shared only through an explicit publish command.
"""

import argparse
import sys
from pathlib import Path

from . import __version__, adapter, generator, speak as speak_mod, talk as talk_mod
from .generator import GenerationError
from .profile import JOURNEY_STEP_COUNT, load_profile, validate_profile
from .qa import reset_check, review_all
from .store import Store

DEFAULT_DB = (
    Path.home() / ".local" / "share" / "persona-content-loop" / "loop.db"
)

PASS_KINDS = (
    "poem", "story", "rap", "essay", "code",
    "poem", "story", "rap", "essay", "code",
    "poem", "story",
)


def _open_store(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return Store(path)


def _current_step(store):
    return int(store.get_state("journey_step", "1"))


def _current_cycle(store):
    return int(store.get_state("cycle", "1"))


def _advance(store):
    step = _current_step(store)
    cycle = _current_cycle(store)
    if step >= JOURNEY_STEP_COUNT:
        store.set_state("journey_step", "1")
        store.set_state("cycle", str(cycle + 1))
    else:
        store.set_state("journey_step", str(step + 1))


def _print_item(item):
    print(
        "[%d] step %d cycle %d %s (%s) seed %s profile %s"
        % (
            item["id"],
            item["journey_step"],
            item["cycle"],
            item["kind"],
            item["visibility"],
            item["seed"],
            item["profile_version"],
        )
    )
    print(item["body"])
    print()


def cmd_init(args):
    profile = load_profile()
    problems = validate_profile(profile)
    if problems:
        print("Profile invalid: " + "; ".join(problems), file=sys.stderr)
        return 1
    store = _open_store(args.db)
    if store.get_state("journey_step") is None:
        store.set_state("journey_step", "1")
    if store.get_state("cycle") is None:
        store.set_state("cycle", "1")
    store.set_state("profile_version", profile["format_version"])
    print("Persona: %s" % profile["name"])
    print("Mission: %s" % profile["mission"])
    print("Journey steps: %d" % JOURNEY_STEP_COUNT)
    print("Store: %s" % args.db)
    print("Visibility default: private. Feed lists shared items only.")
    store.close()
    return 0


def _do_generate(store, profile, kind, step, seed, prompt):
    cycle = _current_cycle(store)
    item = generator.generate(profile, kind, step, seed, prompt, cycle=cycle)
    item_id = store.add_item(item)
    _advance(store)
    item["id"] = item_id
    item["visibility"] = "private"
    return item


def cmd_generate(args):
    profile = load_profile()
    store = _open_store(args.db)
    step = args.step if args.step is not None else _current_step(store)
    seed = args.seed if args.seed is not None else 1000 + step
    try:
        item = _do_generate(store, profile, args.kind, step, seed, args.prompt)
    except GenerationError as exc:
        store.record_refusal("generation refused", str(exc))
        print("Refused: %s" % exc, file=sys.stderr)
        store.close()
        return 1
    print("Generated item %d at journey step %d." % (item["id"], item["journey_step"]))
    print("Visibility: private. Use publish to share it explicitly.")
    _print_item(item)
    store.close()
    return 0


def cmd_pass(args):
    profile = load_profile()
    store = _open_store(args.db)
    cycle = _current_cycle(store)
    if _current_step(store) != 1:
        print("A pass starts at step 1. Current step is %d; run init or finish the cycle first." % _current_step(store), file=sys.stderr)
        store.close()
        return 1
    made = []
    for step in range(1, JOURNEY_STEP_COUNT + 1):
        kind = PASS_KINDS[step - 1]
        step_name = profile["journey"]["steps"][step - 1]
        seed = 1000 + cycle * 100 + step
        prompt = "Journey step %d: %s" % (step, step_name)
        try:
            item = _do_generate(store, profile, kind, step, seed, prompt)
        except GenerationError as exc:
            print("Refused at step %d: %s" % (step, exc), file=sys.stderr)
            store.close()
            return 1
        made.append(item)
        print("Step %2d %-28s -> item %d (%s)" % (step, step_name, item["id"], kind))
    print("Pass complete: %d items, one per journey step, cycle %d." % (len(made), cycle))
    print("Queue now holds %d items." % store.count_items())
    store.close()
    return 0


def _list_visibility(args, visibility):
    store = _open_store(args.db)
    items = store.list_items(visibility=visibility)
    label = "shared (feed)" if visibility == "shared" else "private"
    print("%d %s item(s):" % (len(items), label))
    for item in items:
        _print_item(item)
    store.close()
    return 0


def cmd_publish(args):
    store = _open_store(args.db)
    item = store.get_item(args.id)
    if item is None:
        print("No item with id %d." % args.id, file=sys.stderr)
        store.close()
        return 1
    if not args.confirm:
        print(
            "Refused: publishing requires the explicit publish command. "
            "Re-run with --confirm to share item %d." % args.id,
            file=sys.stderr,
        )
        store.record_refusal(
            "publish without explicit confirmation", "item %d" % args.id
        )
        store.close()
        return 1
    ok, payload, problems = adapter.dry_run(item)
    if not ok:
        print("Payload invalid: " + "; ".join(problems), file=sys.stderr)
        store.close()
        return 1
    store.set_visibility(args.id, "shared")
    print("Item %d is now shared." % args.id)
    print("Dry-run Wix payload validated (no live call made):")
    print(adapter.payload_json(store.get_item(args.id)))
    store.close()
    return 0


def cmd_recall(args):
    profile = load_profile()
    store = _open_store(args.db)
    print("Persona: %s" % profile["name"])
    print("Mission: %s" % profile["mission"])
    print(
        "Journey step: %d of 12 (%s), cycle %d"
        % (
            _current_step(store),
            profile["journey"]["steps"][_current_step(store) - 1],
            _current_cycle(store),
        )
    )
    items = store.list_items()
    print("Queue: %d item(s), %d shared, %d private." % (
        len(items),
        store.count_items("shared"),
        store.count_items("private"),
    ))
    for item in items[-5:]:
        _print_item(item)
    print("Recent owner conversation:")
    for row in reversed(store.recent_conversation(5)):
        print("[%s] %s" % (row["speaker"], row["message"]))
    store.close()
    return 0


def cmd_talk(args):
    profile = load_profile()
    if not talk_mod.check_identity(args.as_name):
        store = _open_store(args.db)
        store.record_refusal("second identity", args.as_name)
        store.close()
        print(talk_mod.SECOND_IDENTITY_MESSAGE, file=sys.stderr)
        return 1
    store = _open_store(args.db)
    print("Owner channel open. One human only: %s. Type quit to leave." % talk_mod.OWNER_NAME)
    print("No network listener, no public endpoint. Everything is logged.")
    for line in sys.stdin:
        reply = talk_mod.handle_line(store, profile, line)
        if reply is not None:
            print("Zara: %s" % reply)
        if line.strip().lower() in ("quit", "exit", "bye"):
            break
    store.close()
    return 0


def cmd_speak(args):
    store = _open_store(args.db)
    item = store.get_item(args.id)
    if item is None:
        print("No item with id %d." % args.id, file=sys.stderr)
        store.close()
        return 1
    status, message = speak_mod.render_text(item["body"], out_path=args.out)
    print(message)
    if status == "text-only":
        print()
        print(item["body"])
    store.close()
    return 0


def cmd_qa(args):
    profile = load_profile()
    store = _open_store(args.db)
    items = store.list_items()
    results = review_all(profile, items)
    failures = 0
    for item_id, problems in results:
        if problems:
            failures += 1
            print("Item %d FAIL: %s" % (item_id, "; ".join(problems)))
        else:
            print("Item %d PASS" % item_id)
    print("QA review: %d item(s), %d pass, %d fail." % (len(items), len(items) - failures, failures))
    store.close()
    return 1 if failures else 0


def cmd_reset_test(args):
    profile = load_profile()

    def factory():
        return _open_store(args.db)

    result = reset_check(factory, profile)
    print("Reset test: items before %d, after %d." % (result["items_before"], result["items_after"]))
    print("Journey step before %s, after %s." % (result["step_before"], result["step_after"]))
    print("Cycle before %s, after %s." % (result["cycle_before"], result["cycle_after"]))
    print("State intact: %s" % ("yes" if result["intact"] else "NO"))
    return 0 if result["intact"] else 1


def build_parser():
    parser = argparse.ArgumentParser(
        prog="persona-loop",
        description="Autonomous Persona Content Loop: Zara Star's own content loop.",
    )
    parser.add_argument("--db", default=str(DEFAULT_DB), help="path to the SQLite store")
    parser.add_argument("--version", action="version", version="persona-loop " + __version__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="set up the store and show the persona profile")
    gen = sub.add_parser("generate", help="generate one item at the current journey step")
    gen.add_argument("--kind", choices=generator.KINDS, default="poem")
    gen.add_argument("--prompt", required=True)
    gen.add_argument("--seed", type=int)
    gen.add_argument("--step", type=int)
    sub.add_parser("pass", help="run one full 12-step journey pass")
    sub.add_parser("feed", help="list shared items only")
    sub.add_parser("private", help="list private items only")
    pub = sub.add_parser("publish", help="share one item explicitly")
    pub.add_argument("--id", type=int, required=True)
    pub.add_argument("--confirm", action="store_true", help="explicit publish confirmation")
    sub.add_parser("recall", help="print journey step, mission, recent items, recent conversation")
    talk = sub.add_parser("talk", help="owner-only text channel")
    talk.add_argument("--as", dest="as_name", default="Aries")
    spk = sub.add_parser("speak", help="spoken render of one queued item")
    spk.add_argument("--id", type=int, required=True)
    spk.add_argument("--out", help="save the spoken render to this file")
    sub.add_parser("qa", help="review every queued item against the profile")
    sub.add_parser("reset-test", help="close and reopen the store and check state is intact")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    handlers = {
        "init": cmd_init,
        "generate": cmd_generate,
        "pass": cmd_pass,
        "feed": lambda a: _list_visibility(a, "shared"),
        "private": lambda a: _list_visibility(a, "private"),
        "publish": cmd_publish,
        "recall": cmd_recall,
        "talk": cmd_talk,
        "speak": cmd_speak,
        "qa": cmd_qa,
        "reset-test": cmd_reset_test,
    }
    return handlers[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
