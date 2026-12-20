"""Release selection for the native desktop. Never follow a URL supplied in release notes."""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import platform
import re
import sys

REPO = "TomHaoZi/ECNUchat"
RELEASES = f"https://github.com/{REPO}/releases"
LATEST = f"https://api.github.com/repos/{REPO}/releases/latest"
VERSION = (Path(__file__).resolve().parents[2] / "desktop/VERSION").read_text("ascii").strip()
MAX_PACKAGE = 512 * 1024 * 1024


def version(text: str) -> tuple[int, ...]:
    if not isinstance(text, str) or not re.fullmatch(r"v?(?:0|[1-9][0-9]{0,4})(?:\.(?:0|[1-9][0-9]{0,4})){2}", text):
        raise ValueError("仅接受 v主版本.次版本.修订号 格式的正式版。")
    return tuple(map(int, text.removeprefix("v").split(".")))


def package_type() -> str:
    arch = platform.machine().lower()
    if sys.platform == "win32" and arch in ("amd64", "x86_64"):
        return "Windows-x64.msi"
    if sys.platform == "darwin" and arch in ("arm64", "x86_64"):
        return f"macOS-{arch}.dmg"
    raise ValueError("当前平台没有对应的自动更新包。")


@dataclass(frozen=True)
class Release:
    tag: str
    name: str
    size: int
    sha256: str
    notes: str

    @property
    def number(self) -> str:
        return self.tag.removeprefix("v")

    @property
    def download(self) -> str:
        return f"{RELEASES}/download/{self.tag}/{self.name}"


def select_release(raw: bytes) -> Release | None:
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get("draft") is not False or data.get("prerelease") is not False:
        raise ValueError("无法确认正式发布状态。")
    tag = data.get("tag_name")
    if version(tag) <= version(VERSION):
        return None
    number = tag.removeprefix("v")
    suffix = package_type()
    # Names from the official build scripts, with optional release number.
    names = {f"ECNUchat-{prefix}{suffix}" for prefix in ("", number + "-", "v" + number + "-")}
    assets = data.get("assets")
    if not isinstance(assets, list):
        raise ValueError("发布信息缺少安装包列表。")
    matches = [a for a in assets if isinstance(a, dict) and a.get("name") in names
               and a.get("state") == "uploaded"]
    if len(matches) != 1:
        raise ValueError(f"已发布 {number}，但缺少唯一匹配的 {suffix} 安装包。")
    asset = matches[0]
    digest = asset.get("digest")
    size = asset.get("size")
    if type(size) is not int or not 0 < size <= MAX_PACKAGE:
        raise ValueError("更新包大小不符合限制。")
    if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
        raise ValueError("GitHub 尚未提供安装包的 SHA-256 校验值。")
    notes = data.get("body")
    return Release(tag, asset["name"], size, digest[7:].lower(),
                   notes.strip()[:600] if isinstance(notes, str) else "")
