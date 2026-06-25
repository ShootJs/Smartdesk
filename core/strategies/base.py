from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Any
from pathlib import Path


@dataclass
class FileItem:
    path: Path
    name: str
    size: int
    modified_time: float
    extension: str


@dataclass
class MoveAction:
    source: Path
    destination: Path


@dataclass
class AnalysisResult:
    files: List[FileItem] = field(default_factory=list)
    folders: List[Path] = field(default_factory=list)
    stats: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PlanResult:
    actions: List[MoveAction] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)


class OrganizationStrategy(ABC):
    @abstractmethod
    def get_name(self) -> str:
        pass

    @abstractmethod
    def get_icon(self) -> str:
        pass

    @abstractmethod
    def analyze(self, path: Path) -> AnalysisResult:
        pass

    @abstractmethod
    def generate_plan(self, result: AnalysisResult) -> PlanResult:
        pass
