from pathlib import Path
from typing import List
from .base import OrganizationStrategy, AnalysisResult, PlanResult, MoveAction


class CompositeStrategy(OrganizationStrategy):
    def __init__(self, strategies: List[OrganizationStrategy] = None):
        self.strategies = strategies or []

    def add_strategy(self, strategy: OrganizationStrategy):
        self.strategies.append(strategy)

    def remove_strategy(self, index: int):
        if 0 <= index < len(self.strategies):
            self.strategies.pop(index)

    def get_name(self) -> str:
        return "混合归类"

    def get_icon(self) -> str:
        return "🔄"

    def analyze(self, path: Path) -> AnalysisResult:
        from core.analyzer import FileAnalyzer
        return FileAnalyzer().analyze(path)

    def generate_plan(self, result: AnalysisResult) -> PlanResult:
        if not self.strategies:
            return PlanResult()

        if len(self.strategies) == 1:
            return self.strategies[0].generate_plan(result)

        return self._multi_level_generate(result, 0)

    def _multi_level_generate(self, result: AnalysisResult, level: int) -> PlanResult:
        if not result.files or level >= len(self.strategies):
            return PlanResult()

        strategy = self.strategies[level]
        plan = strategy.generate_plan(result)

        if not plan.actions:
            return plan

        if level == len(self.strategies) - 1:
            return plan

        all_actions = []
        folders_files = {}
        for action in plan.actions:
            folder = str(action.destination.parent)
            if folder not in folders_files:
                folders_files[folder] = []
            folders_files[folder].append(action)

        for folder, actions in folders_files.items():
            folder_path = Path(folder)
            sub_result = AnalysisResult(
                files=[],
                stats={"total_files": len(actions), "total_size": 0, "by_extension": {}},
            )
            for action in actions:
                from .base import FileItem
                file_item = FileItem(
                    name=action.source.name,
                    path=action.source,
                    size=action.source.stat().st_size if action.source.exists() else 0,
                    modified_time=action.source.stat().st_mtime if action.source.exists() else 0,
                    extension=action.source.suffix.lower(),
                )
                sub_result.files.append(file_item)

            sub_plan = self._multi_level_generate(sub_result, level + 1)

            if sub_plan.actions:
                for sub_action in sub_plan.actions:
                    sub_dest = sub_action.destination
                    sub_parent = sub_dest.parent
                    if sub_parent != sub_dest.parent.parent:
                        relative_from_source = sub_dest.relative_to(sub_action.source.parent)
                    else:
                        relative_from_source = Path(sub_dest.name)
                    new_dest = folder_path / relative_from_source
                    all_actions.append(MoveAction(source=sub_action.source, destination=new_dest))
            else:
                for action in actions:
                    all_actions.append(action)

        return PlanResult(actions=all_actions, summary=plan.summary)
