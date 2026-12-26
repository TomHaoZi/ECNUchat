"""Verify a frozen client (also used after MSI extraction and from the macOS DMG)."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import plistlib
import subprocess
import sys

from PyInstaller.archive.readers import CArchiveReader

if __package__:
    from .bundle_policy import REQUIRED_MODULES, excluded
else:
    from bundle_policy import REQUIRED_MODULES, excluded

FORBIDDEN = ("webengine", "webview", "webchannel", "chromium", "libcef")
SENSITIVE = (".db", ".db-wal", ".db-shm", ".sqlite", ".sqlite3", ".pfx", ".p12", ".key",
             ".dpapi", ".js", ".html", ".htm", ".mjs", ".wasm", ".sqlite3-wal")


def audit(bundle: Path, *, connected: bool) -> None:
    bundle = bundle.resolve(strict=True)
    mac = sys.platform == "darwin"
    binary = bundle / ("Contents/MacOS/ECNUchat" if mac else "ECNUchat.exe")
    if mac:
        info = plistlib.loads((bundle / "Contents/Info.plist").read_bytes())
        if not info.get("NSMicrophoneUsageDescription"):
            raise RuntimeError("Missing microphone permission string")

    members = [file for file in bundle.rglob("*") if file.is_file()]
    names = [file.relative_to(bundle).as_posix().lower() for file in members]
    if sys.platform == "win32":
        plugins = {Path(name).name for name in names}
        if "qschannelbackend.dll" not in plugins or "qopensslbackend.dll" in plugins:
            raise RuntimeError("The Windows updater must use Schannel without the Qt OpenSSL plugin")
    for file, name in zip(members, names):
        if not file.resolve().is_relative_to(bundle):
            raise RuntimeError(f"Resource outside bundle: {name}")
        if name.endswith(SENSITIVE) or file.name in ("accounts.json", "tls.pem", "native_deploy"):
            raise RuntimeError(f"Unexpected runtime data or web asset: {name}")
    profiles = {p.resolve() for p in members if p.suffix == ".ecnuchat"}
    if len(profiles) != int(connected):
        raise RuntimeError("Unexpected number of connection profiles")
    if connected:
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from src.desktop_profile import Endpoint
        Endpoint.read(profiles.pop())

    reader = CArchiveReader(str(binary))
    names += [name.lower() for name in reader.toc]
    pyz = next(name for name in reader.toc if name.lower().endswith(".pyz"))
    modules = reader.open_embedded_archive(pyz).toc
    names += [name.lower() for name in modules]
    blocked = [name for name in names if any(tag in name for tag in FORBIDDEN)]
    blocked.extend(name for name in modules if excluded(name))
    if blocked:
        raise RuntimeError(f"Not a standalone native client: {blocked[:6]}")
    for component in REQUIRED_MODULES:
        if component not in modules:
            raise RuntimeError(f"Missing client component: {component}")
    for asset in ("ecnu-science-building.png", "logo-mark.png", "notice.txt", "lgpl-3.0-only.txt", "multimedia"):
        if not any(asset in name for name in names):
            raise RuntimeError(f"Missing asset: {asset}")

    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    env.pop("PYTHONPATH", None)
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    checks = ["--check-install"]
    if connected:
        checks.append("--check-server")
    for arg in checks:
        subprocess.run([str(binary), arg], check=True, timeout=45, env=env, cwd=binary.parent,
                       creationflags=flags)
        print(arg, "ok", flush=True)
    print(f"Verified {len(members)} files and {len(modules)} Python modules; no web runtime or user data")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("bundle", type=Path)
    cli.add_argument("--connected", action="store_true", help="expect a profile and verify the service")
    args = cli.parse_args()
    audit(args.bundle, connected=args.connected)
