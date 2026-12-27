"""文件分块 AES-256-GCM。

文件钥匙和明文摘要只放进双棘轮信封的内层 JSON。
这一层自己生成 32 字节钥匙，不碰网络、数据库和棘轮状态。
"""

from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import re
import shutil
from collections.abc import Callable, Iterable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, BinaryIO

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from src.pio import read_at
from src.shared.frames import (
    FILE_LIMIT_LABEL, FILE_PLAIN_CHUNK, GCM_TAG_LEN, MAX_FILE_BYTES,
    AttachmentError, chunk_span, cipher_len, expected_chunks, plaintext_len,
)
from src.voice import format_duration, read_voice

FILE_KEY_LEN = 32
FILE_ID_LEN = 16
NONCE_PREFIX_LEN = 8
MAX_NAME_LEN = 120
_MIME_RE = re.compile(r"^[\w.+-]+/[\w.+-]+$")


@dataclass
class FileMeta:
    file_id: bytes
    key: bytes
    nonce_prefix: bytes
    sha256: bytes
    size: int
    chunks: int
    name: str
    mime: str


@dataclass
class SealedFile:
    meta: FileMeta
    chunks: list[bytes]


def new_file_meta(size: int, name: str, mime: str | None = None, *, streaming: bool = False) -> FileMeta:
    """只生成钥匙和编号。摘要在上传时边读边算，避免先把整份视频加密一遍。"""
    safe_name = clean_name(name)
    safe_mime = mime if isinstance(mime, str) and _MIME_RE.fullmatch(mime) else guess_mime(safe_name)
    chunks_n = expected_chunks(size, streaming=streaming and media_kind(safe_mime) == "video")
    return FileMeta(
        file_id=os.urandom(FILE_ID_LEN),
        key=os.urandom(FILE_KEY_LEN),
        nonce_prefix=os.urandom(NONCE_PREFIX_LEN),
        sha256=b"\x00" * 32,
        size=size,
        chunks=chunks_n,
        name=safe_name,
        mime=safe_mime[:80],
    )


def encrypt_chunk(meta: FileMeta, index: int, piece: bytes) -> bytes:
    if not isinstance(piece, (bytes, bytearray)):
        raise AttachmentError("分片长度不对")
    if len(piece) != plaintext_len(meta.size, meta.chunks, index):
        raise AttachmentError("分片长度不对")
    return AESGCM(meta.key).encrypt(
        chunk_nonce(meta.nonce_prefix, index),
        bytes(piece),
        chunk_aad(meta.file_id, index, meta.chunks),
    )


def read_plain_chunk(fd: int, meta: FileMeta, index: int) -> bytes:
    want = plaintext_len(meta.size, meta.chunks, index)
    piece = read_at(fd, want, index * chunk_span(meta.size, meta.chunks))
    if len(piece) != want:
        raise AttachmentError("文件读取中断")
    return piece


def decrypt_chunk(meta: FileMeta, index: int, ciphertext: bytes) -> bytes:
    if index < 0 or index >= meta.chunks:
        raise AttachmentError("GCM 失败")
    if not isinstance(ciphertext, (bytes, bytearray)):
        raise AttachmentError("GCM 失败")
    if len(ciphertext) != cipher_len(meta.size, meta.chunks, index):
        raise AttachmentError("GCM 失败")
    try:
        piece = AESGCM(meta.key).decrypt(
            chunk_nonce(meta.nonce_prefix, index),
            bytes(ciphertext),
            chunk_aad(meta.file_id, index, meta.chunks),
        )
    except (InvalidTag, ValueError) as exc:
        raise AttachmentError("GCM 失败") from exc
    if len(piece) != plaintext_len(meta.size, meta.chunks, index):
        raise AttachmentError("GCM 失败")
    return piece


def hash_file(path: Path) -> bytes:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(FILE_PLAIN_CHUNK)
            if not block:
                break
            digest.update(block)
    return digest.digest()


def _seal(
    source: BinaryIO, meta: FileMeta, store: Callable[[int, bytes], None],
    on_plain: Callable[[int], None] | None = None,
) -> None:
    """Use the same per-chunk encoding for disk, memory and cached media."""
    digest = hashlib.sha256()
    total = 0
    for index in range(meta.chunks):
        want = plaintext_len(meta.size, meta.chunks, index)
        piece = source.read(want)
        if len(piece) != want:
            raise AttachmentError("文件读取中断")
        digest.update(piece)
        total += len(piece)
        if on_plain is not None:
            on_plain(total)
        store(index, encrypt_chunk(meta, index, piece))
    meta.sha256 = digest.digest()


def seal_path(
    src: Path | bytes,
    cipher_root: Path,
    name: str,
    mime: str | None = None,
    on_plain: Callable[[int], None] | None = None,
    *,
    streaming: bool = False,
) -> FileMeta:
    """把文件或内存中的媒体分块加密到缓存，语音无需先写一份明文。"""
    if isinstance(src, Path) and not src.is_file():
        raise AttachmentError("文件不存在")
    size = len(src) if isinstance(src, bytes) else src.stat().st_size
    meta = new_file_meta(size, name, mime, streaming=streaming)
    folder = cipher_root / meta.file_id.hex()
    folder.mkdir(parents=True)

    def write_chunk(index: int, ciphertext: bytes) -> None:
        (folder / str(index)).write_bytes(ciphertext)

    try:
        with (BytesIO(src) if isinstance(src, bytes) else src.open("rb")) as handle:
            _seal(handle, meta, write_chunk, on_plain)
    except Exception:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    return meta


@contextmanager
def atomic_output(dest: Path) -> Iterator[BinaryIO]:
    """Replace the destination only after writing and validating this export."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    output = NamedTemporaryFile(mode="wb", dir=dest.parent, prefix="ecnuchat-", suffix=".part", delete=False)
    temp = Path(output.name)
    try:
        with output as handle:
            yield handle
        temp.replace(dest)
    finally:
        temp.unlink(missing_ok=True)


def verify_chunks(meta: FileMeta, chunks: Iterable[bytes], dest: BinaryIO | None = None) -> None:
    """Verify every authenticated chunk and the ordered file digest, optionally writing plaintext."""
    digest = hashlib.sha256()
    total = count = 0
    for index, ciphertext in enumerate(chunks):
        piece = decrypt_chunk(meta, index, ciphertext)
        digest.update(piece)
        total += dest.write(piece) if dest is not None else len(piece)
        count += 1
    if count != meta.chunks or total != meta.size or digest.digest() != meta.sha256:
        raise AttachmentError("摘要不一致")


def cached_chunks(meta: FileMeta, cache_dir: Path) -> Iterator[bytes]:
    for index in range(meta.chunks):
        yield (cache_dir / str(index)).read_bytes()


def materialize_plain(meta: FileMeta, cache_dir: Path, dest: Path) -> None:
    """先验证每块和整份文件的摘要，再替换目标文件。"""
    with atomic_output(dest) as handle:
        verify_chunks(meta, cached_chunks(meta, cache_dir), handle)


def export_cipher_pack(cache_dir: Path, meta: FileMeta, dest: Path) -> None:
    """另存一份加密副本。文件里没有钥匙，只有分片密文。"""
    with atomic_output(dest) as handle:
        handle.write(b"ECV1")
        handle.write(meta.file_id)
        handle.write(meta.chunks.to_bytes(4, "big"))
        for index, blob in enumerate(cached_chunks(meta, cache_dir)):
            if len(blob) != cipher_len(meta.size, meta.chunks, index):
                raise AttachmentError("加密缓存损坏")
            handle.write(len(blob).to_bytes(8, "big"))
            handle.write(blob)


def discard_playback_file(path: str, file_id: str) -> bool:
    """Clean up only the app's transient preview, never the user's source video."""
    target = Path(path)
    if (not re.fullmatch(r"[0-9a-f]{32}", file_id)
            or not re.fullmatch(rf"{file_id}-[0-9a-f]{{32}}\.mp4", target.name)
            or target.parent.name != "play" or not target.parent.parent.name.endswith(".attachments")
            or target.parent.is_symlink() or target.parent.parent.is_symlink()):
        return False
    try:
        target.unlink(missing_ok=True)
        return True
    except OSError:
        return False


def clear_playback_files(db_path: str | Path) -> None:
    play = attachment_root(db_path) / "play"
    if not play.is_dir() or play.is_symlink() or play.parent.is_symlink():
        return
    owned = re.compile(r"(?:[0-9a-f]{32}(?:-[0-9a-f]{32})?\.mp4(?:\.part)?|ecnuchat-[\w-]+\.part)")
    for child in play.iterdir():
        if child.is_file() and owned.fullmatch(child.name):
            try:
                child.unlink(missing_ok=True)
            except PermissionError:
                # On Windows an active video can still be open during reconnect.
                continue


def place_local_copy(src: Path, dest: Path) -> None:
    """发送方留下一份明文。同一文件系统上用硬链接，避免再读一遍大视频。"""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        dest.unlink()
    try:
        os.link(src, dest)
    except OSError:
        shutil.copyfile(src, dest)


def chunk_nonce(prefix: bytes, index: int) -> bytes:
    if len(prefix) != NONCE_PREFIX_LEN or not 0 <= index <= 0xFFFFFFFF:
        raise AttachmentError("nonce 无效")
    return prefix + index.to_bytes(4, "big")


def chunk_aad(file_id: bytes, index: int, total: int) -> bytes:
    if len(file_id) != FILE_ID_LEN or not 0 <= index <= 0xFFFFFFFF or not 0 <= total <= 0xFFFFFFFF:
        raise AttachmentError("附加数据无效")
    return file_id + index.to_bytes(4, "big") + total.to_bytes(4, "big")


def clean_name(name: str) -> str:
    base = Path(str(name or "")).name.replace("\x00", "").replace("/", "_").replace("\\", "_")
    base = base.strip()
    if base in {"", ".", ".."}:
        base = "file"
    if len(base) > MAX_NAME_LEN:
        stem, dot, ext = base.rpartition(".")
        if dot and 0 < len(ext) <= 16:
            keep = MAX_NAME_LEN - len(ext) - 1
            base = f"{stem[:keep]}.{ext}"
        else:
            base = base[:MAX_NAME_LEN]
    return base


def guess_mime(name: str) -> str:
    mime, _enc = mimetypes.guess_type(clean_name(name))
    if mime and _MIME_RE.fullmatch(mime):
        return mime[:80]
    return "application/octet-stream"


def media_kind(mime: str) -> str:
    value = (mime or "").lower()
    if value.startswith("image/"):
        return "image"
    if value.startswith("video/"):
        return "video"
    return "file"


def format_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    if size < 1024 * 1024 * 1024:
        return f"{size / 1024 / 1024:.1f} MB"
    return f"{size / 1024 / 1024 / 1024:.1f} GB"


def _b64e(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _b64d(data: object, length: int, label: str) -> bytes:
    if not isinstance(data, str):
        raise AttachmentError(f"{label} 无效")
    try:
        raw = base64.b64decode(data, validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise AttachmentError(f"{label} 无效") from exc
    if len(raw) != length:
        raise AttachmentError(f"{label} 长度不对")
    return raw


def seal_bytes(data: bytes, name: str, mime: str | None = None) -> SealedFile:
    if not isinstance(data, (bytes, bytearray)):
        raise AttachmentError("文件内容无效")
    meta = new_file_meta(len(data), name, mime)
    chunks: list[bytes] = []
    with BytesIO(data) as source:
        _seal(source, meta, lambda _index, chunk: chunks.append(chunk))
    return SealedFile(meta=meta, chunks=chunks)


def open_bytes(meta: FileMeta, chunks: Iterable[bytes]) -> bytes:
    with BytesIO() as output:
        verify_chunks(meta, chunks, output)
        return output.getvalue()


def meta_to_dict(meta: FileMeta) -> dict:
    return {
        "id": meta.file_id.hex(),
        "key": _b64e(meta.key),
        "nonce": _b64e(meta.nonce_prefix),
        "sha256": _b64e(meta.sha256),
        "size": meta.size,
        "chunks": meta.chunks,
        "name": meta.name,
        "mime": meta.mime,
    }


def meta_from_dict(data: object) -> FileMeta:
    if not isinstance(data, dict):
        raise AttachmentError("文件说明无效")
    file_id_hex = data.get("id")
    if not isinstance(file_id_hex, str) or not re.fullmatch(r"[0-9a-f]{32}", file_id_hex):
        raise AttachmentError("文件编号无效")
    size = data.get("size")
    chunks = data.get("chunks")
    if isinstance(size, bool) or not isinstance(size, int) or isinstance(chunks, bool) or not isinstance(chunks, int):
        raise AttachmentError("文件大小无效")
    name = data.get("name")
    mime = data.get("mime")
    if not isinstance(name, str) or not isinstance(mime, str):
        raise AttachmentError("文件说明无效")
    safe_mime = mime if _MIME_RE.fullmatch(mime) else "application/octet-stream"
    chunk_span(size, chunks)
    if chunks != expected_chunks(size) and media_kind(safe_mime) != "video":
        raise AttachmentError("仅视频可以使用小分片")
    return FileMeta(
        file_id=bytes.fromhex(file_id_hex),
        key=_b64d(data.get("key"), FILE_KEY_LEN, "文件钥匙"),
        nonce_prefix=_b64d(data.get("nonce"), NONCE_PREFIX_LEN, "nonce 前缀"),
        sha256=_b64d(data.get("sha256"), 32, "摘要"),
        size=size,
        chunks=chunks,
        name=clean_name(name),
        mime=safe_mime[:80],
    )


def attachment_root(db_path: str | Path) -> Path:
    path = Path(db_path)
    return path.parent / f"{path.stem}.attachments"


def history_body(
    *,
    name: str,
    mime: str,
    size: int,
    sha256: bytes,
    rel_path: str,
    caption: str,
    store: str = "plain",
    blob_id: str | None = None,
    saved: bool = True,
    voice: dict | None = None,
) -> str:
    payload: dict[str, Any] = {
        "v": 1,
        "kind": "file",
        "name": name,
        "mime": mime,
        "size": size,
        "sha256": sha256.hex(),
        "caption": caption,
    }
    checked = read_voice(voice, mime) if voice is not None else None
    if voice is not None and checked is None:
        raise AttachmentError("语音无效")
    if checked is not None:
        payload["voice"] = {"ms": checked["ms"], "peaks": checked["peaks"]}
    if blob_id:
        payload["id"] = blob_id
        payload["path"] = ""
        payload["saved"] = bool(saved)
    else:
        payload["path"] = rel_path
        if store != "plain":
            payload["store"] = store
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def parse_history_body(body: str) -> dict | None:
    if not isinstance(body, str) or not body.startswith('{"v":1,"kind":"file"'):
        return None
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or data.get("v") != 1 or data.get("kind") != "file":
        return None
    name = data.get("name")
    mime = data.get("mime")
    size = data.get("size")
    digest = data.get("sha256")
    rel = data.get("path")
    caption = data.get("caption", "")
    store = data.get("store", "plain")
    blob_id = data.get("id")
    saved = data.get("saved", True)
    if (
        not isinstance(name, str)
        or not isinstance(mime, str)
        or isinstance(size, bool)
        or not isinstance(size, int)
        or not isinstance(digest, str)
        or not re.fullmatch(r"[0-9a-f]{64}", digest)
        or not isinstance(caption, str)
        or store not in {"plain", "cipher"}
        or not isinstance(saved, bool)
    ):
        return None
    if blob_id is not None:
        if not isinstance(blob_id, str) or not re.fullmatch(r"[0-9a-f]{32}", blob_id):
            return None
        if rel not in (None, ""):
            return None
        rel = ""
        store = "plain"
    else:
        if (
            not isinstance(rel, str)
            or rel.startswith("/")
            or ".." in Path(rel).parts
        ):
            return None
        if store == "cipher":
            parts = Path(rel).parts
            if len(parts) != 2 or parts[0] != "cache" or not re.fullmatch(r"[0-9a-f]{32}", parts[1]):
                return None
    voice = read_voice(data.get("voice"), mime) if "voice" in data else None
    parsed = {
        "name": name,
        "mime": mime,
        "size": size,
        "sha256": digest,
        "path": rel,
        "caption": caption,
        "store": store,
        "id": blob_id,
        "saved": saved,
    }
    if voice is not None:
        parsed["voice"] = voice
    return parsed


def resolve_rel(db_path: str | Path, rel_path: str) -> Path:
    root = attachment_root(db_path).resolve()
    dest = (root / rel_path).resolve()
    if dest != root and root not in dest.parents:
        raise AttachmentError("附件路径越界")
    return dest


def attachment_view(db_path: str | Path, body: str) -> dict | None:
    record = parse_history_body(body)
    if record is None:
        return None
    kind = media_kind(record["mime"])
    voice = record.get("voice")
    view = {
        "name": record["name"],
        "mime": record["mime"],
        "size": record["size"],
        "sha256": record["sha256"],
        "caption": record["caption"],
        "media": kind,
    }
    if record.get("id"):
        view.update(id=record["id"], saved=record["saved"], path="", rel="",
                    encrypted=kind in {"image", "video"}, file_id=record["id"] if kind == "video" else "")
    else:
        try:
            path = resolve_rel(db_path, record["path"])
        except AttachmentError:
            return None
        encrypted = record.get("store") == "cipher"
        view.update(path=str(path), rel=record["path"], encrypted=encrypted, saved=True, id="",
                    file_id=Path(record["path"]).name if encrypted else "")
    if voice:
        view.update(media="voice", encrypted=True, file_id=view["id"] or view["file_id"],
                    duration_ms=voice["ms"], peaks=list(voice["peaks"]))
    return view


def _label(mime: str) -> str:
    return {"image": "图片", "video": "视频"}.get(media_kind(mime), "文件")


def display_text(body: str, db_path: str | Path | None = None) -> str:
    record = parse_history_body(body)
    if record is None:
        return body
    caption = record["caption"].strip()
    prefix = f"{caption}\n" if caption else ""
    voice = record.get("voice")
    if voice:
        return f"{prefix}[语音] {format_duration(voice['ms'])} · 加密缓存"
    shown = ""
    if record.get("id"):
        cache = " · 加密缓存"
    else:
        shown = record["path"]
        if db_path is not None and shown:
            try:
                shown = str(resolve_rel(db_path, record["path"]))
            except AttachmentError:
                shown = record["path"]
        cache = " · 加密缓存" if record.get("store") == "cipher" else ""
    line = f"[{_label(record['mime'])}] {record['name']}（{format_size(record['size'])}）{cache}"
    if shown:
        line += f" {shown}"
    return prefix + line


def preview_text(body: str) -> str:
    record = parse_history_body(body)
    if record is None:
        return " ".join((body or "").split())
    voice = record.get("voice")
    if voice:
        base = f"语音 {format_duration(voice['ms'])}"
    else:
        base = f"[{_label(record['mime'])}] {record['name']}"
    caption = " ".join(record["caption"].split())
    return f"{caption} {base}" if caption else base
