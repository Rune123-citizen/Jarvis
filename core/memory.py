import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_json(path: Path, data: dict):
    path.parent.mkdir(exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# --------- APP PATH MEMORY ----------

APPS_PATH = DATA_DIR / "apps.json"


def get_app_paths() -> dict:
    return _load_json(APPS_PATH)


def set_app_path(app_name: str, path: str):
    app_name = app_name.lower().strip()
    data = get_app_paths()
    data[app_name] = path
    _save_json(APPS_PATH, data)


def get_app_path(app_name: str) -> str | None:
    app_name = app_name.lower().strip()
    data = get_app_paths()
    return data.get(app_name)


# --------- GENERIC MEMORY (optional) ----------

MEMORY_PATH = DATA_DIR / "memory.json"


def get_memory() -> dict:
    return _load_json(MEMORY_PATH)


def set_memory(data: dict):
    _save_json(MEMORY_PATH, data)
