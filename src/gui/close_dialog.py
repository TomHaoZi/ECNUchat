"""Window-close choices for the native desktop client."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from src.gui.theme import PALETTES


class CloseDialog(QDialog):
    MINIMIZE = 2  # Keep QDialog's Accepted and Rejected for exit and cancel.

    def __init__(self, parent: QWidget, *, theme: str, chatting: bool):
        super().__init__(parent)
        self.setWindowTitle("ECNUchat")
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setWindowFlag(Qt.WindowType.MSWindowsFixedSizeDialogHint, True)
        p = PALETTES[theme]
        self.setStyleSheet(f"""
            QDialog {{ background: {p.bg_card}; }}
            QLabel#question {{ color: {p.text}; font-size: 18px; font-weight: 600; }}
            QLabel#detail {{ color: {p.text_secondary}; font-size: 14px; }}
            QPushButton {{ color: {p.text}; background: {p.bg_input};
                padding: 0 10px; border: 1px solid {p.border}; border-radius: 8px; }}
            QPushButton:hover {{ background: {p.bg_hover}; }}
            QPushButton#minimize {{ background: {p.accent}; color: {p.accent_text};
                border-color: {p.accent}; font-weight: 600; }}
            QPushButton#minimize:hover {{ background: {p.accent_hover}; }}
            QPushButton#exit {{ color: {p.danger_text}; }}
            QPushButton#exit:hover {{ background: {p.danger_bg}; }}
            QPushButton:focus {{ border: 2px solid {p.accent}; }}
            QPushButton#minimize:focus {{ border: 2px solid {p.text}; }}
        """)
        body = QVBoxLayout(self)
        body.setContentsMargins(22, 20, 22, 20)
        body.setSpacing(8)
        header = QHBoxLayout()
        header.setSpacing(10)
        mark = QLabel()
        mark.setPixmap(parent.windowIcon().pixmap(28, 28))
        header.addWidget(mark)
        header.addWidget(QLabel("要关闭 ECNUchat 吗？", objectName="question"), 1)
        body.addLayout(header)
        text = ("最小化后仍可接收消息，退出将断开连接。"
                if chatting else "最小化可保留当前页面，退出将关闭程序。")
        detail = QLabel(text, objectName="detail")
        detail.setWordWrap(True)
        body.addWidget(detail)
        body.addSpacing(8)
        actions = QHBoxLayout()
        actions.setSpacing(10)
        minimize = QPushButton("最小化", objectName="minimize")
        leave = QPushButton("退出", objectName="exit")
        cancel = QPushButton("取消")
        for button in (minimize, leave, cancel):
            button.setMinimumHeight(36)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            actions.addWidget(button, 1)
        body.addLayout(actions)
        minimize.clicked.connect(lambda: self.done(self.MINIMIZE))
        leave.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        cancel.setDefault(True)
        cancel.setFocus()
        self.setFixedWidth(354)
        self.setFixedHeight(self.heightForWidth(self.width()))
