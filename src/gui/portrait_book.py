"""Session-scoped avatar lookup shared by visible widgets and list delegates."""

from __future__ import annotations

from collections import OrderedDict
import time

from PySide6.QtCore import QObject, Signal

from src.gui.widgets import clear_avatar_cache, image_from_avatar


class PortraitBook(QObject):
    changed = Signal()

    def __init__(self, owner: str, submit, parent: QObject) -> None:
        super().__init__(parent)
        self.owner = owner
        self.submit = submit
        self.online = False
        self.own = ""
        self._entries: dict[str, tuple[str, str]] = {}
        self._cache: OrderedDict[tuple[str, str], str] = OrderedDict()
        self._pending: set[tuple[str, str]] = set()
        self._retry: dict[tuple[str, str], float] = {}

    def set_online(self, online: bool) -> None:
        self.online = online
        if not online:
            self._pending.clear()
            self._retry.clear()

    def sync(self, data: dict) -> None:
        self.set_online(bool(data.get("connected", self.online)))
        profile = data.get("profile") or {}
        own = str(profile.get("avatar_hd") or profile.get("avatar") or "")
        entries = {str(item["username"]): (str(item.get("avatar") or ""), str(item.get("avatar_ref") or ""))
                   for item in data.get("friends") or () if item.get("username")}
        if self.own == own and self._entries == entries:
            return
        self.own, self._entries = own, entries
        for mapping in (self._cache, self._retry):
            for key in list(mapping):
                if not self._current(key):
                    del mapping[key]
        clear_avatar_cache()
        self.changed.emit()

    def _current(self, key: tuple[str, str]) -> bool:
        name, version = key
        return name in self._entries and self._entries[name][1] == version

    def resolve(self, name: str) -> str:
        """Called from paint only. Return the thumbnail immediately on cache misses."""
        if name == self.owner:
            return self.own
        thumb, version = self._entries.get(name, ("", ""))
        if len(version) != 64:
            return thumb
        key = (name, version)
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        if (self.online and key not in self._pending and len(self._pending) < 4
                and time.monotonic() >= self._retry.get(key, 0)):
            self._pending.add(key)
            self.submit("avatar_get", username=name, version=version)
        return thumb

    def received(self, name: str, version: str, token: str) -> None:
        key = (name, version)
        if key not in self._pending:
            return
        self._pending.discard(key)
        if self._current(key):
            if token and image_from_avatar(token) is not None:
                self._retry.pop(key, None)
                self._cache[key] = token
                if len(self._cache) > 96:
                    self._cache.popitem(last=False)
            else:
                self._retry[key] = time.monotonic() + 60
        # Bring the new photo on screen and make slots available for visible rows.
        self.changed.emit()

    def clear(self) -> None:
        self.set_online(False)
        self.own = ""
        self._entries.clear()
        self._cache.clear()
        clear_avatar_cache()
