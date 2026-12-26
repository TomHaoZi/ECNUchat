"""Qt-only onboarding. The operating system stores a device key, never a shared password."""
from __future__ import annotations

from pathlib import Path
import re

from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtWidgets import (
    QApplication, QBoxLayout, QComboBox, QDialog, QHBoxLayout, QLabel, QLineEdit,
    QProgressBar, QPushButton, QVBoxLayout, QWidget,
)
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src import PROJECT_NAME
from src.desktop_profile import Profiles
from src.application.config import ConnectionConfig
from src.gui.icons import icon
from src.gui.theme import stylesheet
from src.shared.wire import ProtocolError, validate_username

MARK = Path(__file__).resolve().parents[2] / "prospectus" / "logo-mark.png"
CAMPUS = Path(__file__).with_name("assets") / "ecnu-science-building.png"


class CampusBackdrop(QWidget):
    """Keep the two Science Building towers in view as the window changes shape."""
    def __init__(self):
        super().__init__()
        self.art = QPixmap(str(CAMPUS))
        self.setAccessibleName("华东师范大学理科大楼与丽娃河")
        row = QHBoxLayout(self)
        row.setSpacing(11)
        brand = QLabel()
        brand.setPixmap(QIcon(str(MARK)).pixmap(38, 38))
        row.addWidget(brand, alignment=Qt.AlignmentFlag.AlignTop)
        text = QLabel("ECNUchat")
        text.setFixedHeight(38)
        text.setObjectName("wordmark")
        row.addWidget(text, 1, Qt.AlignmentFlag.AlignTop)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Move the name below the leaves when the side panel is narrow.
        narrow = self.width() < 460 and self.height() > self.width()
        self.layout().setContentsMargins(20 if narrow else 32, 42 if narrow else 30, 20, 0)

    def source_rect(self) -> QRectF:
        """Crop in source pixels, leaving sky for the wordmark above the roofs."""
        if self.art.isNull() or self.size().isEmpty():
            return QRectF()
        w, h = self.art.width(), self.art.height()
        scale = min(w / self.width(), h / self.height())
        sw, sh = min(w, self.width() * scale), min(h, self.height() * scale)
        # Frame the towers just right of centre and keep the plane's wings intact.
        left = (w - sw) * .58
        if sw >= .70 * w:
            left = max(left, .94 * w - sw)
        else:
            left = min(left, .815 * w - sw)
        # Leave sky above the roofs, with the podium at 64% of the image.
        top = max(.64 * h - sh, min(.14 * h, (h - sh) * .35))
        return QRectF(left, top, sw, sh)

    def paintEvent(self, event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.drawPixmap(QRectF(self.rect()), self.art, self.source_rect())


class LoginDialog(QDialog):
    connectRequested = Signal(object)
    importRequested = Signal()

    def __init__(self, profiles: Profiles | None = None, device: Ed25519PrivateKey | None = None):
        super().__init__()
        self.profiles = profiles
        self.device = device
        self.names = profiles.accounts() if profiles else []
        self.setWindowTitle(f"ECNUchat  ·  {PROJECT_NAME}")
        self.setWindowIcon(QIcon(str(MARK)))
        self.setMinimumSize(366, 524)
        area = self.screen().availableGeometry()
        self.resize(min(984, area.width() - 40), min(626, area.height() - 60))
        self.setStyleSheet(stylesheet("telegram_light") + """
            QDialog { background:#FFFFFF; }
            QLabel#wordmark { color:#133358; font-weight:700; font-size:21px; }
            QLabel#caption { color:#102644; font-weight:700; font-size:27px; }
            QLabel#notice { color:#62768c; font-size:13px; }
            QLabel#lead { color:#596f86; font-size:14px; }
            QLineEdit, QComboBox {
                background:#f7f9fc; color:#142942; border:1px solid #dbe4ee;
                border-radius:10px; padding:5px 11px; font-size:14px;
                placeholder-text-color:#728499; selection-background-color:#2470df; }
            QLineEdit:focus, QComboBox:focus { background:#fafdff; border:1px solid #3580e7; }
            QComboBox::drop-down { border:0; width:30px; }
            QComboBox QAbstractItemView { background:white; border:1px solid #d9e2ee;
                selection-background-color:#ebf3ff; selection-color:#1057b9; }
            QLineEdit QToolButton { background:transparent; border:none; }
            QPushButton#primary { background:#2566dc; color:#fff; border-radius:10px;
                font-weight:600; font-size:15px; }
            QPushButton#primary:hover { background:#1654c6; }
            QPushButton#primary:pressed { background:#1446a0; }
            QPushButton#primary:disabled { background:#b0c9ed; color:#f5f9ff; }
            QPushButton#textlink { background: transparent; color:#1b5fc8; padding:3px 0;
                font-size:14px; border:none; }
            QPushButton#textlink:hover { background:#edf4ff; }
            QPushButton:focus { border:2px solid #93bafe; }
            QProgressBar { border:none; background:#e7f0fb; }
            QProgressBar::chunk { background:#377de6; }
        """)
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.illustration = CampusBackdrop()
        root.addWidget(self.illustration, 1)
        form = QWidget()
        form.setMinimumWidth(366)
        root.addWidget(form, 1)
        frame = QVBoxLayout(form)
        frame.setContentsMargins(20, 12, 20, 12)
        panel = QWidget()
        panel.setFixedWidth(320)
        body = QVBoxLayout(panel)
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(12)
        center = Qt.AlignmentFlag.AlignCenter

        def label(text, style):
            w = QLabel(text)
            w.setObjectName(style)
            w.setTextFormat(Qt.TextFormat.PlainText)
            w.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            w.setWordWrap(True)
            body.addWidget(w)
            return w

        def edit(caption, secret=False, glyph="lock"):
            w = QLineEdit()
            w.setPlaceholderText(caption)
            w.setAccessibleName(caption)
            w.setFixedHeight(44)
            prefix = w.addAction(icon(glyph, "#70839c", 17, self.devicePixelRatioF()),
                                 QLineEdit.ActionPosition.LeadingPosition)
            prefix.setEnabled(False)
            if secret:
                w.setEchoMode(QLineEdit.EchoMode.Password)
            body.addWidget(w)
            return w

        def button(text, primary=False):
            w = QPushButton(text)
            w.setObjectName("primary" if primary else "textlink")
            w.setCursor(Qt.CursorShape.PointingHandCursor)
            w.setAutoDefault(False)
            w.setFixedHeight(46 if primary else 30)
            return w

        self.brand = label("ECNUchat", "wordmark")
        self.brand.hide()
        self.caption = label("", "caption")
        self.lead = label("", "lead")
        body.addSpacing(12)
        self.accounts = QComboBox()
        self.accounts.setAccessibleName("选择本机账号")
        for name in self.names:
            self.accounts.addItem(icon("person", "#465e7a", 18, self.devicePixelRatioF()), name)
        if len(self.names) > 1:
            self.accounts.setToolTip("选择其他本机账号")
            self.accounts.setStyleSheet("QComboBox::down-arrow { width: 0; height: 0; "
                                        "border-left: 5px solid transparent; border-right: 5px solid transparent; "
                                        "border-top: 6px solid #667b96; }")
        self.accounts.setFixedHeight(44)
        body.addWidget(self.accounts)
        self.username = edit("用户名", glyph="person")
        self.username.setMaxLength(20)
        self.password = edit("本机口令", True)
        self.confirm = edit("再次输入本机口令", True)
        self.code = edit("24 位单次授权码", True, "key")
        self.password.setMaxLength(128)
        self.confirm.setMaxLength(128)
        self.code.setMaxLength(48)
        self.show_password = self.password.addAction(icon("eye", "#5e768e", 18, self.devicePixelRatioF()),
                                                     QLineEdit.ActionPosition.TrailingPosition)
        self.show_password.setCheckable(True)
        self.show_password.setToolTip("显示口令")
        self.show_password.toggled.connect(self._toggle_password)
        body.addSpacing(5)
        self.connect_button = button("", True)
        body.addWidget(self.connect_button)
        self.import_service = button("选择连接文件", True)
        body.addWidget(self.import_service)
        links = QHBoxLayout()
        self.add_account = button("添加账号")
        self.copy_device = button("复制设备标识")
        self.update_button = button("检查更新")
        links.addWidget(self.add_account)
        links.addWidget(self.copy_device)
        links.addWidget(self.update_button)
        body.addLayout(links)
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(3)
        self.progress.hide()
        body.addWidget(self.progress)
        self.status = label("", "notice")
        self.status.setMinimumHeight(42)
        self.status.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)
        frame.addWidget(panel, alignment=center)
        self.import_service.clicked.connect(self.importRequested)
        self.connect_button.clicked.connect(self._submit)
        self.add_account.clicked.connect(lambda: self._mode(not self.creating))
        self.copy_device.clicked.connect(self._copy_device)
        self.username.returnPressed.connect(self.password.setFocus)
        self.password.returnPressed.connect(lambda: self.confirm.setFocus() if self.creating else self._submit())
        self.confirm.returnPressed.connect(lambda: self.code.setFocus() if self.names else self._submit())
        self.code.returnPressed.connect(self._submit)
        self.accounts.currentIndexChanged.connect(lambda: self.password.clear())
        self._mode(not self.names)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        w, h = self.width(), self.height()
        # Preserve the full form, including the extra-account authorization field.
        header = min(h - self.minimumHeight(), w * 4 // 5)
        stacked = h >= 1.2 * w and header >= max(290, .6 * w)
        show_art = (w >= 760 or stacked) and not self.illustration.art.isNull()
        direction = QBoxLayout.Direction
        self.layout().setDirection(direction.TopToBottom if stacked else direction.LeftToRight)
        self.illustration.setMaximumSize(w if stacked else h * 5 // 4, header if stacked else h)
        self.illustration.setVisible(show_art)
        self.brand.setVisible(not show_art and h >= 570)

    def _toggle_password(self, visible):
        self.show_password.setIcon(icon("eye-off" if visible else "eye", "#5e768e", 18, self.devicePixelRatioF()))
        self.show_password.setToolTip("隐藏口令" if visible else "显示口令")
        for field in (self.password, self.confirm):
            field.setEchoMode(QLineEdit.EchoMode.Normal if visible else QLineEdit.EchoMode.Password)

    def _mode(self, creating):
        self.creating = creating
        ready = self.profiles is not None and self.device is not None
        for field in (self.password, self.confirm, self.code, self.username):
            field.clear()
        self.show_password.setChecked(False)
        self.import_service.setVisible(not ready)
        self.accounts.setVisible(ready and not creating)
        self.username.setVisible(ready and creating)
        self.password.setVisible(ready)
        self.confirm.setVisible(ready and creating)
        self.code.setVisible(ready and creating and bool(self.names))
        self.show_password.setVisible(ready)
        self.connect_button.setVisible(ready)
        self.connect_button.setEnabled(ready)
        self.add_account.setVisible(ready and bool(self.names))
        self.copy_device.setVisible(ready and creating and bool(self.names))
        self.add_account.setText("返回登录" if creating else "添加账号")
        self.connect_button.setText("创建账号" if creating else "登录")
        self.password.setPlaceholderText("设置本机口令，至少 8 位" if creating else "输入本机口令")
        self.status.setStyleSheet("")
        if not ready:
            self.caption.setText("连接 ECNUchat")
            self.lead.setText("选择管理员发给你的 .ecnuchat 连接文件。")
            self.status.setText("核对地址和证书指纹后确认。\n这台电脑只需导入一次。")
        elif creating and self.names:
            self.caption.setText("添加账号")
            self.lead.setText("请先将设备标识和新用户名发给管理员。")
            self.status.setText("授权码仅供这台电脑和指定用户名使用，15 分钟内有效。")
        elif creating:
            self.caption.setText("创建账号")
            self.lead.setText("用户名可用 3–20 位字母、数字或下划线。")
            self.status.setText("账号将与本机绑定。请妥善保管口令和设备密钥，丢失后无法恢复账号。")
        else:
            self.caption.setText("欢迎回来")
            self.lead.setText("使用本机口令解锁你的聊天。")
            self.status.setText("口令只在本机使用。")
        (self.username if creating else self.password).setFocus()

    def _copy_device(self):
        if self.profiles is not None:
            QApplication.clipboard().setText(self.profiles.device)
            self.status.setText("已复制设备标识。请同时告知管理员新用户名。")

    def _submit(self):
        if not self.connect_button.isEnabled() or not self.profiles or not self.device:
            return
        name = self.username.text().strip() if self.creating else self.accounts.currentText()
        try:
            validate_username(name)
        except ProtocolError as exc:
            return self.set_error(str(exc))
        password = self.password.text()
        if not password:
            return self.set_error("请输入本机口令")
        code = ""
        if self.creating:
            if name in self.names:
                return self.set_error("此账号已在本机，请返回登录")
            if len(password) < 8 or not password.strip():
                return self.set_error("请设置至少 8 位的本机口令")
            if password != self.confirm.text():
                return self.set_error("两次输入的口令不一致")
            if self.names:
                code = self.code.text().strip().upper().replace("-", "").replace(" ", "")
                if not re.fullmatch("[A-Z2-7]{24}", code):
                    return self.set_error("请输入管理员提供的 24 位授权码")
        elif not self.profiles.db(name).is_file():
            return self.set_error("找不到原账号密钥，已停止登录。请保留本机数据。")
        self.set_busy(True, "正在连接…")
        self.password.clear()
        self.confirm.clear()
        self.code.clear()
        self.show_password.setChecked(False)
        self.connectRequested.emit(ConnectionConfig(name, password, self.profiles, self.device, code))

    def set_busy(self, busy: bool, text: str = ""):
        for control in (self.username, self.accounts, self.password, self.confirm, self.code,
                        self.show_password, self.add_account, self.copy_device):
            control.setEnabled(not busy)
        self.connect_button.setEnabled(not busy and self.profiles is not None)
        self.progress.setVisible(busy)
        if text:
            self.status.setText(text)
            self.status.setStyleSheet("")

    def set_error(self, text: str):
        self.set_busy(False)
        self.status.setText(text)
        self.status.setStyleSheet("color:#ba3040")
