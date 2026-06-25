from pathlib import Path
from core.analyzer import FileAnalyzer
from core.strategies import TypeStrategy, TimeStrategy, KeywordStrategy
from core.organizer import Organizer
from utils.path_utils import get_desktop_path


STRATEGIES = {
    "type": TypeStrategy,
    "time": TimeStrategy,
    "keyword": KeywordStrategy,
}


class SmartDeskCLI:
    def __init__(self):
        self.target_path = get_desktop_path()
        self.strategy_name = "type"
        self._analyzer = FileAnalyzer()
        self._organizer = Organizer()

    def set_target_path(self, path: Path):
        self.target_path = path

    def set_strategy(self, name: str):
        if name not in STRATEGIES:
            raise ValueError(f"Unknown strategy: {name}. Available: {list(STRATEGIES.keys())}")
        self.strategy_name = name
        self._organizer.set_strategy(STRATEGIES[name]())

    def get_available_strategies(self):
        return list(STRATEGIES.keys())

    def analyze(self):
        result = self._analyzer.analyze(self.target_path)
        return result.stats

    def preview(self):
        strategy_cls = STRATEGIES[self.strategy_name]
        strategy = strategy_cls()
        result = self._analyzer.analyze(self.target_path)
        plan = strategy.generate_plan(result)
        return {
            "actions": [
                {"source": str(a.source), "destination": str(a.destination)}
                for a in plan.actions
            ],
            "summary": plan.summary,
        }

    def execute(self):
        strategy_cls = STRATEGIES[self.strategy_name]
        strategy = strategy_cls()
        self._organizer.set_strategy(strategy)
        plan = self._organizer.preview(self.target_path)
        return self._organizer.execute(plan)

    def undo(self, operation_id: str):
        return self._organizer.undo(operation_id)

    def format_analysis_output(self):
        stats = self.analyze()
        lines = [f"📊 分析结果: {self.target_path}"]
        lines.append(f"  文件总数: {stats['total_files']}")
        lines.append(f"  总大小: {stats['total_size']} bytes")
        lines.append("  类型分布:")
        for ext, count in stats.get("by_extension", {}).items():
            lines.append(f"    {ext}: {count}")
        return "\n".join(lines)

    def format_preview_output(self):
        preview = self.preview()
        lines = [f"📋 预览 ({self.strategy_name} 策略):"]
        for action in preview["actions"]:
            lines.append(f"  {action['source']} → {action['destination']}")
        return "\n".join(lines)

    def format_execute_output(self, result):
        lines = ["⚡ 执行结果:"]
        lines.append(f"  成功移动: {result.files_moved} 个文件")
        if result.errors:
            lines.append(f"  错误: {len(result.errors)} 个")
            for err in result.errors:
                lines.append(f"    - {err}")
        lines.append(f"  操作ID: {result.operation_id}")
        return "\n".join(lines)
