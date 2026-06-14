from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QScrollArea, QLabel, QPushButton, QApplication, QSystemTrayIcon, QMenu,
)
from PySide6.QtGui import Qt, QIcon, QPixmap, QPainter, QColor, QAction
from PySide6.QtCore import QTimer

from .. import storage
from .history_card import TextCard, ImageCard


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ClipMemo")
        self.setFixedSize(750, 550)
        self._apply_theme()

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 8, 12, 8)
        root.setSpacing(6)

        self._build_search_bar(root)
        self._build_card_list(root)
        self._build_footer(root)

        self._clipboard = QApplication.clipboard()
        self._load_data()

        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(2000)
        self._refresh_timer.timeout.connect(self._load_data)
        self._refresh_timer.start()

        self._cleanup_timer = QTimer(self)
        self._cleanup_timer.setInterval(10 * 60 * 1000)
        self._cleanup_timer.timeout.connect(self._run_cleanup)
        self._cleanup_timer.start()

        self._setup_tray()

    def _apply_theme(self):
        self.setStyleSheet("""
            QMainWindow { background: #F5F7FA; }
            QScrollArea { border: none; background: transparent; }
            QScrollBar:vertical { width: 6px; background: transparent; }
            QScrollBar::handle:vertical { background: #ccc; border-radius: 3px; min-height: 30px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
        """)

    def _build_search_bar(self, parent_layout):
        bar = QHBoxLayout()
        bar.setSpacing(8)

        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("搜索复制内容...")
        self._search_input.setFixedHeight(36)
        self._search_input.setStyleSheet("""
            QLineEdit {
                border: 1px solid #ddd; border-radius: 18px;
                padding: 0 16px; font-size: 12px; background: #fff; color: #333;
            }
            QLineEdit:focus { border-color: #87CEEB; }
        """)
        self._search_input.textChanged.connect(self._on_search)
        bar.addWidget(self._search_input)

        self._retention_label = QLabel("保留: 3天")
        self._retention_label.setStyleSheet("color:#888; font-size:11px;")
        bar.addWidget(self._retention_label)

        gear_btn = QPushButton("⚙")
        gear_btn.setFixedSize(28, 28)
        gear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        gear_btn.setStyleSheet("""
            QPushButton { background: transparent; border: none; font-size: 16px; color: #888; }
            QPushButton:hover { color: #333; }
        """)
        gear_btn.clicked.connect(self._open_settings)
        bar.addWidget(gear_btn)

        parent_layout.addLayout(bar)

    def _build_card_list(self, parent_layout):
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._card_container = QWidget()
        self._card_layout = QVBoxLayout(self._card_container)
        self._card_layout.setContentsMargins(0, 0, 0, 0)
        self._card_layout.setSpacing(6)
        self._card_layout.addStretch()
        self._scroll.setWidget(self._card_container)
        parent_layout.addWidget(self._scroll, 1)

    def _build_footer(self, parent_layout):
        self._count_label = QLabel()
        self._count_label.setStyleSheet("color:#888; font-size:11px; padding:4px 0;")
        parent_layout.addWidget(self._count_label)

    def _setup_tray(self):
        self._tray = QSystemTrayIcon(self)
        self._tray.setIcon(self._make_tray_icon())
        self._tray.setToolTip("ClipMemo - 剪贴板历史")

        menu = QMenu()
        show_action = QAction("显示主窗口", menu)
        show_action.triggered.connect(self.show_and_focus)
        menu.addAction(show_action)

        menu.addSeparator()

        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(self._quit_app)
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)
        self._tray.activated.connect(self._on_tray_activate)
        self._tray.show()

    def _make_tray_icon(self) -> QIcon:
        pix = QPixmap(32, 32)
        pix.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(QColor("#87CEEB"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(4, 4, 24, 24)
        painter.end()
        return QIcon(pix)

    def _on_tray_activate(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_and_focus()

    def show_and_focus(self):
        self.show()
        self.raise_()
        self.activateWindow()
        self._search_input.setFocus()

    def toggle_visibility(self):
        if self.isVisible() and self.isActiveWindow():
            self.hide()
        else:
            self.show_and_focus()

    def closeEvent(self, event):
        self.hide()
        event.ignore()

    def _quit_app(self):
        self._refresh_timer.stop()
        self._cleanup_timer.stop()
        self._tray.hide()
        QApplication.instance().quit()

    def _open_settings(self):
        from .settings import SettingsDialog
        dlg = SettingsDialog(self)
        dlg.exec()
        self._load_data()

    def _run_cleanup(self):
        storage.cleanup_expired()

    def _on_search(self, text):
        self._load_data()

    def _load_data(self):
        keyword = self._search_input.text().strip() or None
        rows = storage.query_list(search=keyword, limit=200)

        while self._card_layout.count() > 0:
            item = self._card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for r in rows:
            if r["type"] == "text":
                card = TextCard(r["id"], r["content"], r["created_at"],
                                bool(r["pinned"]), r.get("source_app") or "")
            else:
                card = ImageCard(r["id"], r["image_path"], r["created_at"],
                                 bool(r["pinned"]), r.get("source_app") or "")
            card.clicked.connect(self._on_card_click)
            card.pin_toggled.connect(self._on_pin_toggle)
            card.delete_requested.connect(self._on_delete)
            self._card_layout.addWidget(card)

        self._card_layout.addStretch()

        total = storage.get_count()
        shown = len(rows)
        if keyword:
            self._count_label.setText(f"搜索: {shown} 条结果 / 共 {total} 条记录")
        else:
            self._count_label.setText(f"共 {total} 条记录")
            days = storage.get_setting("retention_days", "3")
            self._retention_label.setText(f"保留: {days}天")

    def _on_card_click(self, item_id):
        rows = storage.query_list()
        for r in rows:
            if r["id"] == item_id:
                if r["type"] == "text":
                    self._clipboard.setText(r["content"])
                else:
                    pix = QPixmap(r["image_path"])
                    if not pix.isNull():
                        self._clipboard.setPixmap(pix)
                break

    def _on_pin_toggle(self, item_id, pinned):
        storage.pin_item(item_id, pinned)
        self._load_data()

    def _on_delete(self, item_id):
        storage.delete_item(item_id)
        self._load_data()
