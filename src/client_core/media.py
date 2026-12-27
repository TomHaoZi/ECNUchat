"""Attachment jobs, encrypted media cache and explicit local exports."""

from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Any

from src.attachments import (
    FileMeta,
    AttachmentError,
    atomic_output,
    attachment_root,
    attachment_view,
    cached_chunks,
    export_cipher_pack,
    guess_mime,
    history_body,
    materialize_plain,
    media_kind,
    meta_from_dict,
    meta_to_dict,
    new_file_meta,
    open_bytes,
    parse_history_body,
    place_local_copy,
    resolve_rel,
    seal_path,
)
from src.client_core.store import ClientStore
from src.client_core.video_stream import VideoSource
from src.shared.wire import ProtocolError
from src.voice import read_voice


IMAGE_PREVIEW_LIMIT = 12 * 1024 * 1024


class MediaLibrary:
    def __init__(self, store: ClientStore) -> None:
        self.store = store

    def new_job(
        self,
        *,
        local_id: str,
        conv: str,
        group: str | None,
        recipients: list[str],
        caption: str,
        path: str | None,
        data: bytes | None,
        filename: str | None,
        mime: str | None,
        voice: dict | None = None,
        streaming: bool = False,
    ) -> dict[str, Any]:
        if data is None:
            if not path:
                raise ProtocolError("没有要发送的文件")
            source = Path(path)
            if not source.is_file():
                raise ProtocolError("文件不存在")
            size = source.stat().st_size
            filename = filename or source.name
        else:
            source = bytes(data)
            size = len(source)
            filename = filename or "file"
        chosen_mime = mime or guess_mime(filename)
        voice_meta = read_voice(voice, chosen_mime) if voice is not None else None
        if voice is not None and voice_meta is None:
            raise ProtocolError("语音无效")
        root = attachment_root(self.store.path)
        media = media_kind(chosen_mime) in {"image", "video"} or voice_meta is not None
        try:
            if media:
                meta = seal_path(source, root / "cipher", filename, chosen_mime, streaming=streaming)
                rel = f"cipher/{meta.file_id.hex()}"
            else:
                meta = new_file_meta(size, filename, mime)
                rel = f"files/{meta.file_id.hex()}/{meta.name}"
                if isinstance(source, Path):
                    place_local_copy(source, root / rel)
                else:
                    with atomic_output(root / rel) as handle:
                        handle.write(source)
        except AttachmentError as exc:
            raise ProtocolError(exc.message) from exc
        return {
            "local_id": local_id,
            "conv": conv,
            "group": group,
            "recipients": recipients,
            "caption": caption,
            "meta": meta_to_dict(meta),
            "rel": rel,
            "sealed": media,
            "media": media,
            "enveloped": [],
            "uploaded": False,
            "logged": False,
            "history": "",
            "voice": voice_meta,
        }

    @staticmethod
    def history_body(record: dict[str, Any]) -> str:
        meta = meta_from_dict(record["meta"])
        media = bool(record.get("media"))
        return history_body(
            name=meta.name,
            mime=meta.mime,
            size=meta.size,
            sha256=meta.sha256,
            rel_path="" if media else str(record["rel"]),
            caption=str(record.get("caption") or ""),
            store="cipher" if not media and record.get("sealed") else "plain",
            blob_id=meta.file_id.hex() if media else None,
            saved=not media,
            voice=record.get("voice") if media else None,
        )

    def _media_folder(self, meta: FileMeta) -> Path:
        root = attachment_root(self.store.path)
        cipher = root / "cipher" / meta.file_id.hex()
        legacy = root / "cache" / meta.file_id.hex()
        return legacy if not cipher.is_dir() and legacy.is_dir() else cipher

    def video_source(self, file_id: str) -> VideoSource:
        meta = self._media_meta(file_id)
        if media_kind(meta.mime) != "video":
            raise ProtocolError("附件不是视频")
        return VideoSource(meta, self._media_folder(meta))

    async def export_video(self, file_id: str, dest: str) -> None:
        meta = self._media_meta(file_id)
        await asyncio.to_thread(export_cipher_pack, self._media_folder(meta), meta, Path(dest))

    def privacy_level(self, conv: str) -> str:
        """会话私密等级：low 是普通，high 是私密。"""
        return self.store.get_conversation_privacy(conv) or "low"

    def media_save_allowed(self, conv: str, mime: str) -> bool:
        """私密聊天不把图片和视频另存成明文。普通文件不受影响。"""
        if self.privacy_level(conv) == "high" and media_kind(mime or "") in {"image", "video"}:
            return False
        return True

    def _media_meta(self, blob_id: str) -> FileMeta:
        raw = self.store.load_media_meta(blob_id)
        if raw is None:
            raise ProtocolError("媒体元数据缺失")
        meta = meta_from_dict(raw)
        if meta.file_id.hex() != blob_id:
            raise ProtocolError("媒体编号不一致")
        return meta

    def media_plaintext(self, blob_id: str) -> bytes:
        """从加密缓存解出明文，只放在内存里。"""
        meta = self._media_meta(blob_id)
        folder = self._media_folder(meta)
        try:
            return open_bytes(meta, cached_chunks(meta, folder))
        except FileNotFoundError as exc:
            raise ProtocolError("媒体密文缺失") from exc

    def view(self, conv: str, body: str, *, pending: bool = False,
             private: bool | None = None) -> dict[str, Any] | None:
        """One presentation policy for active transfers, arrivals and restored messages."""
        view = attachment_view(self.store.path, body)
        if view is None:
            return None
        if private is None:
            private = self.privacy_level(conv) == "high"
        kind = view["media"]
        view["can_save"] = kind != "voice" and not (private and kind in {"image", "video"})
        if pending:
            view["path"] = ""
        elif (kind == "image" and not private and view.get("id")
              and not view["saved"] and view["size"] <= IMAGE_PREVIEW_LIMIT):
            try:
                view["data"] = self.media_plaintext(view["id"])
            except (AttachmentError, OSError, ProtocolError):
                view["data"] = b""
        return view

    def save_attachment(
        self,
        conv: str,
        body: str,
        dest_path: str,
        blob_id: str | None = None,
        mime: str | None = None,
    ) -> str:
        """另存到用户选的位置。不改历史，所以同一份媒体可以反复保存。"""
        record = parse_history_body(body) if body else None
        chosen_mime = mime or (str(record["mime"]) if record else "")
        chosen_id = blob_id or (str(record["id"]) if record and record.get("id") else "")
        if not self.media_save_allowed(conv, chosen_mime):
            raise ProtocolError("私密会话不允许保存媒体")
        dest = Path(dest_path)
        if chosen_id:
            meta = self._media_meta(chosen_id)
            if not self.media_save_allowed(conv, meta.mime):
                raise ProtocolError("私密会话不允许保存媒体")
            materialize_plain(meta, self._media_folder(meta), dest)
        elif record and record.get("path"):
            src = resolve_rel(self.store.path, record["path"])
            if not src.is_file():
                raise ProtocolError("文件不在本机")
            if src.resolve() != dest.resolve():
                with src.open("rb") as reader, atomic_output(dest) as writer:
                    shutil.copyfileobj(reader, writer)
        else:
            raise ProtocolError("这条消息没有可保存的媒体")
        return str(dest)
