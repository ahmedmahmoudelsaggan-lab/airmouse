import json
from airmouse import config
from airmouse.core import Settings


def test_roundtrip(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    config.save(Settings(sensitivity=2200.,middle_action="scroll"))
    assert config.load().sensitivity == 2200.
    assert config.load().middle_action == "scroll"


def test_invalid_config_is_safe(tmp_path,monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    path = config.config_path()
    path.parent.mkdir()
    path.write_text(json.dumps({"camera":-5,"sensitivity":float("nan"),"middle_action":"shell","click_mode":"unknown"}))
    settings = config.load()
    assert settings.camera == 0
    assert settings.sensitivity == 1600.
    assert settings.middle_action == "right"
    assert settings.click_mode == "tap"
    path.write_text("[]")
    assert config.load() == Settings()
