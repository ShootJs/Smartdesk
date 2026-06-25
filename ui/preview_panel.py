from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QTreeWidget


class PreviewPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel("📋 整理预览")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["文件名", "目标位置", "大小"])
        layout.addWidget(self.tree)

        self.info_label = QLabel("等待分析...")
        layout.addWidget(self.info_label)
