from pathlib import Path
from typing import Optional


class BackupService:
    def create_snapshot(self, path: Path) -> Optional[str]:
        return None

    def restore_snapshot(self, snapshot_id: str) -> bool:
        return False

    def list_snapshots(self):
        return []
