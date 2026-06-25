from pathlib import Path
from .base import OrganizationStrategy, AnalysisResult, PlanResult, MoveAction


class TypeStrategy(OrganizationStrategy):
    CATEGORIES = {
        "文档": [".doc", ".docx", ".pdf", ".txt", ".md", ".rtf", ".odt"],
        "表格": [".xls", ".xlsx", ".csv", ".ods"],
        "演示": [".ppt", ".pptx", ".key", ".odp"],
        "图片": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"],
        "设计原图": [".psd", ".psb", ".svg", ".ai", ".sketch", ".fig", ".xd", ".eps", ".indd"],
        "视频": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
        "音频": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma"],
        "压缩包": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
        "代码": [".py", ".js", ".html", ".css", ".java", ".cpp", ".go", ".rs"],
        "可执行": [".exe", ".msi", ".bat", ".sh", ".cmd"],
        "建模模型": [".3mf", ".stl", ".skp", ".blend", ".blend1"],
        "电子书": [".epub", ".mobi", ".azw3"],
    }

    def get_name(self) -> str:
        return "按类型归类"

    def get_icon(self) -> str:
        return "📁"

    def analyze(self, path: Path) -> AnalysisResult:
        from core.analyzer import FileAnalyzer
        return FileAnalyzer().analyze(path)

    def generate_plan(self, result: AnalysisResult) -> PlanResult:
        actions = []
        for file_item in result.files:
            category = self._get_category(file_item.extension)
            dest_dir = file_item.path.parent / category
            dest_path = dest_dir / file_item.name
            actions.append(MoveAction(source=file_item.path, destination=dest_path))

        categories = {}
        for a in actions:
            cat = a.destination.parent.name
            categories[cat] = categories.get(cat, 0) + 1

        return PlanResult(
            actions=actions,
            summary={"categories": categories, "total_files": len(actions)},
        )

    def _get_category(self, ext: str) -> str:
        for category, extensions in self.CATEGORIES.items():
            if ext in extensions:
                return category
        return "其他"
