from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFileDialog, QMessageBox, QTreeWidget, QTreeWidgetItem, QSplitter,
    QProgressBar, QFrame,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QColor, QIcon
from pathlib import Path
from core.strategies import TypeStrategy, TimeStrategy, KeywordStrategy, CompositeStrategy
from core.strategies.by_keyword import KeywordRule
from core.organizer import Organizer
from core.file_scanner import FileScanner
from core.preview import PreviewComparator
from ui.keyword_dialog import KeywordDialog
from ui.composite_dialog import CompositeDialog


STYLE = """
QMainWindow {
    background-color: #ffffff;
}
QLabel {
    color: #333333;
}
QPushButton {
    background-color: #1f6feb;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #388bfd;
}
QPushButton:pressed {
    background-color: #1158c7;
}
QPushButton:disabled {
    background-color: #d0d0d0;
    color: #888888;
}
QTreeWidget {
    background-color: #f8f9fa;
    color: #333333;
    border: 1px solid #dee2e6;
    border-radius: 6px;
    font-size: 13px;
}
QTreeWidget::item {
    padding: 3px;
}
QTreeWidget::item:selected {
    background-color: #1f6feb;
    color: white;
}
QHeaderView::section {
    background-color: #e9ecef;
    color: #333333;
    border: 1px solid #dee2e6;
    padding: 4px;
}
QProgressBar {
    border: 1px solid #dee2e6;
    border-radius: 4px;
    text-align: center;
    background-color: #f8f9fa;
    color: #333333;
    max-height: 18px;
}
QProgressBar::chunk {
    background-color: #1f6feb;
    border-radius: 3px;
}
QSplitter::handle {
    background-color: #dee2e6;
}
QMessageBox {
    color: #333333;
}
QMessageBox QLabel {
    color: #333333;
}
"""


class ScanThread(QThread):
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(list, int)

    def __init__(self, path):
        super().__init__()
        self.path = path

    def run(self):
        scanner = FileScanner()
        items, total = scanner.scan_with_progress(self.path)
        self.progress.emit(total, total)
        self.finished.emit(items, total)


class PreviewThread(QThread):
    finished = pyqtSignal(dict)

    def __init__(self, path, strategy_name, keyword_rules=None, composite_levels=None):
        super().__init__()
        self.path = path
        self.strategy_name = strategy_name
        self.keyword_rules = keyword_rules or []
        self.composite_levels = composite_levels or []

    def run(self):
        try:
            if self.strategy_name == "keyword":
                strategy = KeywordStrategy(self.keyword_rules)
            elif self.strategy_name == "composite":
                strategies = []
                for level in self.composite_levels:
                    if level == "type":
                        strategies.append(TypeStrategy())
                    elif level == "time":
                        strategies.append(TimeStrategy())
                    elif level == "keyword":
                        strategies.append(KeywordStrategy(self.keyword_rules))
                strategy = CompositeStrategy(strategies) if strategies else CompositeStrategy()
            else:
                from core.strategies import STRATEGIES
                strategy = STRATEGIES[self.strategy_name]()

            comparator = PreviewComparator()
            result = comparator.compare(self.path, self.strategy_name, strategy)
            self.finished.emit(result)
        except Exception as e:
            self.finished.emit({"error": str(e)})


class ExecuteThread(QThread):
    progress = pyqtSignal(int, int)
    finished = pyqtSignal(object)

    def __init__(self, organizer, path):
        super().__init__()
        self.organizer = organizer
        self.path = path

    def run(self):
        plan = self.organizer.preview(self.path)
        total = len(plan.actions)
        self.progress.emit(0, total)

        moved = 0
        errors = []
        undo_data = []
        operation_id = None

        import uuid
        operation_id = str(uuid.uuid4())

        for i, action in enumerate(plan.actions):
            if not action.source.exists():
                errors.append(f"Source not found: {action.source}")
                self.progress.emit(i + 1, total)
                continue

            try:
                from services.file_service import FileService
                action.destination.parent.mkdir(parents=True, exist_ok=True)
                import shutil
                shutil.move(str(action.source), str(action.destination))
                moved += 1
                undo_data.append({
                    "source": str(action.source),
                    "destination": str(action.destination),
                })
            except Exception as e:
                errors.append(f"Failed to move {action.source}: {e}")

            self.progress.emit(i + 1, total)

        self.organizer.file_service._operations[operation_id] = undo_data

        from services.file_service import ExecuteResult
        result = ExecuteResult(
            success=len(errors) == 0,
            files_moved=moved,
            errors=errors,
            operation_id=operation_id,
            undo_data=undo_data,
        )
        self.finished.emit(result)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SmartDesk - 智能桌面文件归纳工具")
        self.setMinimumSize(1200, 800)
        icon_path = Path(__file__).parent.parent / "ui" / "resources" / "icons" / "app.ico"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))
        self.setStyleSheet(STYLE)
        self._organizer = Organizer()
        self._scanner = FileScanner()
        self._current_path = Path.home() / "Desktop"
        self._current_operation_id = None
        self._current_strategy = None
        self._keyword_rules = [
            KeywordRule(keyword="报告", target_folder="文档"),
            KeywordRule(keyword="照片", target_folder="图片"),
            KeywordRule(keyword="截图", target_folder="图片"),
        ]
        self._composite_levels = ["type", "time"]
        self._scan_thread = None
        self._preview_thread = None
        self._execute_thread = None
        self._setup_ui()
        self._refresh_file_list()

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(4)
        layout.setContentsMargins(8, 8, 8, 8)

        header = QLabel("🗂️ SmartDesk")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 18px; font-weight: bold; color: #0366d6; padding: 2px;")
        layout.addWidget(header, 1)

        path_frame = QFrame()
        path_frame.setStyleSheet("QFrame { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: 6px; padding: 2px; }")
        path_layout = QHBoxLayout(path_frame)
        path_layout.setContentsMargins(8, 2, 8, 2)
        path_label = QLabel("📁 路径:")
        path_label.setStyleSheet("color: #8b949e; font-size: 12px;")
        path_layout.addWidget(path_label)
        self.path_display = QLabel(str(self._current_path))
        self.path_display.setStyleSheet("color: #0366d6; font-weight: bold; font-size: 12px;")
        path_layout.addWidget(self.path_display)
        path_layout.addStretch()
        btn_select = QPushButton("选择路径")
        btn_select.setStyleSheet("padding: 2px 10px; font-size: 11px;")
        btn_select.clicked.connect(self._select_path)
        path_layout.addWidget(btn_select)
        layout.addWidget(path_frame, 1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        strategy_frame = QFrame()
        strategy_frame.setStyleSheet("QFrame { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: 6px; padding: 2px; }")
        strategy_layout = QHBoxLayout(strategy_frame)
        strategy_layout.setContentsMargins(8, 2, 8, 2)
        self.btn_time = QPushButton("🕐 按时间")
        self.btn_type = QPushButton("📁 按类型")
        self.btn_keyword = QPushButton("🔑 按关键字")
        self.btn_composite = QPushButton("🔄 混合")

        self.btn_time.clicked.connect(lambda: self._on_strategy("time"))
        self.btn_type.clicked.connect(lambda: self._on_strategy("type"))
        self.btn_keyword.clicked.connect(self._on_keyword_click)
        self.btn_composite.clicked.connect(self._on_composite_click)

        for btn in [self.btn_time, self.btn_type, self.btn_keyword, self.btn_composite]:
            btn.setMinimumHeight(32)
            strategy_layout.addWidget(btn)

        layout.addWidget(strategy_frame, 1)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setHandleWidth(6)

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(4)
        left_label = QLabel("📂 当前文件列表")
        left_label.setStyleSheet("color: #0366d6; font-weight: bold; font-size: 13px;")
        left_layout.addWidget(left_label)
        self.file_list = QTreeWidget()
        self.file_list.setHeaderLabels(["名称", "类型", "大小"])
        self.file_list.setColumnWidth(0, 280)
        self.file_list.setColumnWidth(1, 100)
        self.file_list.setSortingEnabled(True)
        self.file_list.sortByColumn(0, Qt.SortOrder.AscendingOrder)
        left_layout.addWidget(self.file_list)
        splitter.addWidget(left_widget)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(4)
        right_label = QLabel("📋 整理预览")
        right_label.setStyleSheet("color: #0366d6; font-weight: bold; font-size: 13px;")
        right_layout.addWidget(right_label)
        self.preview_tree = QTreeWidget()
        self.preview_tree.setHeaderLabels(["图标", "名称", "内容"])
        self.preview_tree.setColumnWidth(0, 35)
        self.preview_tree.setColumnWidth(1, 200)
        right_layout.addWidget(self.preview_tree)

        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(0, 4, 0, 0)
        self.btn_confirm = QPushButton("✅ 确认整理")
        self.btn_confirm.setEnabled(False)
        self.btn_confirm.clicked.connect(self._on_confirm)
        self.btn_undo = QPushButton("↩️ 撤销整理")
        self.btn_undo.setEnabled(False)
        self.btn_undo.clicked.connect(self._on_undo)
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_confirm)
        btn_layout.addWidget(self.btn_undo)
        right_layout.addLayout(btn_layout)

        splitter.addWidget(right_widget)
        splitter.setSizes([500, 500])

        layout.addWidget(splitter, 7)

        self.execute_progress = QProgressBar()
        self.execute_progress.setVisible(False)
        layout.addWidget(self.execute_progress)

    def _select_path(self):
        path = QFileDialog.getExistingDirectory(self, "选择目标路径", str(self._current_path))
        if path:
            self._current_path = Path(path)
            self.path_display.setText(str(self._current_path))
            self.preview_tree.clear()
            self.btn_confirm.setEnabled(False)
            self._refresh_file_list()

    def _refresh_file_list(self):
        self.file_list.clear()
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        self._scan_thread = ScanThread(self._current_path)
        self._scan_thread.progress.connect(self._on_scan_progress)
        self._scan_thread.finished.connect(self._on_scan_finished)
        self._scan_thread.start()

    def _on_scan_progress(self, current, total):
        if total > 0:
            self.progress_bar.setMaximum(total)
            self.progress_bar.setValue(current)

    def _on_scan_finished(self, items, total):
        self.progress_bar.setValue(total)
        self.progress_bar.setVisible(False)

        sorted_items = sorted(items, key=lambda x: (0 if x.item_type == "folder" else 1, x.name.lower()))

        for item in sorted_items:
            tree_item = QTreeWidgetItem()
            tree_item.setText(0, f"{item.icon} {item.name}")
            if item.item_type == "folder":
                tree_item.setText(1, "📁 文件夹")
                tree_item.setForeground(1, QColor("#22863a"))
                tree_item.setData(0, Qt.ItemDataRole.UserRole, 0)
            else:
                tree_item.setText(1, f"{item.extension or '文件'}")
                tree_item.setForeground(1, QColor("#0366d6"))
                tree_item.setData(0, Qt.ItemDataRole.UserRole, 1)
            tree_item.setText(2, self._format_size(item.size))
            tree_item.setData(2, Qt.ItemDataRole.UserRole, item.size)
            self.file_list.addTopLevelItem(tree_item)

    def _format_size(self, size: int) -> str:
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def _on_keyword_click(self):
        dialog = KeywordDialog(self._keyword_rules, self)
        if dialog.exec():
            self._keyword_rules = dialog.get_rules()
            self._on_strategy("keyword")

    def _on_composite_click(self):
        dialog = CompositeDialog(self._composite_levels, self._keyword_rules, self)
        if dialog.exec():
            self._composite_levels = dialog.get_levels()
            self._keyword_rules = dialog.get_keyword_rules()
            self._on_strategy("composite")

    def _on_strategy(self, strategy_name: str):
        self.preview_tree.clear()
        self._current_strategy = strategy_name
        self.btn_confirm.setEnabled(False)

        self._preview_thread = PreviewThread(
            self._current_path,
            strategy_name,
            self._keyword_rules,
            self._composite_levels,
        )
        self._preview_thread.finished.connect(self._on_preview_finished)
        self._preview_thread.start()

    def _on_preview_finished(self, result):
        if "error" in result:
            QMessageBox.warning(self, "错误", f"预览失败: {result['error']}")
            return

        for folder in result.get("after", []):
            folder_item = QTreeWidgetItem()
            folder_item.setText(0, "📁")
            folder_item.setText(1, folder.name)
            folder_item.setText(2, f"📁 {len(folder.children)} 个项")
            folder_item.setForeground(1, QColor("#22863a"))
            font = folder_item.font(1)
            font.setBold(True)
            folder_item.setFont(1, font)

            self._add_children_to_tree(folder_item, folder.children)

            self.preview_tree.addTopLevelItem(folder_item)

        self.preview_tree.expandAll()

        if result.get("after"):
            self.btn_confirm.setEnabled(True)
        else:
            QMessageBox.information(self, "提示", "没有需要整理的文件")

    def _add_children_to_tree(self, parent_item, children, level=1):
        for child in children:
            child_item = QTreeWidgetItem()
            indent = "  " * level
            child_item.setText(0, child.icon)
            child_item.setText(1, f"{indent}{child.name}")
            if child.item_type == "folder":
                child_item.setText(2, f"📁 {len(child.children)} 个项")
                child_item.setForeground(1, QColor("#22863a"))
                font = child_item.font(1)
                font.setBold(True)
                child_item.setFont(1, font)
                self._add_children_to_tree(child_item, child.children, level + 1)
            else:
                child_item.setText(2, f"{child.icon} {self._format_size(child.size)}")
                child_item.setForeground(1, QColor("#333333"))
            parent_item.addChild(child_item)

    def _on_confirm(self):
        reply = QMessageBox.question(
            self,
            "确认整理",
            f"将按 {self._current_strategy} 策略整理文件\n\n是否执行?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.btn_confirm.setEnabled(False)
            self.btn_undo.setEnabled(False)
            self.execute_progress.setVisible(True)
            self.execute_progress.setValue(0)

            self._execute_thread = ExecuteThread(self._organizer, self._current_path)
            self._execute_thread.progress.connect(self._on_execute_progress)
            self._execute_thread.finished.connect(self._on_execute_finished)

            if self._current_strategy == "keyword":
                self._organizer.set_strategy(KeywordStrategy(self._keyword_rules))
            elif self._current_strategy == "composite":
                strategies = []
                for level in self._composite_levels:
                    if level == "type":
                        strategies.append(TypeStrategy())
                    elif level == "time":
                        strategies.append(TimeStrategy())
                    elif level == "keyword":
                        strategies.append(KeywordStrategy(self._keyword_rules))
                self._organizer.set_strategy(CompositeStrategy(strategies))
            else:
                from core.strategies import STRATEGIES
                self._organizer.set_strategy(STRATEGIES[self._current_strategy]())

            self._execute_thread.start()

    def _on_execute_progress(self, current, total):
        if total > 0:
            self.execute_progress.setMaximum(total)
            self.execute_progress.setValue(current)

    def _on_execute_finished(self, result):
        self.execute_progress.setVisible(False)
        self._current_operation_id = result.operation_id
        self.btn_undo.setEnabled(True)
        self.preview_tree.clear()
        self._refresh_file_list()

        msg = f"成功移动 {result.files_moved} 个文件"
        if result.errors:
            msg += f"\n\n⚠️ {len(result.errors)} 个文件移动失败:"
            for err in result.errors[:5]:
                msg += f"\n  • {err}"
            if len(result.errors) > 5:
                msg += f"\n  ...还有 {len(result.errors) - 5} 个错误"
        QMessageBox.information(self, "完成", msg)

    def _on_undo(self):
        if not self._current_operation_id:
            return

        reply = QMessageBox.question(
            self,
            "确认撤销",
            "是否撤销上次整理操作?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )

        if reply == QMessageBox.StandardButton.Yes:
            result = self._organizer.undo(self._current_operation_id)
            if result.files_moved > 0:
                self._current_operation_id = None
                self.btn_undo.setEnabled(False)
                self._refresh_file_list()

                msg = f"成功撤销 {result.files_moved} 个文件"
                if result.errors:
                    msg += f"\n\n⚠️ {len(result.errors)} 个文件撤销失败:"
                    for err in result.errors[:5]:
                        msg += f"\n  • {err}"
                QMessageBox.information(self, "完成", msg)
            else:
                QMessageBox.warning(self, "错误", "撤销失败")
