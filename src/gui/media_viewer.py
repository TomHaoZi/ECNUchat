"""Attachment dialogs and media playback. The application owns cache access."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtWidgets import (
    QDialog, QFileDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from src.attachments import discard_playback_file
from src.gui.logic import ChatItem
from src.gui.playback import VoicePlayback


class MediaViewer:
    def __init__(self, parent: QWidget, submit: Callable, toast: Callable, voice: VoicePlayback) -> None:
        self.parent = parent
        self.submit = submit
        self.show_toast = toast
        self.voice = voice
        self.opening_video = False

    def open(self, item: ChatItem) -> None:
        attachment = item.attachment or {}
        kind = str(attachment.get("media") or "file")
        if kind == "voice":
            self.voice.toggle(item)
            return
        if kind == "image" and (attachment.get("id") or attachment.get("data")):
            raw = attachment.get("data")
            title = str(attachment.get("name") or "图片")
            if isinstance(raw, (bytes, bytearray)) and raw:
                self.show_image(bytes(raw), title)
                return
            file_id = str(attachment.get("id") or "")
            if not file_id:
                self.show_toast("图片不在本机", error=True)
                return
            self.submit("open_image", id=file_id, title=title)
            self.show_toast("正在从加密缓存打开")
            return
        if attachment.get("encrypted"):
            file_id = str(attachment.get("file_id") or "")
            if item.state == "sending" or not file_id:
                self.show_toast("视频还在接收")
                return
            if self.opening_video:
                return
            self.opening_video = True
            self.submit(
                "materialize_video",
                file_id=file_id,
                title=str(attachment.get("name") or "视频"),
            )
            self.show_toast("正在从加密缓存打开")
            return
        path = str(attachment.get("path") or "")
        if not path or not Path(path).is_file():
            self.show_toast("文件不在本机", error=True)
            return
        if kind == "image":
            self.show_image(path, str(attachment.get("name") or "图片"))
        elif kind == "video":
            self.show_video(path, str(attachment.get("name") or "视频"))
        else:
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def save(self, item: ChatItem, conv: str) -> None:
        attachment = item.attachment or {}
        if not attachment.get("can_save"):
            self.show_toast("这个聊天是私密的，不能把图片或视频另存成明文", error=True)
            return
        name = str(attachment.get("name") or "媒体")
        dest, _selected = QFileDialog.getSaveFileName(self.parent, "另存为", name)
        if not dest:
            return
        self.submit(
            "save_attachment",
            conv=conv,
            body=item.raw,
            dest=dest,
            id=str(attachment.get("id") or attachment.get("file_id") or ""),
            mime=str(attachment.get("mime") or ""),
        )

    def download(self, item: ChatItem) -> None:
        attachment = item.attachment or {}
        self._save_encrypted_copy(
            str(attachment.get("file_id") or ""),
            str(attachment.get("name") or "视频"),
            ready=bool(attachment.get("encrypted")) and item.state != "sending",
        )

    def _save_encrypted_copy(self, file_id: str, name: str, *, ready: bool = True) -> None:
        if not ready or not file_id:
            self.show_toast("这支视频没有加密缓存", error=True)
            return
        stem = Path(name).stem or "视频"
        dest, _selected = QFileDialog.getSaveFileName(
            self.parent,
            "下载加密副本",
            f"{stem}.evideo",
            "加密视频 (*.evideo)",
        )
        if not dest:
            return
        if not dest.endswith(".evideo"):
            dest = dest + ".evideo"
        self.submit("export_video", file_id=file_id, dest=dest)

    def show_image(self, source: bytes | str, title: str) -> None:
        pixmap = QPixmap()
        loaded = pixmap.loadFromData(source) if isinstance(source, bytes) else pixmap.load(source)
        if not loaded:
            self.show_toast("图片暂时打不开", error=True)
            return
        dialog = QDialog(self.parent)
        dialog.setWindowTitle(title)
        layout = QVBoxLayout(dialog)
        label = QLabel(dialog)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        screen = self.parent.screen()
        if screen is not None:
            area = screen.availableGeometry()
            pixmap = pixmap.scaled(
                min(pixmap.width(), int(area.width() * 0.8)),
                min(pixmap.height(), int(area.height() * 0.8)),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        label.setPixmap(pixmap)
        layout.addWidget(label)
        dialog.exec()
        dialog.deleteLater()

    def show_video(self, path: str, title: str, file_id: str = "") -> None:
        try:
            self._play(path, title, file_id)
        except (ImportError, OSError, RuntimeError):
            if file_id:
                self.show_toast("此设备暂时无法在聊天内播放视频", error=True)
            else:
                QDesktopServices.openUrl(QUrl.fromLocalFile(path))
        finally:
            self.opening_video = False
            if file_id and not discard_playback_file(path, file_id):
                # A Windows multimedia backend may release the file asynchronously.
                QTimer.singleShot(500, lambda: discard_playback_file(path, file_id))

    def _play(self, path: str, title: str, file_id: str) -> None:
        from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
        from PySide6.QtMultimediaWidgets import QVideoWidget

        dialog = QDialog(self.parent)
        dialog.setWindowTitle(title)
        dialog.resize(960, 540)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        screen = QVideoWidget(dialog)
        screen.setStyleSheet("background:#111111;")
        screen.setMinimumSize(640, 360)
        layout.addWidget(screen, 1)
        if file_id:
            bar = QWidget(dialog)
            bar.setObjectName("composer")
            bar_layout = QHBoxLayout(bar)
            bar_layout.setContentsMargins(12, 8, 12, 8)
            note = QLabel("本机缓存已加密。关闭播放器时会清理临时文件。")
            note.setObjectName("caption")
            save = QPushButton("下载加密副本")
            save.setObjectName("saveEncrypted")
            save.clicked.connect(lambda: self._save_encrypted_copy(file_id, title))
            bar_layout.addWidget(note, 1)
            bar_layout.addWidget(save)
            layout.addWidget(bar)
        player = QMediaPlayer(dialog)
        audio = QAudioOutput(dialog)
        player.setAudioOutput(audio)
        player.setVideoOutput(screen)

        def on_error(_code, text: str) -> None:
            dialog.reject()
            if text:
                self.show_toast(text, error=True)
            if not file_id:
                QDesktopServices.openUrl(QUrl.fromLocalFile(path))

        player.errorOccurred.connect(on_error)
        try:
            player.setSource(QUrl.fromLocalFile(path))
            if player.error() == QMediaPlayer.Error.NoError:
                player.play()
                if player.error() == QMediaPlayer.Error.NoError:
                    dialog.exec()
        finally:
            player.errorOccurred.disconnect(on_error)
            player.stop()
            player.setSource(QUrl())
            dialog.deleteLater()
