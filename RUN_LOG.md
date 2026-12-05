# Run log: Autonomous Persona Content Loop v1.0.0

Build date: Dec 5, 2026. Source of truth: name sheet
~/workspace/research/name-sheet-zara-self-content-program.md, followed
exactly. Article text (poem and rap fixtures) read live from the
LinkedIn edition 154 page the same day.

## Test suite

- Command: `.venv/bin/python -m pytest tests/ -q`
- Result: 41 passed, 0 failed.
- Coverage: profile validity; generation determinism; 12-step journey
  advancement in order; every kind generates; generated items share no
  line with the article fixtures; queue rules (default private, explicit
  flip, feed shared only, private lists private only); payload
  validation and live-call refusal; reset survival and recall; QA
  review pass/fail including a deliberately off-profile item; negative
  controls (empty prompt, unknown journey step, unknown kind, publish
  without explicit confirmation, second identity on the owner channel,
  celebrity-parody refusal); speech render (engine path with a fake
  engine, text-only fallback path).

## Demo walkthrough

- Command: `.venv/bin/python demo/demo.py`
- Result: ALL CHECKS PASSED, exit 0.
- Measured: 12-step pass produced 12 items, one per step, kinds poem,
  story, rap, essay, code cycling. All 12 private by default. After
  publishing items 1 and 3 explicitly, feed held 2 shared and private
  held 10. Dry-run Wix payload for item 1 validated. QA review: 12
  pass, 0 fail. Reset demonstration: talk session started, killed with
  SIGKILL, loop recalled; 12 items before the kill, 12 after; 4
  conversation rows intact; journey step and cycle identical.

## Reset demonstration (shell)

- Command: `sh demo/reset_demo.sh /tmp/reset-demo-db/loop.db`
- Result: queue 12 items, 0 shared, 12 private before the kill; recall
  after the kill showed the same 12 items; reset test reported items
  before 12, after 12, state intact: yes.

## Spoken render listening check

- Command: `.venv/bin/persona-loop --db /tmp/reset-demo-db/loop.db speak --id 1`
- Result: no audio produced. The sandbox has no speech driver (eSpeak
  is not installed), so pyttsx3 reports no engine and the command takes
  the text-only path with the recorded message. Intelligibility is
  UNPROVEN in this environment and is recorded as such in the README and
  release notes, not asserted.

## Fresh-clone verification

- Cloned https://github.com/Frozen-In-Flames/autonomous-persona-content-loop.git
  to a clean directory, created a fresh venv, ran `pip install -e .`,
  then `pip install -e ".[test]"`.
- Tests in the fresh clone: 41 passed, 0 failed.
- Demo in the fresh clone (`python3 demo/demo.py`): ALL CHECKS PASSED.
- CLI in the fresh clone: `init`, `pass` (12 items, one per step),
  `recall` (queue 12 items, 0 shared, 12 private; journey step 1,
  cycle 2) all behaved as documented.
