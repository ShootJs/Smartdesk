from pathlib import Path
from .strategies import OrganizationStrategy, AnalysisResult, PlanResult
from services.file_service import FileService, ExecuteResult


class Organizer:
    def __init__(self, strategy: OrganizationStrategy = None):
        self._strategy = strategy
        self._file_service = FileService()

    @property
    def file_service(self) -> FileService:
        return self._file_service

    def set_strategy(self, strategy: OrganizationStrategy):
        self._strategy = strategy

    def preview(self, path: Path) -> PlanResult:
        if not self._strategy:
            raise ValueError("未设置整理策略")
        result = self._strategy.analyze(path)
        return self._strategy.generate_plan(result)

    def execute(self, plan: PlanResult) -> ExecuteResult:
        return self._file_service.execute_plan(plan)

    def undo(self, operation_id: str) -> ExecuteResult:
        return self._file_service.undo(operation_id)
