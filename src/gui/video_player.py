"""Qt adapter for a seekable, in-process video stream."""

from __future__ import annotations

from PySide6.QtCore import QIODevice, QTimer, Qt, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtMultimediaWidgets import QVideoWidget
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QSlider, QVBoxLayout, QWidget

from src.attachments import AttachmentError


class VideoDevice(QIODevice):
    """Qt maintains the read position and calls readData on the decoder thread."""

    def __init__(self, stream, parent) -> None:
        super().__init__(parent)
        self.stream = stream
        self.failure = ""
        self.open(QIODevice.OpenModeFlag.ReadOnly | QIODevice.OpenModeFlag.Unbuffered)

    def size(self) -> int:
        return self.stream.size

    def isSequential(self) -> bool:
        return False

    def seek(self, pos: int) -> bool:
        return 0 <= pos <= self.size() and super().seek(pos)

    def readData(self, maximum: int) -> bytes:
        if self.failure or self.stream.closed:
            return b""
        try:
            return self.stream.read_at(self.pos(), maximum)
        except (AttachmentError, OSError) as exc:
            self.failure = str(exc) if isinstance(exc, AttachmentError) else "视频缓存不可用"
            self.setErrorString(self.failure)
            return b""

    def writeData(self, _data) -> int:
        return -1


def _time(ms: int) -> str:
    minutes, seconds = divmod(max(0, ms) // 1000, 60)
    return f"{minutes:02d}:{seconds:02d}"


class VideoDialog(QDialog):
    def __init__(self, parent, title: str, *, stream=None, path="", export=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(900, 558)
        self.failure = ""
        self.stream = stream
        self.device = VideoDevice(stream, self) if stream is not None else None
        self.path = path
        self.started = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        screen = QVideoWidget(self)
        screen.setStyleSheet("background:#111111;")
        screen.setMinimumSize(520, 290)
        layout.addWidget(screen, 1)
        bar = QWidget(self)
        bar.setObjectName("composer")
        row = QHBoxLayout(bar)
        row.setContentsMargins(12, 9, 12, 9)
        layout.addWidget(bar)
        self.toggle = QPushButton("播放", bar)
        self.toggle.setEnabled(False)
        self.slider = QSlider(Qt.Orientation.Horizontal, bar)
        self.slider.setAccessibleName("播放进度")
        self.slider.setRange(0, 0)
        self.slider.setEnabled(False)
        self.slider.setTracking(False)
        self.clock = QLabel("00:00 / 00:00", bar)
        self.note = QLabel("正在缓冲", bar)
        self.note.setObjectName("caption")
        row.addWidget(self.toggle)
        row.addWidget(self.slider, 1)
        row.addWidget(self.clock)
        row.addWidget(self.note)
        self.save = None
        if export is not None:
            self.save = QPushButton("加密副本", bar)
            self.save.setEnabled(False)
            self.save.clicked.connect(export)
            row.addWidget(self.save)

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.player.setVideoOutput(screen)
        self.player.errorOccurred.connect(self._error)
        self.toggle.clicked.connect(self._toggle)
        self.slider.sliderMoved.connect(self._clock)
        self.slider.valueChanged.connect(self._seek)
        self.poll = QTimer(self)
        self.poll.timeout.connect(self._refresh)

    def _toggle(self) -> None:
        if self.player.isPlaying():
            self.player.pause()
        else:
            self.player.play()

    def _clock(self, pos: int) -> None:
        self.clock.setText(f"{_time(pos)} / {_time(self.player.duration())}")

    def _seek(self, value: int) -> None:
        if self.player.isSeekable():
            self.player.setPosition(value)

    def _error(self, *_args) -> None:
        self.failure = (self.device.failure if self.device else "") or "无法播放这段视频，请检查视频格式或缓存"
        self.reject()

    def _refresh(self) -> None:
        stream = self.stream
        if stream is not None:
            fault = self.device.failure or stream.error
            if fault:
                self.failure = fault
                self.reject()
                return
            if self.save is not None:
                self.save.setEnabled(stream.complete)
            received = stream.received * 100 // max(1, stream.size)
            if stream.buffering or not stream.received:
                status = f"正在缓冲 · 已接收 {received}%"
            elif not stream.complete:
                status = f"已接收 {received}%" if received < 100 else "正在校验整段视频"
            else:
                status = "加密缓存"
            self.note.setText(status)
            if not stream.received and not stream.complete:
                return
        else:
            self.note.clear()
        if not self.started:
            self.started = True
            if self.device is not None:
                self.player.setSourceDevice(self.device)
            else:
                self.player.setSource(QUrl.fromLocalFile(self.path))
            if not self.failure:
                self.player.play()
            return
        self.toggle.setEnabled(True)
        self.toggle.setText("暂停" if self.player.isPlaying() else "播放")
        self.slider.setEnabled(self.player.isSeekable() and self.player.duration() > 0)
        if not self.slider.isSliderDown():
            self.slider.blockSignals(True)
            self.slider.setMaximum(max(0, self.player.duration()))
            self.slider.setValue(self.player.position())
            self.slider.blockSignals(False)
            self._clock(self.player.position())

    def run(self) -> str:
        self.poll.start(120)
        try:
            self.exec()
        finally:
            self.poll.stop()
            self.player.errorOccurred.disconnect(self._error)
            # Wake a blocked read before asking FFmpeg to join its worker threads.
            if self.stream is not None:
                self.stream.close()
            self.player.stop()
            self.player.setSource(QUrl())
            if self.device is not None:
                self.device.close()
            self.deleteLater()
        return self.failure
