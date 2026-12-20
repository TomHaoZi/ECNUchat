"""Native desktop lifecycle. No embedded web view, browser profile or local web server."""
from __future__ import annotations

from pathlib import Path
import sys

from PySide6.QtCore import QLockFile, QObject, Qt
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.desktop_profile import (
    PROFILE_NAME, Endpoint, Profiles, application_dir, installation_key,
)
from src.device import device_id
from src.gui.engine_worker import ConnectionConfig, EngineWorker
from src.gui.login_dialog import LoginDialog, MARK
from src.gui.main_window import MainWindow
from src.gui.theme import FONT_FAMILIES, stylesheet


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
        self.login = self._dialog(endpoint, device)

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
        self.login.show()
        old.close()
        old.deleteLater()

    def show(self):
        self.login.show()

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
        self.window = MainWindow(self.worker, snapshot)
        self.window.show()
        self.login.accept()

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
        if self.worker is not None and self.worker.isRunning():
            self.worker.stop_async()
            self.worker.wait()
        self._unlock()


def application() -> QApplication:
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication([sys.argv[0]])
    app.setApplicationName("ECNUchat")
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
    return app.exec()
