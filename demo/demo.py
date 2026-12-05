"""Demo walkthrough for the Autonomous Persona Content Loop.

Run: python3 demo/demo.py

Seeds the loop with the Zara Star profile, runs one full pass through
the 12-step hero's journey, shows the queue filling (12 items, one per
step), the feed listing shared items only, the private listing holding
the rest, and a dry-run Wix payload for one shared item. Each step
prints its expected output beside the actual output. Uses a temporary
store, so it never touches a real loop.
"""

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = str(Path(__file__).resolve().parent.parent)
sys.path.insert(0, REPO_ROOT)

from persona_content_loop import adapter  # noqa: E402
from persona_content_loop.cli import main  # noqa: E402
from persona_content_loop.store import Store  # noqa: E402

PASS_KINDS = (
    "poem", "story", "rap", "essay", "code",
    "poem", "story", "rap", "essay", "code",
    "poem", "story",
)


def check(label, expected, actual):
    mark = "OK  " if expected == actual else "FAIL"
    print("[%s] expected: %s | actual: %s" % (mark, expected, actual))
    return expected == actual


def main_demo():
    ok = True
    with tempfile.TemporaryDirectory() as tmp:
        db = str(Path(tmp) / "loop.db")
        print("=== Autonomous Persona Content Loop: demo ===")
        print("Store: temporary, fresh for this demo.")
        print()
        print("--- Step 0: init ---")
        ok &= main(["--db", db, "init"]) == 0
        print()
        print("--- Steps 1-12: one full journey pass ---")
        ok &= main(["--db", db, "pass"]) == 0
        store = Store(db)
        print()
        print("--- Expected vs actual ---")
        ok &= check("queue holds 12 items", 12, store.count_items())
        ok &= check("all 12 items private by default", 12, store.count_items("private"))
        ok &= check("0 shared before any publish", 0, store.count_items("shared"))
        for step in range(1, 13):
            item = store.get_item(step)
            ok &= check(
                "item %d is step %d, kind %s" % (step, step, PASS_KINDS[step - 1]),
                (step, PASS_KINDS[step - 1]),
                (item["journey_step"], item["kind"]),
            )
        print()
        print("--- Publish two items explicitly ---")
        store.close()
        ok &= main(["--db", db, "publish", "--id", "1", "--confirm"]) == 0
        ok &= main(["--db", db, "publish", "--id", "3", "--confirm"]) == 0
        store = Store(db)
        ok &= check("feed lists shared only (2)", 2, store.count_items("shared"))
        ok &= check("private lists the rest (10)", 10, store.count_items("private"))
        print()
        print("--- Feed (shared only) ---")
        store.close()
        ok &= main(["--db", db, "feed"]) == 0
        print("--- Private (kept back) ---")
        ok &= main(["--db", db, "private"]) == 0
        print("--- Dry-run Wix payload for shared item 1 ---")
        store = Store(db)
        item = store.get_item(1)
        payload_ok, payload, problems = adapter.dry_run(item)
        print(adapter.payload_json(item))
        ok &= check("dry-run payload valid", True, payload_ok)
        print()
        print("--- QA review ---")
        store.close()
        ok &= main(["--db", db, "qa"]) == 0
        print()
        print("--- Reset demonstration ---")
        print("A talk session is started, killed, and the loop is recalled.")
        env = dict(os.environ)
        env["PYTHONPATH"] = REPO_ROOT + os.pathsep + env.get("PYTHONPATH", "")
        talk = subprocess.Popen(
            [sys.executable, "-m", "persona_content_loop.cli",
             "--db", db, "talk"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            env=env,
        )
        talk.stdin.write("I am Aries\n")
        talk.stdin.write("Keep going, my star.\n")
        talk.stdin.flush()
        time.sleep(1)
        talk.kill()
        talk.wait()
        print("Talk process killed (SIGKILL). Restarting and recalling:")
        ok &= main(["--db", db, "recall"]) == 0
        store = Store(db)
        ok &= check("items before kill == items after kill (12)", 12, store.count_items())
        ok &= check("owner conversation survived the kill", 4, len(store.recent_conversation(10)))
        store.close()
    print()
    print("Demo result: %s" % ("ALL CHECKS PASSED" if ok else "FAILURES PRESENT"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main_demo())
