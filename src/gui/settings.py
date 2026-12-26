"""Settings fill the content area. Keep account drafts separate from local appearance."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QRectF, QSize, Qt, QThreadPool, Signal, Slot
from PySide6.QtGui import QColor, QIcon, QImage, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractButton, QBoxLayout, QButtonGroup, QDialog, QFileDialog, QFrame, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QTextEdit,
    QVBoxLayout, QWidget,
)

from src.gui.avatar_ui import DEFAULT_CROP, CropDialog, PreparePhoto
from src.gui.icons import icon, paint_icon
from src.gui.media import avatar_versions
from src.gui.releases import VERSION
from src.gui.settings_style import settings_style
from src.gui.theme import PALETTES, THEME_LABELS, THEME_ORDER, Palette
from src.gui.widgets import AVATAR_COLORS, AvatarWidget, ElideLabel, ToggleSwitch, ui_font
from src.social import MAX_BIO, MAX_DISPLAY_NAME

_CENTER = Qt.AlignmentFlag.AlignCenter


def _label(text: str, role: str = "detail", *, wrap: bool = False) -> QLabel:
    label = QLabel(text, objectName=role)
    label.setTextFormat(Qt.TextFormat.PlainText)
    if wrap:
        label.setWordWrap(True)
        label.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    return label


def _button(text: str, role: str, slot, height: int = 36) -> QPushButton:
    button = QPushButton(text, objectName=role)
    button.setFixedHeight(height)
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.clicked.connect(slot)
    return button


def _divider() -> QFrame:
    line = QFrame(objectName="divider")
    line.setFixedHeight(1)
    return line


class _Color(QAbstractButton):
    def __init__(self, index: int) -> None:
        super().__init__()
        self.color = QColor(AVATAR_COLORS[index])
        self.setAccessibleName("字母头像" + ("珊瑚红", "松绿", "蓝色", "湖蓝", "紫色", "靛蓝", "青色", "橙色")[index])
        self.setToolTip(self.accessibleName())
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(29, 32)
        self.setCheckable(True)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        selected = self.isChecked()
        if selected or self.hasFocus():
            painter.setPen(QPen(self.color, 1.6))
            painter.drawEllipse(QRectF(1, 2.5, 27, 27))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.color)
        size = 24 if self.underMouse() and not selected else 21
        painter.drawEllipse(QRectF((29 - size) / 2, (32 - size) / 2, size, size))
        if selected:
            paint_icon(painter, "check", QRectF(6, 7.5, 17, 17), "#FFFFFF", self.devicePixelRatioF())
        painter.end()


class _Theme(QAbstractButton):
    """Small native chat preview in the actual colours for each option."""

    def __init__(self, name: str) -> None:
        super().__init__()
        self.sample = PALETTES[name]
        self.palette_now = PALETTES["telegram_light"]
        self.setText(THEME_LABELS[name])
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(122)

    def paintEvent(self, event) -> None:
        p, sample = self.palette_now, self.sample
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        active = self.isChecked()
        accent = p.accent if active or self.hasFocus() or self.underMouse() else p.border
        painter.setPen(QPen(QColor(accent), 2 if active else 1))
        painter.setBrush(QColor(sample.bg_chat))
        frame = QRectF(2, 2, self.width() - 4, 82)
        painter.drawRoundedRect(frame, 12, 12)
        painter.setPen(Qt.PenStyle.NoPen)
        for mine, y in ((False, 19), (True, 46)):
            width = frame.width() * (.48 if mine else .39)
            left = frame.right() - width - 11 if mine else 13
            painter.setBrush(QColor(sample.bubble_out if mine else sample.bubble_in))
            painter.drawRoundedRect(QRectF(left, y, width, 18), 8, 8)
            tint = QColor(sample.text_out if mine else sample.text)
            tint.setAlpha(95)
            painter.setBrush(tint)
            painter.drawRoundedRect(QRectF(left + 7, y + 7, width - 14, 3), 1.5, 1.5)
        if active:
            painter.setBrush(QColor(accent))
            painter.drawEllipse(QRectF(self.width() - 27, 8, 19, 19))
            paint_icon(painter, "check", QRectF(self.width() - 25, 10, 15, 15), "#FFFFFF", self.devicePixelRatioF())
        painter.setFont(ui_font(14))
        painter.setPen(QColor(p.text))
        painter.drawText(QRectF(0, 86, self.width(), 32), _CENTER, self.text())
        painter.end()


class _Form(QFrame):
    """Mark changes locally. Only a server acknowledgement commits a section."""

    dirtyChanged = Signal(bool)

    def __init__(self, submit) -> None:
        super().__init__(objectName="settingsCard")
        self.saved: dict[str, Any] | None = None
        self.pending: dict[str, Any] | None = None
        self.dirty = False
        self.body = QWidget()
        self.fields = QVBoxLayout(self.body)
        self.fields.setContentsMargins(0, 0, 0, 0)
        self.fields.setSpacing(12)
        wrap = QVBoxLayout(self)
        wrap.setContentsMargins(22, 22, 22, 20)
        wrap.setSpacing(16)
        wrap.addWidget(self.body)
        wrap.addWidget(_divider())
        buttons = QHBoxLayout()
        self.status = _label("", "hint", wrap=True)
        self.undo = _button("撤销修改", "quiet", self.reset, 38)
        self.submit = _button("保存修改", "commit", submit, 38)
        buttons.addWidget(self.status, 1)
        buttons.addWidget(self.undo)
        buttons.addWidget(self.submit)
        wrap.addLayout(buttons)
        self.undo.hide()
        self.submit.setEnabled(False)
        self.body.setEnabled(False)
        self.note("正在读取设置…")

    def note(self, message: str, role: str = "hint") -> None:
        if self.status.objectName() != role:
            self.status.setObjectName(role)
            self.status.style().unpolish(self.status)
            self.status.style().polish(self.status)
        self.status.setText(message)

    def update_form(self) -> None:
        if self.pending is not None:
            return
        dirty = self.saved is not None and self.values() != self.saved
        if dirty != self.dirty:
            self.dirty = dirty
            self.dirtyChanged.emit(dirty)
        self.undo.setVisible(self.dirty)
        error = self.problem()
        self.submit.setEnabled(self.dirty and not error)
        if self.saved is not None:
            self.note(error or ("尚未保存" if self.dirty else ""), "issue" if error else "hint")

    def sync(self, data: dict[str, Any]) -> None:
        if not data or self.pending is not None:
            return
        incoming = self.normalize(data)
        if self.saved == incoming:
            return
        previous, self.saved = self.saved, incoming
        self.body.setEnabled(True)
        if not self.dirty or previous is None:
            self.reset()
        else:
            self.merge_changes(previous, incoming)
            self.update_form()
            if self.dirty:
                self.note("设置有更新，已保留你的修改。")

    def merge_changes(self, previous: dict[str, Any], incoming: dict[str, Any]) -> None:
        """Bring in remote changes only for fields that haven't been edited."""
        draft = self.values()
        merged = {k: draft[k] if draft[k] != previous[k] else v for k, v in incoming.items()}
        if merged != draft:
            self.restore(merged)

    def reset(self) -> None:
        if self.saved is not None and self.pending is None:
            self.restore(self.saved)
            self.update_form()

    def begin(self) -> dict[str, Any] | None:
        if not self.submit.isEnabled() or self.pending is not None:
            return None
        self.pending = self.values()
        self.body.setEnabled(False)
        self.undo.hide()
        self.submit.setEnabled(False)
        self.submit.setText("保存中…")
        self.note("")
        return self.pending

    def finish(self, ok: bool, result: object) -> None:
        if self.pending is None:
            return
        sent, self.pending = self.pending, None
        self.body.setEnabled(True)
        self.submit.setText("保存修改")
        if ok:
            self.saved = self.normalize(result if isinstance(result, dict) and result else sent)
            self.reset()
            self.note("已保存", "saved")
        else:
            self.update_form()
            self.note(str(result or "保存失败，请重试。"), "issue")

    def problem(self) -> str:
        return ""

    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    def values(self) -> dict[str, Any]:
        raise NotImplementedError

    def restore(self, data: dict[str, Any]) -> None:
        raise NotImplementedError


class _Profile(_Form):
    def __init__(self, username: str, submit) -> None:
        super().__init__(submit)
        self.username = username
        self.token = ""
        self.portrait = ""
        self.hd_supported = False
        self.photo = QImage()
        self.crop = DEFAULT_CROP
        self.task: PreparePhoto | None = None
        self.palette_now = PALETTES["telegram_light"]
        self._restoring = False
        top = QHBoxLayout()
        top.setSpacing(14)
        self.avatar = AvatarWidget(78)
        top.addWidget(self.avatar)
        person = QVBoxLayout()
        person.setSpacing(2)
        self.name = ElideLabel()
        self.name.setObjectName("profileName")
        self.name.setTextFormat(Qt.TextFormat.PlainText)
        person.addStretch()
        person.addWidget(self.name)
        person.addWidget(_label("@" + username))
        person.addStretch()
        top.addLayout(person, 1)
        self.fields.addLayout(top)
        controls = QHBoxLayout()
        controls.setSpacing(4)
        self.pick = _button("更换头像", "photoChoice", self._pick_avatar, 34)
        self.reframe = _button("调整裁剪", "quiet", self._adjust, 34)
        self.revert = _button("恢复默认", "quiet", self._default, 34)
        for button in (self.pick, self.reframe, self.revert):
            controls.addWidget(button)
        controls.addStretch()
        self.fields.addLayout(controls)
        self.photo_hint = _label("", "hint", wrap=True)
        self.photo_hint.hide()
        self.fields.addWidget(self.photo_hint)
        self.swatches = QWidget()
        colors = QHBoxLayout(self.swatches)
        colors.setContentsMargins(0, 0, 0, 0)
        colors.setSpacing(4)
        self.presets = []
        for index in range(len(AVATAR_COLORS)):
            swatch = _Color(index)
            swatch.clicked.connect(lambda checked=False, i=index: self._use(f"preset:{i}"))
            self.presets.append(swatch)
            colors.addWidget(swatch)
        colors.addStretch()
        self.fields.addWidget(self.swatches)
        self.fields.addWidget(_divider())
        self.name_edit = QLineEdit(objectName="nickname")
        self.name_edit.setPlaceholderText(username)
        self.name_edit.setFixedHeight(42)
        self.name_count = self._field("昵称", self.name_edit)
        self.bio_edit = QTextEdit(objectName="aboutMe")
        self.bio_edit.setPlaceholderText("写一句介绍自己的话")
        self.bio_edit.setAcceptRichText(False)
        self.bio_edit.setTabChangesFocus(True)
        self.bio_edit.setFixedHeight(92)
        self.bio_edit.document().setDocumentMargin(0)
        self.bio_count = self._field("个人简介", self.bio_edit)
        self.name_edit.textChanged.connect(self._edited)
        self.bio_edit.textChanged.connect(self._edited)
        self._use("")

    def _field(self, title: str, edit: QWidget) -> QLabel:
        heading = QHBoxLayout()
        heading.addWidget(_label(title, "field"))
        count = _label("", "count")
        heading.addStretch()
        heading.addWidget(count)
        edit.setAccessibleName(title)
        self.fields.addLayout(heading)
        self.fields.addWidget(edit)
        return count

    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        return {"display_name": str(data.get("display_name") or self.username),
                "bio": str(data.get("bio") or ""), "avatar": str(data.get("avatar") or ""),
                "avatar_hd": str(data.get("avatar_hd") or "")}

    def values(self) -> dict[str, Any]:
        return self.normalize({"display_name": self.name_edit.text().strip(),
                               "bio": self.bio_edit.toPlainText().strip(), "avatar": self.token,
                               "avatar_hd": self.portrait})

    def sync(self, data: dict[str, Any]) -> None:
        if data:
            self.hd_supported = bool(data.get("avatar_hd_supported"))
        super().sync(data)

    def merge_changes(self, previous: dict[str, Any], incoming: dict[str, Any]) -> None:
        # Thumbnail and portrait always belong to the same crop.
        if self.token != previous["avatar"] or self.portrait != previous["avatar_hd"]:
            incoming = {**incoming, "avatar": self.token, "avatar_hd": self.portrait}
        super().merge_changes(previous, incoming)

    def restore(self, data: dict[str, Any]) -> None:
        self._restoring = True
        if self.name_edit.text() != data["display_name"]:
            self.name_edit.setText(data["display_name"])
        if self.bio_edit.toPlainText() != data["bio"]:
            self.bio_edit.setPlainText(data["bio"])
        self._restoring = False
        if (self.saved and self.token == data["avatar"] and self.portrait == data["avatar_hd"]
                and (self.token != self.saved["avatar"] or self.portrait != self.saved["avatar_hd"])):
            self._edited()
        else:
            self._use(data["avatar"], data["avatar_hd"])

    def problem(self) -> str:
        if len(self.name_edit.text().strip()) > MAX_DISPLAY_NAME:
            return f"昵称最多 {MAX_DISPLAY_NAME} 个字"
        if len(self.bio_edit.toPlainText().strip()) > MAX_BIO:
            return f"简介最多 {MAX_BIO} 个字"
        return ""

    def _edited(self) -> None:
        if self._restoring:
            return
        values = self.values()
        self.name.setText(values["display_name"])
        self.avatar.set_person(values["display_name"], avatar=self.portrait or self.token)
        self.name_count.setText(f"{len(self.name_edit.text().strip())} / {MAX_DISPLAY_NAME}")
        self.bio_count.setText(f"{len(values['bio'])} / {MAX_BIO}")
        self.update_form()
        if self.task is not None:
            self.submit.setEnabled(False)
            self.undo.setEnabled(False)

    def _use(self, token: str, portrait: str = "", photo: QImage | None = None,
             crop: tuple[float, float, float] = DEFAULT_CROP) -> None:
        self.token = token
        self.portrait = portrait
        self.photo = photo if photo is not None else QImage()
        self.crop = crop
        self.reframe.setVisible(not self.photo.isNull())
        self.revert.setVisible(bool(token))
        self.swatches.setVisible(not token.startswith("jpeg:"))
        for index, swatch in enumerate(self.presets):
            swatch.setChecked(token == f"preset:{index}")
        self._photo_note()
        self._edited()

    def _photo_note(self, error: str = "") -> None:
        note = error
        if not note and not self.photo.isNull():
            note = ("保存后，好友可以查看裁剪后的高清头像。" if self.hd_supported else
                    "本机保留高清头像，当前服务器仅同步缩略图。")
        elif not note and self.token.startswith("jpeg:") and not self.portrait:
            note = "这张头像只有缩略图。重新选择原图可以提高清晰度。"
        self.photo_hint.setText(note)
        self.photo_hint.setVisible(bool(note))

    def _default(self) -> None:
        self._use("")

    def _pick_avatar(self) -> None:
        if self.task is not None:
            return
        path, _ = QFileDialog.getOpenFileName(self, "选择头像", "", "图片 (*.jpg *.jpeg *.png *.webp *.bmp)")
        if not path:
            return
        self.task = PreparePhoto(path)
        self.task.result.ready.connect(self._prepared, Qt.ConnectionType.QueuedConnection)
        for button in (self.pick, self.reframe, self.revert, self.swatches, self.submit, self.undo):
            button.setEnabled(False)
        self.photo_hint.setText("正在处理图片…")
        self.photo_hint.show()
        QThreadPool.globalInstance().start(self.task)

    @Slot(QImage, str)
    def _prepared(self, photo: QImage, error: str) -> None:
        self.task = None
        for button in (self.pick, self.reframe, self.revert, self.swatches, self.undo):
            button.setEnabled(True)
        self._photo_note(error)
        self.update_form()
        if not error:
            self._crop_photo(photo, DEFAULT_CROP)

    def _adjust(self) -> None:
        self._crop_photo(self.photo, self.crop)

    def _crop_photo(self, photo: QImage, crop: tuple[float, float, float]) -> None:
        editor = CropDialog(self, photo, crop, self.palette_now)
        if editor.exec() == QDialog.DialogCode.Accepted:
            selected = editor.selection()
            try:
                token, portrait = avatar_versions(photo, selected)
            except ValueError as exc:
                self._photo_note(str(exc))
            else:
                self._use(token, portrait, photo, selected)
        editor.deleteLater()

    def apply_palette(self, p: Palette) -> None:
        self.palette_now = p
        ink = "#087947" if p.name == "wechat" else p.accent
        self.pick.setIcon(icon("camera", ink, 17, self.devicePixelRatioF()))
        self.reframe.setIcon(icon("crop", p.text_secondary, 15, self.devicePixelRatioF()))


def _toggle(layout: QVBoxLayout, title: str, help_text: str) -> ToggleSwitch:
    row = QHBoxLayout()
    row.setSpacing(18)
    text = QVBoxLayout()
    text.setSpacing(4)
    text.addWidget(_label(title, "field"))
    text.addWidget(_label(help_text, wrap=True))
    row.addLayout(text, 1)
    switch = ToggleSwitch()
    switch.setAccessibleName(title)
    switch.setAccessibleDescription(help_text)
    row.addWidget(switch)
    layout.addLayout(row)
    return switch


class _Privacy(_Form):
    scopes = {"friends": "全部动态", "three_days": "最近三天", "none": "不展示"}

    def __init__(self, submit) -> None:
        super().__init__(submit)
        self.fields.setSpacing(18)
        self.switches = {}
        for key, title, help_text in (
            ("require_approval", "好友验证", "添加我为好友需要先得到我的同意"),
            ("show_online", "显示在线状态", "允许好友看到我是否在线"),
            ("searchable", "允许搜索我的账号", "其他人可以通过账号找到我"),
        ):
            switch = _toggle(self.fields, title, help_text)
            switch.setChecked(True)
            switch.toggled.connect(lambda _: self.update_form())
            self.switches[key] = switch
            self.fields.addWidget(_divider())
        self.fields.addWidget(_label("好友可查看的朋友圈", "field"))
        self.group = QButtonGroup(self)
        self.choices = {}
        row = QHBoxLayout()
        for key, text in self.scopes.items():
            option = _button(text, "scope", lambda: self.update_form())
            option.setCheckable(True)
            self.group.addButton(option)
            self.choices[key] = option
            row.addWidget(option, 1)
        self.choices["friends"].setChecked(True)
        self.fields.addLayout(row)
        self.fields.addWidget(_label("单条动态设为「仅自己」时，好友始终看不到。", wrap=True))

    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        fields = {key: bool(data.get(key, True)) for key in self.switches}
        scope = str(data.get("moments_visibility") or "friends")
        return {**fields, "moments_visibility": scope if scope in self.scopes else "none"}

    def values(self) -> dict[str, Any]:
        fields = {key: button.isChecked() for key, button in self.switches.items()}
        selected = next(key for key, button in self.choices.items() if button.isChecked())
        return {**fields, "moments_visibility": selected}

    def restore(self, data: dict[str, Any]) -> None:
        for key, switch in self.switches.items():
            switch.setChecked(data[key])
        self.choices[data["moments_visibility"]].setChecked(True)


class SettingsPage(QFrame):
    backClicked = Signal()
    themeRequested = Signal(str)
    profileSaved = Signal(object)
    privacySaved = Signal(object)
    sections = (("个人资料", "person"), ("隐私", "lock"), ("外观", "appearance"))

    def __init__(self, username: str, reduce_motion: bool) -> None:
        super().__init__(objectName="preferences")
        self._compact = None
        self._palette = None
        self._theme = None
        self.outer = QBoxLayout(QBoxLayout.Direction.LeftToRight, self)
        self.outer.setContentsMargins(0, 0, 0, 0)
        self.outer.setSpacing(0)
        self.nav = QFrame(objectName="settingsNav")
        self.nav_layout = QVBoxLayout(self.nav)
        self.nav_layout.setSpacing(12)
        self.header = QHBoxLayout()
        self.back = _button("", "backSettings", lambda: self.backClicked.emit(), 32)
        self.back.setFixedWidth(32)
        self.back.setToolTip("返回")
        self.back.setAccessibleName("返回")
        self.header.addWidget(self.back)
        self.header.addWidget(_label("设置", "settingsTitle"))
        self.header.addStretch()
        self.nav_layout.addLayout(self.header)
        self.options = QBoxLayout(QBoxLayout.Direction.TopToBottom)
        self.options.setSpacing(6)
        self.links = []
        for index, (title, _) in enumerate(self.sections):
            button = _button(title, "navChoice", lambda checked=False, i=index: self.select(i), 46)
            button.setIconSize(QSize(20, 20))
            button.setCheckable(True)
            button.setAutoExclusive(True)
            self.options.addWidget(button, 1)
            self.links.append(button)
        self.nav_layout.addLayout(self.options)
        self.nav_layout.addStretch()
        self.about = QHBoxLayout()
        self.version = _label("ECNUchat  " + VERSION, "count")
        self.update_button = QPushButton("检查更新", objectName="checkVersion")
        self.update_button.setFixedHeight(30)
        self.update_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.about.addWidget(self.version)
        self.about.addStretch()
        self.about.addWidget(self.update_button)
        self.nav_layout.addLayout(self.about)
        self.outer.addWidget(self.nav)

        self.stack = QStackedWidget()
        self.outer.addWidget(self.stack, 1)
        self.profile = _Profile(username, self._save_profile)
        self.privacy = _Privacy(self._save_privacy)
        self.profile.dirtyChanged.connect(lambda _: self._label_tab(0))
        self.privacy.dirtyChanged.connect(lambda _: self._label_tab(1))
        self._pages = []
        self._headings = []
        for (title, _), form in zip(self.sections, (self.profile, self.privacy, self._appearance(reduce_motion))):
            self._add_page(title, form)
        self.select(0)
        self._arrange(False)

    def _appearance(self, reduce_motion: bool) -> QWidget:
        page = QFrame(objectName="settingsCard")
        fields = QVBoxLayout(page)
        fields.setContentsMargins(22, 22, 22, 24)
        fields.setSpacing(18)
        fields.addWidget(_label("选择主题", "field"))
        choices = QHBoxLayout()
        choices.setSpacing(10)
        self.theme_buttons = {}
        for name in THEME_ORDER:
            button = _Theme(name)
            button.setAutoExclusive(True)
            button.clicked.connect(lambda checked=False, key=name: self.themeRequested.emit(key))
            choices.addWidget(button, 1)
            self.theme_buttons[name] = button
        fields.addLayout(choices)
        fields.addWidget(_divider())
        self.motion_switch = _toggle(fields, "减少动态效果", "减少主题切换和消息滚动时的动画")
        self.motion_switch.setChecked(reduce_motion)
        fields.addWidget(_label("外观更改会立即保存在这台设备上。", wrap=True))
        return page

    def _add_page(self, title: str, form: QWidget) -> None:
        scroll = QScrollArea(objectName="settingsScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        canvas = QWidget(objectName="settingsCanvas")
        wrap = QHBoxLayout(canvas)
        wrap.setSpacing(0)
        wrap.addStretch()
        content = QWidget()
        content.setMaximumWidth(584)
        area = QVBoxLayout(content)
        area.setContentsMargins(0, 0, 0, 0)
        area.setSpacing(18)
        title_label = _label(title, "settingsTitle")
        self._headings.append(title_label)
        area.addWidget(title_label)
        area.addWidget(form)
        area.addStretch()
        wrap.addWidget(content, 100)
        wrap.addStretch()
        self._pages.append(wrap)
        scroll.setWidget(canvas)
        self.stack.addWidget(scroll)

    def select(self, index: int) -> None:
        self.links[index].setChecked(True)
        self.stack.setCurrentIndex(index)

    def _label_tab(self, index: int) -> None:
        title = self.sections[index][0]
        form = (self.profile, self.privacy, None)[index]
        dirty = bool(form and form.dirty)
        prefix = "" if self._compact else "  "
        self.links[index].setText(prefix + title + (" ·" if dirty else ""))
        self.links[index].setAccessibleName(title + ("，尚未保存" if dirty else ""))

    def _arrange(self, compact: bool) -> None:
        if compact == self._compact:
            return
        self._compact = compact
        self.setProperty("compact", compact)
        self.nav.setMinimumWidth(0 if compact else 228)
        self.nav.setMaximumWidth(16777215 if compact else 228)
        self.nav.setSizePolicy(QSizePolicy.Policy.Preferred,
                               QSizePolicy.Policy.Maximum if compact else QSizePolicy.Policy.Expanding)
        self.nav_layout.setContentsMargins(*((14, 10, 14, 12) if compact else (14, 23, 14, 16)))
        self.outer.setDirection(QBoxLayout.Direction.TopToBottom if compact else QBoxLayout.Direction.LeftToRight)
        self.options.setDirection(QBoxLayout.Direction.LeftToRight if compact else QBoxLayout.Direction.TopToBottom)
        for i, button in enumerate(self.links):
            button.setObjectName("tabChoice" if compact else "navChoice")
            button.setFixedHeight(36 if compact else 46)
            self._label_tab(i)
            self._headings[i].setVisible(not compact)
            self._pages[i].setContentsMargins(*((12, 14, 12, 16) if compact else (32, 30, 32, 30)))
        if compact:
            self.header.addWidget(self.update_button)
        else:
            self.about.addWidget(self.update_button)
        self.version.setVisible(not compact)
        if self._palette is not None:
            self._restyle()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._arrange(event.size().width() < 708)

    def apply_palette(self, palette: Palette, theme: str) -> None:
        if self._palette == palette and self._theme == theme:
            return
        self._palette, self._theme = palette, theme
        for name, button in self.theme_buttons.items():
            button.setChecked(name == theme)
            button.palette_now = palette
            button.update()
        for switch in (self.motion_switch, *self.privacy.switches.values()):
            switch.apply_palette(palette)
        self.profile.apply_palette(palette)
        self._restyle()

    def _restyle(self) -> None:
        p = self._palette
        self.setStyleSheet(settings_style(p))
        ratio = self.devicePixelRatioF()
        self.back.setIcon(icon("back", p.text, 18, ratio))
        for (_, symbol), button in zip(self.sections, self.links):
            button.setIcon(icon(symbol, p.text, 19, ratio) if not self._compact else QIcon())

    def _save_profile(self) -> None:
        data = self.profile.begin()
        if data:
            payload = dict(data)
            if self.profile.photo.isNull() or not data["avatar_hd"]:
                payload.pop("avatar_hd")
            self.profileSaved.emit(payload)

    def _save_privacy(self) -> None:
        data = self.privacy.begin()
        if data:
            self.privacySaved.emit(data)

    def finish(self, action: str, ok: bool, result: object) -> None:
        form = self.profile if action == "profile_set" else self.privacy
        form.finish(ok, result)

    def sync(self, snapshot: dict[str, Any]) -> None:
        self.profile.sync(snapshot.get("profile") or {})
        self.privacy.sync(snapshot.get("privacy") or {})
