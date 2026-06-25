from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict
from .file_scanner import FileScanner, ICON_MAP


@dataclass
class PreviewItem:
    name: str
    path: Path
    icon: str
    size: int
    item_type: str
    children: List["PreviewItem"] = field(default_factory=list)


class PreviewComparator:
    def __init__(self):
        self._scanner = FileScanner()

    def compare(self, path: Path, strategy_name: str, strategy=None) -> Dict[str, List[PreviewItem]]:
        before = self._build_before(path)
        after = self._build_after(path, strategy_name, strategy)
        return {"before": before, "after": after}

    def _build_before(self, path: Path) -> List[PreviewItem]:
        items = self._scanner.scan(path)
        return [
            PreviewItem(
                name=item.name,
                path=item.path,
                icon=item.icon,
                size=item.size,
                item_type=item.item_type,
            )
            for item in items
        ]

    def _build_after(self, path: Path, strategy_name: str, strategy=None) -> List[PreviewItem]:
        if strategy is None:
            from .strategies import TypeStrategy, TimeStrategy, KeywordStrategy
            STRATEGIES = {
                "type": TypeStrategy,
                "time": TimeStrategy,
                "keyword": KeywordStrategy,
            }
            strategy_cls = STRATEGIES.get(strategy_name, TypeStrategy)
            strategy = strategy_cls()

        result = strategy.analyze(path)
        plan = strategy.generate_plan(result)

        folders: Dict[str, PreviewItem] = {}
        for action in plan.actions:
            relative = action.destination.relative_to(path)
            parts = relative.parts

            current_path = path
            for i, part in enumerate(parts[:-1]):
                current_path = current_path / part
                folder_key = str(current_path)
                if folder_key not in folders:
                    folders[folder_key] = PreviewItem(
                        name=part,
                        path=current_path,
                        icon="📁",
                        size=0,
                        item_type="folder",
                    )

            file_name = parts[-1]
            file_path = current_path / file_name
            file_item = PreviewItem(
                name=file_name,
                path=file_path,
                icon=ICON_MAP.get(file_path.suffix.lower(), "📄"),
                size=action.source.stat().st_size if action.source.exists() else 0,
                item_type="file",
            )

            parent_folder = str(current_path)
            if parent_folder in folders:
                folders[parent_folder].children.append(file_item)

        result_items = []
        root_path_str = str(path)
        for folder_key, item in folders.items():
            if folder_key == root_path_str:
                continue
            parent_key = str(item.path.parent)
            if parent_key == root_path_str:
                result_items.append(item)
            elif parent_key in folders:
                folders[parent_key].children.append(item)

        return result_items
