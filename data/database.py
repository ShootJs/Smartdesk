from pathlib import Path
import sqlite3
from typing import List, Optional
from .models import OperationRecord


class Database:
    def __init__(self, db_path: str = "smartdesk.db"):
        self._db_path = db_path
        self._conn: Optional[sqlite3.Connection] = None

    def connect(self):
        self._conn = sqlite3.connect(self._db_path)
        self._create_tables()

    def close(self):
        if self._conn:
            self._conn.close()

    def _create_tables(self):
        pass

    def save_operation(self, record: OperationRecord):
        pass

    def get_operations(self, limit: int = 50) -> List[OperationRecord]:
        return []
