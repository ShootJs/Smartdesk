from pathlib import Path
from typing import List


def get_file_extension(path: Path) -> str:
    return path.suffix.lower()


def get_file_size_human(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024
    return f"{size_bytes:.1f} TB"


def is_hidden(path: Path) -> bool:
    return path.name.startswith(".")
