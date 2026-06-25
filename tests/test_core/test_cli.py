import pytest
from pathlib import Path
from cli import SmartDeskCLI


class TestSmartDeskCLI:
    def setup_method(self):
        self.cli = SmartDeskCLI()

    def test_creates_with_default_path(self):
        assert self.cli.target_path is not None

    def test_set_target_path(self, tmp_path):
        self.cli.set_target_path(tmp_path)
        assert self.cli.target_path == tmp_path

    def test_set_strategy(self):
        self.cli.set_strategy("type")
        assert self.cli.strategy_name == "type"

    def test_set_strategy_invalid(self):
        with pytest.raises(ValueError):
            self.cli.set_strategy("invalid_strategy")

    def test_get_available_strategies(self):
        strategies = self.cli.get_available_strategies()
        assert "type" in strategies
        assert "time" in strategies
        assert "keyword" in strategies

    def test_analyze_returns_dict(self, tmp_path):
        (tmp_path / "test.txt").write_text("hello")
        self.cli.set_target_path(tmp_path)
        result = self.cli.analyze()
        assert isinstance(result, dict)
        assert "total_files" in result

    def test_analyze_shows_file_count(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.pdf").write_text("b")
        self.cli.set_target_path(tmp_path)
        result = self.cli.analyze()
        assert result["total_files"] == 2

    def test_analyze_shows_extension_stats(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.txt").write_text("b")
        self.cli.set_target_path(tmp_path)
        result = self.cli.analyze()
        assert result["by_extension"][".txt"] == 2

    def test_preview_returns_actions(self, tmp_path):
        (tmp_path / "file.txt").write_text("content")
        self.cli.set_target_path(tmp_path)
        self.cli.set_strategy("type")
        preview = self.cli.preview()
        assert "actions" in preview
        assert len(preview["actions"]) > 0

    def test_preview_shows_destination(self, tmp_path):
        (tmp_path / "report.pdf").write_text("report")
        self.cli.set_target_path(tmp_path)
        self.cli.set_strategy("type")
        preview = self.cli.preview()
        assert any("文档" in a["destination"] for a in preview["actions"])

    def test_format_analysis_output(self, tmp_path):
        (tmp_path / "test.txt").write_text("hello")
        self.cli.set_target_path(tmp_path)
        output = self.cli.format_analysis_output()
        assert "test.txt" in output or "文件" in output

    def test_format_preview_output(self, tmp_path):
        (tmp_path / "file.txt").write_text("content")
        self.cli.set_target_path(tmp_path)
        self.cli.set_strategy("type")
        output = self.cli.format_preview_output()
        assert isinstance(output, str)
        assert len(output) > 0
