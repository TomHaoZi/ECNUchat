"""Release notifications shared by the native login and chat windows."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import sys
import time

from PySide6.QtCore import QObject, QSettings, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QCheckBox, QDialog, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout,
)

from src.gui.releases import RELEASES, VERSION
from src.gui.update_transfer import UpdateTransfer


class UpdateDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle("软件更新")
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)
        self.setFixedWidth(380)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)
        self.title = QLabel(objectName="pageTitle")
        layout.addWidget(self.title)
        layout.addWidget(QLabel(f"ECNUchat   ·   当前版本 {VERSION}", objectName="secondary"))
        self.detail = QLabel()
        self.detail.setTextFormat(Qt.TextFormat.PlainText)
        self.detail.setWordWrap(True)
        self.detail.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        layout.addWidget(self.detail)
        self.bar = QProgressBar()
        self.bar.setFixedHeight(6)
        self.bar.setTextVisible(False)
        layout.addWidget(self.bar)
        self.automatic = QCheckBox("自动检查 GitHub 正式版")
        self.automatic.setToolTip("启动后及运行期间每 6 小时检查一次，不会自动下载安装。")
        layout.addWidget(self.automatic)
        bottom = QHBoxLayout()
        github = QPushButton("发布页")
        github.clicked.connect(lambda: QDesktopServices.openUrl(QUrl(RELEASES)))
        self.later = QPushButton("关闭")
        self.later.clicked.connect(self.reject)
        self.action = QPushButton(objectName="primary")
        for button in (github, self.later, self.action):
            button.setAutoDefault(False)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            bottom.addWidget(button)
            if button is github:
                bottom.addStretch()
        layout.addLayout(bottom)


class DesktopUpdates(QObject):
    installRequested = Signal(object)

    def __init__(self, parent):
        super().__init__(parent)
        self.settings = QSettings()
        self.transfer = UpdateTransfer(self)
        self.transfer.found.connect(self._found)
        self.transfer.failed.connect(self._failed)
        self.transfer.saved.connect(self._saved)
        self.transfer.progress.connect(self._progress)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._automatic_check)
        self.window = self.dialog = self.release = self.path = None
        self.state, self.title, self.detail = "idle", "", ""
        self.percent = 0

    def attach(self, window):
        if self.dialog:
            self.dialog.reject()
            self.dialog.deleteLater()
            self.dialog = None
        self.window = window
        window.update_button.clicked.connect(self.open)
        self._render()
        if self.state == "available":
            self._notify()

    def start(self):
        self.timer.start(6 * 60 * 60_000)
        QTimer.singleShot(4000, self._automatic_check)

    def stop(self):
        self.timer.stop()
        self.transfer.cancel()

    def _automatic_check(self):
        if (self.timer.isActive() and self.state not in {"checking", "downloading", "ready"}
                and not (self.dialog and self.dialog.isVisible())
                and self.settings.value("updates/automatic", True, type=bool)):
            self._check()

    def _check(self):
        self._set("checking", "正在检查更新", "正在连接 GitHub Releases…")
        self.transfer.start()

    def open(self):
        if not self.dialog:
            self.dialog = UpdateDialog(self.window)
            self.dialog.action.clicked.connect(self._action)
            self.dialog.automatic.setChecked(self.settings.value("updates/automatic", True, type=bool))
            self.dialog.automatic.toggled.connect(
                lambda enabled: self.settings.setValue("updates/automatic", enabled))
        if self.state in {"idle", "error", "current"}:
            self._check()
        else:
            self._render()
        self.dialog.open()

    def _set(self, state, title, detail):
        self.state, self.title, self.detail = state, title, detail
        self._render()

    def _render(self):
        labels = {"checking": "检查中…", "available": "发现新版", "ready": "安装更新",
                  "downloading": f"下载 {self.percent}%"}
        self.window.update_button.setText(labels.get(self.state, "检查更新"))
        self.window.update_button.setToolTip(f"当前版本 {VERSION}   {self.title}")
        d = self.dialog
        if not d:
            return
        d.title.setText(self.title)
        d.detail.setText(self.detail)
        d.bar.setVisible(self.state in {"checking", "downloading"})
        d.bar.setRange(0, 0 if self.state == "checking" else 100)
        d.bar.setValue(self.percent)
        actions = {"available": "下载更新", "downloading": "取消下载", "ready": "退出并安装",
                   "error": "重试", "current": "重新检查"}
        d.action.setVisible(self.state in actions)
        d.action.setText(actions.get(self.state, ""))
        d.later.setText("后台下载" if self.state == "downloading" else "稍后" if self.release else "关闭")
        d.adjustSize()

    def _notify(self):
        if hasattr(self.window, "show_toast") and not (self.dialog and self.dialog.isVisible()):
            self.window.show_toast(f"发现 ECNUchat {self.release.number}，可在设置中更新")

    def _found(self, release):
        previous = self.release
        self.release = release
        if not release:
            self._set("current", "已是最新版本", "当前版本已是最新可用的正式版。")
            return
        size = release.size / (1024 * 1024)
        self._set("available", f"发现新版 {release.number}",
                  f"{release.name}  ·  {size:.1f} MiB\n\n"
                  + (release.notes[:140] or "下载完成后，由你决定何时退出并安装。"))
        if previous != release:
            self._notify()

    def _progress(self, percent):
        if self.percent != percent:
            self.percent = percent
            self._render()

    def _failed(self, reason):
        self.release = self.path = None
        self._set("error", "更新暂不可用", reason + "\n可以继续使用当前版本。")

    def _saved(self, path):
        self.path = path
        self._set("ready", "更新已下载", f"版本 {self.release.number} 的文件大小与 SHA-256 已核对。\n"
                  "请先保存草稿并等文件收发完成。点击「退出并安装」后，按系统提示完成更新。")
        if hasattr(self.window, "show_toast") and not (self.dialog and self.dialog.isVisible()):
            self.window.show_toast("更新已下载，可在设置中安装")

    def _action(self):
        if self.state == "available":
            self.percent = 0
            self._set("downloading", "正在下载更新", "下载到系统的「下载」目录，可继续聊天。")
            self.transfer.start(self.release)
        elif self.state == "downloading":
            self.transfer.cancel()
            self._found(self.release)
        elif self.state == "ready":
            self.installRequested.emit(self.path)
        elif self.state in {"error", "current"}:
            self._check()

    def open_installer(self, path: Path):
        """Recheck the user's download after any wait. Use the OS installer, never a shell."""
        try:
            if path.is_symlink() or path.stat().st_size != self.release.size:
                raise ValueError
            with path.open("rb") as source:
                if hashlib.file_digest(source, "sha256").hexdigest() != self.release.sha256:
                    raise ValueError
            if sys.platform == "win32":
                with open(str(path) + ":Zone.Identifier", "wb") as zone:
                    zone.write(b"[ZoneTransfer]\r\nZoneId=3\r\n")
            elif sys.platform == "darwin":
                os.setxattr(path, "com.apple.quarantine",
                            f"0083;{int(time.time()):x};ECNUchat;".encode("ascii"))
        except (OSError, ValueError):
            self._failed("安装包已变化或无法设置来源标记，请重新下载。")
            return False
        if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            self._failed("无法启动系统安装程序，请从下载目录手动打开安装包。")
            return False
        return True
