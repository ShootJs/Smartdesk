from pathlib import Path
from dataclasses import dataclass
from typing import List, Tuple


ICON_MAP = {
    ".pdf": "📄", ".doc": "📄", ".docx": "📄", ".txt": "📄", ".md": "📄", ".rtf": "📄",
    ".xls": "📊", ".xlsx": "📊", ".csv": "📊",
    ".ppt": "📽️", ".pptx": "📽️",
    ".jpg": "🖼️", ".jpeg": "🖼️", ".png": "🖼️", ".gif": "🖼️", ".bmp": "🖼️", ".webp": "🖼️",
    ".mp4": "🎬", ".avi": "🎬", ".mkv": "🎬", ".mov": "🎬",
    ".mp3": "🎵", ".wav": "🎵", ".flac": "🎵",
    ".zip": "📦", ".rar": "📦", ".7z": "📦", ".tar": "📦", ".gz": "📦",
    ".py": "💻", ".js": "💻", ".html": "💻", ".css": "💻", ".java": "💻", ".cpp": "💻",
    ".exe": "⚙️", ".msi": "⚙️", ".bat": "⚙️",
    ".psd": "🎨", ".psb": "🎨", ".svg": "🎨", ".ai": "🎨", ".sketch": "🎨", ".fig": "🎨",
    ".epub": "📚", ".mobi": "📚",
    ".3mf": "🧊", ".stl": "🧊", ".skp": "🧊", ".blend": "🧊",
}

IGNORED_EXTENSIONS = {".lnk", ".url", ".ini"}


@dataclass
class FileItem:
    name: str
    path: Path
    item_type: str
    size: int
    icon: str
    extension: str = ""


class FileScanner:
    def scan(self, path: Path) -> List[FileItem]:
        items, _ = self.scan_with_progress(path)
        return items

    def scan_with_progress(self, path: Path) -> Tuple[List[FileItem], int]:
        if not path.exists():
            return [], 0

        items = []
        all_items = list(path.iterdir())
        total = len([i for i in all_items if not i.name.startswith(".")])

        for item in sorted(all_items):
            if item.name.startswith("."):
                continue

            ext = item.suffix.lower()
            if ext in IGNORED_EXTENSIONS:
                continue

            if item.is_file():
                stat = item.stat()
                items.append(FileItem(
                    name=item.name,
                    path=item,
                    item_type="file",
                    size=stat.st_size,
                    icon=ICON_MAP.get(ext, "📄"),
                    extension=ext,
                ))
            elif item.is_dir():
                items.append(FileItem(
                    name=item.name,
                    path=item,
                    item_type="folder",
                    size=0,
                    icon="📁",
                ))

        return items, total
