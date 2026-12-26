"""List model, scrolling, palette and hover behavior shared by the desktop views."""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QAbstractListModel, QModelIndex, Qt
from PySide6.QtGui import QColor, QPalette
from PySide6.QtWidgets import QAbstractItemView, QListView, QStyledItemDelegate, QWidget

from src.gui.theme import PALETTES, Palette
from src.gui.widgets import install_overlay_scroll


class ItemModel(QAbstractListModel):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.items: list[Any] = []

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return 0 if parent.isValid() else len(self.items)

    def item_at(self, row: int):
        return self.items[row] if 0 <= row < len(self.items) else None

    def set_items(self, items: list) -> None:
        self.beginResetModel()
        self.items = list(items)
        self.endResetModel()

    def data(self, index: QModelIndex, role: int = Qt.ItemDataRole.DisplayRole):
        item = self.item_at(index.row()) if index.isValid() else None
        if item is None:
            return None
        if role == Qt.ItemDataRole.DisplayRole:
            return item.title
        if role == Qt.ItemDataRole.UserRole:
            return self.user_data(item)
        return None

    def user_data(self, item):
        return item


class ItemDelegate(QStyledItemDelegate):
    def __init__(self, view: QListView) -> None:
        super().__init__(view)
        self.view = view
        self.palette = PALETTES["telegram"]

    def apply_palette(self, palette: Palette) -> None:
        self.palette = palette
        self.view.viewport().update()


class ItemList(QListView):
    def configure(self, *, selectable: bool = False, uniform: bool = False) -> None:
        self.setUniformItemSizes(uniform)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        modes = QAbstractItemView.SelectionMode
        self.setSelectionMode(modes.SingleSelection if selectable else modes.NoSelection)
        self.setFrameShape(QListView.Shape.NoFrame)
        self.setMouseTracking(True)
        install_overlay_scroll(self)

    def apply_palette(self, palette: Palette) -> None:
        self.itemDelegate().apply_palette(palette)
        color = QColor(self.background(palette))
        for widget in (self, self.viewport()):
            colors = widget.palette()
            colors.setColor(QPalette.ColorRole.Base, color)
            colors.setColor(QPalette.ColorRole.Window, color)
            widget.setPalette(colors)
            widget.setAutoFillBackground(True)
        bar = self.verticalScrollBar()
        if hasattr(bar, "set_color"):
            bar.set_color(palette.scroll)
        self.viewport().update()

    def background(self, palette: Palette) -> str:
        return palette.bg_chat


class SidebarList(ItemList):
    hover_row = -1

    def background(self, palette: Palette) -> str:
        return palette.bg_side

    def mouseMoveEvent(self, event) -> None:
        row = self.indexAt(event.pos()).row()
        if row != self.hover_row:
            self.hover_row = row
            self.viewport().update()
        super().mouseMoveEvent(event)

    def leaveEvent(self, event) -> None:
        self.hover_row = -1
        self.viewport().update()
        super().leaveEvent(event)
