"""把用户选中的图片压成能放进协议限制的 JPEG。"""

from __future__ import annotations

import base64

from PySide6.QtCore import QBuffer, QIODevice, QRect, QSize, Qt
from PySide6.QtGui import QImage, QImageReader, QImageWriter, QPainter

from src.social import MAX_AVATAR_CHARS, MAX_PORTRAIT_CHARS, PORTRAIT_EDGE, clean_avatar, clean_portrait


def _read_photo(path: str, edge: int) -> QImage:
    """Downsample during decoding when supported and respect phone orientation."""
    reader = QImageReader(path)
    reader.setAutoTransform(True)
    size = reader.size()
    if not size.isValid() or size.isEmpty():
        raise ValueError("无法读取图片，请选择 JPG、PNG 或 WebP 文件。")
    if max(size.width(), size.height()) > edge:
        scaled = size.scaled(QSize(edge, edge), Qt.AspectRatioMode.KeepAspectRatio)
        reader.setScaledSize(scaled.expandedTo(QSize(1, 1)))
    image = reader.read()
    if image.isNull():
        raise ValueError("无法读取这张图片，请检查文件是否损坏或尺寸过大。")
    image.setDevicePixelRatio(1)
    return image


def _rgb_copy(source: QImage) -> QImage:
    # Fresh pixels only. Discard camera metadata and flatten transparent images.
    result = QImage(source.size(), QImage.Format.Format_RGB32)
    result.fill(Qt.GlobalColor.white)
    painter = QPainter(result)
    painter.drawImage(0, 0, source)
    painter.end()
    return result


def _jpeg(image: QImage, quality: int) -> bytes:
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    writer = QImageWriter(buffer, b"jpeg")
    writer.setOptimizedWrite(True)
    writer.setQuality(quality)
    if not writer.write(image):
        raise ValueError("无法生成 JPEG 图片，请检查图片组件。")
    return bytes(buffer.data())


def avatar_photo(path: str) -> QImage:
    return _rgb_copy(_read_photo(path, 2560))


def crop_rect(photo: QImage, x: float = .5, y: float = .5, zoom: float = 1.) -> QRect:
    """The editor, circular preview and both output sizes use the very same pixels."""
    if photo.isNull():
        raise ValueError("无法读取头像，请重新选择图片。")
    side = max(1, round(min(photo.width(), photo.height()) / max(1., zoom)))
    left = max(0, min(photo.width() - side, round(photo.width() * x - side / 2)))
    top = max(0, min(photo.height() - side, round(photo.height() * y - side / 2)))
    return QRect(left, top, side, side)


def _portrait_jpeg(square: QImage, *, large: bool) -> str:
    """Choose the highest quality within the byte budget at each useful size."""
    prefix = "jpeg:"
    limit = MAX_PORTRAIT_CHARS if large else MAX_AVATAR_CHARS
    budget = (limit - len(prefix)) // 4 * 3
    sizes = ((PORTRAIT_EDGE, 288, 256, 224, 192, 160, 128) if large else
             (112, 96, 80, 72, 64, 60, 56, 52, 48, 44, 40, 36, 32, 28, 24, 20, 16, 12, 8))
    for edge in dict.fromkeys(min(square.width(), target) for target in sizes):
        scaled = square.scaled(edge, edge, Qt.AspectRatioMode.IgnoreAspectRatio,
                               Qt.TransformationMode.SmoothTransformation)
        low = 78 if large else (44 if edge > 32 else 12)
        high = 94
        best = _jpeg(scaled, low)
        if len(best) > budget:
            continue
        while low < high:
            quality = (low + high + 1) // 2
            candidate = _jpeg(scaled, quality)
            if len(candidate) <= budget:
                best, low = candidate, quality
            else:
                high = quality - 1
        token = prefix + base64.b64encode(best).decode("ascii")
        return clean_portrait(token) if large else clean_avatar(token)
    raise ValueError("无法生成头像，请换一张图片。")


def avatar_versions(photo: QImage, crop: tuple[float, float, float]) -> tuple[str, str]:
    # Generate both from the selected pixels, never enlarge a compressed thumbnail.
    square = photo.copy(crop_rect(photo, *crop))
    return _portrait_jpeg(square, large=False), _portrait_jpeg(square, large=True)


def jpeg_token(path: str | QImage, *, max_edge: int, max_chars: int, prefix: str = "") -> str:
    image = _read_photo(path, max_edge) if isinstance(path, str) else path
    if image.isNull():
        raise ValueError("无法读取图片，请重新选择。")
    edge = max(32, max_edge)
    quality = 84
    for _ in range(8):
        scaled = image.scaled(
            edge,
            edge,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        scaled = _rgb_copy(scaled)
        for q in (quality, max(18, quality - 15), max(15, quality - 28)):
            raw = _jpeg(scaled, q)
            token = prefix + base64.b64encode(raw).decode("ascii")
            if len(token) <= max_chars:
                return token
        edge = max(32, int(edge * 0.72))
        quality = max(18, quality - 8)
    raise ValueError("图片处理失败，请换一张图片。")
