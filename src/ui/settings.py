from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QListWidget, QPushButton, QLineEdit, QMessageBox,
)
from PySide6.QtCore import Qt

from .. import storage


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setFixedSize(400, 340)
        self.setStyleSheet("""
            QDialog { background: #F5F7FA; }
            QLabel { color: #333; font-size: 12px; }
            QComboBox {
                border: 1px solid #ddd; border-radius: 4px;
                padding: 4px 8px; background: #fff; color: #333;
            }
            QListWidget {
                border: 1px solid #ddd; border-radius: 4px;
                background: #fff; color: #333;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        # Retention
        retention_layout = QHBoxLayout()
        retention_layout.addWidget(QLabel("保留时长:"))
        self._retention_combo = QComboBox()
        self._retention_combo.addItems(["1 天", "3 天", "5 天"])
        days = storage.get_setting("retention_days", "3")
        idx_map = {"1": 0, "3": 1, "5": 2}
        self._retention_combo.setCurrentIndex(idx_map.get(days, 1))
        self._retention_combo.currentIndexChanged.connect(self._on_retention_changed)
        retention_layout.addWidget(self._retention_combo)
        retention_layout.addStretch()
        layout.addLayout(retention_layout)

        # Blacklist
        layout.addWidget(QLabel("应用黑名单（这些应用中的复制内容不会被记录）:"))

        self._blacklist_list = QListWidget()
        self._blacklist_list.setSelectionMode(
            self._blacklist_list.SelectionMode.ExtendedSelection
        )
        for app in storage.get_blacklist():
            self._blacklist_list.addItem(app)
        layout.addWidget(self._blacklist_list)

        add_layout = QHBoxLayout()
        self._add_input = QLineEdit()
        self._add_input.setPlaceholderText("输入应用名，如 password_manager.exe")
        self._add_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #ddd; border-radius: 4px;
                padding: 4px 8px; background: #fff; color: #333;
            }
        """)
        self._add_input.returnPressed.connect(self._add_app)
        add_layout.addWidget(self._add_input)

        add_btn = QPushButton("添加")
        add_btn.setStyleSheet(_btn_style())
        add_btn.clicked.connect(self._add_app)
        add_layout.addWidget(add_btn)

        del_btn = QPushButton("删除选中")
        del_btn.setStyleSheet(_btn_style("#E57373"))
        del_btn.clicked.connect(self._remove_app)
        add_layout.addWidget(del_btn)

        layout.addLayout(add_layout)

        layout.addStretch()

        tip = QLabel("提示: 应用名请输入进程名，如 notepad.exe。\n不区分大小写，支持部分匹配。")
        tip.setStyleSheet("color:#888; font-size:10px;")
        layout.addWidget(tip)

    def _on_retention_changed(self, idx):
        days_map = {0: "1", 1: "3", 2: "5"}
        storage.set_setting("retention_days", days_map.get(idx, "3"))

    def _add_app(self):
        name = self._add_input.text().strip()
        if not name:
            return
        for i in range(self._blacklist_list.count()):
            if self._blacklist_list.item(i).text().lower() == name.lower():
                return
        self._blacklist_list.addItem(name)
        self._add_input.clear()
        self._save_blacklist()

    def _remove_app(self):
        rows = [self._blacklist_list.row(item) for item in self._blacklist_list.selectedItems()]
        for row in sorted(rows, reverse=True):
            self._blacklist_list.takeItem(row)
        self._save_blacklist()

    def _save_blacklist(self):
        apps = []
        for i in range(self._blacklist_list.count()):
            apps.append(self._blacklist_list.item(i).text())
        storage.set_blacklist(apps)


def _btn_style(color: str = "#87CEEB") -> str:
    return f"""
        QPushButton {{
            background: {color}; border: none; border-radius: 4px;
            padding: 4px 12px; color: #fff; font-size: 12px;
        }}
        QPushButton:hover {{ background: #5BA4CF; }}
    """
