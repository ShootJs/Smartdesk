import pytest
from pathlib import Path
from datetime import datetime, timedelta
from core.strategies.by_time import TimeStrategy, TimeGranularity
from core.strategies.by_keyword import KeywordStrategy, KeywordRule
from core.strategies.composite import CompositeStrategy
from core.strategies.base import AnalysisResult


class TestTimeStrategy:
    def test_month_strategy_generates_folders(self, tmp_path):
        (tmp_path / "file1.txt").write_text("f1")
        strategy = TimeStrategy(TimeGranularity.MONTH)
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        assert len(plan.actions) > 0

    def test_files_sorted_by_month(self, tmp_path):
        f1 = tmp_path / "old.txt"
        f1.write_text("old")
        f1.touch()
        strategy = TimeStrategy(TimeGranularity.MONTH)
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        for action in plan.actions:
            folder_name = action.destination.parent.name
            assert len(folder_name) == 7

    def test_day_strategy(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        strategy = TimeStrategy(TimeGranularity.DAY)
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        for action in plan.actions:
            folder_name = action.destination.parent.name
            assert len(folder_name) == 10

    def test_year_strategy(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        strategy = TimeStrategy(TimeGranularity.YEAR)
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        for action in plan.actions:
            folder_name = action.destination.parent.name
            assert len(folder_name) == 4


class TestKeywordStrategy:
    def test_keyword_matches_filename(self, tmp_path):
        (tmp_path / "报告_2024.pdf").write_text("r")
        (tmp_path / "照片.jpg").write_text("p")
        rules = [KeywordRule(keyword="报告", target_folder="文档")]
        strategy = KeywordStrategy(rules)
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        assert any("文档" in str(a.destination) for a in plan.actions)

    def test_multiple_rules(self, tmp_path):
        (tmp_path / "报告.pdf").write_text("r")
        (tmp_path / "照片.jpg").write_text("p")
        rules = [
            KeywordRule(keyword="报告", target_folder="文档"),
            KeywordRule(keyword="照片", target_folder="图片"),
        ]
        strategy = KeywordStrategy(rules)
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        destinations = [str(a.destination) for a in plan.actions]
        assert any("文档" in d for d in destinations)
        assert any("图片" in d for d in destinations)

    def test_no_match_goes_to_other(self, tmp_path):
        (tmp_path / "random.xyz").write_text("r")
        rules = [KeywordRule(keyword="报告", target_folder="文档")]
        strategy = KeywordStrategy(rules)
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        assert any("其他" in str(a.destination) for a in plan.actions)


class TestCompositeStrategy:
    def test_composite_uses_first_strategy(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        from core.strategies.by_type import TypeStrategy
        strategy = CompositeStrategy([TypeStrategy()])
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        assert len(plan.actions) > 0

    def test_composite_multiple_strategies(self, tmp_path):
        (tmp_path / "doc.pdf").write_text("d")
        (tmp_path / "img.jpg").write_bytes(b"i")
        from core.strategies.by_type import TypeStrategy
        strategy = CompositeStrategy([TypeStrategy()])
        result = strategy.analyze(tmp_path)
        plan = strategy.generate_plan(result)
        categories = set()
        for action in plan.actions:
            categories.add(action.destination.parent.name)
        assert len(categories) > 1
