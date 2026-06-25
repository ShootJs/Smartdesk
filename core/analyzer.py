from pathlib import Path
from .strategies.base import AnalysisResult, FileItem


class FileAnalyzer:
    def analyze(self, path: Path) -> AnalysisResult:
        if not path.exists():
            return AnalysisResult(stats={"total_files": 0, "total_size": 0, "by_extension": {}})

        files = []
        by_extension = {}
        total_size = 0

        for item in path.iterdir():
            if item.is_file() and not item.name.startswith("."):
                stat = item.stat()
                file_item = FileItem(
                    path=item,
                    name=item.name,
                    size=stat.st_size,
                    modified_time=stat.st_mtime,
                    extension=item.suffix.lower(),
                )
                files.append(file_item)
                total_size += stat.st_size
                ext = item.suffix.lower()
                by_extension[ext] = by_extension.get(ext, 0) + 1

        return AnalysisResult(
            files=files,
            stats={
                "total_files": len(files),
                "total_size": total_size,
                "by_extension": by_extension,
            },
        )

    def get_statistics(self, path: Path) -> dict:
        result = self.analyze(path)
        return result.stats
