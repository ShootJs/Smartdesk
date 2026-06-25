import pytest
from pathlib import Path
from core.preview import PreviewComparator, PreviewItem


class TestPreviewComparator:
    def setup_method(self):
        self.comparator = PreviewComparator()

    def test_compare_returns_before_after(self, tmp_path):
        (tmp_path / "file.txt").write_text("content")
        result = self.comparator.compare(tmp_path, "type")
        assert "before" in result
        assert "after" in result

    def test_before_shows_original_files(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.pdf").write_text("b")
        result = self.comparator.compare(tmp_path, "type")
        before_names = [item.name for item in result["before"]]
        assert "a.txt" in before_names
        assert "b.pdf" in before_names

    def test_after_shows_organized_structure(self, tmp_path):
        (tmp_path / "report.pdf").write_text("r")
        (tmp_path / "photo.jpg").write_bytes(b"p")
        result = self.comparator.compare(tmp_path, "type")
        after_names = [item.name for item in result["after"]]
        assert "文档" in after_names
        assert "图片" in after_names

    def test_preview_item_has_icon(self, tmp_path):
        (tmp_path / "doc.pdf").write_text("d")
        result = self.comparator.compare(tmp_path, "type")
        before = result["before"]
        assert any(item.icon == "📄" for item in before)

    def test_preview_item_has_size(self, tmp_path):
        (tmp_path / "data.bin").write_bytes(b"x" * 50)
        result = self.comparator.compare(tmp_path, "type")
        before = result["before"]
        sizes = [item.size for item in before]
        assert 50 in sizes

    def test_after_folders_have_children(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.txt").write_text("b")
        result = self.comparator.compare(tmp_path, "type")
        doc_folder = next(item for item in result["after"] if item.name == "文档")
        assert len(doc_folder.children) == 2

    def test_compare_with_time_strategy(self, tmp_path):
        (tmp_path / "file.txt").write_text("content")
        result = self.comparator.compare(tmp_path, "time")
        assert "before" in result
        assert "after" in result

    def test_compare_empty_directory(self, tmp_path):
        result = self.comparator.compare(tmp_path, "type")
        assert result["before"] == []
        assert result["after"] == []
