"""Drive the actual desktop worker through a local TLS relay, including a restart."""
import asyncio
from pathlib import Path
import os
import threading
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog, QPushButton
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import pytest

from src.client import ChatEngine
from src.desktop_profile import Endpoint
from src.gui.app import AppController
from src.native_service import initialize, listener


@pytest.fixture
def test_service(tmp_path):
    ready = threading.Event()
    stop = threading.Event()
    state = tmp_path / "test_service"
    config = Endpoint.read(initialize(state, "127.0.0.1", 443))
    addresses = []

    async def serve():
        async with listener(state, "127.0.0.1", 0) as server:
            addresses.append(Endpoint("wss://127.0.0.1:" + str(server.sockets[0].getsockname()[1]), config.ca))
            ready.set()
            while not stop.is_set():
                await asyncio.sleep(.04)

    thread = threading.Thread(target=lambda: asyncio.run(serve()), daemon=True)
    thread.start()
    try:
        assert ready.wait(5)
        yield addresses[0]
    finally:
        stop.set()
        thread.join(8)


def wait_for(app, predicate, timeout=10):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        app.processEvents()
        if predicate():
            return
        time.sleep(.02)
    pytest.fail("Timed out waiting for desktop")


@pytest.fixture
def desktop(tmp_path, test_service):
    app = QApplication.instance() or QApplication([])
    controller = AppController(app, root=tmp_path / "client", endpoint=test_service,
                               device=Ed25519PrivateKey.generate())
    controller.show()
    app.processEvents()
    try:
        yield controller
    finally:
        controller.shutdown()
        if controller.window and controller.window.isVisible():
            controller.window.close()
        controller.login.close()
        app.processEvents()


def close_options(window):
    QApplication.processEvents()
    prompt = QApplication.activeModalWidget()
    assert isinstance(prompt, QDialog) and prompt.parentWidget() is window
    choices = {button.text(): button for button in prompt.findChildren(QPushButton)
               if button.isVisible() and button.isEnabled()}
    assert set(choices) == {"最小化", "退出", "取消"}
    return prompt, choices


def register(desktop):
    login = desktop.login
    login.username.setText("laptop")
    login.password.setText("temporary test password")
    login.confirm.setText(login.password.text())
    login.connect_button.click()


@pytest.mark.parametrize("action", ["取消", "escape", "return", "close"])
def test_cancel_close_preserves_login_form_and_only_one_prompt(desktop, action):
    login = desktop.login
    login.username.setText("unfinished")
    assert not login.close()
    prompt, choices = close_options(login)
    assert not login.close()
    assert close_options(login)[0] is prompt
    if action == "取消":
        choices[action].click()
    elif action == "close":
        prompt.close()
    else:
        QTest.keyClick(prompt, Qt.Key.Key_Escape if action == "escape" else Qt.Key.Key_Return)
    desktop.app.processEvents()
    assert desktop.app.activeModalWidget() is None
    assert login.isVisible() and not login.isMinimized()
    assert login.username.text() == "unfinished" and not desktop.closing


def test_escape_in_login_does_not_bypass_choices_and_exit_is_explicit(desktop):
    login = desktop.login
    QTest.keyClick(login.username, Qt.Key.Key_Escape)
    assert login.isVisible()
    close_options(login)[1]["最小化"].click()
    desktop.app.processEvents()
    assert login.isMinimized() and not desktop.closing
    login.showNormal()
    login.close()
    close_options(login)[1]["退出"].click()
    desktop.app.processEvents()
    assert not login.isVisible() and desktop.closing


def test_close_chat_minimize_and_cancel_keep_draft_and_session(desktop):
    register(desktop)
    wait_for(desktop.app, lambda: desktop.window is not None)
    window = desktop.window
    assert not desktop.login.isVisible() and desktop.app.activeModalWidget() is None
    window.composer.setPlainText("未发送的草稿")
    assert not window.close()
    _, choices = close_options(window)
    assert desktop.worker.isRunning() and desktop.lock.isLocked()
    choices["最小化"].click()
    desktop.app.processEvents()
    assert window.isMinimized() and desktop.worker.isRunning() and desktop.lock.isLocked()
    window.showNormal()
    window.close()
    close_options(window)[1]["取消"].click()
    assert window.isVisible() and not window.isMinimized()
    assert window.composer.toPlainText() == "未发送的草稿"
    assert desktop.worker.isRunning() and desktop.lock.isLocked()
    window.close()
    close_options(window)[1]["退出"].click()
    wait_for(desktop.app, lambda: not desktop.worker.isRunning())
    assert not window.isVisible() and desktop.closing


def test_receive_messages_during_close_dialog_and_while_minimized(desktop, tmp_path, test_service):
    register(desktop)
    wait_for(desktop.app, lambda: desktop.window is not None)
    window = desktop.window
    received = []
    desktop.worker.incoming.connect(received.append)

    async def until(predicate):
        async with asyncio.timeout(10):
            while not predicate():
                desktop.app.processEvents()
                await asyncio.sleep(.01)

    async def exercise():
        peer = ChatEngine.open("friend", "local test password", str(tmp_path / "friend.db"))
        try:
            await peer.connect(test_service.server, device=Ed25519PrivateKey.generate(),
                               tls=test_service.context())
            await peer.friend_request("laptop")
            desktop.worker.submit("friend_respond", username="friend", accept=True)
            await until(lambda: "laptop" in peer.friend_names())
            assert not window.close()
            _, choices = close_options(window)
            await peer.send_text("弹窗中", peer="laptop")
            await until(lambda: any(item.get("text") == "弹窗中" for item in received))
            choices["最小化"].click()
            await peer.send_text("最小化后", peer="laptop")
            await until(lambda: any(item.get("text") == "最小化后" for item in received))
            assert window.isMinimized() and window.unread.get("dm:friend", 0) >= 2
        finally:
            await peer.close()

    asyncio.run(exercise())


@pytest.mark.parametrize("minimized", [True, False])
def test_login_completing_during_close_choice_preserves_user_intent(desktop, minimized):
    register(desktop)
    assert not desktop.login.close()
    if minimized:
        close_options(desktop.login)[1]["最小化"].click()
    wait_for(desktop.app, lambda: desktop.window is not None)
    assert not desktop.login.isVisible() and desktop.worker.isRunning()
    if minimized:
        assert desktop.window.isMinimized() and desktop.app.activeModalWidget() is None
    else:
        close_options(desktop.window)[1]["取消"].click()
        assert desktop.window.isVisible() and not desktop.closing


def test_reconnect_after_long_network_loss_and_reject_an_untrusted_service(tmp_path, test_service, monkeypatch):
    import ssl
    from src.desktop_profile import Profiles
    from src.device import device_id
    from src.gui.engine_worker import ConnectionConfig, EngineWorker

    key = Ed25519PrivateKey.generate()
    cfg = ConnectionConfig("laptop", "local sample", Profiles(tmp_path / "local", test_service, device_id(key)), key)
    worker = EngineWorker(cfg)
    attempts = []
    delays = []

    async def delay(seconds):
        delays.append(seconds)

    async def flaky():
        attempts.append(1)
        if len(attempts) < 8:
            raise OSError("offline")

    async def untrusted():
        raise ssl.SSLCertVerificationError("not a trusted endpoint")

    async def exercise():
        worker._open_engine = flaky
        monkeypatch.setattr(worker, "_retry_delay", delay, raising=False)
        assert await worker._reconnect()
        assert len(attempts) == 8 and max(delays) <= 30
        worker._open_engine = untrusted
        assert not await worker._reconnect()
        assert len(delays) == 9

    asyncio.run(exercise())


def test_window_login_restart_and_profile_lock(tmp_path: Path, test_service):
    app = QApplication.instance() or QApplication([])
    key = Ed25519PrivateKey.generate()

    def start():
        controller = AppController(app, root=tmp_path / "client", endpoint=test_service, device=key)
        controller.show()
        app.processEvents()
        return controller

    def attempt(controller, password):
        controller.login.password.setText(password)
        if controller.login.creating:
            controller.login.username.setText("desktop")
            controller.login.confirm.setText(password)
        controller.login.connect_button.click()

    def stop(controller):
        controller.shutdown()
        if controller.window:
            controller.window.close()
        controller.login.close()
        app.processEvents()

    first = start()
    try:
        attempt(first, "first password")
        wait_for(app, lambda: first.window is not None or first.login.connect_button.isEnabled())
        assert first.window is not None, first.login.status.text()
        assert first.window.username == "desktop"
        second = start()
        try:
            assert not second.login.creating
            attempt(second, "first password")
            assert second.worker is None
            assert "打开" in second.login.status.text()
        finally:
            stop(second)
    finally:
        stop(first)
    reopened = start()
    try:
        assert reopened.login.accounts.currentText() == "desktop"
        attempt(reopened, "invalid password")
        wait_for(app, lambda: reopened.login.connect_button.isEnabled())
        assert reopened.window is None
        assert "口令" in reopened.login.status.text()
        attempt(reopened, "first password")
        wait_for(app, lambda: reopened.window is not None or reopened.login.connect_button.isEnabled())
        assert reopened.window is not None, reopened.login.status.text()
        assert reopened.window.username == "desktop"
    finally:
        stop(reopened)
