from typing import List, Dict, Any


class RuleEngine:
    def __init__(self):
        self._rules: List[Dict[str, Any]] = []

    def add_rule(self, rule: Dict[str, Any]):
        self._rules.append(rule)

    def remove_rule(self, index: int):
        if 0 <= index < len(self._rules):
            self._rules.pop(index)

    def get_rules(self) -> List[Dict[str, Any]]:
        return self._rules.copy()
