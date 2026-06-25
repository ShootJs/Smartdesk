import shutil
import uuid
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass, field


@dataclass
class ExecuteResult:
    success: bool
    files_moved: int = 0
    errors: List[str] = field(default_factory=list)
    operation_id: str = ""
    undo_data: List[dict] = field(default_factory=list)


class FileService:
    def __init__(self):
        self._operations: dict[str, List[dict]] = {}

    def move_file(self, source: Path, destination: Path) -> ExecuteResult:
        if not source.exists():
            return ExecuteResult(success=False, errors=[f"Source not found: {source}"])

        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(source), str(destination))
            return ExecuteResult(
                success=True,
                files_moved=1,
                operation_id=str(uuid.uuid4()),
                undo_data=[{"source": str(source), "destination": str(destination)}],
            )
        except Exception as e:
            return ExecuteResult(success=False, errors=[str(e)])

    def execute_plan(self, plan) -> ExecuteResult:
        operation_id = str(uuid.uuid4())
        moved = 0
        errors = []
        undo_data = []

        for action in plan.actions:
            if not action.source.exists():
                errors.append(f"Source not found: {action.source}")
                continue

            try:
                action.destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(action.source), str(action.destination))
                moved += 1
                undo_data.append({
                    "source": str(action.source),
                    "destination": str(action.destination),
                })
            except Exception as e:
                errors.append(f"Failed to move {action.source}: {e}")

        self._operations[operation_id] = undo_data

        return ExecuteResult(
            success=len(errors) == 0,
            files_moved=moved,
            errors=errors,
            operation_id=operation_id,
            undo_data=undo_data,
        )

    def undo(self, operation_id: str) -> ExecuteResult:
        if operation_id not in self._operations:
            return ExecuteResult(success=False, errors=["Invalid operation ID"])

        undo_data = self._operations.pop(operation_id)
        moved = 0
        errors = []

        for item in reversed(undo_data):
            src = Path(item["destination"])
            dst = Path(item["source"])
            try:
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
                moved += 1
            except Exception as e:
                errors.append(f"Failed to undo: {e}")

        return ExecuteResult(
            success=len(errors) == 0,
            files_moved=moved,
            errors=errors,
        )
