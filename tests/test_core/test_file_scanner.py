import pytest
from pathlib import Path
from core.file_scanner import FileScanner, FileItem


class TestFileScanner:
    def setup_method(self):
        self.scanner = FileScanner()

    def test_scan_returns_file_list(self, tmp_path):
        (tmp_path / "file.txt").write_text("content")
        result = self.scanner.scan(tmp_path)
        assert isinstance(result, list)

    def test_scan_finds_files(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.pdf").write_text("b")
        result = self.scanner.scan(tmp_path)
        assert len(result) == 2

    def test_scan_returns_file_items(self, tmp_path):
        (tmp_path / "test.txt").write_text("hello")
        result = self.scanner.scan(tmp_path)
        item = result[0]
        assert isinstance(item, FileItem)
        assert item.name == "test.txt"

    def test_scan_folders_as_items(self, tmp_path):
        (tmp_path / "folder1").mkdir()
        (tmp_path / "folder2").mkdir()
        (tmp_path / "file.txt").write_text("f")
        result = self.scanner.scan(tmp_path)
        assert len(result) == 3

    def test_scan_folder_not_recursed(self, tmp_path):
        sub = tmp_path / "folder"
        sub.mkdir()
        (sub / "inner.txt").write_text("i")
        (tmp_path / "outer.txt").write_text("o")
        result = self.scanner.scan(tmp_path)
        assert len(result) == 2
        names = [item.name for item in result]
        assert "folder" in names
        assert "outer.txt" in names
        assert "inner.txt" not in names

    def test_scan_skips_hidden(self, tmp_path):
        (tmp_path / "visible.txt").write_text("v")
        (tmp_path / ".hidden").write_text("h")
        result = self.scanner.scan(tmp_path)
        assert len(result) == 1
        assert result[0].name == "visible.txt"

    def test_file_item_has_type(self, tmp_path):
        (tmp_path / "doc.pdf").write_text("p")
        (tmp_path / "img.png").write_bytes(b"png")
        (tmp_path / "my_folder").mkdir()
        result = self.scanner.scan(tmp_path)
        types = {item.name: item.item_type for item in result}
        assert types["doc.pdf"] == "file"
        assert types["img.png"] == "file"
        assert types["my_folder"] == "folder"

    def test_file_item_has_size(self, tmp_path):
        (tmp_path / "data.bin").write_bytes(b"x" * 100)
        result = self.scanner.scan(tmp_path)
        assert result[0].size == 100

    def test_file_item_has_icon(self, tmp_path):
        (tmp_path / "doc.pdf").write_text("p")
        (tmp_path / "photo.jpg").write_bytes(b"j")
        (tmp_path / "code.py").write_text("c")
        (tmp_path / "archive.zip").write_bytes(b"z")
        result = self.scanner.scan(tmp_path)
        icons = {item.name: item.icon for item in result}
        assert icons["doc.pdf"] == "📄"
        assert icons["photo.jpg"] == "🖼️"
        assert icons["code.py"] == "💻"
        assert icons["archive.zip"] == "📦"

    def test_scan_empty_directory(self, tmp_path):
        result = self.scanner.scan(tmp_path)
        assert result == []

    def test_scan_nonexistent_path(self):
        result = self.scanner.scan(Path("/nonexistent"))
        assert result == []
