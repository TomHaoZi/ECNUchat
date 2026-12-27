"""File size rules and binary call framing shared with the relay."""

from __future__ import annotations

from src.shared.wire import ProtocolError, validate_username

MAX_FILE_BYTES = 8 * 1024 * 1024 * 1024
FILE_PLAIN_CHUNK = 8 * 1024 * 1024
FILE_LIMIT_LABEL = "8GiB"
GCM_TAG_LEN = 16
CALL_MAGIC = b"ECC1"
CALL_ID_LEN = 16
MAX_CALL_CIPHER = 2048


class AttachmentError(Exception):
    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


def _video_span(size: int) -> int:
    # A fixed, bounded family of layouts. Never accept an arbitrary peer-supplied stride.
    if size <= 512 * 1024:
        return 64 * 1024
    return 256 * 1024 if size <= 1024**3 else 2 * 1024**2


def expected_chunks(size: int, *, streaming: bool = False) -> int:
    if isinstance(size, bool) or not isinstance(size, int):
        raise AttachmentError("文件大小无效")
    if size < 0 or size > MAX_FILE_BYTES:
        raise AttachmentError(f"文件超过 {FILE_LIMIT_LABEL}")
    if size == 0:
        return 1
    span = _video_span(size) if streaming else FILE_PLAIN_CHUNK
    return (size + span - 1) // span


def chunk_span(size: int, chunks: int) -> int:
    """Recover the stride from authenticated metadata, including pre-upgrade files."""
    if isinstance(chunks, bool) or not isinstance(chunks, int):
        raise AttachmentError("分片数量不对")
    if chunks == expected_chunks(size):
        return FILE_PLAIN_CHUNK
    if chunks == expected_chunks(size, streaming=True):
        return _video_span(size)
    raise AttachmentError("分片数量不对")


def plaintext_len(size: int, chunks: int, index: int) -> int:
    if index < 0 or index >= chunks:
        raise AttachmentError("分片序号无效")
    span = chunk_span(size, chunks)
    return span if index < chunks - 1 else size - span * (chunks - 1)


def cipher_len(size: int, chunks: int, index: int) -> int:
    return plaintext_len(size, chunks, index) + GCM_TAG_LEN


def pack_call_frame(
    sender: str,
    recipient: str,
    call_id: bytes,
    direction: int,
    seq: int,
    ciphertext: bytes,
) -> bytes:
    validate_username(sender)
    validate_username(recipient)
    if (
        not isinstance(call_id, (bytes, bytearray))
        or len(call_id) != CALL_ID_LEN
        or direction not in (0, 1)
        or isinstance(seq, bool)
        or not isinstance(seq, int)
        or not 0 <= seq <= 0xFFFFFFFF
        or not isinstance(ciphertext, (bytes, bytearray))
        or not 16 <= len(ciphertext) <= MAX_CALL_CIPHER
    ):
        raise ProtocolError("通话帧无效")
    left = sender.encode("ascii")
    right = recipient.encode("ascii")
    return b"".join(
        (
            CALL_MAGIC,
            bytes([len(left)]),
            left,
            bytes([len(right)]),
            right,
            bytes(call_id),
            bytes([direction]),
            seq.to_bytes(4, "big"),
            bytes(ciphertext),
        )
    )


def unpack_call_frame(
    raw: bytes | bytearray,
) -> tuple[str, str, bytes, int, int, bytes] | None:
    """魔数对不上就返回 None，让附件帧继续走原来的 ECB1。"""
    if not isinstance(raw, (bytes, bytearray)) or len(raw) < 4 or bytes(raw[:4]) != CALL_MAGIC:
        return None
    data = bytes(raw)
    pos = 4

    def take(n: int) -> bytes | None:
        nonlocal pos
        if n < 0 or pos + n > len(data):
            return None
        chunk = data[pos : pos + n]
        pos += n
        return chunk

    first = take(1)
    if first is None or not 3 <= first[0] <= 20:
        return None
    sender_b = take(first[0])
    second = take(1)
    if sender_b is None or second is None or not 3 <= second[0] <= 20:
        return None
    recipient_b = take(second[0])
    call_id = take(CALL_ID_LEN)
    direction_b = take(1)
    seq_b = take(4)
    if recipient_b is None or call_id is None or direction_b is None or seq_b is None:
        return None
    ciphertext = data[pos:]
    if not 16 <= len(ciphertext) <= MAX_CALL_CIPHER:
        return None
    try:
        sender = sender_b.decode("ascii")
        recipient = recipient_b.decode("ascii")
        validate_username(sender)
        validate_username(recipient)
    except (UnicodeDecodeError, ProtocolError):
        return None
    direction = direction_b[0]
    if direction not in (0, 1):
        return None
    return sender, recipient, call_id, direction, int.from_bytes(seq_b, "big"), ciphertext
