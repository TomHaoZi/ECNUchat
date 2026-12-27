"""会话列表和消息列表。消息用 QListView 委托绘制，避免一消息一控件。"""

from __future__ import annotations

from html import escape

from PySide6.QtCore import (
    QEasingCurve,
    QModelIndex,
    QPoint,
    QRect,
    QRectF,
    QSize,
    Qt,
    QVariantAnimation,
    Signal,
)
from PySide6.QtGui import (
    QColor,
    QFont,
    QFontMetrics,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QListView,
    QMenu,
    QWidget,
)

from src.attachments import format_size
from src.client_core.conversations import split_dm_conv
from src.voice import format_duration
from src.gui.attachment_ui import draw_file_icon, draw_preview, read_thumbnail
from src.gui.icons import paint_icon
from src.gui.sidebar import ConvItem
from src.gui.list_views import ItemDelegate, ItemList, ItemModel, SidebarList
from src.gui.logic import ChatItem, message_clock
from src.gui.theme import RADIUS_BUBBLE, Palette
from src.gui.widgets import elide, paint_avatar, rounded_path, ui_font

ROW_HEIGHT = 72


class ConversationModel(ItemModel):
    def user_data(self, item: ConvItem) -> str:
        return item.key


class ConversationDelegate(ItemDelegate):
    def __init__(self, view: "ConversationList") -> None:
        super().__init__(view)
        self.font_name = ui_font(15, QFont.Weight.DemiBold)
        self.font_preview = ui_font(13)
        self.font_time = ui_font(12)
        self.font_badge = ui_font(11, QFont.Weight.DemiBold)

    def sizeHint(self, _option, _index) -> QSize:
        return QSize(self.view.viewport().width(), ROW_HEIGHT)

    def paint(self, painter: QPainter, option, index) -> None:
        item = self.view.model().item_at(index.row())
        if item is None:
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        rect = option.rect
        selected = index.row() == self.view.currentIndex().row()
        hovered = index.row() == self.view.hover_row and not selected
        def highlight(bounds, color):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor(color))
            painter.drawRoundedRect(QRectF(bounds).adjusted(8, 2, -8, -2), 12, 12)
        if hovered:
            highlight(rect, self.palette.bg_hover)
        if selected:
            selection = self.view.selection_rect_for(index.row(), rect)
            if selection is not None:
                painter.setClipRect(rect)
                highlight(selection, self.palette.bg_selected)
                painter.setClipping(False)
        text_color = self.palette.text_selected if selected else self.palette.text
        muted = self.palette.text_selected if selected else self.palette.text_secondary
        if selected and self.palette.light and self.palette.name == "wechat":
            muted = "#3F7A34"
        if selected and self.palette.name == "telegram_light":
            muted = "#436696"
        avatar = QRectF(18, rect.y() + 14, 44, 44)
        token = item.avatar
        if self.view.portraits is not None and item.key.startswith("dm:"):
            token = self.view.portraits.resolve(split_dm_conv(item.key)[0]) or token
        paint_avatar(
            painter,
            avatar,
            item.title,
            online=item.online and item.kind == "dm",
            group=item.kind == "group",
            online_color=self.palette.online,
            pixel=18,
            avatar=token,
            ring=self.palette.bg_selected if selected else self.palette.bg_side,
        )
        left = 76
        right_pad = 16
        clock = item.clock
        clock_w = QFontMetrics(self.font_time).horizontalAdvance(clock) + 4 if clock else 0
        name_w = max(20, rect.width() - left - right_pad - clock_w - 8)
        painter.setFont(self.font_name)
        painter.setPen(QColor(text_color))
        painter.drawText(
            QRectF(left, rect.y() + 12, name_w, 22),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            elide(item.title, self.font_name, int(name_w)),
        )
        if clock:
            painter.setFont(self.font_time)
            painter.setPen(QColor(muted))
            painter.drawText(
                QRectF(rect.right() - right_pad - clock_w, rect.y() + 14, clock_w, 18),
                Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                clock,
            )
        badge_w = 0
        label = ""
        if item.unread:
            label = "99+" if item.unread > 99 else str(item.unread)
            badge_w = max(18, QFontMetrics(self.font_badge).horizontalAdvance(label) + 10)
        icons = 0
        if item.pinned:
            icons += 16
        if item.muted:
            icons += 16
        preview_w = max(20, rect.width() - left - right_pad - badge_w - icons - 12)
        painter.setFont(self.font_preview)
        painter.setPen(QColor(muted))
        preview = " ".join((item.preview or "").split()) or " "
        painter.drawText(
            QRectF(left, rect.y() + 36, preview_w, 20),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            elide(preview, self.font_preview, int(preview_w)),
        )
        dpr = self.view.devicePixelRatioF()
        icon_x = left + preview_w + 4
        if item.pinned:
            paint_icon(painter, "pin", QRectF(icon_x, rect.y() + 38, 14, 14), muted, dpr)
            icon_x += 16
        if item.muted:
            paint_icon(painter, "mute", QRectF(icon_x, rect.y() + 38, 14, 14), muted, dpr)
        if item.unread:
            badge = QRectF(rect.right() - right_pad - badge_w, rect.y() + 38, badge_w, 18)
            painter.setPen(Qt.PenStyle.NoPen)
            if selected:
                painter.setBrush(QColor("#FFFFFF"))
            else:
                painter.setBrush(QColor(self.palette.unread))
            painter.drawRoundedRect(badge, 9, 9)
            painter.setPen(QColor(self.palette.unread if selected else "#FFFFFF"))
            painter.setFont(self.font_badge)
            painter.drawText(badge, Qt.AlignmentFlag.AlignCenter, label)
        painter.restore()


CHAT_ACTIONS = {
    "rename_group": "修改群名称",
    "delete_chat": "删除本机聊天记录",
    "leave_group": "退出群聊",
    "dissolve_group": "解散群聊",
}


def add_chat_actions(menu: QMenu, key: str, exit_action: str) -> dict:
    if not key.startswith(("dm:", "group:")):
        return {}
    actions = {}
    if exit_action == "dissolve_group":
        actions[menu.addAction(CHAT_ACTIONS["rename_group"])] = "rename_group"
    menu.addSeparator()
    for action in ("delete_chat", exit_action):
        if action:
            actions[menu.addAction(CHAT_ACTIONS[action])] = action
    return actions


class ConversationList(SidebarList):
    activated_key = Signal(str)
    context_key = Signal(str, object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("conversations")
        self.portraits = None
        self._model = ConversationModel(self)
        self.setModel(self._model)
        self._delegate = ConversationDelegate(self)
        self.setItemDelegate(self._delegate)
        self.configure(selectable=True, uniform=True)
        self.hover_row = -1
        self._reduce_motion = False
        self._from_row = -1
        self._to_row = -1
        self._progress = 1.0
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(180)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._set_progress)
        self._block = False
        self._sel_rect: QRectF | None = None
        self.selectionModel().currentChanged.connect(self._on_current)
        self.verticalScrollBar().valueChanged.connect(lambda _v: self._update_sel_rect())
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)

    def count(self) -> int:
        return self._model.rowCount()

    def set_reduce_motion(self, enabled: bool) -> None:
        self._reduce_motion = enabled

    def set_items(self, items: list[ConvItem], current: str | None = None) -> None:
        self._block = True
        self._model.set_items(items)
        self._block = False
        if current:
            self.select_key(current, animate=False)
        else:
            self._sel_rect = None
            self.viewport().update()

    def select_key(self, key: str, animate: bool = True) -> None:
        for row, item in enumerate(self._model.items):
            if item.key == key:
                previous = self.currentIndex().row()
                self._block = True
                self.setCurrentIndex(self._model.index(row))
                self._block = False
                self._move_selection(previous, row, animate and previous != row)
                return

    def _on_current(self, current: QModelIndex, previous: QModelIndex) -> None:
        if self._block or not current.isValid():
            return
        self._move_selection(previous.row(), current.row(), True)
        item = self._model.item_at(current.row())
        if item is not None:
            self.activated_key.emit(item.key)

    def _move_selection(self, previous: int, row: int, animate: bool) -> None:
        self._from_row = previous
        self._to_row = row
        if not animate or self._reduce_motion or previous < 0 or previous == row:
            self._progress = 1.0
            self._update_sel_rect()
            return
        self._anim.stop()
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._progress = 0.0
        self._anim.start()

    def _set_progress(self, value: object) -> None:
        self._progress = float(value)
        self._update_sel_rect()

    def _update_sel_rect(self) -> None:
        target = self._to_row if self._to_row >= 0 else self.currentIndex().row()
        if target < 0:
            self._sel_rect = None
            self.viewport().update()
            return
        rect_b = self.visualRect(self._model.index(target))
        if not rect_b.isValid():
            self._sel_rect = None
            self.viewport().update()
            return
        y = rect_b.y()
        if self._from_row >= 0 and self._progress < 1.0:
            rect_a = self.visualRect(self._model.index(self._from_row))
            if rect_a.isValid():
                y = rect_a.y() + (rect_b.y() - rect_a.y()) * self._progress
        self._sel_rect = QRectF(0, y, max(10, self.viewport().width()), ROW_HEIGHT)
        self.viewport().update()

    def selection_rect_for(self, _row: int, row_rect: QRect) -> QRectF | None:
        if self._sel_rect is None or not self._sel_rect.intersects(QRectF(row_rect)):
            return None
        return self._sel_rect

    def _menu(self, pos) -> None:
        index = self.indexAt(pos)
        item = self._model.item_at(index.row())
        if item is None or item.kind == "contact":
            return
        menu = QMenu(self)
        pin = menu.addAction("取消置顶" if item.pinned else "置顶")
        mute = menu.addAction("取消静音" if item.muted else "静音")
        actions = add_chat_actions(menu, item.key, item.exit_action)
        chosen = menu.exec(self.viewport().mapToGlobal(pos))
        if chosen in actions:
            self.context_key.emit(item.key, actions[chosen])
        elif chosen is pin:
            self.context_key.emit(item.key, "pin")
        elif chosen is mute:
            self.context_key.emit(item.key, "mute")


class MessageModel(ItemModel):
    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not 0 <= index.row() < len(self.items):
            return None
        item = self.items[index.row()]
        if role == Qt.ItemDataRole.UserRole:
            return item
        if role == Qt.ItemDataRole.DisplayRole:
            return item.body
        if role == Qt.ItemDataRole.ToolTipRole and item.kind == "message":
            from src.gui.widgets import STATE_TEXT

            return STATE_TEXT.get(item.state, "")
        return None

    def notify(self, row: int) -> None:
        if 0 <= row < len(self.items):
            index = self.index(row)
            self.dataChanged.emit(index, index, [])


def _bubble_radii(mine: bool, head: bool) -> tuple[float, float, float, float]:
    big, small = float(RADIUS_BUBBLE), 6.0
    inner_top = big if head else small
    return (big, inner_top, small, big) if mine else (inner_top, big, big, small)


class MessageDelegate(ItemDelegate):
    def __init__(self, view: "MessageList") -> None:
        super().__init__(view)
        self.font_body = ui_font(15)
        self.font_name = ui_font(13, QFont.Weight.DemiBold)
        self.font_meta = ui_font(12)
        self.font_system = ui_font(12)
        self.font_file = ui_font(15, QFont.Weight.DemiBold)
        self._cache: dict[tuple, QSize] = {}
        self._pix: dict[tuple, QPixmap] = {}
        self.fail_rects: dict[int, QRect] = {}
        self.open_rects: dict[int, QRect] = {}
        self.download_rects: dict[int, QRect] = {}
        self.save_rects: dict[int, QRect] = {}

    def apply_palette(self, palette: Palette) -> None:
        self.palette = palette
        self._cache.clear()

    def invalidate(self) -> None:
        self._cache.clear()

    def reset_content(self) -> None:
        self.invalidate()
        self._pix.clear()
        self.open_rects.clear()
        self.save_rects.clear()
        self.download_rects.clear()
        self.fail_rects.clear()

    def sizeHint(self, option, index) -> QSize:
        item = index.data(Qt.ItemDataRole.UserRole)
        if not isinstance(item, ChatItem):
            return QSize(10, 8)
        width = self.view.viewport().width() or option.rect.width() or 640
        attachment = item.attachment if isinstance(item.attachment, dict) else {}
        key = (
            item.key,
            item.kind,
            item.body,
            item.state,
            item.is_head,
            item.is_tail,
            item.show_avatar,
            item.show_name,
            item.reply_text,
            item.hint,
            attachment.get("path"),
            attachment.get("media"),
            attachment.get("name"),
            self.view.private_media,
            round(float(item.progress), 2),
            width,
            self.palette.name,
        )
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        layout = self.layout_for(item, width)
        size = QSize(width, layout["height"])
        self._cache[key] = size
        return size

    def layout_for(self, item: ChatItem, width: int) -> dict:
        if item.kind == "date":
            return {"height": 36, "kind": "date"}
        if item.kind == "system":
            return {"height": 40, "kind": "system"}
        if item.kind == "typing":
            return {"height": 48, "kind": "typing"}
        if item.kind == "security":
            return self._security_layout(item, width)
        return self._message_layout(item, width)

    def _text_bounds(self, text: str, font: QFont, max_width: int) -> tuple[int, int]:
        metrics = QFontMetrics(font)
        flags = int(Qt.TextFlag.TextWordWrap | Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        rect = metrics.boundingRect(QRect(0, 0, max(20, max_width), 4000), flags, text or " ")
        return max(12, min(max_width, rect.width())), max(metrics.lineSpacing(), rect.height())

    def _message_layout(self, item: ChatItem, width: int) -> dict:
        gutter = 52 if (not item.mine or item.show_avatar) else 0
        if item.mine and not item.show_avatar:
            gutter = 0
        max_bubble = max(120, int(width * 0.65))
        pad_x, pad_y = 12, 8
        meta_h = 16
        reply_h = 36 if item.reply_text else 0
        inner_max = max(48, max_bubble - pad_x * 2)
        attachment = item.attachment if isinstance(item.attachment, dict) else None
        media_kind = str(attachment.get("media") or "file") if attachment else ""
        if self.view.private_media and media_kind in {"image", "video"}:
            media_w, media_h = 218, 54
        elif attachment and media_kind == "image":
            media_w = min(268, inner_max)
            media_h = max(120, round(media_w * 0.61))
        elif attachment and media_kind == "voice":
            media_w, media_h = 248, 40
        elif attachment:
            name_width = QFontMetrics(self.font_file).horizontalAdvance(str(attachment.get("name") or ""))
            media_w, media_h = max(236, min(326, name_width + 78)), 54
        else:
            media_w, media_h = 0, 0
        media_w = min(media_w, inner_max)
        caption = item.body if not attachment or item.body else ""
        if attachment and not item.body:
            text_w, text_h = 0, 0
        else:
            text_w, text_h = self._text_bounds(item.body or " ", self.font_body, inner_max)
        meta_w = QFontMetrics(self.font_meta).horizontalAdvance("00:00") + 22
        content_w = max(text_w, meta_w, media_w, 72)
        bubble_w = min(max_bubble, content_w + pad_x * 2)
        text_gap = 6 if attachment and text_h else 0
        if media_kind in {"image", "video"}:
            meta_h = 22
        progress_h = 12 if attachment and item.state == "sending" else 0
        bubble_h = pad_y + reply_h + media_h + text_gap + text_h + progress_h + 2 + meta_h + pad_y
        top = 8 if item.is_head else 2
        name_h = 18 if item.show_name else 0
        height = top + name_h + max(bubble_h, 36 if item.show_avatar else 0) + 2
        if item.mine:
            bubble_x = width - 16 - bubble_w - (44 if item.show_avatar else 0)
        else:
            bubble_x = 16 + (44 if True else 0)
            if not item.show_avatar and not item.mine:
                bubble_x = 60
            elif item.show_avatar or not item.mine:
                bubble_x = 60
        return {
            "kind": "message",
            "height": height,
            "top": top,
            "bubble": QRect(bubble_x, top + name_h, bubble_w, bubble_h),
            "name_h": name_h,
            "text_w": text_w,
            "text_h": text_h,
            "reply_h": reply_h,
            "pad_x": pad_x,
            "pad_y": pad_y,
            "meta_h": meta_h,
            "media_h": media_h,
            "media_kind": media_kind,
            "text_gap": text_gap,
            "progress_h": progress_h,
            "caption": caption,
        }

    def _security_layout(self, item: ChatItem, width: int) -> dict:
        max_w = min(460, int(width * 0.72))
        inner = max(96, max_w - 56)
        title_font = ui_font(15, QFont.Weight.DemiBold)
        title_w, title_h = self._text_bounds(item.body, title_font, inner)
        hint_w, hint_h = (0, 0)
        if item.hint:
            hint_w, hint_h = self._text_bounds(item.hint, self.font_meta, inner)
            hint_h += 2
        content_w = max(title_w, hint_w, 160)
        bubble_w = min(max_w, content_w + 56)
        inner_w = max(96, bubble_w - 56)
        title_w, title_h = self._text_bounds(item.body, title_font, inner_w)
        if item.hint:
            _hint_w, hint_h = self._text_bounds(item.hint, self.font_meta, inner_w)
            hint_h += 2
        gap = 4 if item.hint else 0
        bubble_h = 10 + max(title_h, 20) + gap + hint_h + 10
        return {
            "kind": "security",
            "height": bubble_h + 12,
            "bubble": QRect((width - bubble_w) // 2, 6, bubble_w, bubble_h),
            "title_h": max(title_h, 20),
            "hint_h": hint_h,
        }

    def paint(self, painter: QPainter, option, index) -> None:
        item = index.data(Qt.ItemDataRole.UserRole)
        if not isinstance(item, ChatItem):
            return
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        layout = self.layout_for(item, option.rect.width())
        painter.translate(option.rect.topLeft())
        progress = 1.0 if item.anim >= 0.999 else max(0.0, min(1.0, item.anim))
        if progress < 1:
            distance = 16 if item.mine else 8
            painter.setOpacity(progress)
            painter.translate(0, (1 - progress) * distance)
            if item.mine:
                scale = 0.96 + 0.04 * progress
                bubble = layout.get("bubble")
                if isinstance(bubble, QRect):
                    cx = bubble.center().x()
                    cy = bubble.bottom()
                    painter.translate(cx, cy)
                    painter.scale(scale, scale)
                    painter.translate(-cx, -cy)
        kind = layout["kind"]
        if kind == "date":
            self._paint_chip(painter, option.rect.width(), 8, item.body, quiet=True)
        elif kind == "system":
            self._paint_chip(painter, option.rect.width(), 8, item.body, quiet=False)
        elif kind == "typing":
            self._paint_typing(painter, option.rect.width())
        elif kind == "security":
            self._paint_security(painter, item, layout)
        else:
            self._paint_message(painter, item, layout, index.row())
        painter.restore()

    def _paint_chip(self, painter: QPainter, width: int, y: int, text: str, quiet: bool) -> None:
        font = self.font_system
        painter.setFont(font)
        metrics = QFontMetrics(font)
        text_w = metrics.horizontalAdvance(text) + 20
        rect = QRectF((width - text_w) / 2, y, text_w, 22)
        painter.setPen(Qt.PenStyle.NoPen)
        color = QColor(self.palette.system_bg)
        if quiet:
            color.setAlpha(180)
        painter.setBrush(color)
        painter.drawRoundedRect(rect, 11, 11)
        painter.setPen(QColor(self.palette.system_text))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)

    def _paint_typing(self, painter: QPainter, width: int) -> None:
        import math

        rect = QRectF(60, 8, 58, 32)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(self.palette.bubble_in))
        painter.drawRoundedRect(rect, 16, 16)
        phase = self.view.typing_phase
        for index in range(3):
            shift = math.sin((phase + index / 3) * math.tau)
            color = QColor(self.palette.text_secondary)
            color.setAlphaF(0.35 + 0.65 * (shift * 0.5 + 0.5))
            painter.setBrush(color)
            painter.drawEllipse(QRectF(72 + index * 12, 20 - shift * 3, 5, 5))

    def _paint_security(self, painter: QPainter, item: ChatItem, layout: dict) -> None:
        rect = QRectF(layout["bubble"])
        painter.setPen(QPen(QColor(self.palette.danger), 1.4))
        painter.setBrush(QColor(self.palette.security_bg))
        painter.drawRoundedRect(rect, 12, 12)
        dpr = self.view.devicePixelRatioF()
        paint_icon(painter, "alert", QRectF(rect.x() + 12, rect.y() + 12, 18, 18), self.palette.danger, dpr)
        painter.setPen(QColor(self.palette.danger))
        painter.setFont(ui_font(15, QFont.Weight.DemiBold))
        title_h = float(layout.get("title_h", 22))
        text_flags = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap
        painter.drawText(QRectF(rect.x() + 38, rect.y() + 8, rect.width() - 50, title_h), text_flags, item.body)
        if item.hint:
            painter.setFont(self.font_meta)
            painter.setPen(QColor(self.palette.text_secondary))
            hint_top = rect.y() + 8 + title_h + 4
            painter.drawText(
                QRectF(rect.x() + 38, hint_top, rect.width() - 50, float(layout.get("hint_h", 18))),
                text_flags,
                item.hint,
            )

    def _paint_message(self, painter: QPainter, item: ChatItem, layout: dict, row: int) -> None:
        bubble = QRectF(layout["bubble"])
        if item.show_avatar:
            if item.mine:
                ax = bubble.right() + 8
            else:
                ax = 16
            avatar = QRectF(ax, bubble.top(), 36, 36)
            portraits = self.view.portraits
            paint_avatar(
                painter,
                avatar,
                item.sender,
                online=False,
                group=False,
                online_color=self.palette.online,
                pixel=14,
                avatar=portraits.resolve(portraits.owner if item.mine else item.sender) if portraits else "",
                ring=self.palette.bg_chat,
            )
        if item.show_name:
            painter.setFont(self.font_name)
            painter.setPen(QColor(self.palette.accent))
            painter.drawText(QRectF(bubble.left() + 4, layout["top"], bubble.width(), 16), item.sender)
        fill = self.palette.bubble_out if item.mine else self.palette.bubble_in
        text_color = self.palette.text_out if item.mine else self.palette.text
        meta_color = self.palette.meta_out if item.mine else self.palette.meta_in
        radii = _bubble_radii(item.mine, item.is_head)
        path = rounded_path(bubble, radii)
        if self.palette.light and not item.mine:
            painter.setPen(QPen(QColor(self.palette.border), 1))
        elif item.state == "failed":
            painter.setPen(QPen(QColor(self.palette.danger), 1.4))
        else:
            painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(fill))
        if item.is_tail:
            path = path.united(self._tail_path(bubble, item.mine))
        painter.drawPath(path)
        cursor_y = bubble.top() + layout["pad_y"]
        if item.reply_text:
            reply = QRectF(bubble.left() + 8, cursor_y, bubble.width() - 16, layout["reply_h"] - 6)
            painter.setPen(Qt.PenStyle.NoPen)
            shade = QColor(0, 0, 0, 28 if not self.palette.light else 18)
            painter.setBrush(shade)
            painter.drawRoundedRect(reply, 8, 8)
            painter.setBrush(QColor(self.palette.accent))
            painter.drawRoundedRect(QRectF(reply.left(), reply.top() + 4, 3, reply.height() - 8), 1.5, 1.5)
            painter.setPen(QColor(self.palette.accent))
            painter.setFont(self.font_meta)
            painter.drawText(QRectF(reply.left() + 10, reply.top() + 2, reply.width() - 16, 14), item.reply_author)
            painter.setPen(QColor(text_color))
            painter.drawText(
                QRectF(reply.left() + 10, reply.top() + 16, reply.width() - 16, 16),
                elide(item.reply_text, self.font_meta, int(reply.width() - 16)),
            )
            cursor_y += layout["reply_h"]
        media_h = int(layout.get("media_h") or 0)
        if media_h and isinstance(item.attachment, dict):
            media = QRectF(
                bubble.left() + layout["pad_x"],
                cursor_y,
                bubble.width() - layout["pad_x"] * 2,
                media_h,
            )
            self._paint_attachment(painter, item, media, text_color)
            self.open_rects[row] = media.toRect()
            cursor_y += media_h + int(layout.get("text_gap") or 0)
        else:
            self.open_rects.pop(row, None)
        self._paint_media_actions(painter, item, row, bubble)
        painter.setPen(QColor(text_color))
        painter.setFont(self.font_body)
        text_rect = QRectF(
            bubble.left() + layout["pad_x"],
            cursor_y,
            bubble.width() - layout["pad_x"] * 2,
            layout["text_h"] + 2,
        )
        painter.drawText(
            text_rect,
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap,
            item.body,
        )
        if media_h and item.state == "sending" and (item.progress >= 0 or layout["media_kind"] != "voice"):
            cursor_y += layout["text_h"]
            ratio = max(0.0, min(1.0, float(item.progress)))
            track = QRectF(
                bubble.left() + layout["pad_x"],
                cursor_y + 5,
                bubble.width() - layout["pad_x"] * 2,
                4,
            )
            accent = QColor(text_color if item.mine else self.palette.accent)
            faded = QColor(accent)
            faded.setAlpha(52)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(faded)
            painter.drawRoundedRect(track, 2, 2)
            painter.setBrush(accent)
            if ratio > 0:
                painter.drawRoundedRect(QRectF(track.left(), track.top(), track.width() * ratio, 4), 2, 2)
            painter.setPen(QColor(text_color))
            painter.setFont(self.font_meta)
            progress_label = "发送中" if item.mine else "接收中"
            if item.progress >= 0:
                progress_label += f" {int(ratio * 100)}%"
            painter.drawText(QRectF(track.left(), bubble.bottom() - layout["meta_h"] - 6,
                                    track.width() - 62, layout["meta_h"]),
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                             progress_label)
        clock = message_clock(item.ts)
        painter.setFont(self.font_meta)
        painter.setPen(QColor(meta_color))
        meta = QRectF(bubble.right() - 68, bubble.bottom() - layout["meta_h"] - 6, 46, layout["meta_h"])
        if not item.mine:
            meta.translate(12, 0)
        painter.drawText(meta, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, clock)
        if not item.mine:
            self.fail_rects.pop(row, None)
            return
        icon_rect = QRectF(bubble.right() - 20, bubble.bottom() - 20, 14, 14)
        dpr = self.view.devicePixelRatioF()
        if item.state == "sending":
            paint_icon(painter, "clock", icon_rect, meta_color, dpr)
            self.view.delegate.fail_rects.pop(row, None)
        elif item.state == "delivered":
            self.fail_rects.pop(row, None)
            paint_icon(painter, "checks", icon_rect, meta_color, dpr)
        elif item.state == "failed":
            paint_icon(painter, "alert", icon_rect, self.palette.danger, dpr)
            self.fail_rects[row] = icon_rect.toRect().adjusted(-4, -4, 4, 4)
        else:
            paint_icon(painter, "check", icon_rect, meta_color, dpr)
            self.fail_rects.pop(row, None)

    def _paint_attachment(self, painter: QPainter, item: ChatItem, rect: QRectF, text_color: str) -> None:
        attachment = item.attachment or {}
        kind = str(attachment.get("media") or "file")
        if kind == "voice":
            self._paint_voice(painter, item, rect, text_color)
            return
        private = self.view.private_media and kind in {"image", "video"}
        painter.save()
        if kind == "image" and not private:
            pix = self._thumbnail(attachment, rect.size().toSize())
            if not pix.isNull():
                draw_preview(painter, rect, pix, self.palette.border)
                painter.restore()
                return
        # Documents, videos and concealed media share one compact, readable row.
        dpr = self.view.devicePixelRatioF()
        accent = text_color if item.mine else self.palette.accent
        name = str(attachment.get("name") or {"image": "图片", "video": "视频"}.get(kind, "文件"))
        size = format_size(int(attachment.get("size") or 0))
        badge = QRectF(rect.left(), rect.center().y() - 22, 40, 44)
        if private or kind == "video":
            soft = QColor(accent)
            soft.setAlpha(36 if item.mine else 24)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(soft)
            painter.drawEllipse(badge.adjusted(0, 2, 0, -2))
            symbol = "lock" if private else "play"
            paint_icon(painter, symbol, badge.adjusted(10, 12, -10, -12), accent, dpr)
        else:
            draw_file_icon(painter, badge, name, kind, dpr)
        if private:
            name = "私密图片" if kind == "image" else "私密视频"
        action = {"video": "播放", "image": "查看"}.get(kind, "打开")
        detail = size if item.state in ("sending", "failed") else f"{size} · {action}"
        if item.can_stream_video:
            detail = f"{size} · 边收边播" if attachment.get("streamable", True) else f"{size} · 接收后播放"
        left = badge.right() + 10
        budget = max(1, int(rect.right() - left - 19))
        flags = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextSingleLine
        painter.setPen(QColor(text_color))
        painter.setFont(self.font_file)
        painter.drawText(
            QRectF(left, rect.center().y() - 22, budget, 22), flags,
            painter.fontMetrics().elidedText(name, Qt.TextElideMode.ElideMiddle, budget),
        )
        secondary = self.palette.meta_out if item.mine else self.palette.text_secondary
        painter.setPen(QColor(secondary))
        painter.setFont(self.font_meta)
        painter.drawText(QRectF(left, rect.center().y() + 2, budget, 20), flags,
                         elide(detail, self.font_meta, budget))
        if item.state not in ("sending", "failed"):
            paint_icon(painter, "forward", QRectF(rect.right() - 17, rect.center().y() - 8, 16, 16),
                       secondary, dpr)
        painter.restore()

    def _thumbnail(self, attachment: dict, bounds: QSize) -> QPixmap:
        raw = attachment.get("data")
        source = bytes(raw) if isinstance(raw, (bytes, bytearray)) and raw else str(attachment.get("path") or "")
        if not source:
            return QPixmap()
        dpr = min(2.5, self.view.devicePixelRatioF())
        # Never retain raw image bytes as cache keys. Keep thumbnails within
        # the current chat and drop them when the privacy level changes.
        identity = attachment.get("id") or attachment.get("sha256") or id(attachment)
        key = (identity, id(raw) if isinstance(source, bytes) else source, bounds.width(), bounds.height(), dpr)
        if key not in self._pix:
            self._pix[key] = read_thumbnail(source, bounds * dpr)
            if len(self._pix) > 24:
                self._pix.pop(next(iter(self._pix)))
        return self._pix[key]

    def _paint_voice(self, painter: QPainter, item: ChatItem, rect: QRectF, text_color: str) -> None:
        attachment = item.attachment or {}
        raw_peaks = attachment.get("peaks")
        peaks: list[int] = []
        if isinstance(raw_peaks, list):
            for value in raw_peaks[:36]:
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    continue
                peaks.append(max(0, min(100, int(value))))
        if not peaks:
            peaks = [8, 18, 12, 28, 16, 22, 10, 20]
        try:
            duration = max(0, int(attachment.get("duration_ms") or 0))
        except (TypeError, ValueError):
            duration = 0
        try:
            ratio = max(0.0, min(1.0, float(attachment.get("play_ratio") or 0)))
        except (TypeError, ValueError):
            ratio = 0.0
        playing = bool(attachment.get("playing"))
        shown = duration
        if playing and ratio > 0:
            shown = max(0, duration - int(duration * ratio))
        circle = QRectF(rect.left(), rect.top() + (rect.height() - 28) / 2, 28, 28)
        painter.setPen(Qt.PenStyle.NoPen)
        if item.mine:
            painter.setBrush(QColor(255, 255, 255, 48))
        else:
            painter.setBrush(QColor(self.palette.accent))
        painter.drawEllipse(circle)
        painter.setBrush(QColor("#FFFFFF"))
        cx, cy = circle.center().x(), circle.center().y()
        if playing:
            painter.drawRoundedRect(QRectF(cx - 5, cy - 5, 3.2, 10), 1, 1)
            painter.drawRoundedRect(QRectF(cx + 1.8, cy - 5, 3.2, 10), 1, 1)
        else:
            triangle = QPainterPath()
            triangle.moveTo(cx - 3, cy - 6)
            triangle.lineTo(cx + 7, cy)
            triangle.lineTo(cx - 3, cy + 6)
            triangle.closeSubpath()
            painter.drawPath(triangle)
        clock = format_duration(shown)
        painter.setFont(self.font_meta)
        clock_w = max(32, painter.fontMetrics().horizontalAdvance(clock) + 4)
        painter.setPen(QColor(text_color))
        painter.drawText(
            QRectF(rect.right() - clock_w, rect.top(), clock_w, rect.height()),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
            clock,
        )
        left = circle.right() + 8
        right = rect.right() - clock_w - 6
        count = len(peaks)
        span = max(8.0, right - left)
        slot = span / count
        bar_w = min(3.0, max(1.5, slot * 0.58))
        played = QColor("#FFFFFF" if item.mine else self.palette.accent)
        idle = QColor(text_color)
        idle.setAlpha(110)
        mid = rect.center().y()
        painter.setPen(Qt.PenStyle.NoPen)
        for index, peak in enumerate(peaks):
            painter.setBrush(played if (index + 0.5) / count <= ratio else idle)
            height = max(3.0, 3 + peak / 100 * 16)
            x = left + index * slot + (slot - bar_w) / 2
            painter.drawRoundedRect(QRectF(x, mid - height / 2, bar_w, height), 1.2, 1.2)

    def _can_save(self, item: ChatItem) -> bool:
        attachment = item.attachment if isinstance(item.attachment, dict) else {}
        return bool(
            not self.view.private_media and attachment.get("can_save")
            and attachment.get("media") in {"image", "video"}
            and item.state not in ("sending", "failed")
        )

    def _paint_media_actions(
        self, painter: QPainter, item: ChatItem, row: int, bubble: QRectF
    ) -> None:
        """Keep the preview unobstructed. Actions share the footer with the time."""
        self.save_rects.pop(row, None)
        self.download_rects.pop(row, None)
        att = item.attachment or {}
        if att.get("media") not in ("image", "video") or item.state in ("sending", "failed"):
            return
        actions = []
        if self._can_save(item):
            actions.append(("save-file", "保存", self.save_rects))
        if att.get("media") == "video" and att.get("encrypted"):
            actions.append(("lock", "加密副本", self.download_rects))
        if not actions:
            return
        painter.save()
        painter.setFont(self.font_meta)
        fg = self.palette.text_out if item.mine else self.palette.accent
        painter.setPen(QColor(fg))
        left = bubble.left() + 8
        widths = [painter.fontMetrics().horizontalAdvance(text) + 31 for _, text, _ in actions]
        compact = sum(widths) + 75 > bubble.width()
        for (symbol, text, targets), width in zip(actions, widths):
            hit = QRectF(left, bubble.bottom() - 31, 30 if compact else width, 27)
            targets[row] = hit.toRect()
            paint_icon(painter, symbol, QRectF(left + 5, hit.center().y() - 7.5, 15, 15),
                       fg, self.view.devicePixelRatioF())
            if not compact:
                painter.drawText(hit.adjusted(24, 0, 0, 0),
                                 Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)
            left += hit.width() + 3
        painter.restore()

    def _tail_path(self, bubble: QRectF, mine: bool) -> QPainterPath:
        """贴在下角的小尖角，伸出不超过 5px，留在头像缝里。"""
        path = QPainterPath()
        if mine:
            path.moveTo(bubble.right() - 12, bubble.bottom() - 9)
            path.lineTo(bubble.right() + 5, bubble.bottom() - 1.5)
            path.lineTo(bubble.right() - 2, bubble.bottom() - 1)
        else:
            path.moveTo(bubble.left() + 12, bubble.bottom() - 9)
            path.lineTo(bubble.left() - 5, bubble.bottom() - 1.5)
            path.lineTo(bubble.left() + 2, bubble.bottom() - 1)
        path.closeSubpath()
        return path


class MessageList(ItemList):
    retryRequested = Signal(str)
    copyRequested = Signal(object)
    replyRequested = Signal(object)
    deleteRequested = Signal(object)
    openRequested = Signal(object)
    downloadRequested = Signal(object)
    saveRequested = Signal(object)
    filesDropped = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("messages")
        self.portraits = None
        self.private_media = False
        self._model = MessageModel(self)
        self.setModel(self._model)
        self.delegate = MessageDelegate(self)
        self.setItemDelegate(self.delegate)
        self.configure()
        self.setAcceptDrops(True)
        self.verticalScrollBar().setSingleStep(12)
        self.setLayoutMode(QListView.LayoutMode.SinglePass)
        self.typing_phase = 0.0
        self._stick = True
        self._scroll_anim = None
        self.verticalScrollBar().valueChanged.connect(self._on_scroll)
        self.verticalScrollBar().rangeChanged.connect(self._on_range)

    def set_private_media(self, private: bool) -> None:
        if private != self.private_media:
            self.private_media = private
            self.delegate.reset_content()
            self.doItemsLayout()
            self.viewport().update()

    def set_messages(self, items: list[ChatItem]) -> None:
        self.delegate.reset_content()
        self._model.set_items(items)
        self._stick = True

    def items(self) -> list[ChatItem]:
        return self._model.items

    def notify_row(self, row: int) -> None:
        self._model.notify(row)

    def at_bottom(self) -> bool:
        bar = self.verticalScrollBar()
        return bar.maximum() - bar.value() <= 48

    def smooth_scroll_to_bottom(self, animated: bool = True) -> None:
        bar = self.verticalScrollBar()
        end = bar.maximum()
        if not animated or abs(end - bar.value()) < 2:
            bar.setValue(end)
            return
        anim = QVariantAnimation(self)
        anim.setStartValue(bar.value())
        anim.setEndValue(end)
        anim.setDuration(220)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.valueChanged.connect(lambda value: bar.setValue(int(value)))
        self._scroll_anim = anim
        anim.start()

    def _on_scroll(self, _value: int) -> None:
        self._stick = self.at_bottom()

    def _on_range(self, _minimum: int, _maximum: int) -> None:
        if self._stick:
            self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())

    def _attachment_action(self, point: QPoint):
        index = self.indexAt(point)
        if not index.isValid():
            return None
        item = index.data(Qt.ItemDataRole.UserRole)
        if not isinstance(item, ChatItem):
            return None
        row = index.row()
        delegate = self.delegate
        # Use row-local hit targets. Scrolling can move a painted row without repainting it.
        point = point - self.visualRect(index).topLeft()
        if item.state == "failed" and item.local_id and delegate.fail_rects.get(row, QRect()).contains(point):
            return self.retryRequested, item.local_id, "重新发送"
        att = item.attachment
        if not att:
            return None
        if delegate.save_rects.get(row, QRect()).contains(point) and delegate._can_save(item):
            return self.saveRequested, item, "另存为"
        if (delegate.download_rects.get(row, QRect()).contains(point)
                and att.get("media") == "video" and att.get("encrypted") and item.state != "sending"):
            return self.downloadRequested, item, "下载加密副本"
        if delegate.open_rects.get(row, QRect()).contains(point):
            if not item.can_stream_video and att.get("media") != "voice" and item.state in ("sending", "failed"):
                return None
            name = str(att.get("name") or "") if att.get("media") == "file" else ""
            return self.openRequested, item, f"<qt>{escape(name)}</qt>" if name else ""
        return None

    def mouseMoveEvent(self, event) -> None:
        action = self._attachment_action(event.pos())
        self.viewport().setCursor(Qt.CursorShape.PointingHandCursor if action else Qt.CursorShape.ArrowCursor)
        self.viewport().setToolTip(action[2] if action else "")
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            action = self._attachment_action(event.pos())
            if action:
                signal, value, _ = action
                signal.emit(value)
                return
        super().mousePressEvent(event)

    def dragEnterEvent(self, event) -> None:
        mime = event.mimeData()
        if mime is not None and mime.hasUrls():
            event.acceptProposedAction()
            return
        event.ignore()

    def dragMoveEvent(self, event) -> None:
        self.dragEnterEvent(event)

    def dropEvent(self, event) -> None:
        paths: list[str] = []
        mime = event.mimeData()
        if mime is not None:
            for url in mime.urls():
                if url.isLocalFile():
                    paths.append(url.toLocalFile())
        if not paths:
            event.ignore()
            return
        event.acceptProposedAction()
        self.filesDropped.emit(paths)

    def contextMenuEvent(self, event) -> None:
        index = self.indexAt(event.pos())
        item = index.data(Qt.ItemDataRole.UserRole) if index.isValid() else None
        if not isinstance(item, ChatItem) or item.kind not in {"message", "security", "system"}:
            return
        menu = QMenu(self)
        copy_action = menu.addAction("复制")
        reply_action = menu.addAction("回复") if item.kind == "message" else None
        delete_action = menu.addAction("删除")
        chosen = menu.exec(event.globalPos())
        if chosen is copy_action:
            self.copyRequested.emit(item)
        elif reply_action is not None and chosen is reply_action:
            self.replyRequested.emit(item)
        elif chosen is delete_action:
            self.deleteRequested.emit(item)

    def resizeEvent(self, event) -> None:
        self.delegate.invalidate()
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            # Wrapped rows need fresh positions as well as fresh size hints.
            self.doItemsLayout()


def group_flags(items: list[ChatItem]) -> list[tuple[bool, bool, bool, str]]:
    return [(item.show_avatar, item.show_name, item.is_tail, item.kind) for item in items]
