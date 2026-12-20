"""Drive the actual desktop worker through a local TLS relay, including a restart."""
import asyncio
from pathlib import Path
import os
import threading
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import pytest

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
        if controller.window:
            controller.window.close()
        controller.shutdown()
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
