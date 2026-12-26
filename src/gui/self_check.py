"""Checks for the packaged client. Don't unlock a vault or access saved credentials."""
from __future__ import annotations

import asyncio
from pathlib import Path
import sys

from src.application.diagnostics import check_service
from src.desktop_profile import Endpoint, PROFILE_NAME, _system_store
from src.gui.login_dialog import LoginDialog, MARK
from src.prekeys import MLKEM_SUPPORTED


def check_install(app, *, with_server=False) -> int:
    from PySide6.QtMultimedia import QAudioFormat, QtAudio, QMediaPlayer
    from PySide6.QtMultimediaWidgets import QVideoWidget

    if sys.platform == "win32" and getattr(sys, "frozen", False):
        # Initialize the updater's TLS backend offline, before shipping the MSI.
        from PySide6.QtNetwork import QSslSocket
        if not QSslSocket.supportsSsl() or QSslSocket.activeBackend() != "schannel":
            return 15

    view = LoginDialog()
    view.resize(980, 620)
    if (app.windowIcon().isNull() or not MARK.is_file() or view.illustration.art.isNull()
            or view.grab().isNull() or not MLKEM_SUPPORTED or _system_store().priority <= 0):
        return 11
    if QAudioFormat is None or QtAudio.Error.NoError.value != 0 or not QVideoWidget or not QMediaPlayer:
        return 12
    if any(name.startswith(("PySide6.QtWeb", "webview", "src.native_service", "src.backend", "src.server", "src.social_api"))
           for name in sys.modules):
        return 13
    view.close()
    if with_server:
        path = MARK.parents[1] / PROFILE_NAME
        if not path.is_file():
            from src.desktop_profile import application_dir
            path = application_dir() / PROFILE_NAME
        asyncio.run(check_service(Endpoint.read(Path(path))))
    return 0
