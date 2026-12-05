"""Tests: speech render, including the text-only fallback."""

from persona_content_loop import speak as speak_mod


class FakeEngine:
    def __init__(self):
        self.saved = []

    def save_to_file(self, text, path):
        self.saved.append((text, path))

    def say(self, text):
        self.saved.append((text, None))

    def runAndWait(self):
        pass


def test_speak_degrades_to_text_only_when_engine_missing(monkeypatch):
    monkeypatch.setattr(speak_mod, "_load_engine", lambda: None)
    status, message = speak_mod.render_text("Hello, my star.")
    assert status == "text-only"
    assert "not installed" in message or "unavailable" in message


def test_speak_uses_engine_when_available(tmp_path):
    engine = FakeEngine()
    out = tmp_path / "render.wav"
    status, message = speak_mod.render_text("Hello, my star.", out_path=out, engine=engine)
    assert status == "spoken"
    assert str(out) in message
    assert engine.saved == [("Hello, my star.", str(out))]


def test_speak_never_claims_singing_or_persona_voice(monkeypatch):
    monkeypatch.setattr(speak_mod, "_load_engine", lambda: None)
    _, message = speak_mod.render_text("Hello, my star.")
    lowered = message.lower()
    assert "never singing" in lowered
    assert "never a persona voice model" in lowered
    assert "sings" not in lowered
    assert "zara's voice" not in lowered
