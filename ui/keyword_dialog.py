from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QLineEdit, QTableWidget, QTableWidgetItem, QHeaderView,
)
from PyQt6.QtCore import Qt
from core.strategies.by_keyword import KeywordRule


class KeywordDialog(QDialog):
    def __init__(self, rules=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置关键字规则")
        self.setMinimumSize(500, 400)
        self.rules = rules or []
        self.setStyleSheet("""
            QDialog { background-color: #ffffff; color: #333333; }
            QLabel { color: #333333; }
            QLineEdit { background-color: #f8f9fa; border: 1px solid #dee2e6; border-radius: 4px; padding: 6px; color: #333333; }
            QPushButton { background-color: #1f6feb; color: white; border: none; border-radius: 4px; padding: 6px 12px; }
            QPushButton:hover { background-color: #388bfd; }
            QTableWidget { background-color: #f8f9fa; color: #333333; border: 1px solid #dee2e6; }
            QHeaderView::section { background-color: #e9ecef; color: #333333; border: 1px solid #dee2e6; padding: 4px; }
        """)
        self._setup_ui()
        self._load_rules()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        header = QLabel("添加关键字分类规则")
        header.setStyleSheet("font-size: 14px; font-weight: bold; color: #0366d6;")
        layout.addWidget(header)

        input_layout = QHBoxLayout()
        self.keyword_input = QLineEdit()
        self.keyword_input.setPlaceholderText("关键字")
        input_layout.addWidget(self.keyword_input)
        self.folder_input = QLineEdit()
        self.folder_input.setPlaceholderText("目标文件夹名")
        input_layout.addWidget(self.folder_input)
        btn_add = QPushButton("添加")
        btn_add.clicked.connect(self._add_rule)
        input_layout.addWidget(btn_add)
        layout.addLayout(input_layout)

        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["关键字", "目标文件夹", "操作"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_ok = QPushButton("确定")
        btn_ok.clicked.connect(self.accept)
        btn_layout.addWidget(btn_ok)
        btn_cancel = QPushButton("取消")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

    def _load_rules(self):
        self.table.setRowCount(len(self.rules))
        for i, rule in enumerate(self.rules):
            self.table.setItem(i, 0, QTableWidgetItem(rule.keyword))
            self.table.setItem(i, 1, QTableWidgetItem(rule.target_folder))
            btn_del = QPushButton("删除")
            btn_del.clicked.connect(lambda _, idx=i: self._delete_rule(idx))
            self.table.setCellWidget(i, 2, btn_del)

    def _add_rule(self):
        keyword = self.keyword_input.text().strip()
        folder = self.folder_input.text().strip()
        if keyword and folder:
            self.rules.append(KeywordRule(keyword=keyword, target_folder=folder))
            self.keyword_input.clear()
            self.folder_input.clear()
            self._load_rules()

    def _delete_rule(self, index):
        if 0 <= index < len(self.rules):
            self.rules.pop(index)
            self._load_rules()

    def get_rules(self):
        return self.rules
