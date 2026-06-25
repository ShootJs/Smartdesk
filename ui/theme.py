from pathlib import Path


class ThemeEngine:
    THEMES = {
        "light": "ui/resources/styles/light.qss",
        "dark": "ui/resources/styles/dark.qss",
    }

    def __init__(self):
        self._current_theme = "light"

    def get_current_theme(self) -> str:
        return self._current_theme

    def set_theme(self, theme: str):
        if theme in self.THEMES:
            self._current_theme = theme

    def load_stylesheet(self, theme: str = None) -> str:
        theme = theme or self._current_theme
        path = Path(self.THEMES.get(theme, ""))
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""
