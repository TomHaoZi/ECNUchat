# -*- mode: python ; coding: utf-8 -*-
"""Build on the target OS. Only explicit, public client assets can be included."""
import importlib.metadata as metadata
import os
from pathlib import Path
import sys

from PyInstaller.utils.hooks import collect_submodules, copy_metadata
from PySide6.QtCore import QLibraryInfo

root = Path(SPECPATH).parent.resolve()
release = (root / "desktop/VERSION").read_text(encoding="ascii").strip()
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / "desktop"))
from bundle_policy import EXCLUDED_MODULES

icon_path = str(root / "prospectus" / "logo-mark.png")
darwin = sys.platform == "darwin"
if not darwin and sys.platform != "win32":
    raise RuntimeError("Build on Windows x64 or macOS")
datas = [
    (str(root / "desktop/VERSION"), "desktop"),
    (icon_path, "prospectus"),
    (str(root / "src/gui/assets/ecnu-science-building.png"), "src/gui/assets"),
    (str(root / "desktop/NOTICE.txt"), "."),
    (str(root / "desktop/licenses/*.txt"), "licenses"),
    (str(root / "LICENSE"), "."),
] + copy_metadata("keyring")
for name in [
    "cryptography", "websockets", "keyring", "rich", "markdown-it-py", "mdurl",
    "pygments", "pywin32-ctypes", "jaraco.classes", "jaraco.functools", "jaraco.context",
    "more-itertools", "cffi", "pycparser", "PyInstaller", "packaging", "importlib-metadata",
]:
    try:
        distribution = metadata.distribution(name)
    except metadata.PackageNotFoundError:
        continue
    for data in distribution.files or ():
        if ".dist-info" in str(data) and data.name.lower().startswith(("license", "copying", "notice")):
            datas.append((str(distribution.locate_file(data)), "licenses/" + name))
cpython = Path(sys.base_prefix) / "LICENSE.txt"
if not cpython.is_file():
    cpython = Path(os.__file__).parent / "LICENSE.txt"
if cpython.is_file():
    datas.append((str(cpython), "licenses/python"))

profile = os.environ.get("ECNUCHAT_BUNDLE_PROFILE")
if profile:
    from src.desktop_profile import Endpoint, PROFILE_NAME
    path = Path(profile).resolve(strict=True)
    if path.name != PROFILE_NAME or os.environ.get("GITHUB_ACTIONS"):
        raise ValueError("The public build must have no service configuration")
    Endpoint.read(path)
    safe = root / "build" / "public-profile" / PROFILE_NAME
    Endpoint.read(path).save(safe)
    datas.append((str(safe), "."))

binaries = []
hidden = ["keyring.backends.macOS" if darwin else "keyring.backends.Windows"]
if darwin:
    plugins = Path(QLibraryInfo.path(QLibraryInfo.LibraryPath.PluginsPath))
    for plugin in (plugins / "permissions").glob("*microphone*.dylib"):
        binaries.append((str(plugin), "PySide6/Qt/plugins/permissions"))
else:
    hidden += collect_submodules("win32ctypes.core.ctypes")

excluded = [
    *EXCLUDED_MODULES, "PyQt5", "PyQt6", "tkinter",
    "pytest", "IPython", "PIL", "PySide6.QtWebEngineCore", "PySide6.QtWebEngine",
    "PySide6.QtWebEngineWidgets", "PySide6.QtWebEngineQuick", "PySide6.QtWebView",
    "PySide6.QtWebChannel", "PySide6.QtWebSockets", "PySide6.QtQuick",
    "PySide6.QtQml", "PySide6.QtQuickWidgets", "PySide6.QtPdf", "PySide6.QtPdfWidgets",
]
a = Analysis([str(root / "src/gui/__main__.py")], pathex=[str(root)],
             binaries=binaries, datas=datas, hiddenimports=hidden, hookspath=[],
             hooksconfig={}, runtime_hooks=[], excludes=excluded,
             noarchive=False, optimize=0)
if sys.platform == "win32":
    # Qt probes available TLS plugins even before choosing the backend. Its
    # OpenSSL plugin can load unrelated DLLs from PATH during the update check.
    # Ship Schannel for Qt HTTPS. Keep CPython's own ssl DLLs for chat.
    a.binaries = [entry for entry in a.binaries
                  if Path(entry[0]).name.casefold() != "qopensslbackend.dll"]
pyz = PYZ(a.pure)
win_version = None
if not darwin:
    from PyInstaller.utils.win32 import versioninfo as vi
    numbers = tuple(map(int, release.split("."))) + (0,)
    info = {"CompanyName": "ECNUchat", "ProductName": "ECNUchat",
            "FileDescription": "ECNUchat", "OriginalFilename": "ECNUchat.exe",
            "ProductVersion": release, "FileVersion": release + ".0"}
    win_version = vi.VSVersionInfo(
        ffi=vi.FixedFileInfo(filevers=numbers, prodvers=numbers),
        kids=[
            vi.StringFileInfo([vi.StringTable("080404B0", [
                vi.StringStruct(key, value) for key, value in info.items()])]),
            vi.VarFileInfo([vi.VarStruct("Translation", [2052, 1200])]),
        ],
    )
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name="ECNUchat", debug=False,
          bootloader_ignore_signals=False, strip=False, upx=False, console=False,
          disable_windowed_traceback=False, icon=icon_path, version=win_version)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name="ECNUchat")
if darwin:
    app = BUNDLE(coll, name="ECNUchat.app", icon=icon_path,
                 bundle_identifier="org.ecnuchat.desktop", version=release,
                 info_plist={
                     "CFBundleDisplayName": "ECNUchat",
                     "CFBundleShortVersionString": release,
                     "CFBundleVersion": "100",
                     "NSHighResolutionCapable": True,
                     "NSMicrophoneUsageDescription": "ECNUchat 使用麦克风录制语音消息和进行语音通话。",
                     "LSMinimumSystemVersion": "14.0",
                 })
