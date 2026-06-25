from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class OperationRecord:
    id: str
    timestamp: datetime
    strategy: str
    source_path: str
    files_moved: int
    success: bool
    details: str = ""


@dataclass
class Setting:
    key: str
    value: str
    category: str = "general"
