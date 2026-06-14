from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QSizePolicy,
)
from PySide6.QtGui import QPixmap, QCursor, Qt
from PySide6.QtCore import Signal


class TextCard(QFrame):
    clicked = Signal(int)
    pin_toggled = Signal(int, bool)
    delete_requested = Signal(int)

    def __init__(self, item_id: int, content: str, created_at: str, pinned: bool,
                 source_app: str = "", parent=None):
        super().__init__(parent)
        self._id = item_id
        self._pinned = pinned
        self.setObjectName("historyCard")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFixedHeight(72)
        self._build_ui(content, created_at, source_app)

    def _build_ui(self, content, created_at, source_app):
        root = QHBoxLayout(self)
        root.setContentsMargins(8, 6, 8, 6)
        root.setSpacing(8)

        if self._pinned:
            pin_indicator = QLabel()
            pin_indicator.setFixedSize(3, 60)
            pin_indicator.setStyleSheet("background:#FFD700; border-radius:2px;")
            root.addWidget(pin_indicator)

        body = QVBoxLayout()
        body.setSpacing(4)

        text_label = QLabel(content[:200])
        text_label.setWordWrap(True)
        text_label.setMaximumHeight(44)
        text_label.setStyleSheet("color:#333; font-size:12px;")
        body.addWidget(text_label)

        meta = QHBoxLayout()
        meta.setSpacing(6)

        time_label = QLabel(_relative_time(created_at))
        time_label.setStyleSheet("color:#888; font-size:10px;")
        meta.addWidget(time_label)

        if source_app:
            app_label = QLabel(f"· {source_app}")
            app_label.setStyleSheet("color:#888; font-size:10px;")
            meta.addWidget(app_label)

        meta.addStretch()
        body.addLayout(meta)
        root.addLayout(body, 1)

        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(4)

        pin_btn = QPushButton("📌" if not self._pinned else "📍")
        pin_btn.setFixedSize(28, 28)
        pin_btn.setStyleSheet(_btn_style())
        pin_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        pin_btn.clicked.connect(self._on_pin)
        btn_layout.addWidget(pin_btn)

        del_btn = QPushButton("🗑")
        del_btn.setFixedSize(28, 28)
        del_btn.setStyleSheet(_btn_style("#E57373"))
        del_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._id))
        btn_layout.addWidget(del_btn)

        root.addLayout(btn_layout)

    def mousePressEvent(self, event):
        self.clicked.emit(self._id)

    def _on_pin(self):
        new_state = not self._pinned
        self.pin_toggled.emit(self._id, new_state)


class ImageCard(QFrame):
    clicked = Signal(int)
    pin_toggled = Signal(int, bool)
    delete_requested = Signal(int)

    def __init__(self, item_id: int, image_path: str, created_at: str,
                 pinned: bool, source_app: str = "", parent=None):
        super().__init__(parent)
        self._id = item_id
        self._pinned = pinned
        self.setObjectName("historyCard")
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFixedHeight(120)
        self._build_ui(image_path, created_at, source_app)

    def _build_ui(self, image_path, created_at, source_app):
        root = QHBoxLayout(self)
        root.setContentsMargins(8, 6, 8, 6)
        root.setSpacing(8)

        if self._pinned:
            pin_indicator = QLabel()
            pin_indicator.setFixedSize(3, 108)
            pin_indicator.setStyleSheet("background:#FFD700; border-radius:2px;")
            root.addWidget(pin_indicator)

        thumb = QLabel()
        pix = QPixmap(image_path)
        if not pix.isNull():
            pix = pix.scaled(108, 98, Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
            thumb.setPixmap(pix)
        thumb.setFixedSize(108, 98)
        thumb.setStyleSheet("background:#eee; border-radius:4px;")
        thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(thumb)

        body = QVBoxLayout()
        body.setSpacing(4)

        body.addStretch()

        meta = QHBoxLayout()
        meta.setSpacing(6)

        time_label = QLabel(_relative_time(created_at))
        time_label.setStyleSheet("color:#888; font-size:10px;")
        meta.addWidget(time_label)

        if source_app:
            app_label = QLabel(f"· {source_app}")
            app_label.setStyleSheet("color:#888; font-size:10px;")
            meta.addWidget(app_label)

        meta.addStretch()
        body.addLayout(meta)
        root.addLayout(body, 1)

        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(4)

        pin_btn = QPushButton("📌" if not self._pinned else "📍")
        pin_btn.setFixedSize(28, 28)
        pin_btn.setStyleSheet(_btn_style())
        pin_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        pin_btn.clicked.connect(self._on_pin)
        btn_layout.addWidget(pin_btn)

        del_btn = QPushButton("🗑")
        del_btn.setFixedSize(28, 28)
        del_btn.setStyleSheet(_btn_style("#E57373"))
        del_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._id))
        btn_layout.addWidget(del_btn)

        root.addLayout(btn_layout)

    def mousePressEvent(self, event):
        self.clicked.emit(self._id)

    def _on_pin(self):
        new_state = not self._pinned
        self.pin_toggled.emit(self._id, new_state)


def _btn_style(color: str = "#87CEEB") -> str:
    return f"""
        QPushButton {{
            background: {color};
            border: none;
            border-radius: 4px;
            font-size: 14px;
        }}
        QPushButton:hover {{
            background: #5BA4CF;
        }}
    """


def _relative_time(created_at: str) -> str:
    try:
        from datetime import datetime
        dt = datetime.strptime(created_at, "%Y-%m-%d %H:%M:%S")
        delta = datetime.now() - dt
        if delta.days > 0:
            return f"{delta.days}天前"
        hours = delta.seconds // 3600
        if hours > 0:
            return f"{hours}小时前"
        minutes = delta.seconds // 60
        if minutes > 0:
            return f"{minutes}分钟前"
        return "刚刚"
    except (ValueError, TypeError):
        return created_at or ""
