import json
import os
from pathlib import Path
from dataclasses import asdict, fields
from .core import Settings


def config_path():
    return Path(os.environ.get("LOCALAPPDATA", str(Path.home()/".config"))) / "AirMouse" / "settings.json"


def load():
    defaults = Settings()
    try:
        raw = json.loads(config_path().read_text())
        if not isinstance(raw, dict):
            return defaults
        for field in fields(defaults):
            value = raw.get(field.name)
            expected = getattr(defaults, field.name)
            if type(value) is type(expected):
                setattr(defaults, field.name, value)
        bounds = {"sensitivity": (200.,4000.), "acceleration": (0.,3.), "smoothing": (.001,.2), "debounce": (.03,.25), "pinch_threshold": (.1,.7), "finger_angle": (110.,175.), "scroll_speed": (5.,100.), "camera": (0,1000)}
        import math
        for key,(low,high) in bounds.items():
            value = getattr(defaults,key)
            if not math.isfinite(value):
                value = getattr(Settings(),key)
            setattr(defaults,key,max(low,min(high,value)))
        for key in ("index_action", "middle_action", "pinch_action"):
            if getattr(defaults,key) not in ("left","right","scroll","zoom","none"):
                setattr(defaults,key,getattr(Settings(),key))
        if defaults.controlling_hand not in ("left", "right"):
            defaults.controlling_hand = "left"
        if defaults.click_mode not in ("tap","pinch"):
            defaults.click_mode = "tap"
    except (OSError, ValueError, TypeError):
        pass
    return defaults


def save(settings):
    path = config_path()
    path.parent.mkdir(parents=True,exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(asdict(settings),indent=2))
    temporary.replace(path)
