"""Local Qt client for the shared LAN application. Keys stay in the Qt profile."""
from __future__ import annotations

import hashlib
import ipaddress
import os
from pathlib import Path
from urllib.parse import urlsplit

from PySide6.QtCore import QSettings, QStandardPaths, Qt, QUrl
from PySide6.QtNetwork import QSsl, QSslCertificate
from PySide6.QtWebEngineCore import (QWebEngineFileSystemAccessRequest, QWebEnginePage, QWebEnginePermission,
                                     QWebEngineProfile, QWebEngineProfileBuilder, QWebEngineSettings)
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog, QFormLayout, QHBoxLayout,
                               QLabel, QLineEdit, QMainWindow, QMessageBox, QPushButton)
from v2.lan.discovery import is_site_name
from v2.lan.tls import certificate_directory

PRIVATE_NETWORKS = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8")))


def lan_origin(value: str) -> str:
    parts = urlsplit(value.strip())
    if (parts.scheme != "https" or parts.username is not None or parts.password is not None
            or parts.path not in ("", "/") or parts.query or parts.fragment):
        raise ValueError("请输入局域网主机提供的完整 HTTPS 地址")
    host = parts.hostname or ""
    try:
        port = 443 if parts.port is None else parts.port
        if port == 0:
            raise ValueError("Invalid HTTPS port")
        if not is_site_name(host):
            ip = ipaddress.IPv4Address(host)
            if not any(ip in net for net in PRIVATE_NETWORKS):
                raise ValueError("Outside the LAN")
    except ValueError:
        raise ValueError("请检查主机的 .local 名称或局域网 IPv4 地址及端口") from None
    return f"https://{host}" + (f":{port}" if port != 443 else "")


def state_dir() -> Path:
    return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ECNUchat-LAN"


def choose_host(parent):
    settings = QSettings()
    previous = settings.value("lan/address", "", str)
    if not previous:
        addresses = list(state_dir().glob("site-*.local/ECNUchat-LAN.cer")) or list(state_dir().glob("*/ECNUchat-LAN.cer"))
        if len(addresses) == 1:
            host = addresses[0].parent.name.removeprefix("site-")
            previous = f"https://{host}:8443"
    dlg = QDialog(parent)
    dlg.setWindowTitle("加入局域网聊天")
    form = QFormLayout(dlg)
    url = QLineEdit(previous)
    url.setPlaceholderText("https://ecnuchat-studio-pc.local:8443")
    cert = QLineEdit(settings.value("lan/cert/" + previous, "", str))
    url.textEdited.connect(lambda value: cert.setText(settings.value("lan/cert/" + value.strip(), "", str)))
    cert.setPlaceholderText("已在系统中信任时可留空")
    browse = QPushButton("选择证书")

    def pick():
        file, _ = QFileDialog.getOpenFileName(dlg, "主机提供的 CA 证书", "", "证书 (*.cer *.der *.pem *.crt)")
        if file:
            cert.setText(file)

    browse.clicked.connect(pick)
    row = QHBoxLayout()
    row.addWidget(cert)
    row.addWidget(browse)
    form.addRow("主机地址", url)
    form.addRow("信任证书", row)
    hint = QLabel("与手机打开同一个 HTTPS 地址。首次连接请与主机持有人核对 CA 证书指纹。")
    hint.setWordWrap(True)
    form.addRow(hint)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    buttons.button(QDialogButtonBox.StandardButton.Ok).setText("进入聊天")
    buttons.accepted.connect(dlg.accept)
    buttons.rejected.connect(dlg.reject)
    form.addRow(buttons)
    while dlg.exec() == QDialog.DialogCode.Accepted:
        try:
            origin = lan_origin(url.text())
            explicit = Path(cert.text().strip()) if cert.text().strip() else None
            if explicit and not explicit.is_file():
                raise ValueError("找不到所选证书")
            settings.setValue("lan/address", origin)
            settings.setValue("lan/cert/" + origin, str(explicit or ""))
            return origin, explicit
        except ValueError as exc:
            hint.setText(str(exc))
    return None


class SitePage(QWebEnginePage):
    def __init__(self, profile, parent, origin):
        super().__init__(profile, parent)
        self.site = QUrl(origin)

    def same_site(self, url):
        return (url.scheme(), url.host(), url.port(443)) == ("https", self.site.host(), self.site.port(443))

    def acceptNavigationRequest(self, url, navigation_type, is_main_frame):
        return self.same_site(url)


class LanWindow(QMainWindow):
    def __init__(self, address: str, ca: Path | None = None):
        super().__init__()
        origin = lan_origin(address)
        self.setWindowTitle("ECNUchat · 局域网聊天")
        self.resize(1020, 720)
        self.setMinimumSize(380, 480)
        profile_id = "lan-" + hashlib.sha256(origin.encode()).hexdigest()[:24]
        data_root = os.environ.get("ECNU_DESKTOP_DATA") or QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
        directory = Path(data_root) / profile_id
        builder = QWebEngineProfileBuilder()
        builder.setPersistentStoragePath(str(directory))
        builder.setHttpCacheType(QWebEngineProfile.HttpCacheType.MemoryHttpCache)
        builder.setPersistentPermissionsPolicy(QWebEngineProfile.PersistentPermissionsPolicy.AskEveryTime)
        host = QUrl(origin).host()
        local_ca = certificate_directory(state_dir(), host) / "ECNUchat-LAN.cer"
        ca = ca or (local_ca if local_ca.is_file() else None)
        if ca:
            data = ca.read_bytes()
            certs = QSslCertificate.fromData(data, QSsl.EncodingFormat.Der) or QSslCertificate.fromData(data, QSsl.EncodingFormat.Pem)
            if len(certs) != 1 or certs[0].isNull():
                raise ValueError("无法读取主机 CA 证书")
            builder.setAdditionalTrustedCertificates(certs)
        self.profile = builder.createProfile(profile_id, self)
        if self.profile is None:
            raise ValueError("此局域网身份目录已被另一桌面窗口使用，请切回原窗口")
        self.view = QWebEngineView(self)
        self.page = SitePage(self.profile, self.view, origin)
        self.page.settings().setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, False)
        self.view.setPage(self.page)
        self.setCentralWidget(self.view)
        self.page.permissionRequested.connect(self._permission)
        self.page.fileSystemAccessRequested.connect(self._file_access)
        self.profile.downloadRequested.connect(self._download)
        self.page.newWindowRequested.connect(self._new_window)
        self.page.loadFinished.connect(self._loaded)
        self.view.setUrl(QUrl(origin + "/"))

    def _loaded(self, ok):
        if ok:
            self.statusBar().hide()
        else:
            self.statusBar().show()
            self.statusBar().showMessage("连接失败。请核对主机地址、网络和 CA 证书。")

    def _new_window(self, request):
        url = request.requestedUrl()
        if self.page.same_site(url) and url.path() == "/help":
            dialog = QDialog(self)
            dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            dialog.setWindowTitle("网页版使用说明")
            dialog.resize(640, 700)
            layout = QHBoxLayout(dialog)
            view = QWebEngineView(dialog)
            page = SitePage(self.profile, view, self.page.site.toString())
            view.setPage(page)
            layout.addWidget(view)
            request.openIn(page)
            dialog.show()

    def _permission(self, request):
        permitted = {QWebEnginePermission.PermissionType.MediaAudioCapture: "使用麦克风通话或录音",
                     QWebEnginePermission.PermissionType.ClipboardReadWrite: "访问剪贴板"}
        use = permitted.get(request.permissionType())
        if (use and self.page.same_site(request.origin())
                and QMessageBox.question(self, "设备权限", f"允许这个聊天页面{use}？") == QMessageBox.StandardButton.Yes):
            request.grant()
        else:
            request.deny()

    def _download(self, request):
        if request.page() != self.page or not self.page.same_site(self.page.url()):
            request.cancel()
            return
        name = Path(request.suggestedFileName()).name or "附件"
        path, _ = QFileDialog.getSaveFileName(self, "保存聊天文件", name)
        if not path:
            request.cancel()
            return
        dest = Path(path)
        request.setDownloadDirectory(str(dest.parent))
        request.setDownloadFileName(dest.name)
        request.accept()

    def _file_access(self, request):
        # The web client requests a single user-selected output file for
        # streaming large transfers. Never grant directory-wide access.
        path = request.filePath().toLocalFile()
        if (path and self.page.same_site(request.origin()) and
                request.handleType() == QWebEngineFileSystemAccessRequest.HandleType.File and
                QMessageBox.question(self, "保存聊天文件", "允许向选定的文件写入内容？\n"+path)
                == QMessageBox.StandardButton.Yes):
            request.accept()
        else:
            request.reject()
