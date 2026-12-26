"""Native desktop lifecycle. No embedded web view, browser profile or local web server."""
from __future__ import annotations

from pathlib import Path
import sys

from PySide6.QtCore import QEvent, QLockFile, QObject, Qt
from PySide6.QtGui import QFont, QIcon, QKeySequence
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.desktop_profile import (
    PROFILE_NAME, Endpoint, Profiles, application_dir, installation_key,
)
from src.client_core.device import device_id
from src.gui.close_dialog import CloseDialog
from src.application.config import ConnectionConfig
from src.gui.engine_worker import EngineWorker
from src.gui.login_dialog import LoginDialog, MARK
from src.gui.main_window import MainWindow
from src.gui.theme import FONT_FAMILIES, stylesheet
from src.gui.updates import DesktopUpdates
from src.gui.releases import VERSION


def trusted_profile(root: Path) -> Endpoint | None:
    for path in (root / PROFILE_NAME, MARK.parents[1] / PROFILE_NAME):
        if path.exists():
            return Endpoint.read(path)
    return None


def profile_lock(path: Path, timeout=2000) -> QLockFile:
    path.parent.mkdir(mode=0o700, exist_ok=True, parents=True)
    lock = QLockFile(str(path))
    lock.setStaleLockTime(0)
    if not lock.tryLock(timeout):
        raise RuntimeError("此账号已在另一个窗口打开，请切换到原窗口。")
    return lock


class AppController(QObject):
    def __init__(self, app: QApplication, *, root: Path, endpoint: Endpoint | None,
                 device: Ed25519PrivateKey | None = None):
        super().__init__()
        self.app, self.root = app, root
        self.window: MainWindow | None = None
        self.worker: EngineWorker | None = None
        self.lock: QLockFile | None = None
        self.closing = False
        self.close_dialog: CloseDialog | None = None
        self.login = self._dialog(endpoint, device)
        self.updates = DesktopUpdates(self)
        self.updates.installRequested.connect(self._install_update)
        self.updates.attach(self.login)

    def _dialog(self, endpoint, device=None):
        profiles = None
        if endpoint is not None:
            guard = profile_lock(self.root / "device.lock")
            try:
                if device is None:
                    saved = any(self.root.glob("*/accounts.json"))
                    device = installation_key(create=not saved)
                profiles = Profiles(self.root, endpoint, device_id(device))
                profiles.accounts()
            finally:
                guard.unlock()
        login = LoginDialog(profiles, device)
        login.installEventFilter(self)
        login.connectRequested.connect(self.connect)
        login.importRequested.connect(self.import_profile)
        return login

    def import_profile(self):
        name, _ = QFileDialog.getOpenFileName(self.login, "选择连接文件", "", "ECNUchat (*.ecnuchat)")
        if not name:
            return
        try:
            endpoint = Endpoint.read(Path(name))
            if QMessageBox.question(
                self.login, "确认聊天服务",
                f"地址  {endpoint.server}\n证书指纹  {endpoint.fingerprint}\n\n请与管理员核对后再导入。",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            ) != QMessageBox.StandardButton.Yes:
                return
            next_login = self._dialog(endpoint)
            endpoint.save(self.root / PROFILE_NAME)
        except Exception as exc:
            self.login.set_error(str(exc) or "请检查连接文件和系统密钥存储")
            return
        old, self.login = self.login, next_login
        self.updates.attach(self.login)
        self.login.show()
        old.close()
        old.deleteLater()

    def show(self):
        self.login.show()

    def eventFilter(self, watched, event):
        # Limit the guard to the current top-level window. Importing a profile
        # replaces the old login window and must not count as a user exit.
        if self.closing or watched is not (self.window or self.login):
            return False
        if event.type() == QEvent.Type.Close:
            if not watched.isVisible() or self.app.isSavingSession():
                return False
            event.ignore()
        elif (event.type() == QEvent.Type.KeyPress and watched is self.login
              and event.matches(QKeySequence.StandardKey.Cancel)):
            # QDialog normally bypasses closeEvent when Escape is pressed.
            event.accept()
        else:
            return False
        self._ask_close()
        return True

    def _ask_close(self):
        if self.close_dialog is not None:
            self.close_dialog.raise_()
            self.close_dialog.activateWindow()
            return
        parent = self.window or self.login
        theme = self.window.theme if self.window else "telegram_light"
        self.close_dialog = CloseDialog(parent, theme=theme, chatting=self.window is not None)
        self.close_dialog.finished.connect(self._finish_close)
        self.close_dialog.open()

    def _finish_close(self, result):
        dialog, self.close_dialog = self.close_dialog, None
        dialog.deleteLater()
        if self.closing:
            return
        parent = self.window or self.login
        if result == CloseDialog.MINIMIZE:
            parent.showMinimized()
        elif result == CloseDialog.DialogCode.Accepted:
            self._exit()

    def _exit(self):
        self.closing = True
        (self.window or self.login).close()  # Preserve call, recording and worker cleanup.
        self.app.quit()

    def _install_update(self, path):
        if self.closing or self.close_dialog:
            return
        if (not self.window and self.worker and self.worker.isRunning()) or (
                self.window and self.window.busy_for_update()):
            QMessageBox.information(self.updates.dialog, "暂缓安装",
                                    "请等待登录、通话、录音或文件传输结束后再安装。")
            return
        # A generic public installer does not include the internal server profile.
        try:
            profile = self.root / PROFILE_NAME
            if not profile.exists():
                endpoint = trusted_profile(self.root)
                if endpoint:
                    endpoint.save(profile)
        except (ValueError, OSError):
            QMessageBox.warning(self.updates.dialog, "暂缓安装", "无法保留连接配置，已暂停安装。")
            return
        if self.updates.open_installer(path):
            self.updates.dialog.reject()
            self._exit()

    def connect(self, config: ConnectionConfig):
        if self.worker is not None and self.worker.isRunning():
            return
        try:
            self.lock = profile_lock(Path(config.db_path + ".lock"), 0)
        except (OSError, RuntimeError) as exc:
            self.login.set_error(str(exc))
            return
        worker = EngineWorker(config)
        self.worker = worker
        worker.connectionChanged.connect(self._on_connection)
        worker.fatalError.connect(self._fatal)
        worker.ready.connect(self._ready)
        worker.start()

    def _on_connection(self, _connected: bool, text: str):
        if self.window is None and self.login.isVisible() and self.sender() is self.worker:
            self.login.set_busy(True, text)

    def _ready(self, snapshot):
        if self.closing or self.worker is None:
            return
        config = self.worker.config
        try:
            lock = profile_lock(self.root / "device.lock")
            try:
                config.profiles.remember(config.username)
            finally:
                lock.unlock()
        except (OSError, ValueError, RuntimeError) as exc:
            self.worker.stop_async()
            self._fatal(str(exc))
            return
        # A login can complete while the user is deciding or already minimized.
        pending = self.close_dialog is not None
        if pending:
            self.close_dialog.reject()
        self.window = MainWindow(self.worker, snapshot)
        self.window.installEventFilter(self)
        if self.login.isMinimized():
            self.window.showMinimized()
        else:
            self.window.show()
        self.login.accept()
        self.updates.attach(self.window)
        if pending:
            self._ask_close()

    def _unlock(self):
        if self.lock is not None:
            self.lock.unlock()
            self.lock = None

    def _fatal(self, text):
        if self.window is None and not self.closing:
            if self.worker is not None:
                self.worker.wait()
                self.worker = None
            self._unlock()
            self.login.set_error(text)
            self.login.show()

    def shutdown(self):
        self.closing = True
        self.updates.stop()
        if self.close_dialog is not None:
            self.close_dialog.reject()
        if self.worker is not None and self.worker.isRunning():
            self.worker.stop_async()
            self.worker.wait()
        self._unlock()


def application() -> QApplication:
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication([sys.argv[0]])
    app.setApplicationName("ECNUchat")
    app.setApplicationVersion(VERSION)
    app.setOrganizationName("ECNUchat")
    app.setWindowIcon(QIcon(str(MARK)))
    app.setStyle("Fusion")
    font = QFont()
    font.setFamilies(list(FONT_FAMILIES))
    font.setPixelSize(15)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)
    app.setStyleSheet(stylesheet("telegram_light"))
    return app


def run() -> int:
    app = application()
    try:
        root = application_dir()
        controller = AppController(app, root=root, endpoint=trusted_profile(root))
    except Exception as exc:
        QMessageBox.critical(None, "ECNUchat", f"无法读取连接文件或系统设备密钥。\n{exc}")
        return 1
    app.aboutToQuit.connect(controller.shutdown)
    controller.show()
    controller.updates.start()
    return app.exec()
