from pathlib import Path
from enum import Enum
from datetime import datetime
from .base import OrganizationStrategy, AnalysisResult, PlanResult, MoveAction


class TimeGranularity(Enum):
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"
    SMART_MIX = "smart_mix"


class TimeStrategy(OrganizationStrategy):
    def __init__(self, granularity: TimeGranularity = TimeGranularity.MONTH):
        self.granularity = granularity

    def get_name(self) -> str:
        return "按时间归类"

    def get_icon(self) -> str:
        return "🕐"

    def analyze(self, path: Path) -> AnalysisResult:
        from core.analyzer import FileAnalyzer
        return FileAnalyzer().analyze(path)

    def generate_plan(self, result: AnalysisResult) -> PlanResult:
        actions = []
        for file_item in result.files:
            mtime = datetime.fromtimestamp(file_item.modified_time)
            folder_name = self._get_folder_name(mtime)
            dest_dir = file_item.path.parent / folder_name
            dest_path = dest_dir / file_item.name
            actions.append(MoveAction(source=file_item.path, destination=dest_path))

        folders = {}
        for a in actions:
            folder = a.destination.parent.name
            folders[folder] = folders.get(folder, 0) + 1

        return PlanResult(actions=actions, summary={"folders": folders})

    def _get_folder_name(self, dt: datetime) -> str:
        if self.granularity == TimeGranularity.DAY:
            return dt.strftime("%Y-%m-%d")
        elif self.granularity == TimeGranularity.WEEK:
            week_num = dt.isocalendar()[1]
            return f"第{week_num:02d}周"
        elif self.granularity == TimeGranularity.MONTH:
            return dt.strftime("%Y-%m")
        elif self.granularity == TimeGranularity.QUARTER:
            quarter = (dt.month - 1) // 3 + 1
            return f"{dt.year}-Q{quarter}"
        elif self.granularity == TimeGranularity.YEAR:
            return dt.strftime("%Y")
        return dt.strftime("%Y-%m")
