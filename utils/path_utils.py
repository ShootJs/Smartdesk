from pathlib import Path


def ensure_directory(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_desktop_path() -> Path:
    return Path.home() / "Desktop"


def safe_join(base: Path, *parts) -> Path:
    result = base
    for part in parts:
        result = result / part
    return result.resolve()
