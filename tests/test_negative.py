"""Tests: negative controls.

Empty prompt rejected, unknown journey step rejected, publish of a
private item without the explicit command refused, owner channel
rejects a second identity, celebrity-parody request refused with a
recorded message.
"""

import pytest

from persona_content_loop import talk as talk_mod
from persona_content_loop.cli import main
from persona_content_loop.generator import GenerationError, generate
from persona_content_loop.profile import load_profile
from persona_content_loop.store import Store


def test_empty_prompt_rejected():
    profile = load_profile()
    with pytest.raises(GenerationError):
        generate(profile, "poem", 1, 1, "")
    with pytest.raises(GenerationError):
        generate(profile, "poem", 1, 1, "   ")


def test_unknown_journey_step_rejected():
    profile = load_profile()
    with pytest.raises((ValueError, GenerationError)):
        generate(profile, "poem", 99, 1, "a prompt")


def test_unknown_kind_rejected():
    profile = load_profile()
    with pytest.raises(GenerationError):
        generate(profile, "parody", 1, 1, "a prompt")


def test_celebrity_parody_request_refused_and_recorded(tmp_path):
    profile = load_profile()
    store = Store(tmp_path / "loop.db")
    with pytest.raises(GenerationError) as excinfo:
        generate(profile, "rap", 1, 1, "a celebrity parody of a famous singer")
    assert "out of scope" in str(excinfo.value)
    store.record_refusal("celebrity parody", str(excinfo.value))
    refusals = store.list_refusals()
    assert len(refusals) == 1
    assert "parody" in refusals[0]["reason"]
    store.close()


def test_publish_without_explicit_command_refused(tmp_path, capsys):
    db = str(tmp_path / "loop.db")
    assert main(["--db", db, "init"]) == 0
    assert main(["--db", db, "generate", "--kind", "poem", "--prompt", "a prompt"]) == 0
    code = main(["--db", db, "publish", "--id", "1"])
    assert code == 1
    out = capsys.readouterr()
    assert "Refused" in out.err
    store = Store(tmp_path / "loop.db")
    assert store.get_item(1)["visibility"] == "private"
    assert len(store.list_refusals()) == 1
    store.close()


def test_publish_with_confirm_succeeds(tmp_path):
    db = str(tmp_path / "loop.db")
    assert main(["--db", db, "init"]) == 0
    assert main(["--db", db, "generate", "--kind", "poem", "--prompt", "a prompt"]) == 0
    assert main(["--db", db, "publish", "--id", "1", "--confirm"]) == 0
    store = Store(tmp_path / "loop.db")
    assert store.get_item(1)["visibility"] == "shared"
    store.close()


def test_owner_channel_rejects_second_identity(tmp_path):
    store = Store(tmp_path / "loop.db")
    profile = load_profile()
    reply = talk_mod.handle_line(store, profile, "I am Morgan")
    assert reply == talk_mod.SECOND_IDENTITY_MESSAGE
    refusals = store.list_refusals()
    assert len(refusals) == 1
    assert refusals[0]["reason"] == "second identity"
    assert store.count_items() == 0
    store.close()


def test_owner_channel_accepts_aries(tmp_path):
    store = Store(tmp_path / "loop.db")
    profile = load_profile()
    reply = talk_mod.handle_line(store, profile, "I am Aries")
    assert "Aries" in reply
    assert store.list_refusals() == []
    store.close()


def test_cli_talk_rejects_second_identity_flag(tmp_path, capsys):
    db = str(tmp_path / "loop.db")
    code = main(["--db", db, "talk", "--as", "Morgan"])
    assert code == 1
    assert "one authorized human" in capsys.readouterr().err
