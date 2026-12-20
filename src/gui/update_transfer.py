"""Single, asynchronous HTTPS transfer. The chat connection and account never participate."""
from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile

from PySide6.QtCore import QIODevice, QObject, QSaveFile, QStandardPaths, QTimer, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkReply, QNetworkRequest

from src.gui.releases import LATEST, VERSION, Release, select_release

_CDN = {"release-assets.githubusercontent.com", "objects.githubusercontent.com",
        "github-releases.githubusercontent.com"}
_MAX_METADATA = 1024 * 1024


class UpdateTransfer(QObject):
    found = Signal(object)
    saved = Signal(object)
    failed = Signal(str)
    progress = Signal(int)

    def __init__(self, parent):
        super().__init__(parent)
        self.network = QNetworkAccessManager(self)
        self.deadline = QTimer(self, singleShot=True)
        self.deadline.timeout.connect(lambda: self._fail("连接超时，请稍后重试。"))
        self.reply = None
        self.file = None
        self.folder = None
        self.asset = None

    def start(self, asset: Release | None = None):
        self.cancel()
        self.asset = asset
        self.redirects = self.received = 0
        self.metadata = bytearray()
        if asset:
            location = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.DownloadLocation)
            try:
                if not location:
                    raise OSError
                Path(location).mkdir(parents=True, exist_ok=True)
                self.folder = Path(tempfile.mkdtemp(prefix=f"ECNUchat-{asset.number}-", dir=location))
            except OSError:
                self._fail("无法创建下载目录。请检查本机权限和剩余空间。")
                return
            self.file = QSaveFile(str(self.folder / asset.name))
            if not self.file.open(QIODevice.OpenModeFlag.WriteOnly):
                self._fail("无法保存更新包。")
                return
            self.hash = hashlib.sha256()
        self.deadline.start(30 * 60_000 if asset else 20_000)
        self._request(QUrl(asset.download if asset else LATEST))

    def _request(self, url: QUrl):
        req = QNetworkRequest(url)
        req.setTransferTimeout(45_000)
        req.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute,
                         QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        req.setRawHeader(b"User-Agent", f"ECNUchat/{VERSION}".encode("ascii"))
        req.setRawHeader(b"Accept-Encoding", b"identity")
        if not self.asset:
            req.setRawHeader(b"Accept", b"application/vnd.github+json")
        self.reply = self.network.get(req)
        self.reply.setReadBufferSize(256 * 1024)
        self.reply.readyRead.connect(self._read)
        self.reply.finished.connect(self._finished)

    def _read(self):
        reply = self.reply
        if reply is None:
            return
        chunk = bytes(reply.readAll())
        if reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute) != 200:
            return
        self.received += len(chunk)
        if self.received > (self.asset.size if self.asset else _MAX_METADATA):
            self._fail("返回的文件过大，已停止下载。")
        elif not self.asset:
            self.metadata.extend(chunk)
        elif self.file.write(chunk) != len(chunk):
            self._fail("无法写入更新包，请检查磁盘空间。")
        else:
            self.hash.update(chunk)
            self.progress.emit(100 * self.received // self.asset.size)

    def _finished(self):
        if self.sender() is not self.reply:
            return
        self._read()
        if self.reply is None:
            return
        reply, self.reply = self.reply, None
        reply.deleteLater()
        code = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
        if self.asset and code in (301, 302, 303, 307, 308):
            dest = reply.attribute(QNetworkRequest.Attribute.RedirectionTargetAttribute)
            if (not isinstance(dest, QUrl) or not dest.isValid() or dest.scheme() != "https"
                    or dest.host() not in _CDN or dest.port(443) != 443 or dest.userInfo()
                    or self.redirects >= 3 or self.received):
                self._fail("下载地址不受信任，已停止。")
                return
            self.redirects += 1
            self._request(dest)
            return
        self.deadline.stop()
        if not self.asset and code == 404:
            self._fail("GitHub 暂未提供可用的正式版本。")
        elif code in (403, 429):
            self._fail("GitHub 暂时限制了请求，请稍后重试。")
        elif code != 200 or reply.error() != QNetworkReply.NetworkError.NoError:
            self._fail("无法从 GitHub 获取更新，请检查网络后重试。")
        elif not self.asset:
            try:
                selected = select_release(bytes(self.metadata))
            except (ValueError, RecursionError):
                self._fail("发布信息异常，或没有适用于本机且带校验值的安装包。")
            else:
                self.found.emit(selected)
        elif self.received != self.asset.size or self.hash.hexdigest() != self.asset.sha256:
            self._fail("更新包不完整或 SHA-256 不匹配，已丢弃。")
        elif not self.file.commit():
            self._fail("无法保存更新包。")
        else:
            path = self.folder / self.asset.name
            self.file = self.folder = None
            self.saved.emit(path)

    def _fail(self, reason):
        self.cancel()
        self.failed.emit(reason)

    def cancel(self):
        self.deadline.stop()
        if self.reply is not None:
            reply, self.reply = self.reply, None
            reply.abort()
            reply.deleteLater()
        if self.file is not None:
            if self.file.isOpen():
                self.file.cancelWriting()
                self.file.commit()
            self.file = None
        if self.folder:
            try:
                self.folder.rmdir()  # Only the new, empty directory from this transfer.
            except OSError:
                pass
            self.folder = None
