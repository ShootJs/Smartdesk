import json
from pathlib import Path
from typing import Any, Optional


class ConfigManager:
    DEFAULT_CONFIG = {
        "theme": "light",
        "desktop_path": "",
        "auto_organize": False,
        "exclude_patterns": [],
    }

    def __init__(self, config_path: str = "config.json"):
        self._config_path = Path(config_path)
        self._config = self.DEFAULT_CONFIG.copy()

    def load(self):
        if self._config_path.exists():
            with open(self._config_path, "r", encoding="utf-8") as f:
                self._config.update(json.load(f))

    def save(self):
        with open(self._config_path, "w", encoding="utf-8") as f:
            json.dump(self._config, f, ensure_ascii=False, indent=2)

    def get(self, key: str, default: Any = None) -> Any:
        return self._config.get(key, default)

    def set(self, key: str, value: Any):
        self._config[key] = value
