"""The async desktop session owns the engine and all access to its local store."""

from __future__ import annotations

import asyncio
import ssl
from collections.abc import Awaitable, Callable
from dataclasses import asdict, dataclass, replace
from typing import Any

from cryptography.exceptions import InvalidTag
from websockets.exceptions import ConnectionClosed

from src.application import queries
from src.application.actions import SEND_ACTIONS, perform, send_message
from src.application.config import ConnectionConfig
from src.client_core.conversations import split_dm_conv
from src.client_core.engine import ChatEngine
from src.shared.wire import ProtocolError


@dataclass(frozen=True, slots=True)
class SessionEvents:
    ready: Callable[[dict], None]
    snapshot: Callable[[dict], None]
    incoming: Callable[[dict], None]
    history: Callable[[str, dict], None]
    search: Callable[[dict], None]
    message: Callable[[str, str, str], None]
    progress: Callable[[str, int, int], None]
    result: Callable[[str, bool, Any], None]
    connection: Callable[[bool, str], None]
    fatal: Callable[[str], None]
    call: Callable[[dict], None]
    audio: Callable[[bytes], None]


def login_error(exc: Exception) -> str:
    if isinstance(exc, InvalidTag):
        return "口令不正确，或本地账号数据已损坏。"
    if isinstance(exc, ssl.SSLCertVerificationError):
        return "无法验证服务器证书，已停止连接。请核对连接文件和系统时间。"
    if isinstance(exc, (ConnectionError, TimeoutError, OSError)):
        return "连接失败，请检查网络和服务器状态后重试。"
    return str(exc) or "无法打开账号"


class DesktopSession:
    def __init__(self, config: ConnectionConfig, events: SessionEvents) -> None:
        self.config = config
        self.events = events
        self._active_command = asyncio.Lock()
        self._stopping = False
        self._reconnecting = False
        self._moments_visible = False
        self._photo_jobs: set[asyncio.Task] = set()
        self.engine: ChatEngine | None = None

    async def run(self, commands: asyncio.Queue, reconnect: Callable[[], Awaitable[bool]]) -> None:
        tasks: list[asyncio.Task] = []
        try:
            await self.open()
            self.events.ready(self._snapshot())
            tasks = [
                asyncio.create_task(self._pump_inbox(reconnect)),
                asyncio.create_task(self._pump_commands(commands)),
            ]
            done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for task in done:
                task.result()
        finally:
            self._stopping = True
            for task in tasks:
                task.cancel()
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            self.config = replace(self.config, password="", extra_code="")
            await self._close_engine()
            if not self._reconnecting:
                self.events.connection(False, "已退出")

    async def _close_engine(self) -> None:
        # Do not close SQLite while a command is completing its final status write.
        async with self._active_command:
            await self._cancel_photos()
            if self.engine is not None:
                old, self.engine = self.engine, None
                await old.close()

    def _snapshot(self) -> dict[str, Any]:
        assert self.engine is not None
        return queries.snapshot(self.engine)

    def offer_audio(self, pcm: bytes) -> None:
        if self.engine is not None and not self._reconnecting:
            self.engine.offer_call_audio(pcm)

    async def open(self) -> None:
        config = self.config
        db_path = config.db_path
        self.events.connection(False, "正在解锁本地保险库…")
        engine = ChatEngine.open(config.username, config.password, db_path)
        engine.show_moments(False)
        engine.on_file_progress = self.events.progress
        engine.on_call = self.events.call
        engine.on_call_audio = self.events.audio
        self.engine = engine
        try:
            await self._connect(engine, config)
        except (Exception, asyncio.CancelledError):
            await self._close_engine()
            raise

    async def _connect(self, engine: ChatEngine, config: ConnectionConfig) -> None:
        outbox_before = set(engine.store.list_outbox_peers())
        self.events.connection(False, "正在建立安全连接…")
        await engine.connect(config.uri, device=config.device, extra_code=config.extra_code,
                             tls=config.profiles.endpoint.context())
        if not engine.connected:
            raise ProtocolError("连接已断开")
        self.config = replace(config, extra_code="")
        outbox_after = set(engine.store.list_outbox_peers())
        for local_id, conv in engine.store.sending_message_ids():
            peer = split_dm_conv(conv)[0] if conv.startswith("dm:") else None
            recovered = (
                peer in outbox_before and peer not in outbox_after
            ) or (
                conv.startswith("group:") and bool(outbox_before) and not outbox_after
            )
            engine.store.update_message_status(
                local_id, "accepted" if recovered else "failed"
            )
        if self._moments_visible:
            engine.show_moments(True)
        if not self._reconnecting:
            self.events.connection(True, "端到端加密连接已建立")

    async def _pump_inbox(self, reconnect: Callable[[], Awaitable[bool]]) -> None:
        while not self._stopping:
            assert self.engine is not None
            inbox = self.engine.inbox
            # Keep every notification in order. Share a single sidebar snapshot
            # among messages already queued, without delaying the first one.
            for _ in range(32):
                item = await inbox.get()
                self.events.incoming(asdict(item))
                if item.kind == "sys" and item.error == "连接断开":
                    self.events.connection(False, "连接断开，正在重连…")
                    if not await reconnect():
                        return
                    break
                if inbox.empty():
                    break
            self._publish_snapshot()
            if not inbox.empty():
                await asyncio.sleep(0)

    async def reconnect(self, connect: Callable[[], Awaitable[None]],
                        sleep: Callable[[float], Awaitable[None]]) -> bool:
        self._reconnecting = True
        await self._close_engine()
        delay = .5
        while not self._stopping:
            await sleep(delay)
            if self._stopping:
                return False
            try:
                await connect()
                self._reconnecting = False
                self.events.connection(True, "已重新连接")
                return True
            except ssl.SSLCertVerificationError:
                reason = "服务器证书验证失败，请核对服务后重新登录"
                break
            except Exception as exc:
                disconnected = isinstance(exc, ProtocolError) and str(exc) in {"连接断开", "连接已断开"}
                if not (isinstance(exc, (OSError, ConnectionClosed)) or disconnected):
                    reason = "无法恢复会话，请关闭窗口后重新登录"
                    break
                delay = min(30, delay * 2)
                self.events.connection(False, f"网络中断，{int(delay)} 秒后自动重连")
        else:
            return False
        self.events.connection(False, reason)
        self.events.fatal(reason)
        return False

    async def _pump_commands(self, commands: asyncio.Queue) -> None:
        while True:
            action, payload = await commands.get()
            if action == "stop":
                self._stopping = True
                return
            if action == "moment_view":
                self._moments_visible = bool(payload["visible"])
                if self.engine is not None and not self._reconnecting:
                    self.engine.show_moments(self._moments_visible)
                continue
            active = None if self._reconnecting else self.engine
            try:
                if active is None:
                    if action in {"history", "mark_read", "set_ui", "users", "search"}:
                        continue
                    raise ProtocolError("未连接，请稍后重试")
                async with self._active_command:
                    refresh = await self._handle(active, action, payload)
            except Exception as exc:
                if action in SEND_ACTIONS:
                    self.events.message(str(payload.get("local_id", "")), "failed", str(exc))
                elif action == "open_voice":
                    self.events.result(action, False, {"token": payload.get("token"), "error": str(exc)})
                elif action == "avatar_get":
                    self.events.result(action, True, (payload.get("username"), payload.get("version"), ""))
                else:
                    self.events.result(action, False, str(exc))
            else:
                # A failed repaint must not turn a successful send into a retry.
                if refresh and active is self.engine and not self._reconnecting:
                    self._publish_snapshot()

    def _publish_snapshot(self) -> None:
        try:
            self.events.snapshot(self._snapshot())
        except Exception as exc:
            self.events.result("refresh", False, str(exc))

    async def _cancel_photos(self) -> None:
        jobs = tuple(self._photo_jobs)
        for job in jobs:
            job.cancel()
        if jobs:
            await asyncio.gather(*jobs, return_exceptions=True)

    async def _fetch_photo(self, engine: ChatEngine, name: str, version: str) -> None:
        try:
            token = await engine.fetch_portrait(name, version)
        except (ProtocolError, TimeoutError, ConnectionClosed, OSError):
            token = ""
        if engine is self.engine and not self._stopping and not self._reconnecting:
            self.events.result("avatar_get", True, (name, version, token))

    async def _handle(self, engine: ChatEngine, action: str, data: dict[str, Any]) -> bool:
        if action == "history":
            conv = str(data["conv"])
            self.events.history(conv, queries.history(engine, conv))
        elif action == "search":
            query = str(data.get("query", ""))
            self.events.search({"query": query, "rows": queries.search(engine, query, data.get("conv"))})
        elif action == "mark_read":
            engine.store.save_unread(dict(data.get("unread", {})))
        elif action == "set_ui":
            values = {key: str(value) for key, value in data.items() if key in queries.UI_DEFAULTS}
            engine.store.save_ui_values(values)
        elif action == "avatar_get":
            task = asyncio.create_task(self._fetch_photo(engine, data["username"], data["version"]))
            self._photo_jobs.add(task)
            task.add_done_callback(self._photo_jobs.discard)
        elif action == "refresh":
            return True
        elif action in SEND_ACTIONS:
            body = await send_message(engine, action, data)
            local_id = str(data["local_id"])
            try:
                engine.store.update_message_status(local_id, "accepted")
            except Exception:
                self.events.result("refresh", False, "消息已发出，本机状态保存失败，请勿重复发送")
            self.events.message(local_id, "accepted", "")
            if action != "send":
                # Only the send itself controls delivery status. Previewing is optional.
                view = None
                if body and self.engine is engine:
                    try:
                        view = engine.media.view(str(data["conv"]), body)
                    except Exception:
                        pass
                self.events.result(action, True, {"local_id": local_id, "attachment": view})
            return True
        else:
            result = await perform(engine, action, data)
            self.events.result(action, True, result.value)
            return result.refresh
        return False
