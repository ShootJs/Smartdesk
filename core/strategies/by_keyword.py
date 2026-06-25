from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional
from .base import OrganizationStrategy, AnalysisResult, PlanResult, MoveAction


@dataclass
class KeywordRule:
    keyword: str
    target_folder: str
    use_regex: bool = False


class KeywordStrategy(OrganizationStrategy):
    def __init__(self, rules: Optional[List[KeywordRule]] = None):
        self.rules = rules or []

    def get_name(self) -> str:
        return "按关键字归类"

    def get_icon(self) -> str:
        return "🔑"

    def analyze(self, path: Path) -> AnalysisResult:
        from core.analyzer import FileAnalyzer
        return FileAnalyzer().analyze(path)

    def generate_plan(self, result: AnalysisResult) -> PlanResult:
        actions = []
        for file_item in result.files:
            folder = self._match_keyword(file_item.name)
            dest_dir = file_item.path.parent / folder
            dest_path = dest_dir / file_item.name
            actions.append(MoveAction(source=file_item.path, destination=dest_path))

        folders = {}
        for a in actions:
            folder = a.destination.parent.name
            folders[folder] = folders.get(folder, 0) + 1

        return PlanResult(actions=actions, summary={"folders": folders})

    def _match_keyword(self, filename: str) -> str:
        for rule in self.rules:
            if rule.keyword in filename:
                return rule.target_folder
        return "其他"
