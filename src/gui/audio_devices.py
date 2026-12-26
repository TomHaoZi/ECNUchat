"""Qt audio devices shared by voice notes and live calls. Multimedia stays optional."""

from __future__ import annotations

from collections.abc import Callable

from PySide6.QtCore import QObject


def _pcm_format(rate: int):
    from PySide6.QtMultimedia import QAudioFormat

    fmt = QAudioFormat()
    fmt.setSampleRate(rate)
    fmt.setChannelCount(1)
    fmt.setSampleFormat(QAudioFormat.SampleFormat.Int16)
    return fmt


def speaker(parent: QObject, rate: int):
    """Return an unstarted sink for either push or pull playback."""
    try:
        from PySide6.QtMultimedia import QAudioSink, QMediaDevices
    except (ImportError, OSError):
        return None
    device = QMediaDevices.defaultAudioOutput()
    fmt = _pcm_format(rate)
    if device.isNull() or not device.isFormatSupported(fmt):
        return None
    return QAudioSink(device, fmt, parent)


class Microphone(QObject):
    """Read complete mono Int16 samples. A read may split one sample in half."""

    def __init__(self, parent: QObject, consume: Callable[[bytes], None]) -> None:
        super().__init__(parent)
        self._consume = consume
        self._source = self._io = None
        self._tail = b""

    def start(self, rate: int) -> str | None:
        self.stop()
        try:
            from PySide6.QtMultimedia import QAudioSource, QMediaDevices, QtAudio
        except (ImportError, OSError):
            return "这台电脑还不能录音"
        device = QMediaDevices.defaultAudioInput()
        if device.isNull():
            return "没有找到麦克风"
        fmt = _pcm_format(rate)
        if not device.isFormatSupported(fmt):
            return "麦克风不支持录音所需的格式"
        source = QAudioSource(device, fmt, self)
        io = source.start()
        if io is None or source.error() != QtAudio.Error.NoError:
            source.stop()
            source.deleteLater()
            return "麦克风打不开"
        self._source, self._io = source, io
        io.readyRead.connect(self.pull)
        return None

    def pull(self) -> None:
        if self._io is None:
            return
        data = self._tail + bytes(self._io.readAll())
        end = len(data) - len(data) % 2
        self._tail = data[end:]
        if end:
            self._consume(data[:end])

    def stop(self, *, drain: bool = False) -> None:
        if self._source is None:
            return
        try:
            if drain:
                self.pull()
            self._io.readyRead.disconnect(self.pull)
        except RuntimeError:
            # Unplugging a device can invalidate the QIODevice before stop.
            pass
        finally:
            self._io = None
            self._tail = b""
            self._source.stop()
            self._source.deleteLater()
            self._source = None
