"""Select the visible square locally, then generate both avatar sizes from it."""

from __future__ import annotations

from PySide6.QtCore import QObject, QPointF, QRectF, QRunnable, QSize, Qt, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QSizePolicy, QSlider,
    QVBoxLayout, QWidget,
)

from src.gui.media import avatar_photo, crop_rect
from src.gui.theme import Palette
from src.social import PORTRAIT_EDGE

DEFAULT_CROP = (.5, .5, 1.)
_CENTER = Qt.AlignmentFlag.AlignCenter
_LARGE_PREVIEW = 122


class _PhotoResult(QObject):
    ready = Signal(QImage, str)


class PreparePhoto(QRunnable):
    """Do not retain a path or the original file in the profile or in its cache."""

    def __init__(self, path: str) -> None:
        super().__init__()
        self.path = path
        self.result = _PhotoResult()

    def run(self) -> None:
        try:
            photo = avatar_photo(self.path)
        except ValueError as exc:
            self.result.ready.emit(QImage(), str(exc))
        except Exception:
            self.result.ready.emit(QImage(), "图片处理失败，请换一张照片。")
        else:
            self.result.ready.emit(photo, "")


class _Frame(QWidget):
    changed = Signal()

    def __init__(self, photo: QImage, crop: tuple[float, float, float], accent: str) -> None:
        super().__init__()
        self.photo = photo
        self.accent = accent
        self.short = min(photo.width(), photo.height())
        self.minimum = min(self.short, max(16, self.short / 10))
        self.drag: QPointF | None = None
        self.anchor: QPointF | None = None
        self.corner = -1
        self.background = QImage()
        self._preview_key = None
        self._preview = QImage()
        self.setMinimumSize(232, 192)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAccessibleName("头像裁剪范围，方向键移动，加减键缩放")
        self.select(crop)

    def select(self, crop: tuple[float, float, float]) -> None:
        self.square = QRectF(crop_rect(self.photo, *crop))
        self._set(self.square.center(), self.square.width())

    def selection(self) -> tuple[float, float, float]:
        center = self.square.center()
        return center.x() / self.photo.width(), center.y() / self.photo.height(), self.short / self.square.width()

    def _set(self, center: QPointF, side: float) -> None:
        side = max(self.minimum, min(self.short, side))
        left = min(self.photo.width() - side, max(0., center.x() - side / 2))
        top = min(self.photo.height() - side, max(0., center.y() - side / 2))
        self.square = QRectF(left, top, side, side)
        self.update()
        self.changed.emit()

    def set_zoom(self, percent: int) -> None:
        self._set(self.square.center(), self.short * 100 / percent)

    def preview_image(self, edge: int) -> QImage:
        # Both previews share a single crop per frame, even while dragging a large photo.
        source = crop_rect(self.photo, *self.selection())
        size = min(PORTRAIT_EDGE, source.width(), round(_LARGE_PREVIEW * self.devicePixelRatioF()))
        if self._preview_key != (source, size):
            self._preview = self.photo.copy(source).scaled(
                size, size, Qt.AspectRatioMode.IgnoreAspectRatio, Qt.TransformationMode.SmoothTransformation,
            )
            self._preview_key = (source, size)
        if edge >= size:
            return self._preview
        return self._preview.scaled(edge, edge, Qt.AspectRatioMode.IgnoreAspectRatio,
                                    Qt.TransformationMode.SmoothTransformation)

    def _bounds(self) -> tuple[QRectF, float]:
        scale = min((self.width() - 28) / self.photo.width(), (self.height() - 28) / self.photo.height())
        rect = QRectF(0, 0, self.photo.width() * scale, self.photo.height() * scale)
        rect.moveCenter(QRectF(self.rect()).center())
        return rect, scale

    def _mapped(self) -> QRectF:
        rect, scale = self._bounds()
        return QRectF(rect.topLeft() + self.square.topLeft() * scale, self.square.size() * scale)

    def _source(self, point: QPointF) -> QPointF:
        rect, scale = self._bounds()
        return (point - rect.topLeft()) / scale

    @staticmethod
    def _corners(rect: QRectF) -> tuple[QPointF, ...]:
        return rect.topLeft(), rect.topRight(), rect.bottomRight(), rect.bottomLeft()

    def _hit(self, point: QPointF) -> int:
        rect = self._mapped()
        radius = min(14., rect.width() * .28)
        for index, vertex in enumerate(self._corners(rect)):
            delta = vertex - point
            if max(abs(delta.x()), abs(delta.y())) <= radius:
                return index
        return -1

    def _cursor(self, point: QPointF) -> None:
        index = self._hit(point)
        if index >= 0:
            shape = Qt.CursorShape.SizeFDiagCursor if index % 2 == 0 else Qt.CursorShape.SizeBDiagCursor
        elif self._mapped().contains(point):
            shape = Qt.CursorShape.OpenHandCursor
        else:
            shape = Qt.CursorShape.CrossCursor if self._bounds()[0].contains(point) else Qt.CursorShape.ArrowCursor
        self.setCursor(shape)

    def mousePressEvent(self, event) -> None:
        if event.button() != Qt.MouseButton.LeftButton:
            return
        point = event.position()
        self.corner = self._hit(point)
        if self.corner < 0 and not self._bounds()[0].contains(point):
            return
        self.setFocus()
        self.drag = self._source(point)
        if self.corner >= 0:
            self.anchor = self._corners(self.square)[(self.corner + 2) % 4]
            self.offset = self._corners(self.square)[self.corner] - self.drag
        else:
            if not self._mapped().contains(point):
                self._set(self.drag, self.square.width())
            self.offset = self.square.center() - self.drag
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        self.update()

    def mouseMoveEvent(self, event) -> None:
        if self.drag is None:
            self._cursor(event.position())
            return
        point = self._source(event.position()) + self.offset
        if self.anchor is None:
            self._set(point, self.square.width())
            return
        # Lock the opposite corner and preserve a square, even beyond the image edge.
        sx = -1 if self.corner in (0, 3) else 1
        sy = -1 if self.corner in (0, 1) else 1
        a = self.anchor
        max_x = a.x() if sx < 0 else self.photo.width() - a.x()
        max_y = a.y() if sy < 0 else self.photo.height() - a.y()
        side = ((point.x() - a.x()) * sx + (point.y() - a.y()) * sy) / 2
        side = min(max_x, max_y, max(self.minimum, side))
        self._set(a + QPointF(sx * side / 2, sy * side / 2), side)

    def mouseReleaseEvent(self, event) -> None:
        self.drag = self.anchor = None
        self._cursor(event.position())
        self.update()

    def wheelEvent(self, event) -> None:
        delta = event.angleDelta().y()
        if delta:
            self._set(self.square.center(), self.square.width() * 1.1 ** (-delta / 120))
            event.accept()

    def keyPressEvent(self, event) -> None:
        directions = {Qt.Key.Key_Left: (-1, 0), Qt.Key.Key_Right: (1, 0),
                      Qt.Key.Key_Up: (0, -1), Qt.Key.Key_Down: (0, 1)}
        if event.key() in directions:
            delta = QPointF(*directions[event.key()]) * max(1., self.square.width() / 60)
            self._set(self.square.center() + delta, self.square.width())
        elif event.key() in (Qt.Key.Key_Plus, Qt.Key.Key_Equal, Qt.Key.Key_Minus):
            scale = 1.1 if event.key() == Qt.Key.Key_Minus else 1 / 1.1
            self._set(self.square.center(), self.square.width() * scale)
        else:
            super().keyPressEvent(event)

    def paintEvent(self, event) -> None:
        rect, _ = self._bounds()
        selection = self._mapped()
        dpr = self.devicePixelRatioF()
        size = QSize(max(1, round(rect.width() * dpr)), max(1, round(rect.height() * dpr)))
        if self.background.size() != size:
            self.background = self.photo.scaled(size, Qt.AspectRatioMode.IgnoreAspectRatio,
                                                Qt.TransformationMode.SmoothTransformation)
        painter = QPainter(self)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#111820"))
        painter.drawRoundedRect(QRectF(self.rect()), 14, 14)
        painter.drawImage(rect, self.background)
        mask = QPainterPath()
        mask.addRect(rect)
        mask.addRect(selection)
        painter.fillPath(mask, QColor(6, 12, 19, 158))
        circle = QPainterPath()
        circle.addRect(selection)
        circle.addEllipse(selection)
        painter.fillPath(circle, QColor(6, 12, 19, 72))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 167), 1))
        painter.drawEllipse(selection)
        if self.drag is not None:
            painter.setPen(QPen(QColor(255, 255, 255, 134), 1))
            for i in (1, 2):
                x = selection.left() + i * selection.width() / 3
                y = selection.top() + i * selection.height() / 3
                painter.drawLine(QPointF(x, selection.top()), QPointF(x, selection.bottom()))
                painter.drawLine(QPointF(selection.left(), y), QPointF(selection.right(), y))
        painter.setPen(QPen(QColor("white"), 1.7))
        painter.drawRect(selection)
        painter.setPen(QPen(QColor(self.accent), 2))
        painter.setBrush(QColor("white"))
        for vertex in self._corners(selection):
            painter.drawEllipse(vertex, 5.5, 5.5)
        painter.end()


class _Preview(QWidget):
    def __init__(self, frame: _Frame, size: int) -> None:
        super().__init__()
        self.frame = frame
        self.setFixedSize(size, size)
        frame.changed.connect(self.update)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        target = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        path = QPainterPath()
        path.addEllipse(target)
        painter.setClipPath(path)
        edge = round(self.width() * self.devicePixelRatioF())
        painter.drawImage(target, self.frame.preview_image(edge))
        painter.end()


class CropDialog(QDialog):
    def __init__(self, parent: QWidget, photo: QImage, crop: tuple[float, float, float],
                 palette: Palette) -> None:
        super().__init__(parent)
        self.setWindowTitle("裁剪头像")
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        accent = {"wechat": "#078450", "telegram": "#2876BF"}.get(palette.name, palette.accent)
        muted = {"wechat": "#616B69", "telegram": "#AEC2D8"}.get(palette.name, palette.text_secondary)
        self.setStyleSheet(f"""
            QDialog {{ background: {palette.bg_card}; }}
            QFrame#previewPanel {{ border-radius: 14px; background: {palette.bg_hover}; }}
            QLabel {{ font-size: 13px; color: {muted}; background: transparent; }}
            QLabel#headline {{ font-size: 20px; color: {palette.text}; font-weight: 700; }}
            QLabel#previewTitle {{ font-size: 15px; color: {palette.text}; font-weight: 600; }}
            QLabel#resolution {{ font-size: 12px; color: {muted}; }}
            QPushButton {{ padding: 0 14px; border-radius: 9px; color: {palette.text}; }}
            QPushButton:hover {{ background: {palette.bg_hover}; }}
            QPushButton#useCrop {{ background: {accent}; color: white; font-weight: 600; }}
            QPushButton#useCrop:hover {{ background: {palette.accent_hover}; }}
            QSlider::groove:horizontal {{ height: 4px; background: {palette.border}; border-radius: 2px; }}
            QSlider::sub-page:horizontal {{ background: {accent}; border-radius: 2px; }}
            QSlider::handle:horizontal {{
                background: {accent}; width: 16px; margin: -6px 0; border-radius: 8px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 18)
        layout.setSpacing(12)
        title = QHBoxLayout()
        title.addWidget(QLabel("调整头像", objectName="headline"))
        title.addStretch()
        self.info = QLabel(objectName="resolution")
        title.addWidget(self.info)
        layout.addLayout(title)
        header = QLabel("拖动选框移动位置，拖动四角或滚动鼠标调整范围。")
        header.setWordWrap(True)
        layout.addWidget(header)
        self.frame = _Frame(photo, crop, accent)
        self.preview = QFrame(objectName="previewPanel")
        panel = QVBoxLayout(self.preview)
        panel.setContentsMargins(14, 18, 14, 18)
        panel.setSpacing(12)
        panel.addWidget(QLabel("头像预览", objectName="previewTitle"), alignment=_CENTER)
        panel.addStretch()
        panel.addWidget(_Preview(self.frame, _LARGE_PREVIEW), alignment=_CENTER)
        panel.addWidget(QLabel("个人资料"), alignment=_CENTER)
        panel.addStretch()
        panel.addWidget(_Preview(self.frame, 44), alignment=_CENTER)
        panel.addWidget(QLabel("聊天列表"), alignment=_CENTER)
        panel.addStretch()
        content = QHBoxLayout()
        content.setSpacing(16)
        content.addWidget(self.frame, 1)
        content.addWidget(self.preview)
        layout.addLayout(content, 1)
        controls = QHBoxLayout()
        controls.setSpacing(10)
        controls.addWidget(QLabel("缩放"))
        self.zoom = QSlider(Qt.Orientation.Horizontal)
        self.zoom.setAccessibleName("头像缩放")
        self.zoom.setFixedHeight(24)
        self.zoom.setRange(100, int(100 * self.frame.short / self.frame.minimum))
        self.zoom.valueChanged.connect(self.frame.set_zoom)
        controls.addWidget(self.zoom, 1)
        self.percent = QLabel()
        self.percent.setFixedWidth(54)
        controls.addWidget(self.percent)
        layout.addLayout(controls)
        actions = QHBoxLayout()
        reset = QPushButton("重置")
        reset.clicked.connect(lambda: self.frame.select(DEFAULT_CROP))
        cancel = QPushButton("取消")
        cancel.clicked.connect(self.reject)
        confirm = QPushButton("使用裁剪", objectName="useCrop")
        confirm.clicked.connect(self.accept)
        for button in (reset, cancel, confirm):
            button.setFixedHeight(38)
            button.setAutoDefault(False)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
        confirm.setDefault(True)
        actions.addWidget(reset)
        actions.addStretch()
        actions.addWidget(cancel)
        actions.addWidget(confirm)
        layout.addLayout(actions)
        screen = parent.screen().availableGeometry()
        self.preview.setVisible(screen.width() >= 610 and screen.height() >= 570)
        self.resize(min(730, screen.width() - 48), min(606, screen.height() - 76))
        self.frame.changed.connect(self._sync)
        self._sync()
        self.frame.setFocus()

    def _sync(self) -> None:
        value = round(self.frame.selection()[2] * 100)
        self.zoom.blockSignals(True)
        self.zoom.setValue(value)
        self.zoom.blockSignals(False)
        self.percent.setText(f"{value}%")
        side = round(self.frame.square.width())
        hint = ""
        if side < min(PORTRAIT_EDGE, round(_LARGE_PREVIEW * self.devicePixelRatioF())):
            hint = "  ·  建议扩大选区" if side < self.frame.short else "  ·  原图较小"
        self.info.setText(f"选区  {side} × {side} 像素{hint}")

    def selection(self) -> tuple[float, float, float]:
        return self.frame.selection()
