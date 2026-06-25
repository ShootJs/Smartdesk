from pathlib import Path
from typing import Callable, Optional


class WatchService:
    def __init__(self):
        self._callback: Optional[Callable] = None

    def set_callback(self, callback: Callable):
        self._callback = callback

    def start(self, path: Path):
        pass

    def stop(self):
        pass
