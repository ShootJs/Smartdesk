from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QComboBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QLineEdit, QGroupBox, QWidget,
)
from PyQt6.QtCore import Qt
from core.strategies import TypeStrategy, TimeStrategy, KeywordStrategy
from core.strategies.by_keyword import KeywordRule


STRATEGY_OPTIONS = {
    "按类型归类": "type",
    "按时间归类": "time",
    "按关键字归类": "keyword",
}


class CompositeDialog(QDialog):
    def __init__(self, levels=None, keyword_rules=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置混合归类")
        self.setMinimumSize(600, 500)
        self.levels = levels or ["type", "time"]
        self.keyword_rules = keyword_rules or []
        self.setStyleSheet("""
            QDialog { background-color: #ffffff; color: #333333; }
            QLabel { color: #333333; }
            QLineEdit { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: 4px; padding: 6px; color: #333333; }
            QComboBox { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: 4px; padding: 6px; color: #333333; }
            QPushButton { background-color: #1f6feb; color: white; border: none; border-radius: 4px; padding: 6px 12px; }
            QPushButton:hover { background-color: #388bfd; }
            QTableWidget { background-color: #f8f9fa; color: #333333; border: 1px solid #dee2e6; }
            QHeaderView::section { background-color: #e9ecef; color: #333333; border: 1px solid #dee2e6; padding: 4px; }
            QGroupBox { color: #0366d6; font-weight: bold; border: 1px solid #dee2e6; border-radius: 6px; padding: 8px; }
        """)
        self._setup_ui()
        self._load_levels()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        header = QLabel("设置多级分类方式")
        header.setStyleSheet("font-size: 14px; font-weight: bold; color: #0366d6;")
        layout.addWidget(header)

        add_layout = QHBoxLayout()
        self.level_combo = QComboBox()
        self.level_combo.addItems(STRATEGY_OPTIONS.keys())
        add_layout.addWidget(self.level_combo)
        btn_add = QPushButton("添加分类级别")
        btn_add.clicked.connect(self._add_level)
        add_layout.addWidget(btn_add)
        layout.addLayout(add_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["级别", "分类方式", "排序", "操作"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        keyword_group = QGroupBox("关键字规则设置 (用于按关键字分类)")
        keyword_group.setStyleSheet("QGroupBox { color: #58a6ff; font-weight: bold; border: 1px solid #30363d; border-radius: 6px; padding: 8px; }")
        keyword_layout = QVBoxLayout(keyword_group)

        kw_input_layout = QHBoxLayout()
        self.keyword_input = QLineEdit()
        self.keyword_input.setPlaceholderText("关键字")
        kw_input_layout.addWidget(self.keyword_input)
        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("目标文件夹名")
        kw_input_layout.addWidget(self.folder_input)
        btn_add_kw = QPushButton("添加规则")
        btn_add_kw.clicked.connect(self._add_keyword_rule)
        kw_input_layout.addWidget(btn_add_kw)
        keyword_layout.addLayout(kw_input_layout)

        self.kw_table = QTableWidget()
        self.kw_table.setColumnCount(3)
        self.kw_table.setHorizontalHeaderLabels(["关键字", "目标文件夹", "操作"])
        self.kw_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        keyword_layout.addWidget(self.kw_table)

        layout.addWidget(keyword_group)

        info = QLabel("提示: 第一级分类产生文件夹后，第二级会对子文件夹内的文件再次分类")
        info.setStyleSheet("color: #8b949e; font-size: 11px;")
        layout.addWidget(info)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_ok = QPushButton("确定")
        btn_ok.clicked.connect(self.accept)
        btn_layout.addWidget(btn_ok)
        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

        self._load_keyword_rules()

    def _load_levels(self):
        self.table.setRowCount(len(self.levels))
        for i, level in enumerate(self.levels):
            name = [k for k, v in STRATEGY_OPTIONS.items() if v == level][0]
            self.table.setItem(i, 0, QTableWidgetItem(f"第{i+1}级"))
            self.table.setItem(i, 1, QTableWidgetItem(name))

            sort_widget = QWidget()
            sort_layout = QHBoxLayout(sort_widget)
            sort_layout.setContentsMargins(0, 0, 0, 0)
            btn_up = QPushButton("↑")
            btn_up.setMaximumWidth(30)
            btn_up.clicked.connect(lambda _, idx=i: self._move_level(idx, -1))
            btn_up.setEnabled(i > 0)
            btn_down = QPushButton("↓")
            btn_down.setMaximumWidth(30)
            btn_down.clicked.connect(lambda _, idx=i: self._move_level(idx, 1))
            btn_down.setEnabled(i < len(self.levels) - 1)
            sort_layout.addWidget(btn_up)
            sort_layout.addWidget(btn_down)
            self.table.setCellWidget(i, 2, sort_widget)

            btn_del = QPushButton("删除")
            btn_del.clicked.connect(lambda _, idx=i: self._delete_level(idx))
            self.table.setCellWidget(i, 3, btn_del)

    def _move_level(self, index, direction):
        new_index = index + direction
        if 0 <= new_index < len(self.levels):
            self.levels[index], self.levels[new_index] = self.levels[new_index], self.levels[index]
            self._load_levels()

    def _add_level(self):
        level = STRATEGY_OPTIONS[self.level_combo.currentText()]
        if len(self.levels) < 3:
            self.levels.append(level)
            self._load_levels()

    def _delete_level(self, index):
        if 0 <= index < len(self.levels):
            self.levels.pop(index)
            self._load_levels()

    def _load_keyword_rules(self):
        self.kw_table.setRowCount(len(self.keyword_rules))
        for i, rule in enumerate(self.keyword_rules):
            self.kw_table.setItem(i, 0, QTableWidgetItem(rule.keyword))
            self.kw_table.setItem(i, 1, QTableWidgetItem(rule.target_folder))
            btn_del = QPushButton("删除")
            btn_del.clicked.connect(lambda _, idx=i: self._delete_keyword_rule(idx))
            self.kw_table.setCellWidget(i, 2, btn_del)

    def _add_keyword_rule(self):
        keyword = self.keyword_input.text().strip()
        folder = self.folder_input.text().strip()
        if keyword and folder:
            self.keyword_rules.append(KeywordRule(keyword=keyword, target_folder=folder))
            self.keyword_input.clear()
            self.folder_input.clear()
            self._load_keyword_rules()

    def _delete_keyword_rule(self, index):
        if 0 <= index < len(self.keyword_rules):
            self.keyword_rules.pop(index)
            self._load_keyword_rules()

    def get_levels(self):
        return self.levels

    def get_keyword_rules(self):
        return self.keyword_rules
