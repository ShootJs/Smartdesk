import pytest
from pathlib import Path
from core.file_scanner import FileScanner


class TestFileScannerV2:
    def setup_method(self):
        self.scanner = FileScanner()

    def test_skips_lnk_shortcut_files(self, tmp_path):
        (tmp_path / "normal.txt").write_text("n")
        (tmp_path / "shortcut.lnk").write_bytes(b"lnk")
        result = self.scanner.scan(tmp_path)
        names = [item.name for item in result]
        assert "normal.txt" in names
        assert "shortcut.lnk" not in names

    def test_skips_all_shortcut_types(self, tmp_path):
        (tmp_path / "a.lnk").write_bytes(b"a")
        (tmp_path / "b.url").write_bytes(b"b")
        (tmp_path / "c.exe").write_text("e")
        result = self.scanner.scan(tmp_path)
        names = [item.name for item in result]
        assert "a.lnk" not in names
        assert "b.url" not in names
        assert "c.exe" in names

    def test_returns_total_count(self, tmp_path):
        (tmp_path / "a.txt").write_text("a")
        (tmp_path / "b.txt").write_text("b")
        (tmp_path / "folder").mkdir()
        result, total = self.scanner.scan_with_progress(tmp_path)
        assert total == 3
        assert len(result) == 3
