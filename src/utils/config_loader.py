"""Load and save toolkit configuration."""

from pathlib import Path
import copy

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
CONFIG_DIR = PROJECT_ROOT / "config"
CONFIG_FILE = CONFIG_DIR / "config.yaml"
PROFILES_DIR = CONFIG_DIR / "profiles"
WORKFLOWS_DIR = CONFIG_DIR / "workflows"

DEFAULT_CONFIG = {
    "language": "en",
    "defaults": {
        "pdf_rename_prefix": "renamed",
        "pdf_combine_output": "combined",
        "organizer_threshold": 80,
        "rotate_min_pages": 8,
        "arabic_threshold": 90,
        "arabic_batch_size": 1000,
    },
    "last_paths": {
        "input_folder": "",
        "output_folder": "",
        "excel_file": "",
    },
}


def ensure_config_dirs():
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    PROFILES_DIR.mkdir(parents=True, exist_ok=True)
    WORKFLOWS_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> dict:
    ensure_config_dirs()
    if not CONFIG_FILE.exists():
        save_config(copy.deepcopy(DEFAULT_CONFIG))
        return copy.deepcopy(DEFAULT_CONFIG)
    with open(CONFIG_FILE, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    merged = copy.deepcopy(DEFAULT_CONFIG)
    _deep_merge(merged, data)
    return merged


def save_config(config: dict):
    ensure_config_dirs()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)


def _deep_merge(base: dict, override: dict):
    for k, v in override.items():
        if k in base and isinstance(base[k], dict) and isinstance(v, dict):
            _deep_merge(base[k], v)
        else:
            base[k] = v


def load_profile(name: str) -> dict | None:
    path = PROFILES_DIR / f"{name}.yaml"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def save_profile(name: str, options: dict):
    ensure_config_dirs()
    path = PROFILES_DIR / f"{name}.yaml"
    with open(path, "w", encoding="utf-8") as f:
        yaml.dump(options, f, default_flow_style=False, allow_unicode=True)


def list_profiles() -> list[str]:
    ensure_config_dirs()
    return [p.stem for p in PROFILES_DIR.glob("*.yaml")]


def load_workflow(name: str) -> dict | None:
    path = WORKFLOWS_DIR / f"{name}.yaml"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def list_workflows() -> list[str]:
    ensure_config_dirs()
    return [p.stem for p in WORKFLOWS_DIR.glob("*.yaml")]
