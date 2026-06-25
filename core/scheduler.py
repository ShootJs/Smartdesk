from typing import Optional, Callable


class Scheduler:
    def __init__(self):
        self._tasks = []

    def add_task(self, name: str, callback: Callable, interval: int):
        self._tasks.append({"name": name, "callback": callback, "interval": interval})

    def remove_task(self, name: str):
        self._tasks = [t for t in self._tasks if t["name"] != name]

    def start(self):
        pass

    def stop(self):
        pass
