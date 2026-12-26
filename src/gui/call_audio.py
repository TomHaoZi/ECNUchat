"""通话的麦克风和扬声器。钥匙不经过这里。"""

from __future__ import annotations

from collections import deque
from collections.abc import Callable

from PySide6.QtCore import QObject, QTimer

from src.call import FRAME_BYTES, SAMPLE_RATE
from src.gui.audio_devices import Microphone, speaker


class CallCapture(QObject):
    """16kHz 单声道，每 40 毫秒吐一帧。没有麦克风时 start 返回一句给人看的原因。"""

    def __init__(self) -> None:
        super().__init__()
        self._mic = Microphone(self, self._accept)
        self._buf = bytearray()
        self._on_frame: Callable[[bytes], None] | None = None

    def start(self, on_frame: Callable[[bytes], None]) -> str | None:
        self.stop()
        error = self._mic.start(SAMPLE_RATE)
        if not error:
            self._on_frame = on_frame
        return error

    def _accept(self, samples: bytes) -> None:
        self._buf.extend(samples)
        while len(self._buf) >= FRAME_BYTES and self._on_frame is not None:
            frame = bytes(self._buf[:FRAME_BYTES])
            del self._buf[:FRAME_BYTES]
            self._on_frame(frame)

    def stop(self) -> None:
        self._mic.stop()
        self._on_frame = None
        self._buf.clear()


class CallPlayback(QObject):
    """先攒三帧再开播，短抖动不把声音撕开。"""

    def __init__(self) -> None:
        super().__init__()
        self._sink = None
        self._io = None
        self._pending: deque[bytes] = deque()
        self._started = False
        self._timer = QTimer(self)
        self._timer.setInterval(20)
        self._timer.timeout.connect(self._drain)

    def start(self) -> str | None:
        self.stop()
        sink = speaker(self, SAMPLE_RATE)
        if sink is None:
            return "没有找到扬声器"
        from PySide6.QtMultimedia import QtAudio

        io = sink.start()
        if io is None or sink.error() != QtAudio.Error.NoError:
            sink.stop()
            sink.deleteLater()
            return "没有找到扬声器"
        self._sink = sink
        self._io = io
        self._timer.start()
        return None

    def push(self, pcm: bytes) -> None:
        if not pcm or self._sink is None:
            return
        self._pending.append(bytes(pcm))
        if not self._started and len(self._pending) >= 3:
            self._started = True
        if self._started:
            self._drain()

    def _drain(self) -> None:
        io = self._io
        if io is None or not self._started:
            return
        while self._pending:
            frame = self._pending[0]
            try:
                written = int(io.write(frame))
            except Exception:
                return
            if written <= 0:
                return
            if written >= len(frame):
                self._pending.popleft()
                continue
            self._pending[0] = frame[written:]
            return

    def stop(self) -> None:
        self._timer.stop()
        sink = self._sink
        self._sink = None
        self._io = None
        self._pending.clear()
        self._started = False
        if sink is not None:
            sink.stop()
            sink.deleteLater()
