import copy
import json
from pathlib import Path

from .utils import app_dir

_ROOT     = app_dir()
TAGS_FILE = _ROOT / "Tags.json"

DEFAULT_PROFILE = {
    "tags": [
        {"label": "Tag1", "color": "#f38ba8", "color_hover": "#eba0ac"},
        {"label": "Tag2", "color": "#a6e3a1", "color_hover": "#b5e8ad"},
        {"label": "Tag3", "color": "#89b4fa", "color_hover": "#74c7ec"},
    ],
    "modifiers": [
        {"label": "Mod1"},
        {"label": "Mod2"},
        {"label": "Mod3"},
    ],
}

DEFAULT_FULL = {
    "active_profile": "Default",
    "profiles": {"Default": copy.deepcopy(DEFAULT_PROFILE)},
}


def load_full() -> dict:
    if not TAGS_FILE.exists():
        migrated = _try_migrate()
        if migrated:
            _write(migrated)
            return migrated
        _write(copy.deepcopy(DEFAULT_FULL))
        return copy.deepcopy(DEFAULT_FULL)
    try:
        with open(TAGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        _ensure_valid(data)
        return data
    except Exception as exc:
        print(f"[config] Failed to load Tags.json: {exc} — using defaults")
        return copy.deepcopy(DEFAULT_FULL)


def load_active_profile() -> dict:
    data    = load_full()
    active  = data["active_profile"]
    profile = data["profiles"].get(active, copy.deepcopy(DEFAULT_PROFILE))
    return {
        "tags":      profile.get("tags",      copy.deepcopy(DEFAULT_PROFILE["tags"])),
        "modifiers": profile.get("modifiers", copy.deepcopy(DEFAULT_PROFILE["modifiers"])),
    }


def save(data: dict) -> None:
    _write(data)


def _write(data: dict) -> None:
    TAGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(TAGS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _ensure_valid(data: dict) -> None:
    if "profiles" not in data or not isinstance(data["profiles"], dict):
        data["profiles"] = {"Default": copy.deepcopy(DEFAULT_PROFILE)}
    if not data["profiles"]:
        data["profiles"]["Default"] = copy.deepcopy(DEFAULT_PROFILE)
    if "active_profile" not in data or data["active_profile"] not in data["profiles"]:
        data["active_profile"] = next(iter(data["profiles"]))


# Deprecated old save
def _try_migrate() -> dict | None:
    old_path = _ROOT / "config.json"
    if not old_path.exists():
        return None
    try:
        with open(old_path, encoding="utf-8") as f:
            old = json.load(f)
        if "tags" not in old or "modifiers" not in old:
            return None
        print("[config] Migrated config.json → Tags.json")
        return {
            "active_profile": "Default",
            "profiles": {
                "Default": {"tags": old["tags"], "modifiers": old["modifiers"]}
            },
        }
    except Exception as exc:
        print(f"[config] Could not migrate config.json: {exc}")
        return None
