import pytest
from pathlib import Path
from services.file_service import FileService, ExecuteResult


class TestFileService:
    def setup_method(self):
        self.service = FileService()

    def test_move_file_returns_execute_result(self, tmp_path):
        src = tmp_path / "file.txt"
        src.write_text("content")
        dst = tmp_path / "moved.txt"
        result = self.service.move_file(src, dst)
        assert isinstance(result, ExecuteResult)

    def test_move_file_success(self, tmp_path):
        src = tmp_path / "file.txt"
        src.write_text("content")
        dst = tmp_path / "moved.txt"
        result = self.service.move_file(src, dst)
        assert result.success is True
        assert dst.exists()
        assert not src.exists()

    def test_move_file_preserves_content(self, tmp_path):
        src = tmp_path / "file.txt"
        src.write_text("hello world")
        dst = tmp_path / "moved.txt"
        self.service.move_file(src, dst)
        assert dst.read_text() == "hello world"

    def test_move_file_creates_destination_dir(self, tmp_path):
        src = tmp_path / "file.txt"
        src.write_text("content")
        dst = tmp_path / "subdir" / "moved.txt"
        result = self.service.move_file(src, dst)
        assert result.success is True
        assert dst.exists()

    def test_move_file_nonexistent_source(self, tmp_path):
        src = tmp_path / "nonexistent.txt"
        dst = tmp_path / "moved.txt"
        result = self.service.move_file(src, dst)
        assert result.success is False
        assert len(result.errors) > 0

    def test_execute_plan_returns_execute_result(self, tmp_path):
        from core.strategies.base import PlanResult, MoveAction
        src = tmp_path / "file.txt"
        src.write_text("content")
        dst = tmp_path / "folder" / "file.txt"
        plan = PlanResult(actions=[MoveAction(source=src, destination=dst)])
        result = self.service.execute_plan(plan)
        assert isinstance(result, ExecuteResult)

    def test_execute_plan_moves_all_files(self, tmp_path):
        from core.strategies.base import PlanResult, MoveAction
        src1 = tmp_path / "a.txt"
        src2 = tmp_path / "b.txt"
        src1.write_text("a")
        src2.write_text("b")
        folder = tmp_path / "output"
        plan = PlanResult(actions=[
            MoveAction(source=src1, destination=folder / "a.txt"),
            MoveAction(source=src2, destination=folder / "b.txt"),
        ])
        result = self.service.execute_plan(plan)
        assert result.success is True
        assert result.files_moved == 2
        assert (folder / "a.txt").exists()
        assert (folder / "b.txt").exists()

    def test_execute_plan_partial_failure(self, tmp_path):
        from core.strategies.base import PlanResult, MoveAction
        src1 = tmp_path / "exists.txt"
        src1.write_text("ok")
        src2 = tmp_path / "missing.txt"
        folder = tmp_path / "output"
        plan = PlanResult(actions=[
            MoveAction(source=src1, destination=folder / "exists.txt"),
            MoveAction(source=src2, destination=folder / "missing.txt"),
        ])
        result = self.service.execute_plan(plan)
        assert result.files_moved == 1
        assert len(result.errors) == 1

    def test_undo_restores_files(self, tmp_path):
        from core.strategies.base import PlanResult, MoveAction
        src = tmp_path / "file.txt"
        src.write_text("content")
        dst = tmp_path / "moved.txt"
        plan = PlanResult(actions=[MoveAction(source=src, destination=dst)])
        result = self.service.execute_plan(plan)
        undo_result = self.service.undo(result.operation_id)
        assert undo_result.success is True
        assert src.exists()
        assert not dst.exists()

    def test_undo_invalid_id_returns_failure(self):
        result = self.service.undo("invalid_id")
        assert result.success is False
