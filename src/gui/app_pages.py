"""联系人、好友申请和群聊邀请。"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from src.gui.sidebar import invite_note, request_note, waiting_note
from src.gui.widgets import AvatarWidget


def _clear(layout: QVBoxLayout) -> None:
    while layout.count():
        item = layout.takeAt(0)
        widget = item.widget()
        if widget is not None:
            widget.hide()
            widget.setParent(None)
            widget.deleteLater()


def _scroll(host: QWidget) -> QScrollArea:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.Shape.NoFrame)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    scroll.setWidget(host)
    scroll.viewport().setAutoFillBackground(False)
    return scroll


def _section(text: str) -> QLabel:
    label = QLabel(text)
    label.setObjectName("section")
    label.setContentsMargins(12, 10, 12, 2)
    return label


def _button(text: str, name: str, signal, *args: str, kind: str = "",
            invite_id: str | None = None) -> QPushButton:
    button = QPushButton(text)
    button.setObjectName("-".join((name, *args)))
    button.setCursor(Qt.CursorShape.PointingHandCursor)
    button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    if kind:
        button.setProperty("kind", kind)
    payload = args if invite_id is None else (*args, invite_id)
    button.clicked.connect(lambda _checked=False: signal.emit(*payload))
    return button


def _card(title: str, caption: str, *buttons: QPushButton, person: dict | None = None) -> QFrame:
    frame = QFrame()
    frame.setObjectName("row")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(12, 8, 8, 8)
    layout.setSpacing(2)
    text = QVBoxLayout()
    text.setSpacing(0)
    for role, value in (("name", title), ("caption", caption)):
        label = QLabel()
        label.setObjectName(role)
        label.setTextFormat(Qt.TextFormat.PlainText)
        label.setText(value)
        label.setWordWrap(role == "caption")
        text.addWidget(label)
    if person is not None:
        avatar = AvatarWidget(40)
        avatar.set_person(title, online=bool(person.get("online")), avatar=str(person.get("avatar") or ""))
        top = QHBoxLayout()
        top.setSpacing(10)
        top.addWidget(avatar)
        top.addLayout(text, 1)
        layout.addLayout(top)
    else:
        layout.addLayout(text)
    if buttons:
        row = QHBoxLayout()
        for button in buttons:
            row.addWidget(button)
        row.addStretch(1)
        layout.addLayout(row)
    return frame


def _person(item: dict, caption: str, *buttons: QPushButton) -> QFrame:
    name = str(item.get("display_name") or item.get("username") or "")
    return _card(name, caption, *buttons, person=item)


class PeoplePanel(QWidget):
    """好友申请、同意、拒绝、取消、拉黑和搜索结果。"""

    acceptClicked = Signal(str)
    rejectClicked = Signal(str)
    cancelClicked = Signal(str)
    removeClicked = Signal(str)
    blockClicked = Signal(str)
    unblockClicked = Signal(str)
    messageClicked = Signal(str)
    addClicked = Signal(str)
    groupAcceptClicked = Signal(str, str)
    groupRejectClicked = Signal(str, str)
    groupApproveClicked = Signal(str, str, str)
    groupDenyClicked = Signal(str, str, str)
    groupJoinClicked = Signal(str)
    groupOpenClicked = Signal(str)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._host = QWidget()
        self._body = QVBoxLayout(self._host)
        self._body.setContentsMargins(0, 0, 0, 12)
        self._body.setSpacing(0)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(_scroll(self._host))
        self.set_model()

    def show_results(self, snapshot: dict, query: str, users: list, groups: list) -> None:
        def matching(key: str, field: str) -> list:
            return [item for item in snapshot.get(key) or ()
                    if not query or any(query in str(item.get(k) or "").lower() for k in ("group", "display_name", field))]

        rows = {key: snapshot.get(key) or [] for key in ("incoming", "outgoing", "blocked", "rejected")}
        rows.update(
            results=users if query else [],
            group_results=groups if query else [],
            group_invites=matching("group_incoming", "inviter"),
            group_requests=matching("group_requests", "username"),
            group_outgoing=matching("group_outgoing", "username"),
            group_joining=matching("group_joining", "inviter"),
        )
        self.setVisible(any(rows.values()))
        self.set_model(show_friends=False, **rows)

    def set_model(
        self,
        *,
        friends: list[dict[str, Any]] | None = None,
        incoming: list[dict[str, Any]] | None = None,
        outgoing: list[dict[str, Any]] | None = None,
        blocked: list[dict[str, Any]] | None = None,
        rejected: list[dict[str, Any]] | None = None,
        results: list[dict[str, Any]] | None = None,
        group_invites: list[dict[str, Any]] | None = None,
        group_outgoing: list[dict[str, Any]] | None = None,
        group_joining: list[dict[str, Any]] | None = None,
        group_requests: list[dict[str, Any]] | None = None,
        group_results: list[dict[str, Any]] | None = None,
        show_friends: bool = True,
    ) -> None:
        pending = {item.get("group") for item in [*(group_invites or ()), *(group_joining or ())]}
        hits = [item for item in group_results or () if item.get("name") not in pending]
        sections = (
            ("群邀请", group_invites, self._group_invite_card),
            ("群主审批", group_requests, self._group_request_card),
            ("我的入群进度", group_joining, self._group_joining_card),
            ("邀请进度", group_outgoing, self._group_outgoing_card),
            ("搜到的群", hits, self._group_result_card),
            ("搜索结果", results, self._result_card),
            ("新的朋友", incoming, self._incoming_card),
            ("等待对方同意", outgoing, self._outgoing_card),
            ("未通过", rejected, self._rejected_card),
            ("好友", friends if show_friends else None, self._friend_card),
            ("黑名单", blocked, self._blocked_card),
        )
        payload = (show_friends, tuple(tuple(dict(item) for item in rows or ()) for _, rows, _ in sections))
        if payload == getattr(self, "_payload", None):
            return
        self._payload = payload
        _clear(self._body)
        for title, rows, build in sections:
            if rows:
                self._body.addWidget(_section(title))
                for item in rows:
                    self._body.addWidget(build(item))
        if show_friends and not self._body.count():
            empty = QLabel("还没有好友")
            empty.setObjectName("secondary")
            empty.setContentsMargins(12, 8, 12, 8)
            self._body.addWidget(empty)
        self._body.addStretch(1)
        self._fit()

    def _fit(self) -> None:
        margins = self._body.contentsMargins()
        height = margins.top() + margins.bottom()
        spacing = self._body.spacing()
        counted = 0
        for index in range(self._body.count()):
            widget = self._body.itemAt(index).widget()
            if widget is None:
                continue
            height += widget.sizeHint().height()
            counted += 1
        if counted > 1:
            height += spacing * (counted - 1)
        height = min(max(height, 1), 360)
        self.setMinimumHeight(height)
        self.setMaximumHeight(height)

    def _group_invite_card(self, item: dict) -> QWidget:
        group, token = str(item["group"]), str(item.get("invite_id") or "")
        return _card(
            item.get("display_name") or group, invite_note(item),
            _button("同意", "agree", self.groupAcceptClicked, group, invite_id=token),
            _button("拒绝", "decline", self.groupRejectClicked, group, kind="quiet", invite_id=token),
        )

    def _group_request_card(self, item: dict) -> QWidget:
        group, user = str(item["group"]), str(item["username"])
        token = str(item.get("invite_id") or "")
        return _card(
            item.get("display_name") or group, request_note(item),
            _button("确认" if item.get("confirm") else "同意", "allow",
                    self.groupApproveClicked, group, user, invite_id=token),
            _button("拒绝", "deny", self.groupDenyClicked, group, user, kind="quiet", invite_id=token),
        )

    def _group_joining_card(self, item: dict) -> QWidget:
        return _card(str(item.get("display_name") or item["group"]), waiting_note(item))

    def _group_outgoing_card(self, item: dict) -> QWidget:
        target = item["username"]
        if not item["owner_approved"]:
            note = "等待群主审批" if item["invitee_accepted"] else "等待群主和对方同意"
        elif not item["invitee_accepted"]:
            note = "等待对方同意"
        else:
            note = "双方已同意，等待群主同步名单"
        return _card(str(item.get("display_name") or item["group"]), f"邀请 {target} · {note}")

    def _group_result_card(self, item: dict) -> QWidget:
        name = str(item.get("name") or "")
        relation = item.get("relation")
        if relation == "invited":
            return self._group_invite_card({**item, "group": name})
        notes = {
            "member": "已加入",
            "requested": waiting_note(item),
            "joining": waiting_note(item),
            "discover": f"{item.get('via') or '好友'} 的群 · {item.get('size') or 0} 人",
        }
        actions = {
            "member": ("打开", "open-group", self.groupOpenClicked),
            "discover": ("申请加入", "ask", self.groupJoinClicked),
        }
        buttons = [_button(*actions[relation], name)] if relation in actions else []
        return _card(item.get("display_name") or name, notes.get(relation, "群聊"), *buttons)

    def _incoming_card(self, item: dict) -> QWidget:
        user = str(item["username"])
        return _person(
            item, str(item.get("greeting") or "请求添加你为好友"),
            _button("同意", "accept", self.acceptClicked, user),
            _button("拒绝", "reject", self.rejectClicked, user, kind="quiet"),
        )

    def _outgoing_card(self, item: dict) -> QWidget:
        cancel = _button("取消申请", "cancel", self.cancelClicked, str(item["username"]), kind="quiet")
        return _person(item, str(item.get("greeting") or "等待对方同意"), cancel)

    def _rejected_card(self, item: dict) -> QWidget:
        return _person(item, "对方没有通过", _button("再次申请", "again", self.addClicked, str(item["username"])))

    def _friend_card(self, item: dict) -> QWidget:
        user = str(item["username"])
        return _person(
            item, str(item.get("bio") or user),
            _button("发消息", "message", self.messageClicked, user),
            _button("删除", "remove", self.removeClicked, user, kind="quiet"),
            _button("拉黑", "block", self.blockClicked, user, kind="danger"),
        )

    def _blocked_card(self, item: dict) -> QWidget:
        return _person(item, "已拉黑", _button("取消拉黑", "unblock", self.unblockClicked, str(item["username"])))

    def _result_card(self, item: dict) -> QWidget:
        user = str(item["username"])
        relation = str(item.get("relation") or "none")
        labels = {
            "none": "可以添加", "friend": "已是好友", "outgoing": "已申请，等待同意",
            "incoming": "对方申请了你", "blocked": "你已拉黑对方", "unavailable": "无法添加",
        }
        actions = {
            "none": ("添加", "add", self.addClicked),
            "incoming": ("同意", "accept", self.acceptClicked),
            "friend": ("发消息", "message", self.messageClicked),
        }
        buttons = [_button(*actions[relation], user)] if relation in actions else []
        return _person(item, labels.get(relation, relation), *buttons)
