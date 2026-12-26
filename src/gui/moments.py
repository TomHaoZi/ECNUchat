"""原生朋友圈。动态和互动由服务端保存，与私聊附件和加密消息分开。"""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from PySide6.QtCore import QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QIcon, QImage, QImageReader, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import (
    QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QMessageBox,
    QPushButton, QScrollArea, QSizePolicy, QTextEdit, QVBoxLayout, QWidget,
)

from src.gui import icons
from src.gui.logic import list_clock
from src.gui.media import jpeg_token
from src.gui.moments_style import timeline_style
from src.gui.theme import PALETTES, Palette
from src.gui.widgets import AvatarWidget, ElideLabel, EmojiPanel
from src.social import MAX_COMMENT, MAX_MOMENT_BODY, MAX_MOMENT_IMAGE_CHARS

CAMPUS = Path(__file__).with_name("assets") / "ecnu-science-building.png"
NOTICE = "动态、图片和评论保存在服务器上，未采用聊天的端到端加密。"
SCOPE = {"friends": ("好友可见", "group"), "private": ("仅自己", "lock")}
CENTER = Qt.AlignmentFlag.AlignCenter
TOP = Qt.AlignmentFlag.AlignTop


def _label(text: str, role: str = "meta", *, wrap: bool = False, elide: bool = False) -> QLabel:
    label = ElideLabel() if elide else QLabel()
    label.setObjectName(role)
    label.setTextFormat(Qt.TextFormat.PlainText)
    label.setText(text)
    if wrap:
        label.setWordWrap(True)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    return label


def _button(title: str, role: str, slot, height: int = 30) -> QPushButton:
    button = QPushButton(title)
    button.setObjectName(role)
    button.setFixedHeight(height)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.clicked.connect(slot)
    return button


def _glyph(button: QPushButton, symbol: str, color: str, size: int = 18) -> None:
    button.setIcon(icons.icon(symbol, color, size, button.devicePixelRatioF()))
    button.setIconSize(QSize(size, size))


def _tool(symbol: str, title: str, slot) -> QPushButton:
    button = _button("", "action", slot, 32)
    button.setFixedWidth(34)
    button.setToolTip(title)
    button.setAccessibleName(title)
    button.setProperty("symbol", symbol)
    return button


def _image(token: str) -> QPixmap:
    pix = QPixmap()
    if token and len(token) <= MAX_MOMENT_IMAGE_CHARS:
        try:
            data = base64.b64decode(token, validate=True)
        except ValueError:
            return pix
        pix.loadFromData(data, "JPEG")
    return pix


def _rounded(pix: QPixmap, width: int, height: int, radius: int = 14, cover: bool = False) -> QPixmap:
    mode = Qt.AspectRatioMode.KeepAspectRatioByExpanding if cover else Qt.AspectRatioMode.KeepAspectRatio
    scaled = pix.scaled(width, height, mode, Qt.TransformationMode.SmoothTransformation)
    if not cover:
        width, height = scaled.width(), scaled.height()
    result = QPixmap(width, height)
    result.fill(Qt.GlobalColor.transparent)
    painter = QPainter(result)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    path = QPainterPath()
    path.addRoundedRect(QRectF(0, 0, width, height), radius, radius)
    painter.setClipPath(path)
    painter.drawPixmap((width - scaled.width()) // 2, (height - scaled.height()) // 2, scaled)
    painter.end()
    return result


class FeedTab(QPushButton):
    def __init__(self, title: str, board: MomentBoard, index: int) -> None:
        super().__init__(title)
        self.board = board
        self.setObjectName("tab")
        self.setFixedHeight(46)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self.setAutoExclusive(True)
        self.clicked.connect(lambda: board._select(index))

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if self.isChecked():
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(self.board.colors.accent))
            painter.drawRoundedRect((self.width() - 42) // 2, self.height() - 4, 42, 4, 2, 2)
            painter.end()


class _PostEdit(QTextEdit):
    imagePasted = Signal(QImage)

    def canInsertFromMimeData(self, data) -> bool:
        return data.hasImage() or super().canInsertFromMimeData(data)

    def insertFromMimeData(self, data) -> None:
        if data.hasImage():
            image = data.imageData()
            if isinstance(image, QPixmap):
                image = image.toImage()
            if isinstance(image, QImage) and not image.isNull():
                self.imagePasted.emit(image)
            return
        super().insertFromMimeData(data)


class _EmojiTray(QFrame):
    """An inline picker bound to one editor. Comments allocate it on demand."""

    def __init__(self, editor: QTextEdit | QLineEdit, button: QPushButton, pick=None) -> None:
        super().__init__(objectName="emojiTray")
        self.editor = editor
        self.button = button
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.panel = EmojiPanel(self, cell=30, expand=True)
        self.panel.setObjectName("emojiGrid")
        self.panel.chosen.connect(self._insert)
        layout.addWidget(self.panel)
        self.panel.show()
        if pick is not None:
            choose = _button("选择本地表情图", "pickSticker", pick, 34)
            layout.addWidget(choose, alignment=Qt.AlignmentFlag.AlignLeft)
        self.hide()

    def toggle(self) -> None:
        self.setVisible(self.isHidden())
        self.button.setChecked(not self.isHidden())
        if not self.isHidden():
            QTimer.singleShot(0, self, self._reveal)

    def _reveal(self) -> None:
        parent = self.parentWidget()
        while parent and not isinstance(parent, QScrollArea):
            parent = parent.parentWidget()
        if parent and self.isVisible():
            parent.ensureWidgetVisible(self, 0, 12)

    def dismiss(self) -> None:
        self.hide()
        self.button.setChecked(False)

    def _insert(self, symbol: str) -> None:
        if isinstance(self.editor, QLineEdit):
            self.editor.insert(symbol)
        else:
            self.editor.insertPlainText(symbol)
        self.dismiss()
        self.editor.setFocus()


class _ScopeButton(QPushButton):
    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        painter = QPainter(self)
        icons.paint_icon(painter, "down", QRectF(self.width() - 19, (self.height() - 14) / 2, 14, 14),
                         self.palette().buttonText().color().name(), self.devicePixelRatioF())
        painter.end()


class Composer(QFrame):
    postRequested = Signal(str, str, str)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("editor")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        self._image = ""
        self._scope = "friends"
        self._pending = False
        layout = QHBoxLayout(self)
        layout.setContentsMargins(17, 16, 17, 12)
        layout.setSpacing(12)
        self.avatar = AvatarWidget(42)
        layout.addWidget(self.avatar, alignment=TOP)
        content = QVBoxLayout()
        content.setSpacing(7)
        layout.addLayout(content, 1)
        self.body = _PostEdit()
        self.body.imagePasted.connect(self._add_image)
        self.body.setObjectName("postText")
        self.body.setPlaceholderText("有什么新鲜事？")
        self.body.setAccessibleName("动态内容")
        self.body.setAcceptRichText(False)
        self.body.setTabChangesFocus(True)
        self.body.setFixedHeight(48)
        self.body.setFrameShape(QFrame.Shape.NoFrame)
        self.body.document().documentLayout().documentSizeChanged.connect(
            lambda size: self.body.setFixedHeight(max(48, min(156, int(size.height()) + 4)))
        )
        content.addWidget(self.body)
        self.preview = QLabel()
        self.preview.hide()
        self.remove = _tool("close", "移除图片", self._clear_image)
        self.remove.setParent(self.preview)
        self.remove.setObjectName("remove")
        self.remove.setFixedSize(26, 26)
        _glyph(self.remove, "close", "#FFFFFF", 16)
        content.addWidget(self.preview, alignment=Qt.AlignmentFlag.AlignLeft)
        self.preview_note = _label("动图将以第一帧静态图片发布。", "note", wrap=True)
        self.preview_note.hide()
        content.addWidget(self.preview_note)
        rule = QFrame()
        rule.setObjectName("rule")
        rule.setFixedHeight(1)
        content.addWidget(rule)
        row = QHBoxLayout()
        row.setSpacing(1)
        self.photo = _tool("photo", "添加或更换图片", self._pick)
        self.emoji = _tool("emoji", "插入表情", self._emojis)
        self.emoji.setCheckable(True)
        self.scope = _ScopeButton(objectName="chooseScope")
        self.scope.setFixedHeight(30)
        self.scope.setCursor(Qt.CursorShape.PointingHandCursor)
        self.scope.clicked.connect(self._choose_scope)
        self.scope.setToolTip("选择谁能看到这条动态")
        self.count = _label("", "note")
        self.publish = _button("发布", "publish", self._post, 34)
        self.publish.setMinimumWidth(72)
        row.addWidget(self.photo)
        row.addWidget(self.emoji)
        row.addWidget(self.scope)
        row.addStretch()
        row.addWidget(self.count)
        row.addSpacing(6)
        row.addWidget(self.publish)
        content.addLayout(row)
        self.tray = _EmojiTray(self.body, self.emoji, self._pick)
        content.addWidget(self.tray)
        self.notice = _label(NOTICE, "note", wrap=True)
        content.addWidget(self.notice)
        self.body.textChanged.connect(self._refresh)
        self._refresh()

    def apply_palette(self, palette: Palette) -> None:
        self._accent = palette.accent
        for button in (self.photo, self.emoji):
            _glyph(button, button.property("symbol"), palette.accent, 20)
        self._set_scope(self._scope)

    def _set_scope(self, key: str) -> None:
        self._scope = key
        label, symbol = SCOPE[key]
        self.scope.setText(" " + label)
        _glyph(self.scope, symbol, self._accent, 16)

    def _choose_scope(self) -> None:
        menu = QMenu(self)
        for key, (title, _) in SCOPE.items():
            action = menu.addAction(title)
            action.setCheckable(True)
            action.setChecked(key == self._scope)
            action.triggered.connect(lambda checked=False, k=key: self._set_scope(k))
        menu.exec(self.scope.mapToGlobal(self.scope.rect().bottomLeft()))
        menu.deleteLater()

    def _emojis(self) -> None:
        self.tray.toggle()

    def _pick(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "选择图片", "", "图片 (*.jpg *.jpeg *.png *.webp *.gif *.bmp)")
        if not path:
            return
        self._add_image(path)

    def _add_image(self, path: str | QImage) -> None:
        if self._pending:
            return
        try:
            token = jpeg_token(path, max_edge=320, max_chars=MAX_MOMENT_IMAGE_CHARS)
        except Exception as exc:
            QMessageBox.warning(self, "无法添加图片", str(exc))
            return
        self._image = token
        self.tray.dismiss()
        self.preview_note.setVisible(isinstance(path, str) and QImageReader(path).supportsAnimation())
        pix = _rounded(_image(token), 248, 168)
        self.preview.setMinimumSize(max(34, pix.width()), max(34, pix.height()))
        self.preview.setPixmap(pix)
        self.remove.move(max(0, pix.width() - 33), 7)
        self.preview.show()
        self._refresh()

    def _clear_image(self) -> None:
        self._image = ""
        self.preview.clear()
        self.preview.hide()
        self.preview_note.hide()
        self._refresh()

    def _refresh(self) -> None:
        text = self.body.toPlainText().strip()
        left = MAX_MOMENT_BODY - len(text)
        self.count.setText(str(left) if left <= 80 else "")
        self.count.setStyleSheet("color: #E5485A" if left < 0 else "")
        self.publish.setEnabled(not self._pending and left >= 0 and bool(text or self._image))

    def _post(self) -> None:
        if self._pending or not self.publish.isEnabled():
            return
        self.tray.dismiss()
        self._pending = True
        self.setEnabled(False)
        self.publish.setText("发布中")
        self.postRequested.emit(self.body.toPlainText().strip(), self._image, self._scope)

    def finish(self, ok: bool) -> None:
        self._pending = False
        self.setEnabled(True)
        self.publish.setText("发布")
        if ok:
            self.body.clear()
            self._clear_image()
        self._refresh()


class Post(QFrame):
    """保留每条动态的回复输入框，点赞和收到新动态时不打断输入。"""

    def __init__(self, board: MomentBoard, item: dict[str, Any]) -> None:
        super().__init__()
        self.setObjectName("post")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
        self.board = board
        self.mid = str(item["id"])
        self.item: dict[str, Any] = {}
        layout = QHBoxLayout(self)
        layout.setContentsMargins(17, 15, 17, 10)
        layout.setSpacing(12)
        self.avatar = AvatarWidget(42)
        if board.portraits is not None:
            self.avatar.bind_portraits(board.portraits, str(item.get("author") or ""))
        layout.addWidget(self.avatar, alignment=TOP)
        column = QVBoxLayout()
        column.setSpacing(6)
        layout.addLayout(column, 1)
        head = QHBoxLayout()
        head.setSpacing(6)
        self.name = _label("", "bold", elide=True)
        self.meta = _label("", "meta", elide=True)
        self.when = _label("")
        head.addWidget(self.name)
        head.addWidget(self.meta, 1)
        head.addWidget(self.when)
        self.delete = _tool("trash", "删除这条动态", self._delete)
        self.delete.setFixedSize(30, 26)
        head.addWidget(self.delete)
        column.addLayout(head)
        self.body = _label("", "momentBody", wrap=True)
        self.body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        column.addWidget(self.body)
        self.picture = _label("", "momentImage")
        self.picture.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        column.addWidget(self.picture)
        actions = QHBoxLayout()
        self.comment = _button("", "respond", self._toggle_reply)
        self.comment.setAccessibleName("评论")
        self.like = _button("", "like", lambda: board.likeClicked.emit(self.mid))
        actions.addWidget(self.comment)
        actions.addSpacing(32)
        actions.addWidget(self.like)
        actions.addStretch()
        column.addLayout(actions)
        self.replies = _label("", "reply", wrap=True)
        self.replies.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        column.addWidget(self.replies)
        self.reply = QWidget()
        self.reply_layout = QVBoxLayout(self.reply)
        self.reply_layout.setContentsMargins(0, 0, 0, 0)
        form = QHBoxLayout()
        self.reply_layout.addLayout(form)
        form.setContentsMargins(0, 2, 0, 6)
        self.edit = QLineEdit()
        self.edit.setPlaceholderText("写评论…")
        self.edit.returnPressed.connect(self._submit)
        self.reply_tray: _EmojiTray | None = None
        self.reply_emoji = _tool("emoji", "在评论中插入表情", self._reply_emojis)
        self.reply_emoji.setCheckable(True)
        self.send = _button("发送", "action", self._submit)
        self.send.setEnabled(False)
        self.edit.textChanged.connect(self._check_comment)
        form.addWidget(self.edit, 1)
        form.addWidget(self.reply_emoji)
        form.addWidget(self.send)
        self.comment_limit = _label("", "warning", wrap=True)
        self.comment_limit.hide()
        self.reply_layout.addWidget(self.comment_limit)
        column.addWidget(self.reply)
        self.reply.hide()
        self.sync(item)

    def sync(self, item: dict[str, Any]) -> None:
        if item == self.item:
            return
        author = str(item.get("author") or "")
        name = str(item.get("display_name") or author)
        self.avatar.set_person(name, avatar=str(item.get("avatar") or ""))
        self.name.setText(name)
        self.name.setToolTip(name)
        self.name.setFixedWidth(min(150, self.name.fontMetrics().horizontalAdvance(name) + 9))
        self.meta.setText("@" + author)
        created = float(item.get("created") or 0)
        private = item.get("visibility") == "private"
        self.when.setText(("仅自己 · " if private else "") + (list_clock(created) if created else ""))
        self.delete.setVisible(bool(item.get("mine")))
        body = str(item.get("body") or "")
        self.body.setText(body)
        self.body.setVisible(bool(body))
        if not self.item or self.item.get("image") != item.get("image"):
            self.original = _image(str(item.get("image") or ""))
            self._fit_image()
        if self.original.isNull():
            self.picture.setText("图片暂未加载")
        self.picture.setVisible(not self.original.isNull() or bool(item.get("has_image")))
        comments = item.get("comments") or []
        likes = item.get("likes") or []
        self.comment.setText(str(len(comments)) if comments else "评论")
        self.like.setObjectName("liked" if item.get("liked") else "like")
        self.like.style().unpolish(self.like)
        self.like.style().polish(self.like)
        self.like.setText(str(len(likes)) if likes else "赞")
        self.like.setAccessibleName("取消点赞" if item.get("liked") else "点赞")
        self.replies.setText("\n".join(
            f"{c.get('display_name') or c.get('author')}：{c.get('body')}" for c in comments
        ))
        self.replies.setVisible(bool(comments))
        self.item = item
        self.apply_palette(self.board.colors)

    def _fit_image(self) -> None:
        if not self.original.isNull():
            self.picture.setPixmap(_rounded(self.original, min(360, max(120, self.width() - 94)), 340))

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self._fit_image()

    def apply_palette(self, p: Palette) -> None:
        _glyph(self.comment, "chat", p.text_secondary)
        _glyph(self.reply_emoji, "emoji", p.accent, 19)
        _glyph(self.delete, "trash", p.text_secondary, 16)
        if self.item.get("liked"):
            _glyph(self.like, "liked", "#F43F78")
        else:
            _glyph(self.like, "heart", p.text_secondary, 21)

    def _reply_emojis(self) -> None:
        if self.reply_tray is None:
            self.reply_tray = _EmojiTray(self.edit, self.reply_emoji)
            self.reply_layout.addWidget(self.reply_tray)
        self.reply_tray.toggle()

    def _check_comment(self, text: str) -> None:
        # QLineEdit counts UTF-16 units. The server counts Unicode code points.
        length = len(text.strip())
        self.send.setEnabled(0 < length <= MAX_COMMENT)
        self.comment_limit.setVisible(length > MAX_COMMENT)
        if length > MAX_COMMENT:
            self.comment_limit.setText(f"评论最多 {MAX_COMMENT} 个字，已超出 {length - MAX_COMMENT} 个字")

    def _toggle_reply(self) -> None:
        if self.reply_tray is not None:
            self.reply_tray.dismiss()
        self.reply.setVisible(self.reply.isHidden())
        if not self.reply.isHidden():
            self.edit.setFocus()
            self.board.scroll.ensureWidgetVisible(self.edit)

    def _submit(self) -> None:
        text = self.edit.text().strip()
        if text and len(text) <= MAX_COMMENT and self.board.pending_reply is None:
            if self.reply_tray is not None:
                self.reply_tray.dismiss()
            self.reply.setEnabled(False)
            self.board.pending_reply = self.mid
            self.board.commentClicked.emit(self.mid, text)

    def _delete(self) -> None:
        answer = QMessageBox.question(
            self, "删除动态", "删除这条动态及其点赞和评论？删除后无法恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.board.deleteClicked.emit(self.mid)


class Profile(QFrame):
    def __init__(self, board: MomentBoard) -> None:
        super().__init__()
        self.setObjectName("profile")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(1, 1, 1, 16)
        layout.setSpacing(0)
        banner = QLabel()
        banner.setFixedSize(264, 94)
        campus = QPixmap(str(CAMPUS))
        if not campus.isNull():
            banner.setPixmap(_rounded(campus, 264, 112, 17, cover=True).copy(0, 0, 264, 94))
        layout.addWidget(banner)
        row = QHBoxLayout()
        row.setContentsMargins(16, 9, 14, 0)
        row.addStretch()
        row.addWidget(_button("编辑资料", "outline", lambda: board.settingsClicked.emit(), 32))
        layout.addLayout(row)
        ring = QFrame(self)
        ring.setObjectName("portrait")
        ring.setGeometry(14, 63, 62, 62)
        self.avatar = AvatarWidget(56, ring)
        self.avatar.move(3, 3)
        info = QVBoxLayout()
        info.setContentsMargins(16, 4, 16, 0)
        info.setSpacing(3)
        self.name = _label("", "bold", elide=True)
        self.handle = _label("", elide=True)
        self.bio = _label("", "reply", wrap=True)
        info.addWidget(self.name)
        info.addWidget(self.handle)
        info.addWidget(self.bio)
        layout.addLayout(info)

    def populate(self, username: str, profile: dict[str, Any]) -> None:
        name = str(profile.get("display_name") or username)
        self.avatar.set_person(name, avatar=str(profile.get("avatar") or ""))
        self.name.setText(name)
        self.handle.setText("@" + username)
        bio = str(profile.get("bio") or "")
        self.bio.setVisible(bool(bio))
        self.bio.setText(bio)


class MomentBoard(QFrame):
    likeClicked = Signal(str)
    commentClicked = Signal(str, str)
    deleteClicked = Signal(str)
    backClicked = Signal()
    contactsClicked = Signal()
    settingsClicked = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("timeline")
        self.portraits = None
        self.colors = PALETTES["telegram_light"]
        self.pending_reply: str | None = None
        self._items: list[dict[str, Any]] = []
        self._identity = None
        self._posts: dict[str, Post] = {}
        self._gallery_keys: tuple[tuple[str, int], ...] = ()
        self._tab = 0
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addStretch()
        column = QFrame()
        column.setObjectName("momentColumn")
        column.setMaximumWidth(520)
        column.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Expanding)
        layout.addWidget(column, 100)
        feed = QVBoxLayout(column)
        feed.setContentsMargins(1, 0, 1, 0)
        feed.setSpacing(0)
        feed.addWidget(self._header())
        self.loading = _label("正在同步朋友圈…")
        self.loading.setAlignment(CENTER)
        self.loading.hide()
        feed.addWidget(self.loading, 1)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        host = QWidget()
        stream = QVBoxLayout(host)
        stream.setContentsMargins(0, 0, 0, 0)
        stream.setSpacing(0)
        self.composer = Composer()
        stream.addWidget(self.composer)
        self.posts = QVBoxLayout()
        self.posts.setSpacing(0)
        stream.addLayout(self.posts)
        self.empty = self._empty_state()
        stream.addWidget(self.empty)
        stream.addStretch()
        self.scroll.setWidget(host)
        feed.addWidget(self.scroll, 1)
        self.aside = self._sidebar()
        layout.addWidget(self.aside)
        layout.addStretch()
        self.apply_palette(self.colors)
        self.search.textChanged.connect(self._filter)
        self._filter()

    def _header(self) -> QFrame:
        frame = QFrame()
        frame.setObjectName("feedHeader")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        row = QHBoxLayout()
        row.setContentsMargins(16, 13, 16, 5)
        self.back_button = _tool("back", "返回消息", lambda: self.backClicked.emit())
        self.back_button.hide()
        row.addWidget(self.back_button)
        row.addWidget(_label("朋友圈", "headline"))
        row.addStretch()
        self.search = QLineEdit()
        self.search.setMaximumWidth(195)
        self.search.setFixedHeight(36)
        self.search.setPlaceholderText("搜索动态")
        self.search.setToolTip("搜索已加载的动态、昵称或用户名")
        self.search.setClearButtonEnabled(True)
        self.search_action = self.search.addAction(QIcon(), QLineEdit.ActionPosition.LeadingPosition)
        row.addWidget(self.search)
        layout.addLayout(row)
        self.tabs = []
        tabs = QHBoxLayout()
        tabs.setSpacing(0)
        for index, title in enumerate(("最新", "我的动态", "赞过")):
            tab = FeedTab(title, self, index)
            tabs.addWidget(tab, 1)
            self.tabs.append(tab)
        self.tabs[0].setChecked(True)
        layout.addLayout(tabs)
        return frame

    def _sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setFixedWidth(294)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(28, 22, 0, 12)
        layout.setSpacing(18)
        self.profile = Profile(self)
        layout.addWidget(self.profile)
        self.gallery = QWidget()
        photos = QVBoxLayout(self.gallery)
        photos.setContentsMargins(4, 4, 4, 0)
        photos.setSpacing(12)
        photos.addWidget(_label("最近图片", "bold"))
        self.thumbs = QHBoxLayout()
        self.thumbs.setSpacing(6)
        photos.addLayout(self.thumbs)
        self.gallery.hide()
        layout.addWidget(self.gallery)
        note = _label(NOTICE, "meta", wrap=True)
        note.setContentsMargins(6, 0, 6, 0)
        layout.addWidget(note)
        layout.addStretch()
        return sidebar

    def _empty_state(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(12, 54, 12, 34)
        layout.setSpacing(9)
        self.art = QLabel()
        self.art.setFixedSize(124, 82)
        self.empty_title = _label("", "headline")
        self.empty_hint = _label("")
        self.empty_button = _button("", "outline", self._empty_action, 32)
        layout.addWidget(self.art, alignment=CENTER)
        layout.addWidget(self.empty_title, alignment=CENTER)
        layout.addWidget(self.empty_hint, alignment=CENTER)
        layout.addSpacing(5)
        layout.addWidget(self.empty_button, alignment=CENTER)
        return widget

    def _illustrate(self, p: Palette) -> None:
        # 纸飞机和虚线轨迹
        pix = QPixmap(248, 164)
        pix.setDevicePixelRatio(2)
        pix.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pix)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(p.accent_soft))
        painter.drawEllipse(28, 3, 74, 74)
        painter.drawEllipse(6, 34, 7, 7)
        painter.drawEllipse(106, 54, 11, 11)
        painter.setPen(QPen(QColor(p.accent), 1.6, Qt.PenStyle.DashLine))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        trail = QPainterPath()
        trail.moveTo(4, 63)
        trail.cubicTo(28, 84, 44, 41, 28, 50)
        trail.cubicTo(14, 60, 48, 73, 60, 48)
        painter.drawPath(trail)
        icons.paint_icon(painter, "send", QRectF(44, 17, 44, 44), p.accent, 2)
        icons.paint_icon(painter, "plus", QRectF(98, 9, 16, 16), p.accent, 2)
        painter.end()
        self.art.setPixmap(pix)

    def apply_palette(self, palette: Palette) -> None:
        if self.colors == palette and self.styleSheet():
            return
        self.colors = palette
        self.setStyleSheet(timeline_style(palette))
        self.search_action.setIcon(icons.icon("search", palette.text_secondary, 19, self.devicePixelRatioF()))
        _glyph(self.back_button, "back", palette.text)
        self.composer.apply_palette(palette)
        self._illustrate(palette)
        for post in self._posts.values():
            post.apply_palette(palette)

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        wide = self.width() >= 846
        self.aside.setVisible(wide)
        self.composer.notice.setVisible(not wide)

    def focus_search(self) -> None:
        self.search.setFocus()
        self.search.selectAll()

    def set_context(self, username: str, profile: dict[str, Any]) -> None:
        identity = (username, profile.get("display_name"), profile.get("avatar"), profile.get("bio"))
        if self._identity == identity:
            return
        self._identity = identity
        self.profile.populate(username, profile)
        self.composer.avatar.set_person(
            str(profile.get("display_name") or username), avatar=str(profile.get("avatar") or "")
        )

    def set_loading(self, loading: bool) -> None:
        self.loading.setVisible(loading)
        self.scroll.setVisible(not loading)
        self.gallery.setVisible(not loading and bool(self._gallery_keys))

    def set_moments(self, moments: list[dict[str, Any]]) -> None:
        self.set_loading(False)
        if self._items == moments:
            return
        self._items = list(moments)
        ids = {str(item["id"]) for item in moments}
        for mid in self._posts.keys() - ids:
            old = self._posts.pop(mid)
            self.posts.removeWidget(old)
            old.hide()
            old.deleteLater()
        for index, item in enumerate(moments):
            mid = str(item["id"])
            if mid in self._posts:
                self._posts[mid].sync(item)
            else:
                self._posts[mid] = Post(self, item)
            post = self._posts[mid]
            if self.posts.indexOf(post) != index:
                self.posts.removeWidget(post)
                self.posts.insertWidget(index, post)
        self._gallery()
        self._filter(reset=False)

    def _gallery(self) -> None:
        photos = [self._posts[str(item["id"])] for item in self._items
                  if not self._posts[str(item["id"])].original.isNull()][:3]
        keys = tuple((post.mid, post.original.cacheKey()) for post in photos)
        if self._gallery_keys == keys:
            return
        self._gallery_keys = keys
        while self.thumbs.count():
            old = self.thumbs.takeAt(0).widget()
            if old is not None:
                old.hide()
                old.deleteLater()
        for post in photos:
            thumb = _button("", "thumbnail", lambda checked=False, mid=post.mid: self._locate(mid), 82)
            thumb.setFixedWidth(82)
            thumb.setAccessibleName("查看原动态")
            thumb.setToolTip("查看原动态")
            thumb.setIcon(QIcon(_rounded(post.original, 80, 80, 10, cover=True)))
            thumb.setIconSize(QSize(80, 80))
            self.thumbs.addWidget(thumb)
        self.gallery.setVisible(self.thumbs.count() > 0)
        self.thumbs.addStretch()

    def _locate(self, mid: str) -> None:
        self.search.clear()
        self._select(0)
        self.scroll.widget().layout().activate()
        self.scroll.ensureWidgetVisible(self._posts[mid].picture)

    def _select(self, index: int) -> None:
        self._tab = index
        self.tabs[index].setChecked(True)
        self._filter()

    def _filter(self, _text: str = "", *, reset: bool = True) -> None:
        query = self.search.text().strip().casefold()
        found = False
        for post in self._posts.values():
            item = post.item
            show = (self._tab == 0 or bool(item.get("mine" if self._tab == 1 else "liked")))
            if query:
                show = show and any(query in str(item.get(k) or "").casefold()
                                    for k in ("display_name", "author", "body"))
            post.setVisible(show)
            found |= show
        self.empty.setVisible(not found)
        self.composer.setVisible(not query and self._tab != 2)
        if not found:
            title, hint, action = (
                ("没有找到相关动态", "试试其他关键词或用户名", "清除搜索") if query else (
                    ("还没有动态", "分享今天的见闻，或看看好友的新鲜事。", "添加好友"),
                    ("写下第一条动态", "发一张照片，或记录此刻的想法。", "写动态"),
                    ("还没有赞过的动态", "点亮动态下方的爱心，就能在这里找到它。", "查看最新"),
                )[self._tab]
            )
            self.empty_title.setText(title)
            self.empty_hint.setText(hint)
            self.empty_button.setText(action)
        if reset:
            self.scroll.verticalScrollBar().setValue(0)

    def _empty_action(self) -> None:
        if self.search.text().strip():
            self.search.clear()
        elif self._tab == 0:
            self.contactsClicked.emit()
        elif self._tab == 1:
            self.scroll.verticalScrollBar().setValue(0)
            self.composer.body.setFocus()
        else:
            self._select(0)

    def finish(self, action: str, ok: bool, data: object) -> None:
        if action == "moment_post":
            self.composer.finish(ok)
            if ok:
                self.search.clear()
                self._select(0)
        elif action == "moment_comment":
            post = self._posts.get(self.pending_reply or "")
            self.pending_reply = None
            if post:
                post.reply.setEnabled(True)
                if ok and str(data) == post.mid:
                    post.edit.clear()
                    post.reply.hide()
