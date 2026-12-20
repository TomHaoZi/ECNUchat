"""Checks for the packaged client. Don't unlock a vault or access saved credentials."""
from __future__ import annotations

import asyncio
from pathlib import Path
import sys

from src.desktop_profile import Endpoint, PROFILE_NAME, _system_store
from src.gui.login_dialog import LoginDialog, MARK
from src.prekeys import MLKEM_SUPPORTED


async def check_service(profile: Endpoint) -> None:
    from src.client import _DirectConnect
    from src.protocol import b64d, dumps, loads

    async with _DirectConnect(profile.server, ssl=profile.context(), compression=None, proxy=None,
                              open_timeout=10, close_timeout=3) as channel:
        await channel.send(dumps({"type": "device_nonce", "username": "desktop_check"}))
        reply = loads(await asyncio.wait_for(channel.recv(), timeout=6))
        if reply.get("type") != "device_nonce_ok" or len(b64d(reply.get("nonce")) or b"") != 32:
            raise RuntimeError("Server did not return a device challenge")


def check_install(app, *, with_server=False) -> int:
    from PySide6.QtMultimedia import QAudioFormat, QtAudio, QMediaPlayer
    from PySide6.QtMultimediaWidgets import QVideoWidget

    view = LoginDialog()
    view.resize(980, 620)
    if (app.windowIcon().isNull() or not MARK.is_file() or not view.illustration.art.isValid()
            or view.grab().isNull() or not MLKEM_SUPPORTED or _system_store().priority <= 0):
        return 11
    if QAudioFormat is None or QtAudio.Error.NoError.value != 0 or not QVideoWidget or not QMediaPlayer:
        return 12
    if any(name.startswith(("PySide6.QtWeb", "webview", "src.native_service", "src.server"))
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
