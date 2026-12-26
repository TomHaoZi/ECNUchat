"""Adapt the Qt thread and signals to a headless desktop session."""

from __future__ import annotations

import asyncio
import threading
from typing import Any

from PySide6.QtCore import QThread, Signal

from src.application.config import ConnectionConfig
from src.application.session import DesktopSession, SessionEvents, login_error


class EngineWorker(QThread):
    ready = Signal(object)
    snapshot = Signal(object)
    incoming = Signal(object)
    historyReady = Signal(str, object)
    searchReady = Signal(object)
    messageState = Signal(str, str, str)
    # File sizes can exceed the signed 32-bit range of a Qt int.
    fileProgress = Signal(str, object, object)
    actionResult = Signal(str, bool, object)
    connectionChanged = Signal(bool, str)
    fatalError = Signal(str)
    callState = Signal(object)
    callAudio = Signal(object)

    def __init__(self, config: ConnectionConfig) -> None:
        super().__init__()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._commands: asyncio.Queue[tuple[str, dict[str, Any]]] | None = None
        self._pending: list[tuple[str, dict[str, Any]]] = []
        self._pending_lock = threading.Lock()
        self._finished = False
        self._session = DesktopSession(config, SessionEvents(
            ready=self.ready.emit,
            snapshot=self.snapshot.emit,
            incoming=self.incoming.emit,
            history=self.historyReady.emit,
            search=self.searchReady.emit,
            message=self.messageState.emit,
            progress=self.fileProgress.emit,
            result=self.actionResult.emit,
            connection=self.connectionChanged.emit,
            fatal=self.fatalError.emit,
            call=self.callState.emit,
            audio=self.callAudio.emit,
        ))
        self._open_engine = self._session.open

    @property
    def config(self) -> ConnectionConfig:
        return self._session.config

    def submit(self, action: str, **payload: Any) -> None:
        item = (action, payload)
        # Publish the queue and drain pre-start requests under the same lock.
        with self._pending_lock:
            if self._finished:
                return
            if self._loop is None or self._commands is None:
                self._pending.append(item)
                return
            self._loop.call_soon_threadsafe(self._commands.put_nowait, item)

    def stop_async(self) -> None:
        self.submit("stop")

    def push_call_audio(self, pcm: bytes) -> None:
        with self._pending_lock:
            if self._loop is not None:
                self._loop.call_soon_threadsafe(self._session.offer_audio, bytes(pcm))

    def run(self) -> None:
        try:
            asyncio.run(self._main())
        except Exception as exc:
            self.fatalError.emit(login_error(exc))

    async def _main(self) -> None:
        queue = asyncio.Queue()
        with self._pending_lock:
            self._loop = asyncio.get_running_loop()
            self._commands = queue
            for item in self._pending:
                queue.put_nowait(item)
            self._pending.clear()
        try:
            await self._session.run(queue, self._reconnect)
        finally:
            with self._pending_lock:
                self._finished = True
                self._commands = self._loop = None

    _retry_delay = staticmethod(asyncio.sleep)

    async def _reconnect(self) -> bool:
        return await self._session.reconnect(self._open_engine, self._retry_delay)
