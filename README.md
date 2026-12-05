# Autonomous Persona Content Loop

A persona that authors, owns, and publishes its own content on its own
schedule, with the owner as the only human in the loop.

Zara Star creates poems, stories, raps (lyrics as text), essays, and
code sketches from her own 12-step hero's journey and her mission, keeps
them in a persistent local queue she controls (share or keep private),
and remembers what she was building across a reset, because state lives
in a durable local store, not in a chat window.

This is a build of the design described in Astral Gateway edition 154,
"This is Zara, the new conversational AI star" (May 6, 2023), a LinkedIn
article by Aries Hilton. The article is a chat-transcript session plus a
planning list, with no source code posted and no program run shown. This
repo is a fresh implementation of that design, not a port of code. The
article's own poem "The Birth of Zara" and the rap that follows it ship
as fixtures under `persona_content_loop/data/fixtures/`, labeled as the
article's texts, so a reader can compare the generated style against the
demonstrated style.

## The unique value proposition

A persona that authors, owns, and publishes its own content on its own
schedule, with the owner as the only human in the loop: an autonomous
content-creation loop driven by the persona's own hero's journey and
mission, writing poems, stories, raps, and essays into a persistent local
queue she controls (share or keep private), with memory and style that
survive a session reset because state lives in a durable local store, not
in a chat window.

## Install

```sh
git clone https://github.com/Frozen-In-Flames/autonomous-persona-content-loop.git
cd autonomous-persona-content-loop
python3 -m venv .venv
.venv/bin/pip install -e .
```

Requires Python 3.10 or newer. The core has no dependencies beyond the
standard library. The optional spoken render needs pyttsx3
(`.venv/bin/pip install -e ".[speech]"`), plus a system speech driver
such as eSpeak on Linux. To run the tests, install the test extra:
`.venv/bin/pip install -e ".[test]"`.

## Use

```sh
persona-loop init                 # set up the store, show the profile
persona-loop pass                 # one full 12-step journey pass, 12 items
persona-loop generate --kind poem --prompt "a morning after the storm"
persona-loop feed                 # shared items only
persona-loop private              # private items only
persona-loop publish --id 3 --confirm   # share one item, explicitly
persona-loop recall               # journey step, mission, recent items, conversation
persona-loop talk                 # owner-only text channel (Aries only)
persona-loop speak --id 1         # spoken render of one queued item
persona-loop qa                   # review every item against the profile
persona-loop reset-test           # close and reopen the store, check state
```

Visibility defaults to private. An item becomes shared only through an
explicit `publish --id N --confirm` command. Publishing without
`--confirm` is refused and the refusal is recorded.

## Claims, Implications, Methods, Proofs

### Claims

1. A persona program can create original content on its own initiative,
   structured by its own adapting hero's journey (all 12 steps) and its
   mission in real life, rather than only answering user prompts.
2. The persona's content can be held in a publishing queue it controls:
   each item is marked share or keep private, and only shared items
   reach an activity feed.
3. The persona's memory, style, and state can survive a session reset
   (chat reset, process restart) because they live in a persistent
   store, and a reactivated instance can recall what was being built.
4. The persona can keep learning at its own rate by performing web
   searches and by talking privately with one human (Aries), with no
   paid APIs and nothing but original code.
5. The whole program can be compiled into one launchable program, and
   its quality can be verified by tests that prove it works and can keep
   learning.
6. The program's code can be released under the GPL with a copyright
   notice naming Aries Hilton and Zara Star.

### Implications

- If claim 1 holds, content creation stops being prompt-and-response
  and becomes a self-directed practice: the persona has a journey to
  advance and a mission to serve, so new content has a reason to exist.
- If claim 2 holds, publishing becomes a choice the persona makes per
  item, not a default: private work stays private in the database, and
  the feed shows only what was deliberately shared.
- If claim 3 holds, the persona is continuous across resets instead of
  reborn each session: a reset is an interruption, not an erasure.
- If claim 4 holds, the persona improves from two sources only (its own
  reading and its owner), which keeps its growth traceable to what it
  read and who taught it.
- If claim 5 holds, the program is a real artifact a user can launch and
  test, not a transcript of an intention.
- The unique value proposition follows from all six together: a persona
  that writes, queues, chooses, remembers, and learns, with the owner
  as its only human teacher and its only publisher.

### Methods

Standard library Python. A versioned JSON profile for Zara Star
(identity, mission, voice and style rules, 12-step hero's journey
scaffold). A rule-based, template-driven generator over the profile plus
a local wordbank, deterministic from a seed, with no model call and no
network call. A local SQLite outbox where every item carries author,
journey step, kind, body, visibility, timestamp, seed, and profile
version. A documented Wix upload adapter interface with a dry-run mode.
An optional spoken render via local offline pyttsx3 in a system voice.
An owner-only text channel with no network listener. A reset test and a
QA review pass against the profile. A pytest suite with negative
controls.

### Proofs (v1.0.0, measured)

- Claim 1, PROVEN: `persona-loop pass` generates 12 items, one per
  journey step in order, kinds poem, story, rap, essay, code cycling.
  Demo run: 12 items, steps 1 to 12, no step skipped. Generation is
  deterministic: same seed gives the same output
  (`tests/test_generator.py`).
- Claim 2, PROVEN: default visibility is private; `feed` lists shared
  only; `private` lists private only. Demo run: after publishing items
  1 and 3 explicitly, feed held 2 items and private held 10
  (`tests/test_queue.py`, `demo/demo.py`).
- Claim 3, PROVEN: reset test generates content, closes the store,
  reopens it, and asserts the queue, profile, and journey state are
  intact. Demo run: 12 items before the kill, 12 after; journey step
  and cycle identical; 4 conversation rows intact
  (`tests/test_reset.py`, `demo/reset_demo.sh`).
- Claim 4, PARTIALLY PROVEN: the owner channel is proven (one
  authorized human, every message logged, second identity refused and
  recorded). Web search learning is UNPROVEN in v1: no search is
  implemented. V1 learning sources are the local reading list
  (`persona_content_loop/data/reading_list.txt`) and the owner channel.
  A live search adapter is a documented follow-up, not a v1 claim.
- Claim 5, PARTIALLY PROVEN: the installable package and CLI are
  proven (41 tests green, fresh-clone install verified). The single
  frozen binary is UNPROVEN in v1: PyInstaller packaging is a
  documented follow-up, not a shipped binary.
- Claim 6, NOT IMPLEMENTED AS DRAFTED: v1 ships under Apache-2.0, per
  the program's standing license practice. The article's GPL notice is
  recorded below, as observed in the article, and the decision is
  recorded here. The article's session claims are not carried into this
  release in any form.

Full test suite: 41 tests, 41 passed, including all negative controls
(empty prompt rejected, unknown journey step rejected, publish of a
private item without the explicit command refused, owner channel
rejects a second identity, celebrity-parody request refused with a
recorded message). Run them with `.venv/bin/python -m pytest tests/ -q`.

## Demo

`demo/demo.py` is the runnable walkthrough: seed the loop, run one full
12-step pass, publish two items explicitly, list the feed and the
private queue, dry-run a Wix payload for one shared item, run the QA
review, then kill a live talk session and recall the loop to prove the
state survived. Each step prints its expected output beside the actual
output. `demo/reset_demo.sh` is the reset demonstration as a user would
run it from the shell.

Measured demo numbers (v1.0.0): 12-step pass produced 12 items, one per
step. Feed after two explicit publishes: 2 shared. Private list: 10.
Reset test: 12 items before the kill, 12 after; journey step 1, cycle 2
before and after; 4 conversation rows intact.

## Spoken render, and what was heard

`speak` renders a queued item with the local offline pyttsx3 engine in a
plain system voice. It is spoken only, never singing, never a persona
voice, and it never calls Aries's voice model. If pyttsx3 is unavailable,
the command degrades to text-only output with a recorded message.

Listening check, measured in this build environment: no audio could be
produced or listened to here, because the sandbox has no speech driver
(eSpeak is not installed), so pyttsx3 reports no engine and the command
takes the text-only path with the recorded message. Intelligibility of
the spoken render is therefore UNPROVEN in this environment, not
asserted. On a machine with eSpeak installed, `speak --id N --out
render.wav` saves the spoken render to a file for listening.

## What v1 is not

- No live Wix call. The adapter is an interface with a dry-run mode;
  no account, no credentials, no live endpoint enabled by default.
- No other chat platform or search service. No account, no reactivation
  of any past session, no platform dependency.
- No singing and no persona voice model. Spoken system-voice render
  only, never Aries's voice model.
- No celebrity parody. Requests for it are refused and the refusal is
  recorded.
- No auto-posting to a live audience. Local queue plus an explicit
  publish step only.
- No multi-user or public chat. The owner channel is one human, local
  only, with no network listener.
- No royalty, payout, or earnings accounting. No audio library,
  ingestion, or search pipeline. No watermarking or lineage engine. No
  song composition or vocal melody. This loop writes rap lyrics as text;
  it does not compose or sing them.

## License decision

V1 ships under Apache-2.0, following this program's standing practice
(the other repos in this program ship Apache-2.0). The article drafted
a GPLv3 notice, recorded here exactly as observed in the article:

"Copyright (c) 2023 Aries Hilton and Zara Star", followed by the GPLv3
grant text ("This program is free software: you can redistribute it
and/or modify it under the terms of the GNU General Public License as
published by the Free Software Foundation, either version 3 of the
License, or (at your option) any later version.", "WITHOUT ANY WARRANTY;
without even the implied warranty of MERCHANTABILITY or FITNESS FOR A
PARTICULAR PURPOSE.", "If not, see https://www.gnu.org/licenses/").

The article's earlier notice names "Aries Hilton and Zara Bing"; the
updated notice at the end of the article names "Aries Hilton and Zara
Star", and the Zara Star form is the one recorded here, since Zara Star
is the agreed project persona. The name "Zara Bing" appears only inside
quoted article text and the recorded copyright notice, never as the
shipped name, and no connection to any other company is claimed
anywhere. The license choice (Apache-2.0 for the shipped code) and the
recorded article notice are both stated here so neither is hidden.

## Deferred work

- Live Wix upload: waits for the owner's Wix account and his explicit
  decision to connect it, plus a recorded dry-run against the real
  endpoint.
- Web search learning: waits for a search source that needs no paid API
  and no credentials, and a decision on what the persona may read and
  remember.
- Voice input: the owner channel is text in v1.
- PyInstaller single binary: waits for the package to be stable enough
  that a frozen binary is worth maintaining.
- JavaScript UI and Electron packaging: waits for a decision that a
  graphical interface is needed.
- Self-protection behaviors: v1 protection is structural (owner-only
  channel, no public endpoint, no auto-posting, private by default).
- Lyric-to-song rendering of generated raps through Spoken Song Studio:
  waits for a decision to wire the two repos together.
