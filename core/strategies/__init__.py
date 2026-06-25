from .base import OrganizationStrategy, AnalysisResult, PlanResult, FileItem, MoveAction
from .by_type import TypeStrategy
from .by_time import TimeStrategy, TimeGranularity
from .by_keyword import KeywordStrategy, KeywordRule
from .composite import CompositeStrategy

STRATEGIES = {
    "type": TypeStrategy,
    "time": TimeStrategy,
    "keyword": KeywordStrategy,
    "composite": CompositeStrategy,
}

__all__ = [
    "OrganizationStrategy",
    "AnalysisResult",
    "PlanResult",
    "FileItem",
    "MoveAction",
    "TypeStrategy",
    "TimeStrategy",
    "TimeGranularity",
    "KeywordStrategy",
    "KeywordRule",
    "CompositeStrategy",
    "STRATEGIES",
]
