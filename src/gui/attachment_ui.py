"""Local attachment selection, confirmation and thumbnails for the native client."""

from __future__ import annotations

from dataclasses import replace
from html import escape
from pathlib import Path

from PySide6.QtCore import QBuffer, QIODevice, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QImageReader, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel, QLayout, QListView, QPushButton,
    QSizePolicy, QVBoxLayout, QWidget,
)

from src.gui.icons import icon, paint_icon
from src.gui.theme import Palette, lerp_color
from src.gui.widgets import AvatarWidget, ElideLabel, IconButton, InputShell, ui_font


def choose_attachment(parent: QWidget, p: Palette) -> str:
    """Use the platform picker where available. Keep the Qt fallback legible too."""
    dialog = QFileDialog(parent, "选择要发送的文件")
    dialog.setFileMode(QFileDialog.FileMode.ExistingFile)
    dialog.setNameFilters([
        "所有文件 (*)", "图片 (*.png *.jpg *.jpeg *.gif *.webp *.bmp)",
        "视频 (*.mp4 *.mov *.mkv *.webm *.avi)",
        "文档 (*.pdf *.doc *.docx *.xls *.xlsx *.ppt *.pptx *.txt *.md)",
    ])
    label = QFileDialog.DialogLabel
    for key, text in ((label.LookIn, "位置"), (label.FileName, "文件名"),
                      (label.FileType, "类型"), (label.Accept, "选择"), (label.Reject, "取消")):
        dialog.setLabelText(key, text)
    # Global chat list styling uses transparent selections. Let the picker show
    # the actual selected row and keep native Windows/macOS dialogs untouched.
    if dialog.findChild(QListView, "listView") is not None:
        dialog.setStyleSheet(f"""
            QFileDialog {{ background: {p.bg_menu}; }}
            QListView, QTreeView {{
                background: {p.bg_menu}; color: {p.text}; outline: 0;
                border: 1px solid {p.border}; border-radius: 9px;
                padding: 4px; selection-background-color: {p.accent_soft};
                selection-color: {p.text};
            }}
            QListView::item, QTreeView::item {{ padding: 5px 3px; border-radius: 5px; }}
            QListView::item:hover, QTreeView::item:hover {{ background: {p.bg_hover}; }}
            QListView::item:selected, QTreeView::item:selected {{
                background: {p.accent_soft}; color: {p.text};
            }}
            QHeaderView::section {{ background: {p.bg_input}; color: {p.text_secondary};
                border: none; padding: 5px; }}
            QPushButton {{ border-radius: 9px; min-width: 66px; padding: 7px 10px;
                background: {p.bg_input}; color: {p.text}; }}
            QPushButton:default {{ background: {p.accent}; color: {p.accent_text}; }}
            QPushButton:disabled {{ background: {p.bg_input}; color: {p.text_tertiary}; }}
        """)
    try:
        if dialog.exec() == QFileDialog.DialogCode.Accepted:
            files = dialog.selectedFiles()
            return files[0] if files else ""
        return ""
    finally:
        dialog.deleteLater()


def read_thumbnail(source: str | bytes, bounds: QSize) -> QPixmap:
    """Request a bounded decode from the image plugin, including EXIF orientation."""
    if not source or bounds.isEmpty():
        return QPixmap()
    if isinstance(source, bytes):
        device = QBuffer()
        device.setData(source)
        device.open(QIODevice.OpenModeFlag.ReadOnly)
        reader = QImageReader(device)
    else:
        reader = QImageReader(source)
    reader.setAutoTransform(True)
    size = reader.size()
    if size.isValid() and not size.isEmpty():
        edge = max(bounds.width(), bounds.height())
        if max(size.width(), size.height()) > edge:
            reader.setScaledSize(size.scaled(edge, edge, Qt.AspectRatioMode.KeepAspectRatio))
    image = reader.read()
    if image.isNull():
        return QPixmap()
    if image.width() > bounds.width() or image.height() > bounds.height():
        image = image.scaled(bounds, Qt.AspectRatioMode.KeepAspectRatio,
                             Qt.TransformationMode.SmoothTransformation)
    return QPixmap.fromImage(image)


def draw_preview(painter: QPainter, rect: QRectF, pix: QPixmap, border: str) -> None:
    """Fit the whole photo rather than cutting off a document's margins."""
    size = pix.size().scaled(rect.size().toSize(), Qt.AspectRatioMode.KeepAspectRatio)
    frame = QRectF(0, 0, size.width(), size.height())
    frame.moveCenter(rect.center())
    path = QPainterPath()
    path.addRoundedRect(frame, 10, 10)
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
    painter.drawPixmap(frame, pix, QRectF(pix.rect()))
    line = QColor(border)
    line.setAlpha(125)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(line, 1.4))
    painter.drawPath(path)
    painter.restore()


def draw_file_icon(painter: QPainter, area: QRectF, name: str, kind: str, dpr: float) -> None:
    """One document symbol for the confirmation panel and the message delegate."""
    ext = Path(name).suffix[1:].lower()
    color = "#3878DE"
    if ext == "pdf":
        color = "#D74848"
    elif ext in {"xls", "xlsx", "csv", "ods"}:
        color = "#16835C"
    elif ext in {"ppt", "pptx", "odp"}:
        color = "#CC5828"
    elif ext in {"7z", "zip", "rar", "gz", "tar"}:
        color = "#AB6D12"
    elif kind == "video":
        color = "#7351CC"
    label = ext.upper() if 0 < len(ext) <= 4 and ext.isascii() and ext.isalnum() else ""
    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.translate(area.left(), area.top())
    painter.scale(area.width() / 44, area.height() / 50)
    page = QPainterPath()
    page.moveTo(8, 1)
    page.lineTo(28, 1)
    page.lineTo(42, 15)
    page.lineTo(42, 42)
    page.quadTo(42, 49, 35, 49)
    page.lineTo(8, 49)
    page.quadTo(2, 49, 2, 42)
    page.lineTo(2, 8)
    page.quadTo(2, 1, 8, 1)
    painter.setPen(QPen(QColor(255, 255, 255, 112), 0.9))
    painter.setBrush(QColor(color))
    painter.drawPath(page)
    fold = QPainterPath()
    fold.moveTo(28, 1)
    fold.lineTo(28, 10)
    fold.quadTo(28, 15, 33, 15)
    fold.lineTo(42, 15)
    painter.fillPath(fold, QColor(255, 255, 255, 131))
    if kind in ("image", "video") or not label:
        symbol = {"image": "photo", "video": "play"}.get(kind, "paperclip")
        paint_icon(painter, symbol, QRectF(11, 19, 22, 22), "#FFFFFF", dpr)
    else:
        painter.setFont(ui_font(11 if len(label) < 4 else 10, QFont.Weight.Bold))
        painter.setPen(QColor("#FFFFFF"))
        painter.drawText(QRectF(2, 18, 40, 23), Qt.AlignmentFlag.AlignCenter, label)
    painter.restore()


class _Picture(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self._pix = QPixmap()
        self.border = "#C6D0DE"
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setMinimumHeight(56)
        self.hide()

    def sizeHint(self) -> QSize:
        if self._pix.isNull():
            return QSize(0, 0)
        return QSize(220, max(82, min(226, round(384 * self._pix.height() / self._pix.width()))))

    def set_picture(self, pix: QPixmap) -> None:
        self._pix = pix
        self.setVisible(not pix.isNull())
        self.updateGeometry()
        self.update()

    def paintEvent(self, event) -> None:
        if not self._pix.isNull():
            with QPainter(self) as painter:
                painter.setRenderHint(QPainter.RenderHint.Antialiasing)
                draw_preview(painter, QRectF(self.rect()), self._pix, self.border)


class _Document(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setFixedSize(42, 48)
        self.name = ""
        self.kind = "file"

    def paintEvent(self, event) -> None:
        with QPainter(self) as painter:
            draw_file_icon(painter, QRectF(self.rect()), self.name, self.kind, self.devicePixelRatioF())


def _button(text: str, role: str) -> QPushButton:
    btn = QPushButton(text)
    btn.setObjectName(role)
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.setAutoDefault(False)
    return btn


class AttachmentPanel(QWidget):
    """Non-blocking confirmation in the chat pane. The caption is the existing draft."""

    cleared = Signal()
    replaceRequested = Signal()
    sendRequested = Signal()

    def __init__(self, parent: QWidget, editor: InputShell, emoji: IconButton, home: QHBoxLayout) -> None:
        super().__init__(parent)
        self._editor = editor
        self._emoji = emoji
        self._home = home
        self._index = home.indexOf(editor)
        self._emoji_index = home.indexOf(emoji)
        self._placeholder = editor.edit.placeholderText()
        self._tint = QColor(15, 27, 45, 85)
        self.setObjectName("attachmentShade")
        self.hide()
        outer = QVBoxLayout(self)
        outer.setSizeConstraint(QLayout.SizeConstraint.SetNoConstraint)
        outer.setContentsMargins(14, 12, 14, 12)
        outer.addStretch()
        self.card = QFrame()
        self.card.setObjectName("attachmentPanel")
        shadow = QGraphicsDropShadowEffect(self.card)
        shadow.setColor(QColor(8, 20, 38, 49))
        shadow.setBlurRadius(32)
        shadow.setOffset(0, 7)
        self.card.setGraphicsEffect(shadow)
        self.card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        outer.addWidget(self.card, 0, Qt.AlignmentFlag.AlignHCenter)
        outer.addStretch()
        self.stack = stack = QVBoxLayout(self.card)
        stack.setContentsMargins(20, 19, 20, 18)
        stack.setSpacing(15)

        recipient = QHBoxLayout()
        recipient.setSpacing(9)
        self.avatar = AvatarWidget(32)
        self.recipient = ElideLabel()
        self.recipient.setObjectName("recipient")
        self.recipient.setTextFormat(Qt.TextFormat.PlainText)
        recipient.addWidget(self.avatar)
        recipient.addWidget(QLabel("发送给"))
        recipient.addWidget(self.recipient, 1)
        stack.addLayout(recipient)
        self.thumb = _Picture()
        stack.addWidget(self.thumb)
        details = QHBoxLayout()
        details.setSpacing(10)
        self.document = _Document()
        details.addWidget(self.document)
        info = QVBoxLayout()
        info.setSpacing(1)
        self.title = ElideLabel(elide_mode=Qt.TextElideMode.ElideMiddle)
        self.title.setTextFormat(Qt.TextFormat.PlainText)
        self.title.setObjectName("attachmentTitle")
        self.meta = ElideLabel()
        self.meta.setObjectName("attachmentMeta")
        info.addWidget(self.title)
        info.addWidget(self.meta)
        details.addLayout(info, 1)
        self.change = _button("更换", "changeAttachment")
        self.change.setAccessibleName("更换附件")
        self.change.clicked.connect(self.replaceRequested.emit)
        details.addWidget(self.change)
        stack.addLayout(details)

        self.caption = QHBoxLayout()
        self.caption.setSpacing(5)
        stack.addLayout(self.caption)
        bottom = QHBoxLayout()
        bottom.setSpacing(8)
        self.lock = QLabel()
        self.privacy = ElideLabel()
        self.privacy.setObjectName("attachmentMeta")
        self.cancel = _button("取消", "cancelAttachment")
        self.cancel.setToolTip("移除附件，保留文字 (Esc)")
        self.cancel.clicked.connect(self.cleared.emit)
        self.confirm = _button("发送", "sendAttachment")
        self.confirm.setIconSize(QSize(16, 16))
        self.confirm.clicked.connect(self.sendRequested.emit)
        bottom.addWidget(self.lock)
        bottom.addWidget(self.privacy, 1)
        bottom.addWidget(self.cancel)
        bottom.addWidget(self.confirm)
        stack.addLayout(bottom)

    def show_file(self, path: Path, size_text: str, kind: str, recipient: str, *,
                  group: bool, private: bool) -> None:
        self.avatar.set_person(recipient, group=group)
        self.recipient.setText(recipient)
        self.confirm.setAccessibleName(f"发送给 {recipient}")
        self.title.setText(path.name)
        self.title.setToolTip(f"<qt>{escape(path.name)}</qt>")
        self.document.name = path.name
        self.document.kind = kind
        self.document.update()
        self.thumb.set_picture(QPixmap())
        if kind == "image" and not private:
            self.thumb.set_picture(read_thumbnail(str(path), QSize(1152, 720)))
        self.document.setVisible(self.thumb._pix.isNull())
        label = {"image": "图片", "video": "视频"}.get(kind, "文件")
        self.meta.setText(f"{label} · {size_text}")
        self.set_private(private)
        if self._editor.parentWidget() is not self.card:
            self._home.removeWidget(self._editor)
            self._home.removeWidget(self._emoji)
            self.caption.addWidget(self._editor, 1)
            self.caption.addWidget(self._emoji, 0, Qt.AlignmentFlag.AlignBottom)
            self._editor.apply_palette(self._panel_palette)
            self._emoji.show()
            self._editor.show()
        self._editor.edit.setPlaceholderText("添加说明（选填）")
        self.setGeometry(self.parentWidget().rect())
        self.show()
        self.raise_()
        self._editor.edit.setFocus()

    def set_private(self, private: bool) -> None:
        if private and not self.thumb._pix.isNull():
            self.thumb.set_picture(QPixmap())
            self.document.show()
        self.privacy.setText("私密聊天" if private else "端到端加密")

    def dismiss(self) -> None:
        self.hide()
        if self._editor.parentWidget() is self.card:
            self.caption.removeWidget(self._editor)
            self.caption.removeWidget(self._emoji)
            self._home.insertWidget(self._emoji_index, self._emoji, 0, Qt.AlignmentFlag.AlignBottom)
            self._home.insertWidget(self._index, self._editor, 1)
            self._editor.edit.setPlaceholderText(self._placeholder)
            self._editor.apply_palette(self._normal_palette)
            self._emoji.show()
            self._editor.show()
        self.thumb.set_picture(QPixmap())
        self.title.setText("")
        self.title.setToolTip("")
        self.document.name = ""
        self.recipient.setText("")

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.card.setFixedWidth(max(1, min(424, self.width() - 28)))
        inset = 14 if self.width() < 430 else 20
        self.stack.setContentsMargins(inset, 18, inset, 18)
        self.stack.setSpacing(11 if self.height() < 560 else 15)

    def paintEvent(self, event) -> None:
        with QPainter(self) as painter:
            painter.fillRect(self.rect(), self._tint)

    def apply_palette(self, p: Palette) -> None:
        self._normal_palette = p
        secondary = lerp_color(p.text_secondary, p.text, 0.12 if p.light else 0.33)
        field = p.bg_input if p.light and p.bg_input != p.bg_menu else lerp_color(p.bg_menu, p.text, 0.065)
        self._panel_palette = replace(p, bg_input=field, text_tertiary=secondary)
        if self._editor.parentWidget() is self.card:
            self._editor.apply_palette(self._panel_palette)
        self._tint.setAlpha(82 if p.light else 140)
        self.thumb.border = p.border
        self.thumb.update()
        dpr = self.devicePixelRatioF()
        self.lock.setPixmap(icon("lock", secondary, 14, dpr).pixmap(QSize(14, 14), dpr))
        self.confirm.setIcon(icon("send", p.accent_text, 16, dpr))
        self.card.setStyleSheet(f"""
            QFrame#attachmentPanel {{ background: {p.bg_menu}; border: 1px solid {p.border};
                border-radius: 18px; }}
            QLabel {{ color: {secondary}; background: transparent; }}
            QLabel#recipient {{ font-size: 16px; font-weight: 600; color: {p.text}; }}
            QLabel#attachmentTitle {{ color: {p.text}; font-size: 15px; font-weight: 600; }}
            QLabel#attachmentMeta {{ color: {secondary}; font-size: 13px; }}
            QPushButton#cancelAttachment, QPushButton#sendAttachment {{
                padding: 0 14px; min-height: 36px; border-radius: 11px; font-weight: 600;
                background: {p.bg_input}; color: {p.text}; border: 1px solid {p.hairline}; }}
            QPushButton#cancelAttachment:hover {{ background: {p.bg_hover}; }}
            QPushButton#sendAttachment {{ background: {p.accent}; color: {p.accent_text}; border-color: {p.accent}; }}
            QPushButton#sendAttachment:hover, QPushButton#sendAttachment:pressed {{
                background: {p.accent_hover}; }}
            QPushButton#changeAttachment {{ color: {p.accent}; padding: 6px 8px;
                border-radius: 8px; font-size: 14px; font-weight: 500; }}
            QPushButton#changeAttachment:hover {{ background: {p.accent_soft}; }}
            QPushButton#cancelAttachment:focus, QPushButton#changeAttachment:focus {{
                border: 1px solid {p.accent}; }}
        """)
        self.update()
