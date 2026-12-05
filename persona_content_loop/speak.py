"""Speech render: spoken render of a queued item, nothing more.

The render is spoken text in a plain system voice, using the local
offline pyttsx3 engine named in the article. It is never described as
singing, never described as Zara's voice, and it never calls Aries's
voice model. If pyttsx3 is unavailable on the machine, the module
degrades to text-only output with a recorded message.
"""

SPEECH_UNAVAILABLE_MESSAGE = (
    "Speech render unavailable on this machine: the local text-to-speech "
    "engine (pyttsx3) is not installed or has no speech driver here. "
    "Falling back to text-only output. This is a spoken render only, in a "
    "plain system voice, never singing and never a persona voice model."
)


def render_text(item_body, out_path=None, engine=None):
    """Render text to speech.

    With an engine available, save the spoken render to out_path (or
    speak it live when out_path is None) and return
    ("spoken", message). Without one, return ("text-only", message) and
    the caller prints the text. The engine argument exists so tests can
    inject a fake engine; in real use it defaults to pyttsx3.
    """
    if engine is None:
        engine = _load_engine()
    if engine is None:
        return ("text-only", SPEECH_UNAVAILABLE_MESSAGE)
    if out_path is not None:
        engine.save_to_file(item_body, str(out_path))
        engine.runAndWait()
        return ("spoken", "Spoken render saved to %s." % out_path)
    engine.say(item_body)
    engine.runAndWait()
    return ("spoken", "Spoken render played in the system voice.")


def _load_engine():
    try:
        import pyttsx3
    except ImportError:
        return None
    try:
        return pyttsx3.init()
    except Exception:
        return None
