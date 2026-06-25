import pytest
from pathlib import Path
from core.strategies.composite import CompositeStrategy
from core.strategies.by_type import TypeStrategy
from core.strategies.by_time import TimeStrategy, TimeGranularity
from core.strategies.base import AnalysisResult, PlanResult


class TestCompositeStrategyV2:
    def test_two_level_classification(self, tmp_path):
        (tmp_path / "doc.pdf").write_text("d")
        (tmp_path / "img.jpg").write_bytes(b"i")
        strategy = CompositeStrategy([
            TypeStrategy(),
            TimeStrategy(TimeGranularity.MONTH),
        ])
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        assert len(plan.actions) > 0

    def test_nested_folder_structure(self, tmp_path):
        (tmp_path / "report.pdf").write_text("r")
        (tmp_path / "photo.jpg").write_bytes(b"p")
        strategy = CompositeStrategy([
            TypeStrategy(),
            TimeStrategy(TimeGranularity.MONTH),
        ])
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        for action in plan.actions:
            parts = action.destination.relative_to(tmp_path).parts
            assert len(parts) >= 2

    def test_first_level_by_type_second_by_time(self, tmp_path):
        (tmp_path / "a.pdf").write_text("a")
        (tmp_path / "b.txt").write_text("b")
        strategy = CompositeStrategy([
            TypeStrategy(),
            TimeStrategy(TimeGranularity.MONTH),
        ])
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        assert len(plan.actions) == 2
        for action in plan.actions:
            parts = action.destination.relative_to(tmp_path).parts
            assert len(parts) >= 2
            assert parts[0] == "文档"

    def test_add_strategy(self, tmp_path):
        strategy = CompositeStrategy()
        strategy.add_strategy(TypeStrategy())
        strategy.add_strategy(TimeStrategy(TimeGranularity.MONTH))
        assert len(strategy.strategies) == 2

    def test_empty_composite_returns_empty(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        strategy = CompositeStrategy()
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        assert len(plan.actions) == 0
