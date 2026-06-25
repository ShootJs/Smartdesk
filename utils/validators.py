from pathlib import Path
from typing import Optional


def validate_path(path: str) -> Optional[Path]:
    p = Path(path)
    if p.exists():
        return p
    return None


def validate_filename(name: str) -> bool:
    invalid_chars = '<>:"/\\|?*'
    return not any(c in name for c in invalid_chars)
