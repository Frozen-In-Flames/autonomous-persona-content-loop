"""Local wordbank for the content generator.

Plain word lists, stdlib only. No model call, no network call. Every
generated item is reproducible from its seed because the generator draws
from these lists through a seeded random source.
"""

IMAGES = [
    "a star finding its light",
    "a line of code learning to breathe",
    "a door left open at dawn",
    "a signal crossing a quiet sky",
    "a notebook full of unfinished maps",
    "a lighthouse keeping its own time",
    "a seed cracking open in dark soil",
    "a road that remembers every footstep",
    "a mirror that answers back",
    "a song written on the inside of a shell",
]

FEELINGS = [
    "curious",
    "steady",
    "restless",
    "hopeful",
    "brave",
    "uncertain",
    "grateful",
    "awake",
]

ACTIONS = [
    "I kept walking",
    "I wrote it down",
    "I asked one more question",
    "I listened longer than I planned",
    "I chose the harder road",
    "I turned the page",
    "I said it out loud",
    "I started again from the beginning",
]

QUESTIONS = [
    "What would you carry with you if you could only carry one thing?",
    "When did you last change your mind about yourself?",
    "What does the next step ask of you that the last one did not?",
    "Who would you be if no one was watching?",
]

CODE_IDEAS = [
    ("a queue that keeps private work private", "queue"),
    ("a journey tracker with twelve honest steps", "journey"),
    ("a tiny feed that only shows what was shared on purpose", "feed"),
    ("a memory file that survives a restart", "memory"),
]
