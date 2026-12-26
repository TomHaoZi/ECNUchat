"""Play a voice note without putting audio resources in the main window."""

from __future__ import annotations

import time
from collections.abc import Callable

from PySide6.QtCore import QBuffer, QIODevice, QObject, QTimer

from src.gui.audio_devices import speaker
from src.gui.chat_view import MessageList
from src.gui.logic import ChatItem
from src.voice import duration_ms


class VoicePlayback(QObject):
    def __init__(self, messages: MessageList, submit: Callable, toast: Callable) -> None:
        super().__init__(messages)
        self.messages = messages
        self.submit = submit
        self.show_toast = toast
        self.token = ""
        self._sink = self._buffer = None
        self._timer = QTimer(self)
        self._timer.setInterval(80)
        self._timer.timeout.connect(self._poll)

    def toggle(self, item: ChatItem) -> None:
        attachment = item.attachment if isinstance(item.attachment, dict) else {}
        if self.token == item.key:
            self.stop()
            return
        pcm = attachment.get("pcm")
        if isinstance(pcm, (bytes, bytearray)) and pcm:
            self._play_pcm(item, bytes(pcm), int(attachment.get("rate") or 16000))
            return
        if item.state == "sending":
            self.show_toast("语音还在接收")
            return
        file_id = str(attachment.get("file_id") or attachment.get("id") or "")
        if not file_id:
            self.show_toast("语音不在本机", error=True)
            return
        self.stop()
        self.token = item.key
        self._set_ratio(0.0)
        self.submit("open_voice", id=file_id, token=item.key)

    def accept(self, data: dict) -> None:
        token = str(data.get("token") or "")
        if not token or token != self.token:
            return
        item = self._item_by_key(token)
        pcm = data.get("pcm")
        if item is None or not isinstance(pcm, (bytes, bytearray)) or not pcm:
            self.stop()
            self.show_toast(str(data.get("error") or "语音解不开"), error=True)
            return
        rate = int(data.get("rate") or 16000)
        self._play_pcm(item, bytes(pcm), rate)

    def _item_by_key(self, key: str) -> ChatItem | None:
        for item in self.messages.items():
            if item.key == key:
                return item
        return None

    def _play_pcm(self, item: ChatItem, pcm: bytes, rate: int) -> None:
        self.stop()
        sink = speaker(self, rate)
        if sink is None:
            self.show_toast("没有可用的扬声器或不支持该格式", error=True)
            return
        from PySide6.QtMultimedia import QtAudio

        self._sink = sink
        self._buffer = QBuffer(self)
        self._buffer.setData(pcm)
        if not self._buffer.open(QIODevice.OpenModeFlag.ReadOnly):
            self.stop()
            self.show_toast("语音解不开", error=True)
            return
        sink.start(self._buffer)
        if sink.error() != QtAudio.Error.NoError:
            self.stop()
            self.show_toast("语音播放失败", error=True)
            return
        self.token = item.key
        self._duration = max(1, duration_ms(pcm, rate))
        self._started = time.monotonic()
        self._timer.start()
        self._set_ratio(0.0)

    def _poll(self) -> None:
        from PySide6.QtMultimedia import QtAudio

        sink = self._sink
        if sink is None:
            return
        heard = int(sink.processedUSecs())
        idle = sink.state() == QtAudio.State.IdleState
        if sink.error() != QtAudio.Error.NoError or (idle and not heard and time.monotonic() - self._started > 1.2):
            self.show_toast("这台电脑暂时放不了语音", error=True)
            self.stop()
        elif idle and heard:
            self.stop()
        else:
            self._set_ratio(min(1.0, heard / (1000 * self._duration)))

    def _set_ratio(self, ratio: float, *, playing: bool = True) -> None:
        item = self._item_by_key(self.token)
        if item is not None and isinstance(item.attachment, dict):
            item.attachment.update(playing=playing, play_ratio=ratio)
            self.messages.viewport().update()

    def stop(self) -> None:
        self._timer.stop()
        if self._sink is not None:
            self._sink.stop()
            self._sink.deleteLater()
            self._sink = None
        if self._buffer is not None:
            self._buffer.close()
            self._buffer.deleteLater()
            self._buffer = None
        if self.token:
            self._set_ratio(0.0, playing=False)
            self.token = ""
