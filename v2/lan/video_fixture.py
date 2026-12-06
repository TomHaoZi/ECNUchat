"""Build a seekable large MP4 locally from the project's short, one-track recording."""

import struct
from pathlib import Path


def _boxes(data):
    offset = 0
    while offset < len(data):
        size, kind = struct.unpack_from(">I4s", data, offset)
        assert 8 <= size <= len(data) - offset
        yield kind, data[offset + 8:offset + size]
        offset += size


def _box(kind, payload):
    return struct.pack(">I4s", len(payload) + 8, kind) + payload


def make_seekable_video(path: Path, size_mib: int = 64) -> float:
    """Put the latter frames in the final MiB. Return a seek time in that region (seconds)."""
    clip = Path(__file__).resolve().parents[2] / "docs/media/ui-demo.mp4"
    source = dict(_boxes(clip.read_bytes()))
    moov = source[b"moov"]
    media = source[b"mdat"]
    tables = moov
    for kind in (b"trak", b"mdia", b"minf", b"stbl"):
        tables = dict(_boxes(tables))[kind]
    tables = dict(_boxes(tables))
    size_type, count = struct.unpack_from(">II", tables[b"stsz"], 4)
    assert size_type == 0 and struct.unpack_from(">I", tables[b"stco"], 4) == (1,)
    lengths = struct.unpack_from(f">{count}I", tables[b"stsz"], 12)
    assert sum(lengths) == len(media)
    # Start the second region on the third keyframe of this recording.
    split = struct.unpack_from(">I", tables[b"stss"], 16)[0] - 1
    first_size = sum(lengths[:split])
    tail = media[first_size:]

    def movie(data, first, second):
        result = bytearray()
        for kind, payload in _boxes(data):
            if kind in (b"trak", b"mdia", b"minf", b"stbl"):
                payload = movie(payload, first, second)
            elif kind == b"stco":
                payload = struct.pack(">4I", 0, 2, first, second)
            elif kind == b"stsc":
                payload = struct.pack(">8I", 0, 2, 1, split, 1, 2, count - split, 1)
            result.extend(_box(kind, payload))
        return result

    prefix = _box(b"ftyp", source[b"ftyp"])
    first = len(prefix) + len(movie(moov, 0, 0)) + 16
    second = size_mib * 1024**2 - len(tail)
    padding = second - (first + first_size)
    assert padding >= 0
    with path.open("wb") as output:
        output.write(prefix + _box(b"moov", movie(moov, first, second)))
        # Unreferenced padding inside a single mdat keeps both sample offsets
        # valid without requiring the decoder to scan for a second box header.
        output.write(struct.pack(">I4s", len(media) + padding + 8, b"mdat"))
        output.write(media[:first_size])
        output.seek(padding, 1)
        output.write(tail)
    assert path.stat().st_size == size_mib * 1024**2
    mdia = dict(_boxes(dict(_boxes(moov))[b"trak"]))[b"mdia"]
    timescale = struct.unpack_from(">I", dict(_boxes(mdia))[b"mdhd"], 12)[0]
    runs, samples, delta = struct.unpack_from(">III", tables[b"stts"], 4)
    assert runs == 1 and samples == count
    return (split + 30) * delta / timescale
