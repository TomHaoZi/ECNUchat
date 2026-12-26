"""In-memory, visibility-aware feed. No widgets or database access."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Any

from websockets.exceptions import ConnectionClosed

from src.client_core.conversations import Incoming
from src.shared.wire import ProtocolError
from src.social import MAX_MOMENT_IMAGE_CHARS


class MomentFeed:
    def __init__(self, username: str, rows: list[dict], request: Callable[..., Awaitable[dict]],
                 friend_names: Callable[[], set[str]], emit: Callable[[Incoming], None]) -> None:
        self.username = username
        self.rows = rows
        self.request = request
        self.friend_names = friend_names
        self.emit = emit
        self.visible = True
        self.ready = False
        self.task: asyncio.Task | None = None
        self._dirty = self._notify = False

    def friends_changed(self, current: set[str]) -> None:
        # Evict inaccessible posts immediately, even if the next refresh fails.
        allowed = current | {self.username}
        self.rows[:] = [row for row in self.rows if row.get("author") in allowed]
        if self.task is not None:
            self._dirty = True
        elif self.visible and self.ready:
            self.schedule(notify=True)

    def show(self, visible: bool) -> None:
        """The desktop only follows the feed while its tab is open."""
        self.visible = visible
        self.ready = False
        if visible:
            self.schedule(notify=True)

    def schedule(self, *, notify: bool) -> asyncio.Task:
        self._dirty = True
        self._notify |= notify
        if self.task is None:
            self.task = asyncio.create_task(self._sync())
            # Background pushes have no awaiting caller to observe errors.
            self.task.add_done_callback(self._finished)
        return self.task

    @staticmethod
    def _finished(task: asyncio.Task) -> None:
        if not task.cancelled():
            task.exception()  # _sync reports background errors through the inbox.

    async def refresh(self) -> None:
        await asyncio.shield(self.schedule(notify=False))

    async def _sync(self) -> None:
        """At most one active feed fetch. A change during I/O schedules a fresh read."""
        try:
            while self._dirty and self.visible:
                self._dirty = False
                feed = await self.request({"type": "moment_feed"}, "moment_feed")
                if self._dirty or not self.visible:
                    continue
                allowed = self.friend_names() | {self.username}
                rows = [
                    dict(row) for row in feed.get("moments") or []
                    if row.get("author") in allowed
                ]
                await self._load_images(rows)
                if self._dirty or not self.visible:
                    continue
                changed = rows != self.rows or not self.ready
                self.rows[:] = rows
                self.ready = True
                if self._notify and changed and self.visible:
                    self.emit(Incoming("系统", "", None, "moment"))
        except Exception:
            if self.visible:
                self.rows.clear()
                self.ready = True
                if self._notify:
                    self.emit(Incoming("系统", "", None, "moment", "朋友圈刷新失败，请重新打开"))
            raise
        finally:
            self._notify = False
            self.task = None

    async def _load_images(self, rows: list[dict[str, Any]]) -> None:
        # Posts are immutable. Reuse an image only after this session's fresh
        # authorized feed confirms the same post, author, creation time and photo.
        def key(row: dict[str, Any]) -> tuple:
            return row.get("id"), row.get("author"), row.get("created")

        known = {key(row): row["image"] for row in self.rows if row.get("image")}

        async def load(row: dict[str, Any]) -> None:
            cached = known.get(key(row))
            if cached:
                row["image"] = cached
                return
            try:
                result = await self.request(
                    {"type": "moment_get", "id": row["id"], "image_only": True}, "moment_item"
                )
            except (ProtocolError, TimeoutError, OSError, ConnectionClosed):
                return
            detail = result.get("moment") or {}
            image = detail.get("image")
            if (key(detail) == key(row) and isinstance(image, str)
                    and 0 < len(image) <= MAX_MOMENT_IMAGE_CHARS):
                row["image"] = image

        pictures = [row for row in rows if row.get("has_image")][:8]
        for start in range(0, len(pictures), 4):
            if self._dirty or not self.visible:
                return
            await asyncio.gather(*(load(row) for row in pictures[start:start + 4]))

    async def change(self, action: str, **fields: Any) -> dict:
        result = await self.request({"type": action, **fields}, "moment_ok")
        if action == "moment_delete":
            self.rows[:] = [item for item in self.rows if item.get("id") != fields.get("id")]
        await self._after_change()
        return result

    async def _after_change(self) -> None:
        # moment_ok already committed the change. A read error must not prompt
        # the user to post the same thing twice.
        if not self.visible:
            return
        try:
            await self.refresh()
        except Exception:
            self.emit(Incoming("系统", "操作已保存，朋友圈暂未刷新", None, "presence"))
