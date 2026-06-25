import pytest
from pathlib import Path
from core.analyzer import FileAnalyzer
from core.strategies.base import FileItem, AnalysisResult


class TestFileAnalyzer:
    def setup_method(self):
        self.analyzer = FileAnalyzer()

    def test_analyze_returns_analysis_result(self, tmp_path):
        (tmp_path / "test.txt").write_text("hello")
        result = self.analyzer.analyze(tmp_path)
        assert isinstance(result, AnalysisResult)

    def test_analyze_finds_files(self, tmp_path):
        (tmp_path / "file1.txt").write_text("content1")
        (tmp_path / "file2.pdf").write_bytes(b"content2")
        result = self.analyzer.analyze(tmp_path)
        assert len(result.files) == 2

    def test_analyze_returns_file_items(self, tmp_path):
        (tmp_path / "test.txt").write_text("hello")
        result = self.analyzer.analyze(tmp_path)
        file = result.files[0]
        assert isinstance(file, FileItem)
        assert file.name == "test.txt"
        assert file.extension == ".txt"
        assert file.size == 5

    def test_analyze_counts_by_extension(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.txt").write_text("b")
        (tmp_path / "c.pdf").write_text("c")
        result = self.analyzer.analyze(tmp_path)
        assert result.stats["total_files"] == 3
        assert result.stats["by_extension"][".txt"] == 2
        assert result.stats["by_extension"][".pdf"] == 1

    def test_analyze_calculates_total_size(self, tmp_path):
        (tmp_path / "small.txt").write_text("hi")
        (tmp_path / "large.bin").write_bytes(b"x" * 1000)
        result = self.analyzer.analyze(tmp_path)
        assert result.stats["total_size"] == 1002

    def test_analyze_skips_hidden_files(self, tmp_path):
        (tmp_path / "visible.txt").write_text("v")
        (tmp_path / ".hidden").write_text("h")
        result = self.analyzer.analyze(tmp_path)
        assert len(result.files) == 1
        assert result.files[0].name == "visible.txt"

    def test_analyze_skips_directories(self, tmp_path):
        (tmp_path / "file.txt").write_text("f")
        (tmp_path / "subdir").mkdir()
        result = self.analyzer.analyze(tmp_path)
        assert len(result.files) == 1

    def test_get_statistics_returns_dict(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        stats = self.analyzer.get_statistics(tmp_path)
        assert isinstance(stats, dict)
        assert "total_files" in stats
        assert "total_size" in stats

    def test_analyze_nonexistent_path(self):
        result = self.analyzer.analyze(Path("/nonexistent/path"))
        assert len(result.files) == 0
        assert result.stats["total_files"] == 0
