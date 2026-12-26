"""Call lifecycle, timers, audio and call history. ChatEngine owns encrypted signal delivery."""

from __future__ import annotations

import asyncio
import os
import time
from collections.abc import Callable
from typing import Any, Protocol

from src.call import (
    CALLEE_TIMEOUT,
    FRAME_BYTES,
    RING_TIMEOUT,
    CallSession,
    elapsed_seconds,
    format_call_clock,
    invite_is_fresh,
    open_frame,
    pack_call_frame,
    parse_call_body,
    seal_frame,
)
from src.shared.wire import ProtocolError, validate_username


class CallHost(Protocol):
    """The call state machine does not own a socket or database."""

    username: str
    connected: bool
    last_error: str | None
    on_call: Callable[[dict], None] | None
    on_call_audio: Callable[[bytes], None] | None

    def record_call(self, peer: str, text: str) -> None: ...
    async def send_call_signal(self, peer: str, op: str, call_id: bytes, key: bytes | None = None) -> None: ...
    async def send_call_frame(self, frame: bytes) -> None: ...


class CallController:
    def __init__(self, host: CallHost) -> None:
        self.host = host
        self.session: CallSession | None = None
        self._call_out: asyncio.Queue | None = None
        self._call_timer_task: asyncio.Task | None = None
        self._call_pump_task: asyncio.Task | None = None

    def view(self) -> dict[str, Any]:
        session = self.session
        if session is None:
            return {"phase": "idle", "peer": "", "role": "", "started": None}
        return {
            "phase": session.phase,
            "peer": session.peer,
            "role": session.role,
            "started": session.started,
        }

    def _emit_call(self) -> None:
        callback = self.host.on_call
        if callback is not None:
            callback(self.view())

    def _emit_call_audio(self, pcm: bytes) -> None:
        callback = self.host.on_call_audio
        if callback is not None:
            callback(pcm)

    async def invite(self, peer: str) -> None:
        validate_username(peer)
        if peer == self.host.username:
            raise ProtocolError("不能给自己打电话")
        if self.session is not None:
            raise ProtocolError("正在通话")
        call_id = os.urandom(16)
        key = os.urandom(32)
        session = CallSession(
            call_id=call_id,
            peer=peer,
            key=key,
            role="caller",
            phase="outgoing",
            direction=0,
        )
        self.session = session
        self._emit_call()
        try:
            await self.host.send_call_signal(peer, "invite", call_id, key)
        except Exception:
            if self.session is session:
                self._finish_call(session, "")
            raise
        if self.session is session and session.phase == "outgoing":
            self._arm_call_timer(session, RING_TIMEOUT, "caller")

    async def accept(self) -> None:
        session = self.session
        if session is None or session.phase != "incoming":
            raise ProtocolError("没有来电")
        await self.host.send_call_signal(session.peer, "accept", session.call_id)
        if self.session is session and session.phase == "incoming":
            self._activate_call(session)

    async def reject(self) -> None:
        session = self.session
        if session is None or session.phase != "incoming":
            raise ProtocolError("没有来电")
        try:
            await self.host.send_call_signal(session.peer, "reject", session.call_id)
        finally:
            self._finish_call(session, "已拒绝")

    async def hangup(self) -> None:
        session = self.session
        if session is None:
            return
        if session.phase == "incoming":
            await self.reject()
            return
        op = "cancel" if session.phase == "outgoing" else "hangup"
        text = "已取消" if session.phase == "outgoing" else self._call_duration_text(session)
        try:
            await self.host.send_call_signal(session.peer, op, session.call_id)
        finally:
            self._finish_call(session, text)

    def offer_audio(self, pcm: bytes) -> None:
        session = self.session
        queue = self._call_out
        if session is None or queue is None or session.phase != "active":
            return
        if not isinstance(pcm, (bytes, bytearray)) or not pcm or len(pcm) > FRAME_BYTES or len(pcm) % 2:
            return
        if queue.qsize() > 4:
            return
        queue.put_nowait(bytes(pcm))

    def _call_duration_text(self, session: CallSession) -> str:
        return f"语音通话 {format_call_clock(elapsed_seconds(session.started))}"

    def _stop_call_tasks(self) -> None:
        current = asyncio.current_task()
        for attr in ("_call_timer_task", "_call_pump_task"):
            task = getattr(self, attr)
            setattr(self, attr, None)
            if task is not None and task is not current and not task.done():
                task.cancel()
        self._call_out = None

    def _finish_call(self, session: CallSession, text: str) -> None:
        if self.session is not session:
            return
        peer = session.peer
        self.session = None
        self._stop_call_tasks()
        self._emit_call()
        if text:
            self.host.record_call(peer, text)

    def _activate_call(self, session: CallSession) -> None:
        if self.session is not session:
            return
        timer = self._call_timer_task
        self._call_timer_task = None
        if timer is not None and timer is not asyncio.current_task() and not timer.done():
            timer.cancel()
        session.phase = "active"
        session.started = time.time()
        self._call_out = asyncio.Queue()
        self._call_pump_task = asyncio.create_task(self._call_audio_pump())
        self._emit_call()

    def _arm_call_timer(self, session: CallSession, seconds: float, outcome: str) -> None:
        timer = self._call_timer_task
        self._call_timer_task = None
        if timer is not None and not timer.done():
            timer.cancel()
        self._call_timer_task = asyncio.create_task(self.expire(session, seconds, outcome))

    async def expire(self, session: CallSession, seconds: float, outcome: str) -> None:
        try:
            await asyncio.sleep(seconds)
        except asyncio.CancelledError:
            return
        if self.session is not session:
            return
        if outcome == "caller" and session.phase == "outgoing":
            try:
                await self.host.send_call_signal(session.peer, "cancel", session.call_id)
            except Exception:
                pass
            if self.session is session and session.phase == "outgoing":
                self._finish_call(session, "对方无应答")
        elif outcome == "callee" and session.phase == "incoming":
            self._finish_call(session, "未接听")

    async def _call_audio_pump(self) -> None:
        try:
            while True:
                queue = self._call_out
                if queue is None:
                    return
                pcm = await queue.get()
                if pcm is None:
                    return
                session = self.session
                if session is None or session.phase != "active" or not self.host.connected:
                    continue
                seq = session.send_seq
                session.send_seq = seq + 1
                try:
                    ciphertext = seal_frame(session.key, session.call_id, session.direction, seq, pcm)
                    frame = pack_call_frame(
                        self.host.username,
                        session.peer,
                        session.call_id,
                        session.direction,
                        seq,
                        ciphertext,
                    )
                    await self.host.send_call_frame(frame)
                except Exception:
                    continue
        except asyncio.CancelledError:
            return

    async def receive_audio(self, frame: tuple[str, str, bytes, int, int, bytes]) -> None:
        try:
            sender, recipient, call_id, direction, seq, ciphertext = frame
            session = self.session
            if recipient != self.host.username or session is None or session.phase != "active":
                return
            if sender != session.peer or call_id != session.call_id:
                return
            expected = 0 if session.role == "callee" else 1
            if direction != expected or seq in session.recv_seen:
                return
            pcm = open_frame(session.key, call_id, direction, seq, ciphertext)
        except Exception:
            return
        session.recv_seen.add(seq)
        if len(session.recv_seen) > 256:
            session.recv_seen = set(sorted(session.recv_seen)[-128:])
        self._emit_call_audio(pcm)

    async def receive_signal(self, sender: str, raw: object) -> None:
        try:
            call = raw if isinstance(raw, dict) and "op" in raw and isinstance(raw.get("id"), (bytes, bytearray)) else parse_call_body(raw)
        except (ValueError, ProtocolError):
            return
        op = str(call["op"])
        call_id = bytes(call["id"])
        ts = int(call["ts"])
        session = self.session
        if op == "invite":
            if not invite_is_fresh(ts):
                return
            key = call.get("key")
            if not isinstance(key, (bytes, bytearray)) or len(key) != 32:
                return
            if session is not None:
                if session.call_id == call_id:
                    return
                try:
                    await self.host.send_call_signal(sender, "busy", call_id)
                except Exception:
                    self.host.last_error = "忙线回复没有发出去"
                return
            incoming = CallSession(
                call_id=call_id,
                peer=sender,
                key=bytes(key),
                role="callee",
                phase="incoming",
                direction=1,
            )
            self.session = incoming
            self._arm_call_timer(incoming, CALLEE_TIMEOUT, "callee")
            self._emit_call()
            return
        if session is None or session.call_id != call_id:
            return
        if op == "accept" and session.role == "caller" and session.phase == "outgoing":
            self._activate_call(session)
        elif op == "reject" and session.role == "caller":
            text = self._call_duration_text(session) if session.phase == "active" else "对方已拒绝"
            self._finish_call(session, text)
        elif op == "cancel" and session.role == "callee":
            text = self._call_duration_text(session) if session.phase == "active" else "对方已取消"
            self._finish_call(session, text)
        elif op == "hangup":
            if session.phase == "active":
                self._finish_call(session, self._call_duration_text(session))
            elif session.phase == "outgoing":
                self._finish_call(session, "对方已拒绝")
            elif session.phase == "incoming":
                self._finish_call(session, "对方已取消")
        elif op == "busy" and session.role == "caller" and session.phase == "outgoing":
            self._finish_call(session, "对方忙线中")

    async def close(self) -> None:
        tasks = [task for task in (self._call_timer_task, self._call_pump_task) if task is not None]
        session = self.session
        if session is not None:
            if session.phase == "active":
                note = self._call_duration_text(session)
            elif session.phase == "incoming":
                note = "未接听"
            else:
                note = "已取消"
            self._finish_call(session, note)
        else:
            self._stop_call_tasks()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
