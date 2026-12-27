"""桌面主窗口。左列是会话列表，右列是聊天。加密仍走 ChatEngine。"""

from __future__ import annotations

import json
import sys
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

from PySide6.QtCore import QEasingCurve, QEvent, QPoint, Qt, QTimer, QVariantAnimation
from PySide6.QtGui import (
    QAction,
    QCloseEvent,
    QCursor,
    QGuiApplication,
    QIcon,
    QKeySequence,
)
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

import src.gui.widgets as gui_widgets
from src.gui.app_pages import PeoplePanel
from src.gui.settings import SettingsPage
from src.gui.portrait_book import PortraitBook
from src.gui.moments import MomentBoard
from src.attachments import MAX_FILE_BYTES, format_size, guess_mime, media_kind
from src.client_core.conversations import latest_thread, split_dm_conv
from src.shared.wire import MAX_GROUP_MEMBERS, ProtocolError, validate_group_name
from src.gui.chat_view import CHAT_ACTIONS, ConversationList, MessageList, add_chat_actions, group_flags
from src.gui.icons import icon
from src.gui.attachment_ui import AttachmentPanel, choose_attachment
from src.gui.people import ContactBook, PeoplePicker, build_directory, people_from_snapshot
from src.gui.engine_worker import EngineWorker
from src.gui.sidebar import (
    conversation_items, conversation_title, group_action_item, invite_note, request_note,
    exit_action, resolve_group_action, search_items, split_request, waiting_note,
)
from src.gui.history import history_items, message_item
from src.gui.logic import (
    drop_orphan_dates,
    ChatItem,
    day_label,
    encode_reply,
    finalize_groups,
    hidden_key,
)
from src.gui.theme import PALETTES, THEME_LABELS, THEME_ORDER, Palette, lerp_palette, next_theme, stylesheet
from src.gui.call_audio import CallCapture, CallPlayback
from src.gui.call_overlay import CallOverlay
from src.gui.media_viewer import MediaViewer
from src.gui.playback import VoicePlayback
from src.gui.voice_bar import VoiceCapture, VoiceHoldBar
from src.voice import (
    MIN_VOICE_MS,
    duration_ms,
    hold_should_cancel,
    pcm_to_wav,
    peaks_from_pcm,
)
from src.gui.widgets import (
    ElideLabel,
    AvatarWidget,
    BlurDialog,
    EmptyState,
    EmojiPanel,
    IconButton,
    InputShell,
    MenuRow,
    NavButton,
    MessageBubble,
    NewMessageButton,
    SendButton,
    TypingDots,
    ui_font,
)


class ConnectionBanner(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMaximumHeight(0)
        self.label = QLabel()
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.addWidget(self.label)
        self._mode = "hidden"
        self._palette = PALETTES["telegram"]
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(200)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._anim.valueChanged.connect(self._set_height)

    def _set_height(self, value: object) -> None:
        self.setMaximumHeight(int(value))

    def apply_palette(self, palette: Palette) -> None:
        self._palette = palette
        self._paint()

    def set_mode(self, mode: str, text: str) -> None:
        self._mode = mode
        self.label.setText(text)
        self._paint()
        target = 0 if mode == "hidden" else 28
        self._anim.stop()
        self._anim.setStartValue(self.maximumHeight())
        self._anim.setEndValue(target)
        self._anim.start()

    def _paint(self) -> None:
        palette = self._palette
        if self._mode == "warn":
            bg, fg = palette.warning_bg, palette.warning_text
        elif self._mode == "error":
            bg, fg = palette.danger_bg, palette.danger_text
        else:
            bg, fg = palette.bg, palette.text_secondary
        self.setStyleSheet(f"background:{bg};")
        self.label.setStyleSheet(f"color:{fg};font-size:12px;background:transparent;")


class MainWindow(QMainWindow):
    def __init__(self, worker: EngineWorker, initial: dict[str, Any]) -> None:
        super().__init__()
        self.worker = worker
        self.username = str(initial["username"])
        self.current_conv: str | None = None
        self.snapshot_data = initial
        self.unread: dict[str, int] = dict(initial.get("unread", {}))
        self.bubbles: dict[str, MessageBubble] = {}
        self._sending_ids: set[str] = set()
        self._receiving_ids: set[str] = set()
        self._live_files: dict[str, dict[str, Any]] = {}
        self.theme = str(initial.get("theme", "telegram_light"))
        if self.theme not in PALETTES:
            self.theme = "telegram"
        self._palette = PALETTES[self.theme]
        self._reduce_motion = bool(initial.get("reduce_motion", False))
        self._connected = bool(initial.get("connected", False))
        self.portraits = PortraitBook(self.username, self.worker.submit, self)
        self.portraits.set_online(self._connected)
        self._pane = "list"
        self._compact = False
        self._in_open = False
        self._search_mode = False
        self._voice_active = False
        self._voice_cancel = False
        self._voice_limit = False
        self._call_phase = "idle"
        self._call_peer = ""
        self._call_capture = CallCapture()
        self._call_playback = CallPlayback()
        self._arm_text_send = False
        self._capture = VoiceCapture()
        self._group_hits: list[dict[str, Any]] = []
        self._results_query = ""
        self._friend_results: list[dict[str, Any]] = []
        self._history_hits: list[dict[str, Any]] = []
        self._typing = False
        self._pending_new = 0
        self._hidden = _load_set(initial.get("hidden", ""))
        self._pins = _load_set(initial.get("pins", ""))
        self._mutes = _load_set(initial.get("mutes", ""))
        self.directory: list[str] = []
        self._theme_anim: QVariantAnimation | None = None
        self._theme_from = self._palette
        self._fp: BlurDialog | None = None
        self._fp_value = ""
        self._staged: dict[str, Any] | None = None
        self._drafts: dict[str, str] = {}
        self._paste_dir: tempfile.TemporaryDirectory | None = None
        self.setWindowTitle(f"ECNUchat — {self.username}")
        area = self.screen().availableGeometry()
        self.resize(min(1200, area.width() - 40), min(780, area.height() - 64))
        self.setMinimumSize(380, 520)
        self._build()
        self._connect_worker()
        self.apply_theme(self.theme, persist=False, animate=False)
        self.update_snapshot(initial)
        self.update_header()
        self.banner.set_mode("hidden" if self._connected else "error", "" if self._connected else "未连接")
        saved = resolve_group_action(initial, str(initial.get("current_conv") or ""))
        if saved:
            QTimer.singleShot(0, lambda: self.open_conversation(saved))
        QTimer.singleShot(0, lambda: self.worker.submit("users"))

    def _build(self) -> None:
        root = QWidget()
        root.setObjectName("root")
        root.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setCentralWidget(root)
        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.banner = ConnectionBanner()
        outer.addWidget(self.banner)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        outer.addLayout(body, 1)

        self._build_rail()
        body.addWidget(self.rail)
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(1)
        body.addWidget(self.splitter, 1)
        self._build_sidebar()
        self._build_chat()
        self._build_extra_pages(body)
        self.splitter.addWidget(self.chat)
        self.splitter.setSizes([300, 860])
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)

        self._build_overlays(root)
        self._install_shortcuts()
        self._show_page(0)

    def _build_rail(self) -> None:
        self._page_index = 0
        self.rail = QWidget()
        self.rail.setObjectName("nav")
        self.rail.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.rail.setFixedWidth(68)
        rail = QVBoxLayout(self.rail)
        rail.setContentsMargins(0, 18, 0, 16)
        rail.setSpacing(9)
        self.rail_avatar = AvatarWidget(38)
        self.rail_avatar.set_person(self.username, online=self._connected)
        self.rail_avatar.setToolTip(self.username)
        rail.addWidget(self.rail_avatar, alignment=Qt.AlignmentFlag.AlignHCenter)
        rail.addSpacing(12)
        self.rail_buttons = []
        for i, (name, label) in enumerate((("chat", "消息"), ("contacts", "联系人"),
                                           ("moments", "朋友圈"), ("settings", "设置"))):
            if i == 3:
                rail.addStretch()
            btn = NavButton(name)
            btn.setToolTip(label)
            btn.setAccessibleName(label)
            btn.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            btn.clicked.connect(lambda checked=False, page=i: self._show_page(page))
            rail.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)
            self.rail_buttons.append(btn)

    def _build_sidebar(self) -> None:
        self.sidebar = QWidget()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.sidebar.setMinimumWidth(260)
        side = QVBoxLayout(self.sidebar)
        side.setContentsMargins(0, 0, 0, 0)
        side.setSpacing(0)
        self.side_head = QWidget()
        self.side_head.setFixedHeight(66)
        head_layout = QHBoxLayout(self.side_head)
        head_layout.setContentsMargins(16, 8, 12, 6)
        head_layout.setSpacing(2)
        self.menu_button = IconButton("menu", 40, 20)
        self.menu_button.setToolTip("菜单")
        self.menu_button.clicked.connect(self._toggle_menu)
        self.side_back = IconButton("back", 40, 18)
        self.side_back.setToolTip("返回")
        self.side_back.clicked.connect(lambda: self._show_page(0))
        self.side_back.hide()
        self.side_title = QLabel("聊天")
        self.side_title.setObjectName("pageTitle")
        self.side_title.hide()
        self.compose_button = IconButton("plus", 36, 18)
        self.compose_button.setToolTip("新建")
        self.compose_button.clicked.connect(self._compose_menu)
        self.search = QLineEdit()
        self.search.setObjectName("searchField")
        self.search.setPlaceholderText("搜索会话和消息")
        self.search_action = self.search.addAction(QIcon(), QLineEdit.ActionPosition.LeadingPosition)
        self.search.setClearButtonEnabled(True)
        self.search.setFixedHeight(36)
        self.search_timer = QTimer(self)
        self.search_timer.setSingleShot(True)
        self.search_timer.setInterval(200)
        self.search_timer.timeout.connect(self.perform_search)
        self.search.textChanged.connect(lambda: self.search_timer.start())
        head_layout.addWidget(self.menu_button)
        head_layout.addWidget(self.side_back)
        head_layout.addWidget(self.side_title, 1)
        head_layout.addWidget(self.compose_button)
        side.addWidget(self.side_head)
        self.search_row = QWidget()
        search_layout = QHBoxLayout(self.search_row)
        search_layout.setContentsMargins(14, 0, 14, 12)
        search_layout.addWidget(self.search)
        side.addWidget(self.search_row)

        self.page_chat = QWidget()
        chat_page = QVBoxLayout(self.page_chat)
        chat_page.setContentsMargins(0, 0, 0, 0)
        self.conversations = ConversationList()
        self.conversations.activated_key.connect(self._activate_key)
        self.conversations.context_key.connect(self._conv_menu)
        chat_page.addWidget(self.conversations)

        self._build_contacts()
        self.pages = QWidget()
        pages_layout = QVBoxLayout(self.pages)
        pages_layout.setContentsMargins(0, 0, 0, 0)
        self._side_pages = {0: self.page_chat, 1: self.page_contacts}
        for page in self._side_pages.values():
            pages_layout.addWidget(page)
        self.menu_panel = self._build_menu()
        self.side_stack = QStackedWidget()
        self.side_stack.setAutoFillBackground(False)
        self.pages.setAutoFillBackground(False)
        self.menu_panel.setAutoFillBackground(False)
        self.side_stack.addWidget(self.pages)
        self.side_stack.addWidget(self.menu_panel)
        side.addWidget(self.side_stack, 1)
        self.page_contacts.hide()
        self.splitter.addWidget(self.sidebar)

    def _build_contacts(self) -> None:
        self.page_contacts = QWidget()
        contacts_layout = QVBoxLayout(self.page_contacts)
        contacts_layout.setContentsMargins(0, 0, 0, 0)
        self.contacts = ContactBook()
        self.contacts.activated_key.connect(self._activate_contact)
        self.contacts.messageRequested.connect(self._open_friend_chat)
        self.contacts.secretRequested.connect(self._open_secret_chat)
        self.people_panel = PeoplePanel()
        for signal in (self.contacts.removeRequested, self.people_panel.cancelClicked,
                       self.people_panel.removeClicked, self.people_panel.unblockClicked):
            signal.connect(lambda name: self.worker.submit("friend_remove", username=name))
        for signal in (self.contacts.blockRequested, self.people_panel.blockClicked):
            signal.connect(lambda name: self.worker.submit("friend_block", username=name))
        self.people_panel.acceptClicked.connect(
            lambda name: self.worker.submit("friend_respond", username=name, accept=True)
        )
        self.people_panel.rejectClicked.connect(
            lambda name: self.worker.submit("friend_respond", username=name, accept=False)
        )
        self.people_panel.messageClicked.connect(self._open_friend_chat)
        self.people_panel.addClicked.connect(
            lambda name: self.worker.submit("friend_request", username=name, greeting="")
        )
        self.people_panel.groupAcceptClicked.connect(
            lambda name, token: self.worker.submit("group_respond", group=name, accept=True, invite_id=token)
        )
        self.people_panel.groupRejectClicked.connect(
            lambda name, token: self.worker.submit("group_respond", group=name, accept=False, invite_id=token)
        )
        self.people_panel.groupApproveClicked.connect(
            lambda group, username, token: self.worker.submit(
                "group_approve", group=group, username=username, accept=True, invite_id=token
            )
        )
        self.people_panel.groupDenyClicked.connect(
            lambda group, username, token: self.worker.submit(
                "group_deny", group=group, username=username, invite_id=token
            )
        )
        self.people_panel.groupJoinClicked.connect(
            lambda name: self.worker.submit("group_join", group=name)
        )
        self.people_panel.groupOpenClicked.connect(self._open_known_group)
        self.people_panel.hide()
        contacts_layout.addWidget(self.people_panel)
        contacts_layout.addWidget(self.contacts, 1)

    def _build_chat(self) -> None:
        self.chat = QWidget()
        self.chat.setObjectName("chat")
        self.chat.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        chat_layout = QVBoxLayout(self.chat)
        chat_layout.setContentsMargins(0, 0, 0, 0)
        chat_layout.setSpacing(0)

        self._build_chat_header()
        chat_layout.addWidget(self.header)

        self.chat_body = QWidget()
        self.empty_state = EmptyState(self.chat_body)
        self.messages = MessageList(self.chat_body)
        self.messages.retryRequested.connect(self._retry)
        self.messages.copyRequested.connect(self._copy_item)
        self.messages.replyRequested.connect(self._reply_to)
        self.messages.deleteRequested.connect(self._delete_item)
        self.messages.openRequested.connect(self._open_attachment)
        self.messages.downloadRequested.connect(self._download_attachment)
        self.messages.saveRequested.connect(self._save_attachment_item)
        self.messages.filesDropped.connect(self._on_files_dropped)
        self.new_button = NewMessageButton(self.chat_body)
        self.new_button.clicked.connect(self._jump_bottom)
        chat_layout.addWidget(self.chat_body, 1)

        self._build_composer()
        self._build_invite_bar()
        chat_layout.addWidget(self.invite_bar)
        chat_layout.addWidget(self.composer_bar)
        self.composer.installEventFilter(self)

    def _build_chat_header(self) -> None:
        self.header = QWidget()
        self.header.setObjectName("header")
        self.header.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.header.setFixedHeight(68)
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(20, 10, 16, 10)
        header_layout.setSpacing(10)
        self.back_button = IconButton("back", 36, 18)
        self.back_button.setToolTip("返回")
        self.back_button.clicked.connect(self._back)
        self.back_button.hide()
        header_layout.addWidget(self.back_button)
        self.header_avatar = AvatarWidget(40)
        header_layout.addWidget(self.header_avatar)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        self.chat_title = ElideLabel("")
        self.chat_title.setObjectName("title")
        self.chat_subtitle = ElideLabel("")
        self.chat_subtitle.setObjectName("secondary")
        typing_row = QHBoxLayout()
        typing_row.setSpacing(6)
        self.typing_dots = TypingDots()
        self.typing_label = QLabel("正在输入…")
        self.typing_label.setObjectName("secondary")
        self.typing_dots.hide()
        self.typing_label.hide()
        typing_row.addWidget(self.chat_subtitle, 1)
        typing_row.addWidget(self.typing_dots)
        typing_row.addWidget(self.typing_label)
        titles.addWidget(self.chat_title)
        titles.addLayout(typing_row)
        header_layout.addLayout(titles, 1)
        self.info_button = IconButton("lock", 36, 18)
        self.info_button.setAccessibleName("核对加密指纹")
        header_layout.addWidget(self.info_button)
        self.info_button.hide()
        self.info_button.setEnabled(False)
        self.info_button.clicked.connect(self.show_fingerprint)
        self.call_button = IconButton("phone", 36, 18)
        self.call_button.setObjectName("callButton")
        self.call_button.setToolTip("语音通话")
        self.call_button.clicked.connect(self._dial_call)
        self.call_button.hide()
        header_layout.addWidget(self.call_button)
        self.more_button = IconButton("more", 36, 18)
        self.more_button.setToolTip("更多")
        self.more_button.clicked.connect(self._more_menu)
        header_layout.addWidget(self.more_button)

    def _build_composer(self) -> None:
        self.composer_bar = QWidget()
        self.composer_bar.setObjectName("composer")
        self.composer_bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        composer_layout = QHBoxLayout(self.composer_bar)
        composer_layout.setContentsMargins(16, 14, 16, 16)
        composer_layout.setSpacing(8)
        self.emoji_button = IconButton("emoji", 36, 20)
        self.emoji_button.setToolTip("表情")
        self.attach_button = IconButton("paperclip", 36, 20)
        self.attach_button.setToolTip("附件")
        self.input_shell = InputShell()
        self.composer = self.input_shell.edit
        self.reply_bar = self.input_shell.reply
        self.send_button = SendButton()
        self.send_button.setToolTip("发送")
        self.emoji_button.clicked.connect(self._toggle_emoji)
        self.attach_button.clicked.connect(self._attach)
        self.composer.sendRequested.connect(self.send_current)
        self.composer.textChanged.connect(self._refresh_send)
        self.send_button.pressed.connect(self._composer_pressed)
        self.send_button.released.connect(self._composer_released)
        self.voice_hold = VoiceHoldBar()
        self.voice_hold.hide()
        composer_layout.addWidget(self.emoji_button, alignment=Qt.AlignmentFlag.AlignBottom)
        composer_layout.addWidget(self.attach_button, alignment=Qt.AlignmentFlag.AlignBottom)
        composer_layout.addWidget(self.input_shell, 1)
        composer_layout.addWidget(self.voice_hold, 1)
        composer_layout.addWidget(self.send_button, alignment=Qt.AlignmentFlag.AlignBottom)
        self.file_preview = AttachmentPanel(self.chat, self.input_shell, self.emoji_button, composer_layout)
        self.file_preview.cleared.connect(self._clear_staged)
        self.file_preview.replaceRequested.connect(self._attach)
        self.file_preview.sendRequested.connect(self.send_current)

    def _build_invite_bar(self) -> None:
        self.invite_bar = QWidget()
        self.invite_bar.setObjectName("composer")
        self.invite_bar.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        invite_layout = QHBoxLayout(self.invite_bar)
        invite_layout.setContentsMargins(12, 10, 12, 12)
        invite_layout.setSpacing(8)
        self.invite_text = QLabel("")
        self.invite_text.setWordWrap(True)
        self.invite_text.setObjectName("secondary")
        self.invite_ok = QPushButton("同意")
        self.invite_ok.setObjectName("primary")
        self.invite_ok.setCursor(Qt.CursorShape.PointingHandCursor)
        self.invite_no = QPushButton("拒绝")
        self.invite_no.setCursor(Qt.CursorShape.PointingHandCursor)
        self.invite_ok.clicked.connect(self._invite_accept)
        self.invite_no.clicked.connect(self._invite_reject)
        invite_layout.addWidget(self.invite_text, 1)
        invite_layout.addWidget(self.invite_no)
        invite_layout.addWidget(self.invite_ok)
        self.invite_bar.hide()

    def _build_extra_pages(self, body: QHBoxLayout) -> None:
        self._settings_return = 0
        self.page_settings = self._build_settings()
        body.addWidget(self.page_settings, 1)
        self.moment_board = MomentBoard()
        body.addWidget(self.moment_board, 1)
        self.moment_board.backClicked.connect(lambda: self._leave_moments(0))
        self.moment_board.contactsClicked.connect(lambda: self._leave_moments(1))
        self.moment_board.settingsClicked.connect(self._edit_my_profile)
        self.moment_board.composer.postRequested.connect(
            lambda body, image, visibility: self.worker.submit(
                "moment_post", body=body, image=image, visibility=visibility
            )
        )
        self.moment_board.likeClicked.connect(
            lambda moment_id: self.worker.submit("moment_like", id=moment_id)
        )
        self.moment_board.commentClicked.connect(
            lambda moment_id, body: self.worker.submit("moment_comment", id=moment_id, body=body)
        )
        self.moment_board.deleteClicked.connect(
            lambda moment_id: self.worker.submit("moment_delete", id=moment_id)
        )

    def _build_overlays(self, root: QWidget) -> None:
        self.emoji_panel = EmojiPanel(self.chat)
        self.emoji_panel.chosen.connect(self._insert_emoji)

        self.toast = QLabel(self)
        self.toast.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.toast.hide()
        self.toast_timer = QTimer(self)
        self.toast_timer.setSingleShot(True)
        self.toast_timer.timeout.connect(self.toast.hide)
        self._hold_timer = QTimer(self)
        self._hold_timer.setInterval(80)
        self._hold_timer.timeout.connect(self._poll_hold)
        self.voice_player = VoicePlayback(self.messages, self.worker.submit, self.show_toast)
        self.viewer = MediaViewer(self, self.worker.submit, self.show_toast, self.voice_player)
        self._toast_anim: QVariantAnimation | None = None
        self._typing_anim = QVariantAnimation(self)
        self._typing_anim.setStartValue(0.0)
        self._typing_anim.setEndValue(1.0)
        self._typing_anim.setDuration(900)
        self._typing_anim.setLoopCount(-1)
        self._typing_anim.valueChanged.connect(self._on_typing_phase)
        # Calls must remain accessible while the full-width settings or feed is open.
        self.call_overlay = CallOverlay(root)
        for view in (self.conversations, self.contacts.list, self.messages):
            view.portraits = self.portraits
            self.portraits.changed.connect(view.viewport().update)
        self.header_avatar.bind_portraits(self.portraits)
        self.call_overlay.avatar.bind_portraits(self.portraits)
        self.moment_board.portraits = self.portraits
        self.call_overlay.acceptClicked.connect(self._accept_call)
        self.call_overlay.rejectClicked.connect(lambda: self.worker.submit("call_reject"))
        self.call_overlay.hangupClicked.connect(lambda: self.worker.submit("call_hangup"))
        self.chat.installEventFilter(self)
        self.chat_body.installEventFilter(self)

    def _install_shortcuts(self) -> None:
        find_action = QAction(self)
        find_action.setShortcut(QKeySequence.StandardKey.Find)
        find_action.triggered.connect(self._focus_search)
        self.addAction(find_action)
        for index, name in enumerate(THEME_ORDER, start=1):
            action = QAction(self)
            action.setShortcut(QKeySequence(f"Ctrl+{index}"))
            action.triggered.connect(lambda _checked=False, theme=name: self.apply_theme(theme))
            self.addAction(action)

    def _build_menu(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 4, 0, 8)
        layout.setSpacing(0)
        profile = QHBoxLayout()
        profile.setContentsMargins(16, 8, 16, 14)
        profile.setSpacing(12)
        self.self_avatar = AvatarWidget(54)
        self.self_avatar.set_person(self.username, online=True)
        text = QVBoxLayout()
        text.setSpacing(0)
        self.menu_name = QLabel(self.username)
        self.menu_name.setObjectName("name")
        self.menu_handle = QLabel(self.username)
        self.menu_handle.setObjectName("caption")
        text.addWidget(self.menu_name)
        text.addWidget(self.menu_handle)
        profile.addWidget(self.self_avatar)
        profile.addLayout(text, 1)
        layout.addLayout(profile)
        hair = QFrame()
        hair.setObjectName("hair")
        layout.addWidget(hair)
        layout.addSpacing(6)
        rows = (
            ("chat", "聊天", 0),
            ("contacts", "联系人", 1),
            ("moments", "朋友圈", 2),
            ("settings", "设置", 3),
        )
        built: list[MenuRow] = []
        for icon, label, index in rows:
            row = MenuRow(icon, label)
            row.clicked.connect(lambda _checked=False, page=index: self._show_page(page))
            layout.addWidget(row)
            built.append(row)
        self.nav_chat, self.nav_contacts, self.nav_moments, self.nav_settings = built
        layout.addStretch(1)
        return panel

    def _toggle_menu(self) -> None:
        if self.side_stack.currentWidget() is self.menu_panel:
            self.side_stack.setCurrentWidget(self.pages)
            return
        self._set_palette(self._palette)
        self.side_stack.setCurrentWidget(self.menu_panel)

    def _build_settings(self) -> SettingsPage:
        page = SettingsPage(self.username, self._reduce_motion)
        page.backClicked.connect(lambda: self._show_page(self._settings_return))
        page.themeRequested.connect(self.apply_theme)
        page.motion_switch.toggled.connect(self.set_reduce_motion)
        page.profileSaved.connect(lambda profile: self.worker.submit("profile_set", **profile))
        page.privacySaved.connect(lambda privacy: self.worker.submit("privacy_set", **privacy))
        self.update_button = page.update_button
        return page

    def _edit_my_profile(self) -> None:
        self.page_settings.select(0)
        self._leave_moments(3)

    def eventFilter(self, watched, event):
        if watched is self.chat and event.type() == QEvent.Type.Resize:
            if self._staged:
                self.file_preview.setGeometry(self.chat.rect())
            self._place_call_overlay()
        if watched is self.chat_body and event.type() == QEvent.Type.Resize:
            self._place_overlays()
        if watched is self.composer and event.type() == QEvent.Type.KeyPress:
            if event.matches(QKeySequence.StandardKey.Paste) and self._paste_image():
                return True
        return super().eventFilter(watched, event)

    def _place_overlays(self) -> None:
        rect = self.chat_body.rect()
        self.empty_state.setGeometry(rect)
        self.messages.setGeometry(rect)
        self.new_button.adjustSize()
        self.new_button.move(
            max(8, (rect.width() - self.new_button.width()) // 2),
            max(8, rect.height() - self.new_button.height() - 12),
        )
        self.new_button.raise_()

    def _place_call_overlay(self) -> None:
        if not hasattr(self, "call_overlay"):
            return
        root = self.centralWidget()
        rect = root.rect()
        if self.chat.isVisibleTo(root):
            rect = self.chat.rect()
            rect.moveTopLeft(self.chat.mapTo(root, QPoint()))
        self.call_overlay.setGeometry(rect)
        if self.call_overlay.isVisible():
            self.call_overlay.raise_()

    def _connect_worker(self) -> None:
        self.worker.snapshot.connect(self.update_snapshot)
        self.worker.incoming.connect(self.on_incoming)
        self.worker.historyReady.connect(self.show_history)
        self.worker.searchReady.connect(self.show_search_results)
        self.worker.messageState.connect(self.on_message_state)
        self.worker.actionResult.connect(self.on_action_result)
        self.worker.connectionChanged.connect(self.on_connection)
        self.worker.fatalError.connect(self.on_fatal)
        self.worker.fileProgress.connect(self.on_file_progress)
        self.worker.callState.connect(self.on_call_state)
        self.worker.callAudio.connect(self.on_call_audio)

    def apply_theme(self, theme: str, *, persist: bool = True, animate: bool = True) -> None:
        if theme not in PALETTES:
            theme = "telegram"
        if self._theme_anim is not None:
            self._theme_anim.stop()
            self._theme_anim.deleteLater()
            self._theme_anim = None
        self.theme = theme
        target = PALETTES[theme]
        if persist:
            self.worker.submit("set_ui", theme=theme)
        if not animate or self._reduce_motion:
            self._set_palette(target)
            return
        start = self._palette
        self._theme_from = start
        anim = QVariantAnimation(self)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setDuration(200)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        last = {"t": 0.0}

        def step(value: object) -> None:
            now = time.monotonic()
            ratio = float(value)
            if ratio < 1 and now - last["t"] < 0.016:
                return
            last["t"] = now
            self._set_palette(lerp_palette(start, target, ratio))

        anim.valueChanged.connect(step)
        anim.finished.connect(lambda: self._set_palette(target))
        self._theme_anim = anim
        anim.start()

    def _set_palette(self, palette: Palette) -> None:
        self._palette = palette
        self.setStyleSheet(stylesheet(palette))
        self.banner.apply_palette(palette)
        self.conversations.apply_palette(palette)
        self.contacts.apply_palette(palette)
        self.messages.apply_palette(palette)
        self.empty_state.apply_palette(palette)
        self.input_shell.apply_palette(palette)
        self.new_button.apply_palette(palette)
        self.send_button.apply_palette(palette)
        self.voice_hold.apply_palette(palette)
        if hasattr(self, "call_overlay"):
            self.call_overlay.apply_palette(palette)
        gui_widgets.AVATAR_RING = palette.bg_side
        self.self_avatar.online_color = palette.online
        self.header_avatar.online_color = palette.online
        self.self_avatar.ring = palette.bg_nav
        self.rail_avatar.online_color = palette.online
        self.rail_avatar.ring = palette.bg_nav
        self.rail_avatar.update()
        self.search_action.setIcon(icon("search", palette.text_secondary, 17, self.devicePixelRatioF()))
        for index, btn in enumerate(self.rail_buttons):
            btn.set_active(index == self._page_index)
            btn.apply_nav(palette.accent, palette.accent_soft, palette.text_secondary,
                          palette.bg_selected, palette.unread)
        self.header_avatar.ring = palette.bg_header
        self.self_avatar.update()
        self.header_avatar.update()
        self.typing_dots.set_color(palette.text_secondary)
        muted = palette.text_secondary
        hover = palette.bg_hover
        for button in (
            self.emoji_button,
            self.attach_button,
            self.more_button,
            self.info_button,
            self.call_button,
            self.back_button,
            self.compose_button,
            self.menu_button,
            self.side_back,
        ):
            button.apply_colors(muted, hover)
        self.file_preview.apply_palette(palette)
        self.moment_board.apply_palette(palette)
        for index, nav in enumerate((self.nav_chat, self.nav_contacts, self.nav_moments, self.nav_settings)):
            nav.apply_nav(palette.accent, palette.text, muted, hover, palette.unread)
            nav.set_active(index == self._page_index)
        self.page_settings.apply_palette(palette, self.theme)
        if self._fp is not None:
            self._fp.apply_palette(palette)
        self._refresh_badges()

    def _leave_moments(self, index: int) -> None:
        if self._compact:
            self._back()
        self._show_page(index)

    def _show_page(self, index: int) -> None:
        if (index == 2) != (self._page_index == 2):
            self.moment_board.set_loading(index == 2)
            self.worker.submit("moment_view", visible=index == 2)
        if index == 3 and self._page_index != 3:
            self._settings_return = self._page_index
        self._page_index = index
        titles = ("消息", "联系人", "朋友圈", "设置")
        self.side_title.setText(titles[index])
        for i, page in self._side_pages.items():
            page.setVisible(i == index)
        self.splitter.setVisible(index in (0, 1))
        self.page_settings.setVisible(index == 3)
        self.moment_board.setVisible(index == 2)
        self._place_call_overlay()
        if self.current_conv and self.chat.isVisibleTo(self.centralWidget()) and self.unread.get(self.current_conv):
            self.unread[self.current_conv] = 0
            self.worker.submit("mark_read", unread=dict(self.unread))
            self.rebuild_conversations()
        on_chats = index == 0
        on_contacts = index == 1
        self.menu_button.setVisible(self._compact and on_chats)
        self.side_back.setVisible(self._compact and not on_chats)
        self.side_title.show()
        self.compose_button.setVisible(index in (0, 1))
        self.compose_button.setToolTip("新建消息" if index == 0 else "新建")
        searching = index in (0, 1)
        self.search.setVisible(searching)
        self.search_row.setVisible(searching)
        if hasattr(self, "side_stack"):
            self.side_stack.setCurrentWidget(self.pages)
        self.search.blockSignals(True)
        self.search.clear()
        self.search.setPlaceholderText("搜索用户名，添加好友" if index == 1 else "搜索会话和消息")
        self.search.blockSignals(False)
        if self._palette:
            self._set_palette(self._palette)
        if index == 1:
            self.rebuild_contacts()
            self._fill_people()

    def set_reduce_motion(self, enabled: bool) -> None:
        self._reduce_motion = enabled
        self.conversations.set_reduce_motion(enabled)
        self.contacts.set_reduce_motion(enabled)
        if hasattr(self, "send_button"):
            self._refresh_send()
        self.worker.submit("set_ui", reduce_motion="1" if enabled else "0")

    def update_snapshot(self, data: dict[str, Any]) -> None:
        changed = any(data.get(key) != self.snapshot_data.get(key) for key in
                      ("groups", "group_titles", "group_incoming", "group_joining", "group_requests"))
        self.snapshot_data = data
        query = self.search.text().strip()
        if changed and query:
            self._group_hits = []
            self.worker.submit("search_groups", query=query)
            self._render_search()
        self.portraits.sync(data)
        if not self.search.text().strip():
            self.rebuild_conversations()
        elif self._history_hits:
            privacy = data.get("conversation_privacy") or {}
            visible = [row for row in self._history_hits if privacy.get(row.get("conv")) != "high"]
            if len(visible) != len(self._history_hits):
                self._history_hits = visible
                self._render_search()
        if self.page_contacts.isVisible():
            self.rebuild_contacts()
            self._fill_people()
        if "profile" in data:
            self.moment_board.set_context(self.username, {**(data.get("profile") or {}),
                                                         "avatar": self.portraits.own})
        if self._page_index == 2 and "moments" in data:
            self.moment_board.set_moments(list(data.get("moments") or []))
        conv = self.current_conv or ""
        current = resolve_group_action(data, conv)
        if conv != current:
            if current:
                self.open_conversation(current)
            else:
                self.current_conv = None
                self._pane = "list"
                self.messages.hide()
                self.empty_state.show()
                self.worker.submit("set_ui", current_conv="")
                self.update_header()
                self._apply_responsive()
        self.page_settings.sync(data)
        if data.get("profile"):
            profile = dict(data["profile"])
            display = str(profile.get("display_name") or self.username)
            self.menu_name.setText(display)
            self.self_avatar.set_person(display, online=True, avatar=self.portraits.own)
            self.rail_avatar.set_person(display, online=self._connected, avatar=self.portraits.own)
        if self.current_conv:
            self.update_header()
        self._refresh_badges()

    def rebuild_conversations(self) -> None:
        snapshot = self.snapshot_data
        if self._live_files:
            recent = list(snapshot.get("recent") or [])
            for live in self._live_files.values():
                media = live["attachment"].get("media")
                preview = "正在接收视频" if media == "video" else "正在接收文件"
                recent.append({"conv": live["conv"], "body": preview, "ts": live["ts"]})
            snapshot = {**snapshot, "recent": recent}
        items = conversation_items(snapshot, self.current_conv, self.unread, self._pins, self._mutes)
        self.conversations.set_items(items, self.current_conv)

    def known_people(self) -> list[dict]:
        """联系人页只列好友。没有好友快照时，退回原来的通讯录。"""
        return people_from_snapshot(self.snapshot_data, self.username, self.directory)

    def rebuild_contacts(self) -> None:
        query = self.search.text().strip() if self.page_contacts.isVisible() else ""
        groups = sorted(str(name) for name in self.snapshot_data.get("groups", {}))
        self.contacts.set_entries(build_directory(self.known_people(), groups, query, self.snapshot_data.get("group_titles")))
        if query:
            self.contacts.empty.setText("没有匹配的联系人")
        else:
            self.contacts.empty.setText("还没有好友。在上面搜索用户名，发送好友申请。")

    def _fill_people(self) -> None:
        if "friends" not in self.snapshot_data:
            self.people_panel.hide()
            return
        query = self.search.text().strip().lower() if self.page_contacts.isVisible() else ""
        self.people_panel.show_results(self.snapshot_data, query, self._friend_results, self._group_hits)

    def _dm_allowed(self, username: str) -> bool:
        if "friends" not in self.snapshot_data:
            return True
        return any(
            str(item.get("username")) == username
            for item in self.snapshot_data.get("friends") or []
        )

    def _refresh_badges(self) -> None:
        total = sum(self.unread.values())
        self.nav_chat.set_badge(total)
        self.rail_buttons[0].set_badge(total)
        if "friends" in self.snapshot_data:
            pending = len(self.snapshot_data.get("incoming") or [])
            pending += len(self.snapshot_data.get("group_incoming") or [])
            pending += len(self.snapshot_data.get("group_requests") or [])
            self.nav_contacts.set_badge(pending)
            self.rail_buttons[1].set_badge(pending)

    def conv_title(self, conv: str) -> str:
        return conversation_title(self.snapshot_data, conv)

    def _activate_key(self, key: str) -> None:
        if key.startswith("find:"):
            self.worker.submit("group_join", group=key[5:])
            return
        if key.startswith("wait:"):
            self.show_toast("等待群主审批")
            return
        if self._search_mode:
            self._search_mode = False
            self.search.blockSignals(True)
            self.search.clear()
            self.search.blockSignals(False)
        self.open_conversation(key)

    def _activate_contact(self, key: str) -> None:
        if key.startswith("dm:"):
            self._open_friend_chat(key[3:])
        elif key.startswith("group:"):
            self._show_page(0)
            self.open_conversation(key)

    def _dm_peer(self, conv: str) -> str:
        return split_dm_conv(conv)[0] if conv.startswith("dm:") else conv

    def _latest_thread(self, name: str) -> str | None:
        return latest_thread(self.snapshot_data.get("threads") or {}, name)

    def _open_friend_chat(self, name: str) -> None:
        """点好友打开最近的一条聊天；还没有聊天就开一条普通聊天。"""
        name = split_dm_conv(name)[0]
        latest = self._latest_thread(name)
        self._show_page(0)
        if latest:
            self.open_conversation(latest)
            return
        recent = {str(row.get("conv")) for row in self.snapshot_data.get("recent") or []}
        if f"dm:{name}" in recent or name in self.snapshot_data.get("sessions", {}):
            self.open_conversation(f"dm:{name}")
            return
        self.worker.submit("create_thread", username=name, level="low")

    def _open_secret_chat(self, name: str) -> None:
        name = split_dm_conv(name)[0]
        self.worker.submit("create_thread", username=name, level="high")

    def open_conversation(self, conv: str) -> None:
        if self._in_open:
            return
        self._in_open = True
        try:
            if self._voice_active:
                self._cancel_voice()
            self._stop_voice_playback()
            if self.current_conv != conv:
                if self.current_conv:
                    draft = self.composer.toPlainText()
                    if draft:
                        self._drafts[self.current_conv] = draft
                    else:
                        self._drafts.pop(self.current_conv, None)
                self._arm_text_send = False
                self._clear_staged()
                self.reply_bar.clear_reply()
                self.emoji_panel.hide()
                self.composer.setPlainText(self._drafts.pop(conv, ""))
                self.composer.moveCursor(self.composer.textCursor().MoveOperation.End)
                self.messages.set_messages([])
                self.bubbles.clear()
            self.current_conv = conv
            self.unread[conv] = 0
            self._pending_new = 0
            self.new_button.set_count(0)
            self.worker.submit("mark_read", unread=dict(self.unread))
            self.worker.submit("set_ui", current_conv=conv)
            self._pane = "chat"
            self.info_button.setEnabled(conv.startswith("dm:"))
            self.update_header()
            self._apply_responsive()
            if conv.startswith(("dm:", "group:")):
                self.worker.submit("history", conv=conv)
            else:
                self.messages.set_messages([])
                self.bubbles.clear()
            self.empty_state.hide()
            self.messages.show()
            if not self._search_mode:
                self.rebuild_conversations()
            else:
                self.conversations.select_key(conv, animate=False)
            self._refresh_send()
            if conv.startswith(("dm:", "group:")):
                self.composer.setFocus()
        finally:
            self._in_open = False

    def _archive_status(self) -> str:
        conv = self.current_conv or ""
        if conv.startswith("group:"):
            return self.snapshot_data.get("archived_groups", {}).get(conv[6:], "")
        return ""

    def update_header(self) -> None:
        self.header.setVisible(bool(self.current_conv))
        level = (self.snapshot_data.get("conversation_privacy") or {}).get(self.current_conv, "low")
        self.messages.set_private_media(level == "high")
        if self._staged:
            self.file_preview.set_private(level == "high")
        if not self.current_conv:
            self.chat_title.setText("")
            self.chat_subtitle.setText("")
            self.header_avatar.hide()
            self.info_button.setEnabled(False)
            self.info_button.hide()
            self.call_button.hide()
            self.composer_bar.hide()
            self.invite_bar.hide()
            return
        self.header_avatar.show()
        conv = self.current_conv
        item = group_action_item(self.snapshot_data, conv) if conv.startswith(("invite:", "request:", "joining:")) else None
        pending = bool(item and conv.startswith(("invite:", "request:")))
        archive = self._archive_status()
        if archive:
            if self._voice_active:
                self._cancel_voice()
            self._clear_staged()
            self.reply_bar.clear_reply()
            self.emoji_panel.hide()
        self.composer_bar.setVisible(not archive and not self._staged and conv.startswith(("dm:", "group:")))
        self.invite_bar.setVisible(pending)
        self.info_button.setEnabled(conv.startswith("dm:"))
        self.info_button.setVisible(conv.startswith("dm:"))
        self.call_button.setVisible(conv.startswith("dm:"))
        if conv.startswith("dm:"):
            peer = self._dm_peer(conv)
            online = peer in set(self.snapshot_data.get("online", []))
            generation = self.snapshot_data.get("sessions", {}).get(peer, 0)
            short_fp = self.snapshot_data.get("fingerprints", {}).get(peer, "")
            fp_text = f" · 指纹 {short_fp}" if short_fp else ""
            privacy = " · 私密" if level == "high" else ""
            self.chat_title.setText(self.conv_title(conv))
            self.chat_subtitle.setText(f"{'在线' if online else '离线'} · 端到端加密{privacy}")
            self.info_button.setToolTip(f"核对加密指纹\n双棘轮代数 {generation}{fp_text}")
            self.header_avatar.set_person(peer, online=online)
        elif conv.startswith("invite:"):
            name = conv[7:]
            self.chat_title.setText(self.conv_title(conv))
            self.chat_subtitle.setText("等待你同意")
            self.header_avatar.set_person(self.conv_title(conv), group=True)
            self.invite_text.setText(invite_note(item) if item else "邀请已失效")
            self.invite_ok.setText("同意")
            self.invite_no.show()
        elif conv.startswith("request:"):
            _, name = split_request(conv)
            self.chat_title.setText(self.conv_title(conv))
            self.chat_subtitle.setText("等待你以群主身份审批" if item else "申请已处理")
            self.header_avatar.set_person(self.conv_title(conv), group=True)
            self.invite_text.setText(request_note(item) if item else "")
            self.invite_ok.setText("确认" if item and item.get("confirm") else "同意")
            self.invite_no.show()
        elif conv.startswith("joining:"):
            name = conv[8:]
            self.chat_title.setText(self.conv_title(conv))
            self.chat_subtitle.setText(waiting_note(item) if item else "正在同步入群进度")
            self.header_avatar.set_person(self.conv_title(conv), group=True)
        else:
            name = conv[6:] if conv.startswith("group:") else conv
            members = self.snapshot_data.get("groups", {}).get(name, [])
            self.chat_title.setText(self.conv_title(conv))
            self.chat_subtitle.setText(f"{archive} · 仅查看本机记录" if archive else f"{len(members)} 位成员")
            self.header_avatar.set_person(self.conv_title(conv), group=True)
        self._sync_typing_visibility()

    def _invite_accept(self) -> None:
        self._answer_invitation(True)

    def _invite_reject(self) -> None:
        self._answer_invitation(False)

    def _answer_invitation(self, accept: bool) -> None:
        conv = self.current_conv or ""
        if not conv.startswith(("invite:", "request:")):
            return
        item = group_action_item(self.snapshot_data, conv)
        if not item or not item.get("invite_id"):
            self.show_toast("邀请已失效，请更新服务并刷新邀请", error=True)
            return
        group, token = item["group"], item["invite_id"]
        if conv.startswith("invite:"):
            self.worker.submit("group_respond", group=group, accept=accept, invite_id=token)
        elif accept:
            self.worker.submit("group_approve", group=group, username=item["username"], accept=True, invite_id=token)
        else:
            self.worker.submit("group_deny", group=group, username=item["username"], invite_id=token)

    def _open_known_group(self, name: str) -> None:
        self._show_page(0)
        self.open_conversation(f"group:{name}")

    def show_history(self, conv: str, rows: list[dict[str, Any]] | dict[str, Any]) -> None:
        if conv != self.current_conv:
            return
        if isinstance(rows, dict):
            pending_rows = rows["pending"]
            rows = rows["messages"]
        else:
            # Support earlier workers which supplied pending rows in the snapshot.
            pending_rows = self.snapshot_data.get("pending", [])
        items = history_items(conv, self.username, rows, pending_rows, self._hidden)
        self.bubbles = {
            item.local_id: MessageBubble(item, self._on_bubble_state, self)
            for item in items if item.local_id
        }
        self.messages.set_messages(items)
        for token, live in self._live_files.items():
            if live["conv"] == conv:
                self._upsert_incoming_file(token, live["sender"], live["attachment"], "sending", create=True)
                if "progress" in live:
                    self.on_file_progress(token, *live["progress"])
        self.empty_state.setVisible(False)
        self.messages.setVisible(True)
        self._pending_new = 0
        self.new_button.set_count(0)
        if not self._reduce_motion:
            self._play_switch()
        QTimer.singleShot(0, lambda: self.messages.smooth_scroll_to_bottom(animated=False))
        self._place_overlays()

    def append_message(
        self,
        sender: str,
        body: str,
        timestamp: float,
        mine: bool,
        state: str = "accepted",
        kind: str = "chat",
        local_id: str | None = None,
        animate: bool = True,
        attachment: dict[str, Any] | None = None,
    ) -> MessageBubble:
        item = message_item(
            sender, body, timestamp, mine=mine, state=state, kind=kind,
            local_id=local_id or "", key=local_id or uuid.uuid4().hex,
            animate=animate and not self._reduce_motion, attachment=attachment,
        )
        items = [existing for existing in self.messages.items() if existing.kind != "typing"]
        day = day_label(timestamp)
        if not any(existing.kind == "date" and existing.body == day for existing in items):
            items.append(ChatItem(kind="date", body=day, ts=timestamp, key=f"date:{day}"))
        items.append(item)
        if self._typing and not mine:
            items.append(ChatItem(kind="typing", key="typing", sender=sender))
        finalize_groups(items, is_group=bool(self.current_conv and self.current_conv.startswith("group:")))
        was_bottom = self.messages.at_bottom() or mine or not self.messages.items()
        self.messages.set_messages(items)
        bubble = MessageBubble(item, self._on_bubble_state, self)
        if local_id:
            self.bubbles[local_id] = bubble
        if item.anim < 1:
            self._animate_item(item)
        if mine or was_bottom:
            self._pending_new = 0
            self.new_button.set_count(0)
            QTimer.singleShot(0, lambda: self.messages.smooth_scroll_to_bottom(not self._reduce_motion))
        else:
            self._pending_new += 1
            self.new_button.set_count(self._pending_new)
        self.empty_state.setVisible(False)
        self.messages.setVisible(True)
        return bubble

    def _animate_item(self, item: ChatItem) -> None:
        anim = QVariantAnimation(self)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setDuration(220)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        def step(value: object) -> None:
            item.anim = float(value)
            row = self._row_of(item)
            if row >= 0:
                self.messages.notify_row(row)

        anim.valueChanged.connect(step)
        anim.start()
        self._msg_anim = anim

    def _row_of(self, item: ChatItem) -> int:
        for index, current in enumerate(self.messages.items()):
            if current is item:
                return index
        return -1

    def _on_bubble_state(self, item: ChatItem) -> None:
        row = self._row_of(item)
        if row >= 0:
            self.messages.delegate.invalidate()
            self.messages.notify_row(row)

    def _play_switch(self) -> None:
        from PySide6.QtWidgets import QGraphicsOpacityEffect

        effect = QGraphicsOpacityEffect(self.messages)
        effect.setOpacity(0.0)
        self.messages.setGraphicsEffect(effect)
        self.messages.move(0, 8)
        fade = QVariantAnimation(self)
        fade.setStartValue(0.0)
        fade.setEndValue(1.0)
        fade.setDuration(180)
        fade.setEasingCurve(QEasingCurve.Type.OutCubic)

        def step(value: object) -> None:
            ratio = float(value)
            effect.setOpacity(ratio)
            self.messages.move(0, int(8 * (1 - ratio)))

        def done() -> None:
            self.messages.setGraphicsEffect(None)
            self._place_overlays()

        fade.valueChanged.connect(step)
        fade.finished.connect(done)
        self._switch_anim = fade
        fade.start()

    def _queue_send(self, action: str, *, local_id: str, **payload) -> None:
        # Visible bubbles are rebuilt when switching chats. Active transfers are not.
        self._sending_ids.add(local_id)
        self.worker.submit(action, local_id=local_id, **payload)

    def send_current(self) -> None:
        if self._archive_status():
            self.show_toast("群聊已结束，只能查看记录")
            return
        if not self._connected:
            self.show_toast("连接恢复后再发送，草稿已保留")
            return
        if self._staged:
            self._send_staged()
            return
        text = self.composer.toPlainText()
        if not self.current_conv or not text.strip():
            if not self.current_conv and text.strip():
                self.show_toast("先选择一个聊天")
            return
        if len(text.encode("utf-8")) > 48 * 1024:
            self.show_toast("消息过长；加密信封必须小于 64KB", error=True)
            return
        if not self.current_conv.startswith(("dm:", "group:")):
            self.show_toast("先同意加入，才能在群里发消息", error=True)
            return
        if self.current_conv.startswith("dm:") and not self._dm_allowed(self._dm_peer(self.current_conv)):
            self.show_toast("需要对方同意好友申请后才能发消息", error=True)
            return
        if self.reply_bar.author:
            text = encode_reply(self.reply_bar.author, self.reply_bar.quote, text.strip())
            self.reply_bar.clear_reply()
        self.composer.clear()
        self.emoji_panel.hide()
        local_id = uuid.uuid4().hex
        self.append_message(
            self.username,
            text,
            time.time(),
            mine=True,
            state="sending",
            local_id=local_id,
        )
        self._queue_send("send", local_id=local_id, conv=self.current_conv, text=text)
        self._refresh_send()

    def on_message_state(self, local_id: str, state: str, error: str) -> None:
        if state in {"accepted", "failed"}:
            self._sending_ids.discard(local_id)
        bubble = self.bubbles.get(local_id)
        if bubble:
            bubble.set_state(state)
        if state == "failed":
            self.show_toast(f"发送失败：{error}", error=True)

    def on_file_progress(self, local_id: str, done: int, total: int) -> None:
        if local_id in self._live_files:
            self._live_files[local_id]["progress"] = (done, total)
        bubble = self.bubbles.get(local_id)
        if bubble is None or total <= 0:
            return
        bubble.item.progress = max(0.0, min(1.0, done / total))
        self.messages.delegate.invalidate()
        row = self._row_of(bubble.item)
        if row >= 0:
            self.messages.notify_row(row)

    def on_incoming(self, item: dict[str, Any]) -> None:
        if item.get("kind") == "typing":
            self.set_peer_typing(True, str(item.get("sender") or ""))
            return
        local_id = str(item.get("local_id") or "")
        if local_id and item.get("kind") == "file_progress":
            self._receiving_ids.add(local_id)
        elif local_id:
            self._receiving_ids.discard(local_id)
            self._live_files.pop(local_id, None)
        if item.get("kind") == "file_abort":
            self._drop_live_file(local_id)
            return
        if item.get("kind") == "presence":
            note = str(item.get("text") or "")
            if note:
                self.show_toast(note)
            return
        if item.get("kind") == "call_note":
            self._show_call_note(str(item.get("conv") or ""), str(item.get("text") or ""))
            return
        group = item.get("group")
        sender = str(item.get("sender") or "")
        conv = str(item.get("conv") or "")
        if not conv:
            conv = f"group:{group}" if group else (f"dm:{sender}" if sender and sender != "系统" else "")
        attachment = item.get("attachment") if isinstance(item.get("attachment"), dict) else None
        if item.get("error"):
            attachment = None
            body = str(item.get("error") or "")
        elif attachment:
            body = str(attachment.get("caption") or "")
        else:
            body = str(item.get("text") or "")
        kind = "error" if item.get("error") else str(item.get("kind") or "chat")
        if kind == "file_progress":
            if conv and attachment and local_id:
                self._live_files[local_id] = dict(conv=conv, sender=sender, attachment=attachment, ts=time.time())
            if conv and conv == self.current_conv and attachment and local_id:
                self._upsert_incoming_file(local_id, sender, attachment, "sending", create=True)
            return
        if conv and conv not in self._mutes and (conv != self.current_conv or self._page_index in (2, 3)):
            # Keep the backing conversation up to date without reading it behind another page.
            self.unread[conv] = self.unread.get(conv, 0) + 1
            self.worker.submit("mark_read", unread=dict(self.unread))
        if kind == "file" and attachment and local_id:
            if self._upsert_incoming_file(
                local_id,
                sender,
                attachment,
                "accepted",
                create=bool(conv and conv == self.current_conv),
            ):
                if conv == self.current_conv:
                    self.set_peer_typing(False)
                return
        if conv and conv == self.current_conv:
            self.set_peer_typing(False)
            self.append_message(
                sender,
                body,
                time.time(),
                mine=False,
                kind=kind,
                animate=True,
                attachment=attachment,
            )
        if item.get("error"):
            self.show_toast(str(item["error"]), error=True)

    def set_peer_typing(self, typing: bool, name: str = "") -> None:
        self._typing = typing
        self._sync_typing_visibility()
        self.typing_dots.set_running(typing)
        if typing:
            if self._typing_anim.state() != QVariantAnimation.State.Running:
                self._typing_anim.start()
        else:
            self._typing_anim.stop()
        items = [item for item in self.messages.items() if item.kind != "typing"]
        if typing and self.current_conv:
            items.append(ChatItem(kind="typing", key="typing", sender=name))
            self.messages.set_messages(items)
            if self.messages.at_bottom():
                QTimer.singleShot(0, lambda: self.messages.smooth_scroll_to_bottom(False))
        elif self.messages.items() and any(item.kind == "typing" for item in self.messages.items()):
            self.messages.set_messages(items)

    def _sync_typing_visibility(self) -> None:
        self.chat_subtitle.setVisible(not self._typing)
        self.typing_dots.setVisible(self._typing)
        self.typing_label.setVisible(self._typing)

    def _on_typing_phase(self, value: object) -> None:
        self.messages.typing_phase = float(value)
        for row, item in enumerate(self.messages.items()):
            if item.kind == "typing":
                self.messages.notify_row(row)

    def perform_search(self) -> None:
        query = self.search.text().strip()
        if not query or (self._results_query and self._results_query != query):
            self._group_hits = []
            self._friend_results = []
        self._results_query = query
        if self.page_contacts.isVisible():
            self.rebuild_contacts()
            self._fill_people()
            if query:
                self.worker.submit("search_users", query=query)
                self.worker.submit("search_groups", query=query)
            return
        if not query:
            self._search_mode = False
            self._history_hits = []
            self.rebuild_conversations()
            return
        self._search_mode = True
        self._history_hits = []
        self._render_search()
        self.worker.submit("search", query=query)
        self.worker.submit("search_groups", query=query)

    def show_search_results(self, rows: list[dict[str, Any]] | dict) -> None:
        query = self.search.text().strip()
        if not query or self.page_contacts.isVisible():
            return
        if isinstance(rows, dict):
            if rows.get("query") != query:
                return
            rows = rows["rows"]
        privacy = self.snapshot_data.get("conversation_privacy") or {}
        self._history_hits = [row for row in rows if privacy.get(row.get("conv")) != "high"]
        self._search_mode = True
        self._render_search()

    def _render_search(self) -> None:
        query = self.search.text().strip()
        if not query or self.page_contacts.isVisible():
            return
        items = search_items(self.snapshot_data, query, self.known_people(), self._history_hits, self._group_hits)
        self.conversations.set_items(items)

    def _compose_menu(self) -> None:
        from PySide6.QtWidgets import QMenu

        menu = QMenu(self)
        chat = menu.addAction("新建消息")
        group = menu.addAction("新建群组")
        chosen = menu.exec(self.compose_button.mapToGlobal(QPoint(0, self.compose_button.height())))
        if chosen is chat:
            self.new_chat()
        elif chosen is group:
            self.new_group()

    def new_chat(self) -> None:
        picked = self._pick_people("chat")
        if not picked:
            return
        level = self._ask_privacy_level(picked[0])
        if level is None:
            return
        self.worker.submit("create_thread", username=picked[0], level=level)

    def new_group(self) -> None:
        picked = self._pick_people("group")
        if not picked:
            return
        name, members = picked
        try:
            validate_group_name(name)
        except ProtocolError as exc:
            self.show_toast(str(exc), error=True)
            return
        self.worker.submit("create_group", name=name, members=members)

    def _invite_friend(self, group: str) -> None:
        from PySide6.QtWidgets import QMessageBox

        members = set(self.snapshot_data.get("groups", {}).get(group, []))
        if self.username not in members:
            self.show_toast("请先加入此群", error=True)
            return
        if len(members) >= MAX_GROUP_MEMBERS:
            self.show_toast("群人数已满")
            return
        busy = {i["username"] for key in ("group_outgoing", "group_requests")
                for i in self.snapshot_data.get(key) or [] if i["group"] == group}
        people = [p for p in self.known_people() if p["name"] not in members | busy]
        if not people:
            self.show_toast("没有可邀请的好友")
            return
        picker = PeoplePicker(people, mode="invite", palette=self._palette, parent=self)
        if picker.exec() != QDialog.DialogCode.Accepted or not picker.selected():
            return
        target = picker.selected()[0]
        confirm = QMessageBox(self)
        confirm.setWindowTitle("邀请好友入群")
        confirm.setTextFormat(Qt.TextFormat.PlainText)
        confirm.setText(f"邀请 {target} 加入「{self.conv_title('group:' + group)}」？")
        confirm.setInformativeText("对方同意后才能加入。普通成员发出的邀请还需群主同意。")
        send = confirm.addButton("发送邀请", QMessageBox.ButtonRole.AcceptRole)
        confirm.addButton("取消", QMessageBox.ButtonRole.RejectRole)
        confirm.exec()
        if confirm.clickedButton() is send:
            self.worker.submit("group_invite", group=group, username=target)

    def _pick_people(self, mode: str) -> list[str] | tuple[str, list[str]] | None:
        picker = PeoplePicker(self.known_people(), mode=mode, palette=self._palette, parent=self)
        if picker.exec() != QDialog.DialogCode.Accepted:
            return None
        if mode == "chat":
            names = picker.selected()
            return names[:1] or None
        return picker.group_name(), picker.selected()

    def show_fingerprint(self) -> None:
        if self.current_conv and self.current_conv.startswith("dm:"):
            self.worker.submit("fingerprint", username=self._dm_peer(self.current_conv))

    def _show_fingerprint_card(self, username: str, fingerprint: str) -> None:
        if self._fp is None:
            overlay = BlurDialog(self.centralWidget(), username)
            card_layout = QVBoxLayout(overlay.card)
            card_layout.setContentsMargins(24, 22, 24, 20)
            card_layout.setSpacing(8)
            self._fp_title = QLabel()
            self._fp_title.setObjectName("title")
            self._fp_title.setWordWrap(True)
            self._fp_hint = QLabel("请用线下渠道核对这 16 组。不一致就不要继续聊。")
            self._fp_hint.setObjectName("secondary")
            self._fp_hint.setWordWrap(True)
            self._fp_body = QLabel()
            self._fp_body.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            self._fp_body.setFont(ui_font(15))
            copy = QPushButton("复制指纹")
            copy.setObjectName("primary")
            copy.clicked.connect(self._copy_fingerprint)
            close = QPushButton("关闭")
            close.clicked.connect(overlay.dismiss)
            card_layout.addWidget(self._fp_title)
            card_layout.addWidget(self._fp_hint)
            card_layout.addWidget(self._fp_body)
            card_layout.addWidget(copy)
            card_layout.addWidget(close)
            overlay.card.setMaximumWidth(420)
            self._fp = overlay
            self._fp.apply_palette(self._palette)
        self._fp_value = fingerprint
        self._fp_title.setText(f"{username} 的身份指纹")
        groups = fingerprint.split()
        lines = ["  ".join(groups[index : index + 4]) for index in range(0, len(groups), 4)]
        self._fp_body.setText("\n".join(lines))
        self._fp.present()

    def _copy_fingerprint(self) -> None:
        QGuiApplication.clipboard().setText(self._fp_value)
        self.show_toast("指纹已复制")

    def on_action_result(self, action: str, ok: bool, data: object) -> None:
        if action == "avatar_get":
            if ok and isinstance(data, tuple) and len(data) == 3:
                self.portraits.received(*data)
            return
        if action in {"profile_set", "privacy_set"}:
            self.page_settings.finish(action, ok, data)
            if not ok and self._page_index != 3:
                self.show_toast(str(data), error=True)
            return
        if action.startswith("moment_"):
            self.moment_board.finish(action, ok, data)
        if action == "open_voice" and isinstance(data, dict):
            self.voice_player.accept(data)
            return
        if not ok:
            if action == "open_video_stream":
                self.viewer.opening_video = False
            self.show_toast(str(data), error=True)
            return
        if action == "delete_chat" and isinstance(data, dict):
            self._forget_chat(data["conv"])
            self.show_toast(data["note"])
            return
        if action in {"leave_group", "dissolve_group", "rename_group"}:
            self.show_toast(str(data))
            return
        if action == "open_video_stream" and isinstance(data, dict):
            self.viewer.show_video(
                "", str(data.get("title") or "视频"), stream=data["stream"],
                file_id=str(data.get("file_id") or ""),
            )
            return
        if action == "export_video" and isinstance(data, str):
            self.show_toast(data)
            return
        if action in {"send_file", "send_voice"} and isinstance(data, dict):
            local_id = str(data.get("local_id") or "")
            if action == "send_voice" and local_id and local_id == self.voice_player.token:
                self._stop_voice_playback()
            self._bind_sent_attachment(local_id, data.get("attachment"))
        if action == "open_chat":
            self._show_page(0)
            self.open_conversation(f"dm:{data}")
        elif action == "create_thread" and isinstance(data, dict):
            conv = str(data.get("conv") or "")
            if conv:
                self._show_page(0)
                self.open_conversation(conv)
            self.show_toast(str(data.get("note") or "新聊天已创建"))
        elif action == "save_attachment" and isinstance(data, str):
            self.show_toast("已另存到你选的位置")
        elif action == "open_image" and isinstance(data, dict):
            raw = data.get("data")
            if isinstance(raw, (bytes, bytearray)) and raw:
                self.viewer.show_image(bytes(raw), str(data.get("title") or "图片"))
            else:
                self.show_toast("图片还在加密缓存里，暂时打不开", error=True)
        elif action == "create_group":
            self._show_page(0)
            self.open_conversation(f"group:{data}")
        elif action == "fingerprint" and isinstance(data, dict):
            self._show_fingerprint_card(str(data["username"]), str(data["fingerprint"]))
        elif action == "users" and isinstance(data, dict):
            self.directory = [str(name) for name in data.get("users") or []]
            self.rebuild_contacts()
        elif action in {"search_users", "search_groups"} and isinstance(data, dict):
            if "query" in data and data["query"] != self.search.text().strip():
                return
            if action == "search_users":
                self._friend_results = list(data.get("users") or [])
            else:
                self._group_hits = list(data.get("groups") or [])
            if self.page_contacts.isVisible():
                self._fill_people()
            elif self._search_mode:
                self._render_search()
        elif action in {"group_invite", "group_respond", "group_approve", "group_join", "group_deny"} and isinstance(data, str):
            self.show_toast(data)

    def on_connection(self, connected: bool, text: str) -> None:
        if not connected:
            for local_id in self._live_files:
                self._drop_live_file(local_id)
            self._live_files.clear()
            self._receiving_ids.clear()
        was_connected = self._connected
        self._connected = connected
        self.portraits.set_online(connected)
        if not connected and self._page_index == 2:
            self.moment_board.set_loading(True)
        self.rail_avatar.online = connected
        self.rail_avatar.update()
        if connected:
            self.banner.set_mode("hidden", text)
            if not was_connected and self.current_conv and self.current_conv.startswith(("dm:", "group:")):
                self.worker.submit("history", conv=self.current_conv)
        elif "重连" in text or "正在" in text:
            self.banner.set_mode("warn", text)
        else:
            self.banner.set_mode("error", text)
        self._refresh_send()

    def on_fatal(self, text: str) -> None:
        self.show_toast(text, error=True)

    def show_toast(self, text: str, error: bool = False) -> None:
        palette = self._palette
        bg = palette.danger_bg if error else palette.bg_menu
        fg = palette.danger_text if error else palette.text
        self.toast.setText(text)
        self.toast.setStyleSheet(
            f"background:{bg};color:{fg};border:none;border-radius:8px;padding:8px 14px;font-size:13px;"
        )
        self.toast.adjustSize()
        self.toast.move(
            max(16, (self.width() - self.toast.width()) // 2),
            max(48, self.height() - self.toast.height() - 96),
        )
        self.toast.show()
        self.toast.raise_()
        if not self._reduce_motion:
            anim = QVariantAnimation(self)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setDuration(160)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.valueChanged.connect(lambda value: self.toast.setWindowOpacity(float(value)) if False else None)
            self._toast_anim = anim
            anim.start()
        self.toast_timer.start(3200)

    def _refresh_send(self) -> None:
        if self._voice_active:
            return
        has_text = bool(self.composer.toPlainText().strip() or self._staged)
        self.send_button.set_active(has_text, animate=not self._reduce_motion)
        self.send_button.setToolTip("发送" if has_text else "按住说话")

    def _has_outgoing_draft(self) -> bool:
        return bool(self.composer.toPlainText().strip() or self._staged)

    def _composer_pressed(self) -> None:
        if self._voice_active:
            return
        if self._has_outgoing_draft():
            self._arm_text_send = True
            return
        self._arm_text_send = False
        self._begin_recording()

    def _composer_released(self) -> None:
        if self._arm_text_send:
            self._arm_text_send = False
            self.send_current()
            return
        if self._voice_active:
            self._end_recording()

    def _voice_blocked_reason(self) -> str | None:
        if self._archive_status():
            return "群聊已结束，只能查看记录"
        if not self._connected:
            return "未连接，暂时不能发送语音"
        if not self.current_conv:
            return "先选择一个聊天"
        if not self.current_conv.startswith(("dm:", "group:")):
            return "先同意加入，才能在群里发消息"
        if self.current_conv.startswith("dm:") and not self._dm_allowed(self._dm_peer(self.current_conv)):
            return "需要对方同意好友申请后才能发消息"
        if self._call_phase not in {"", "idle"}:
            return "正在通话"
        return None

    def _microphone_allowed(self) -> bool:
        if sys.platform != "darwin":
            return True
        from PySide6.QtCore import QMicrophonePermission
        app = QGuiApplication.instance()
        permission = QMicrophonePermission()
        status = app.checkPermission(permission)
        if status == Qt.PermissionStatus.Granted:
            return True
        denied = "请在系统设置的隐私与安全性中允许 ECNUchat 使用麦克风"
        if status == Qt.PermissionStatus.Undetermined:
            def resolved(*_args):
                granted = app.checkPermission(permission) == Qt.PermissionStatus.Granted
                self.show_toast("麦克风已开启，请再试一次" if granted else denied, error=not granted)
            app.requestPermission(permission, self, resolved)
        else:
            self.show_toast(denied, error=True)
        return False

    def _accept_call(self) -> None:
        if self._microphone_allowed():
            self.worker.submit("call_accept")

    def _begin_recording(self) -> None:
        if self._voice_active:
            return
        reason = self._voice_blocked_reason()
        if reason:
            self.show_toast(reason, error=True)
            return
        if not self._microphone_allowed():
            return
        self.emoji_panel.hide()
        error = self._capture.start()
        if error:
            self.show_toast(error, error=True)
            return
        self._voice_active = True
        self._voice_cancel = False
        self._voice_limit = False
        self._voice_origin = QCursor.pos()
        self.send_button.set_recording(True)
        self.input_shell.hide()
        self.voice_hold.show()
        self._sync_voice_hold()
        self._hold_timer.start()

    def _poll_hold(self) -> None:
        if not self._voice_active:
            return
        self._capture.pull()
        if self._capture.hit_limit:
            self._voice_limit = True
            self._end_recording()
            return
        pos = QCursor.pos()
        origin = self._voice_origin
        self._voice_cancel = hold_should_cancel(origin.x(), origin.y(), pos.x(), pos.y())
        if not (QGuiApplication.mouseButtons() & Qt.MouseButton.LeftButton):
            self._end_recording()
            return
        self._sync_voice_hold()

    def _sync_voice_hold(self) -> None:
        self.voice_hold.show_state(
            self._capture.elapsed_ms(),
            self._capture.levels,
            self._voice_cancel,
            pulse=not self._reduce_motion,
        )
        self.send_button.setToolTip("松开取消" if self._voice_cancel else "松开发送")

    def _hide_voice_hold(self) -> None:
        self._hold_timer.stop()
        self.voice_hold.hide()
        self.input_shell.show()
        self.send_button.set_recording(False)

    def _cancel_voice(self) -> None:
        if not self._voice_active:
            return
        self._voice_cancel = True
        self._end_recording()

    def _end_recording(self) -> None:
        if not self._voice_active:
            return
        self._voice_active = False
        try:
            pcm = self._capture.stop()
        except Exception:
            pcm = b""
        cancel = self._voice_cancel
        reached_limit = self._voice_limit
        self._voice_cancel = False
        self._voice_limit = False
        self._hide_voice_hold()
        self._refresh_send()
        if cancel:
            self.show_toast("已取消")
            return
        self._queue_voice(pcm, reached_limit=reached_limit)

    def _queue_voice(self, pcm: bytes, *, reached_limit: bool = False) -> None:
        length = duration_ms(pcm)
        if length < MIN_VOICE_MS:
            self.show_toast("按住久一点，松开发送")
            return
        reason = self._voice_blocked_reason()
        if reason:
            self.show_toast(reason, error=True)
            return
        if not self.current_conv:
            return
        wav = pcm_to_wav(pcm)
        peaks = peaks_from_pcm(pcm)
        local_id = uuid.uuid4().hex
        attachment = {
            "name": "语音",
            "mime": "audio/wav",
            "size": len(wav),
            "path": "",
            "media": "voice",
            "caption": "",
            "duration_ms": length,
            "peaks": peaks,
            "pcm": pcm,
            "rate": 16000,
            "encrypted": True,
            "sha256": "",
        }
        self.append_message(
            self.username,
            "",
            time.time(),
            mine=True,
            state="sending",
            local_id=local_id,
            attachment=attachment,
        )
        self._queue_send("send_voice", local_id=local_id, conv=self.current_conv, wav=wav)
        if reached_limit:
            self.show_toast("已经录了 3 分钟，这段先发出去了")

    def _toggle_emoji(self) -> None:
        if self.emoji_panel.isVisible():
            self.emoji_panel.hide()
            return
        point = self.emoji_button.mapTo(self.chat, QPoint(0, -self.emoji_panel.height() - 8))
        x = min(point.x(), self.chat.width() - self.emoji_panel.width() - 8)
        self.emoji_panel.move(max(8, x), max(8, point.y()))
        self.emoji_panel.show()
        self.emoji_panel.raise_()

    def _insert_emoji(self, emoji: str) -> None:
        self.composer.insert_text(emoji)
        self.emoji_panel.hide()
        self._refresh_send()

    def _attach(self) -> None:
        conv = self.current_conv
        self.emoji_panel.hide()
        path = choose_attachment(self, self._palette)
        if path and self.current_conv == conv:
            self._stage_path(path)

    def _on_files_dropped(self, paths: object) -> None:
        chosen = [str(path) for path in paths] if isinstance(paths, list) else []
        if len(chosen) > 1:
            self.show_toast("一次发一个文件")
        if chosen:
            self._stage_path(chosen[0])

    def _stage_path(self, path: str) -> None:
        if self._archive_status():
            self.show_toast("群聊已结束，只能查看记录")
            return
        if not self.current_conv or not self.current_conv.startswith(("dm:", "group:")):
            self.show_toast("先选择一个聊天")
            return
        if self._voice_active:
            self.show_toast("请先结束录音")
            return
        file_path = Path(path)
        try:
            if not file_path.is_file():
                self.show_toast("找不到这个文件", error=True)
                return
            size = file_path.stat().st_size
        except OSError:
            self.show_toast("无法读取这个文件", error=True)
            return
        if size > MAX_FILE_BYTES:
            self.show_toast("文件超过 8GiB，发送前已拒绝", error=True)
            return
        mime = guess_mime(file_path.name)
        kind = media_kind(mime)
        self._staged = {
            "conv": self.current_conv,
            "path": str(file_path),
            "name": file_path.name,
            "size": size,
            "mime": mime,
            "media": kind,
        }
        self.emoji_panel.hide()
        self.composer_bar.hide()
        conv = self.current_conv
        group = conv.startswith("group:")
        recipient = self.conv_title(conv) if group else self._dm_peer(conv)
        self.file_preview.show_file(
            file_path, format_size(size), kind, recipient,
            group=group, private=self.messages.private_media,
        )
        self._refresh_send()

    def _clear_staged(self) -> None:
        if self._staged is None:
            return
        self._staged = None
        self.emoji_panel.hide()
        self.file_preview.dismiss()
        self.composer_bar.setVisible(bool(self.current_conv and self.current_conv.startswith(("dm:", "group:"))))
        self.composer.setFocus()
        self._refresh_send()

    def _paste_image(self) -> bool:
        clipboard = QGuiApplication.clipboard()
        mime = clipboard.mimeData()
        if mime is None or not mime.hasImage():
            return False
        if mime.hasText() and mime.text().strip():
            return False
        image = clipboard.image()
        if image.isNull():
            return False
        if self._paste_dir is None:
            self._paste_dir = tempfile.TemporaryDirectory(prefix="ecnuchat-paste-")
        folder = Path(self._paste_dir.name)
        path = folder / f"{uuid.uuid4().hex}.png"
        if not image.save(str(path), "PNG"):
            return False
        self._stage_path(str(path))
        return True

    def _send_staged(self) -> None:
        staged = self._staged
        if staged is None:
            return
        if not self.current_conv or not self.current_conv.startswith(("dm:", "group:")):
            self.show_toast("先选择一个聊天")
            return
        if staged.get("conv") != self.current_conv:
            self._clear_staged()
            self.show_toast("会话已更换，请重新选择文件")
            return
        if self.current_conv.startswith("dm:") and not self._dm_allowed(self._dm_peer(self.current_conv)):
            self.show_toast("需要对方同意好友申请后才能发送文件", error=True)
            return
        caption = self.composer.toPlainText().strip()
        if self.reply_bar.author:
            caption = encode_reply(
                self.reply_bar.author,
                self.reply_bar.quote,
                caption or str(staged["name"]),
            )
        if len(caption.encode("utf-8")) > 2000:
            self.show_toast("附件说明过长", error=True)
            return
        self.reply_bar.clear_reply()
        self.composer.clear()
        self.emoji_panel.hide()
        local_id = uuid.uuid4().hex
        attachment = {
            "name": staged["name"],
            "mime": staged["mime"],
            "size": staged["size"],
            "path": staged["path"],
            "media": staged["media"],
            "caption": caption,
            "sha256": "",
        }
        self.append_message(
            self.username,
            caption,
            time.time(),
            mine=True,
            state="sending",
            local_id=local_id,
            attachment=attachment,
        )
        path = str(staged["path"])
        name = str(staged["name"])
        mime = str(staged["mime"])
        self._clear_staged()
        self._queue_send(
            "send_file",
            local_id=local_id,
            conv=self.current_conv,
            path=path,
            caption=caption,
            name=name,
            mime=mime,
        )
        self._refresh_send()

    def _ask_privacy_level(self, name: str) -> str | None:
        dialog = QDialog(self)
        dialog.setWindowTitle("新聊天")
        dialog.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        dialog.setStyleSheet(stylesheet(self._palette))
        dialog.setMinimumWidth(420)
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        heading = QLabel(f"和 {name} 的新聊天")
        heading.setObjectName("title")
        hint = QLabel("两种聊天均使用端到端加密。请选择预览和保存方式。")
        hint.setObjectName("secondary")
        hint.setWordWrap(True)
        normal = QPushButton("普通聊天")
        normal.setObjectName("primary")
        normal_hint = QLabel("显示消息摘要和媒体预览，允许另存图片和视频。")
        normal_hint.setObjectName("caption")
        normal_hint.setWordWrap(True)
        secret = QPushButton("私密聊天")
        secret_hint = QLabel("隐藏摘要、搜索结果和缩略图。点开可查看图片和视频，只允许下载加密副本。")
        secret_hint.setObjectName("caption")
        secret_hint.setWordWrap(True)
        cancel = QPushButton("取消")
        chosen = {"level": ""}

        def pick(level: str) -> None:
            chosen["level"] = level
            dialog.accept()

        normal.clicked.connect(lambda: pick("low"))
        secret.clicked.connect(lambda: pick("high"))
        cancel.clicked.connect(dialog.reject)
        layout.addWidget(heading)
        layout.addWidget(hint)
        layout.addWidget(normal)
        layout.addWidget(normal_hint)
        layout.addWidget(secret)
        layout.addWidget(secret_hint)
        layout.addWidget(cancel)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return None
        return chosen["level"] or None

    def _open_attachment(self, item: ChatItem) -> None:
        self.viewer.open(item)

    def _save_attachment_item(self, item: ChatItem) -> None:
        self.viewer.save(item, self.current_conv or "")

    def _download_attachment(self, item: ChatItem) -> None:
        self.viewer.download(item)

    def _bind_sent_attachment(self, local_id: str, attachment: object) -> None:
        if not local_id or not isinstance(attachment, dict):
            return
        bubble = self.bubbles.get(local_id)
        if bubble is None:
            return
        bubble.item.attachment = attachment
        self.messages.delegate.invalidate()
        row = self._row_of(bubble.item)
        if row >= 0:
            self.messages.notify_row(row)

    def _find_file_item(self, local_id: str, attachment: dict[str, Any]) -> ChatItem | None:
        bubble = self.bubbles.get(local_id)
        if bubble is not None:
            return bubble.item
        digest = str(attachment.get("sha256") or "")
        name = str(attachment.get("name") or "")
        for current in self.messages.items():
            current_attachment = current.attachment or {}
            if local_id and current.local_id == local_id:
                return current
            if (
                digest
                and current_attachment.get("sha256") == digest
                and current_attachment.get("name") == name
                and current_attachment.get("path")
            ):
                return current
        return None

    def _drop_live_file(self, local_id: str) -> None:
        bubble = self.bubbles.pop(local_id, None)
        if bubble is None:
            return
        kept = [
            current
            for current in self.messages.items()
            if current is not bubble.item and current.kind != "typing"
        ]
        finalize_groups(kept, is_group=bool(self.current_conv and self.current_conv.startswith("group:")))
        self.messages.set_messages(kept)

    def _upsert_incoming_file(
        self,
        local_id: str,
        sender: str,
        attachment: dict[str, Any],
        state: str,
        *,
        create: bool,
    ) -> bool:
        existing = self._find_file_item(local_id, attachment)
        if existing is None:
            if not create:
                return False
            self.append_message(
                sender,
                str(attachment.get("caption") or ""),
                time.time(),
                mine=False,
                state=state,
                kind="file",
                local_id=local_id,
                animate=state == "sending",
                attachment=attachment,
            )
            return True
        existing.attachment = attachment
        existing.state = state
        existing.progress = 0.0 if state == "sending" else 1.0
        caption = str(attachment.get("caption") or "")
        if caption:
            existing.body = caption
        existing.local_id = local_id
        existing.key = local_id
        self.bubbles[local_id] = MessageBubble(existing, self._on_bubble_state, self)
        self.messages.delegate.invalidate()
        row = self._row_of(existing)
        if row >= 0:
            self.messages.notify_row(row)
        self.messages.viewport().update()
        return True

    def _more_menu(self) -> None:
        from PySide6.QtWidgets import QMenu

        menu = QMenu(self)
        search = menu.addAction("搜索")
        conv = self.current_conv or ""
        invite = menu.addAction("邀请好友") if conv.startswith("group:") and not self._archive_status() else None
        fingerprint = menu.addAction("身份指纹") if conv.startswith("dm:") else None
        pin = menu.addAction("置顶会话")
        mute = menu.addAction("静音")
        theme = menu.addAction(f"切换主题 · {THEME_LABELS.get(next_theme(self.theme), '')}")
        actions = add_chat_actions(menu, conv, exit_action(self.snapshot_data, conv))
        chosen = menu.exec(self.more_button.mapToGlobal(QPoint(0, self.more_button.height())))
        if chosen in actions:
            self._conv_menu(conv, actions[chosen])
        elif chosen is search:
            self._focus_search()
        elif invite is not None and chosen is invite:
            self._invite_friend(conv[6:])
        elif fingerprint is not None and chosen is fingerprint:
            self.show_fingerprint()
        elif chosen is pin and self.current_conv:
            self._conv_menu(self.current_conv, "pin")
        elif chosen is mute and self.current_conv:
            self._conv_menu(self.current_conv, "mute")
        elif chosen is theme:
            self.apply_theme(next_theme(self.theme))

    def _rename_group(self, key: str) -> None:
        from PySide6.QtWidgets import QInputDialog

        name = key[6:]
        if self.snapshot_data.get("group_owners", {}).get(name) != self.username:
            self.show_toast("只有群主可以修改群名称", error=True)
            return
        old = self.conv_title(key)
        dialog = QInputDialog(self)
        dialog.setWindowTitle("修改群名称")
        dialog.setLabelText("新群名称（最多 32 个字符）")
        dialog.setTextValue(old)
        dialog.setOkButtonText("保存")
        dialog.setCancelButtonText("取消")
        dialog.setMinimumWidth(360)
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        title = dialog.textValue().strip()
        dialog.deleteLater()
        if not accepted or title == old:
            return
        try:
            validate_group_name(title)
        except ProtocolError as exc:
            self.show_toast(str(exc), error=True)
            return
        self.worker.submit("rename_group", group=name, title=title)

    def _confirm_chat_action(self, key: str, action: str) -> None:
        from PySide6.QtWidgets import QMessageBox

        if action != "delete_chat" and action != exit_action(self.snapshot_data, key):
            self.show_toast("群成员已变化，请重新打开菜单")
            return
        title = CHAT_ACTIONS[action]
        details = {
            "delete_chat": "将删除本机的聊天记录和草稿，无法恢复。保留好友、群成员关系和附件文件。"
                           "不会撤回已发送或排队中的消息，也不影响其他人的记录。",
            "leave_group": "退出后将无法收发群消息，重新加入需要审批。本机旧记录保留为只读。",
            "dissolve_group": "所有成员都将停止收发群消息，待处理的邀请和申请会失效。"
                              "此操作无法撤销，群名不能复用。各成员仍可查看本机旧记录。",
        }
        dialog = QMessageBox(self)
        dialog.setWindowTitle(title)
        dialog.setTextFormat(Qt.TextFormat.PlainText)
        name = self.conv_title(key)
        prompts = {"delete_chat": f"删除「{name}」的本机聊天记录？",
                   "leave_group": f"退出群聊「{name}」？", "dissolve_group": f"解散群聊「{name}」？"}
        dialog.setText(prompts[action])
        dialog.setInformativeText(details[action])
        confirm = dialog.addButton(title, QMessageBox.ButtonRole.DestructiveRole)
        cancel = dialog.addButton("取消", QMessageBox.ButtonRole.RejectRole)
        dialog.setDefaultButton(cancel)
        dialog.setEscapeButton(cancel)
        dialog.exec()
        accepted = dialog.clickedButton() is confirm
        dialog.deleteLater()
        if accepted:
            if action == "delete_chat":
                self.worker.submit(action, conv=key)
            else:
                self.worker.submit(action, group=key[6:])

    def _forget_chat(self, key: str) -> None:
        self._drafts.pop(key, None)
        self._hidden = {v for v in self._hidden if not v.startswith(key + "\n")}
        self._pins.discard(key)
        self._mutes.discard(key)
        self.unread.pop(key, None)
        self._history_hits = [hit for hit in self._history_hits if hit.get("conv") != key]
        if self._search_mode:
            self.search.clear()
        if self.current_conv == key:
            if self._voice_active:
                self._cancel_voice()
            self._stop_voice_playback()
            self.current_conv = None
            self._arm_text_send = False
            self._clear_staged()
            self.composer.clear()
            self.reply_bar.clear_reply()
            self.emoji_panel.hide()
            self.bubbles.clear()
            self.messages.set_messages([])
            self.messages.hide()
            self.empty_state.show()
            self._pending_new = 0
            self.new_button.set_count(0)
            self._pane = "list"
            self.update_header()
            self._apply_responsive()

    def _conv_menu(self, key: str, action: str) -> None:
        if action == "rename_group":
            self._rename_group(key)
            return
        if action in CHAT_ACTIONS:
            self._confirm_chat_action(key, action)
            return
        target = self._pins if action == "pin" else self._mutes
        if key in target:
            target.remove(key)
        else:
            target.add(key)
        self.worker.submit(
            "set_ui",
            pins=json.dumps(sorted(self._pins), ensure_ascii=False),
            mutes=json.dumps(sorted(self._mutes), ensure_ascii=False),
        )
        self.rebuild_conversations()

    def _focus_search(self) -> None:
        if self._page_index == 2:
            self.moment_board.focus_search()
            return
        if self._compact and self._pane == "chat":
            self._back()
        self._show_page(0)
        self.search.setFocus()
        self.search.selectAll()

    def _back(self) -> None:
        self._pane = "list"
        self._apply_responsive()

    def _jump_bottom(self) -> None:
        self._pending_new = 0
        self.new_button.set_count(0)
        self.messages.smooth_scroll_to_bottom(not self._reduce_motion)

    def _retry(self, local_id: str) -> None:
        if self._archive_status():
            return
        bubble = self.bubbles.get(local_id)
        if bubble is None or not self.current_conv:
            return
        bubble.set_state("sending")
        attachment = bubble.item.attachment
        if isinstance(attachment, dict) and attachment.get("media") == "voice":
            pcm = attachment.get("pcm")
            bubble.item.progress = 0.0
            if isinstance(pcm, (bytes, bytearray)) and pcm:
                self._queue_send(
                    "send_voice",
                    local_id=local_id,
                    conv=self.current_conv,
                    wav=pcm_to_wav(bytes(pcm)),
                )
                return
            self._queue_send(
                "send_file",
                local_id=local_id,
                conv=self.current_conv,
                path="",
                caption="",
                name="voice.wav",
                mime="audio/wav",
            )
            return
        if attachment:
            bubble.item.progress = 0.0
            self._queue_send(
                "send_file",
                local_id=local_id,
                conv=self.current_conv,
                path=str(attachment.get("path") or ""),
                caption=str(attachment.get("caption") or bubble.item.body),
                name=str(attachment.get("name") or ""),
                mime=str(attachment.get("mime") or ""),
            )
            return
        self._queue_send("send", local_id=local_id, conv=self.current_conv, text=bubble.item.raw)

    def _copy_item(self, item: ChatItem) -> None:
        QGuiApplication.clipboard().setText(item.raw or item.body)
        self.show_toast("已复制")

    def _reply_to(self, item: ChatItem) -> None:
        if self._archive_status():
            return
        quote = item.body or str((item.attachment or {}).get("name") or "")
        if not quote:
            return
        self.reply_bar.set_reply(item.sender or "对方", quote)
        self.composer.setFocus()

    def _delete_item(self, item: ChatItem) -> None:
        if not self.current_conv:
            return
        self._hidden.add(hidden_key(self.current_conv, item.sender, item.ts, item.raw or item.body))
        self.worker.submit("set_ui", hidden=json.dumps(sorted(self._hidden), ensure_ascii=False))
        if item.local_id and item.local_id in self.bubbles:
            del self.bubbles[item.local_id]
        kept = [current for current in self.messages.items() if current is not item and current.kind != "typing"]
        kept = drop_orphan_dates(kept)
        finalize_groups(kept, is_group=self.current_conv.startswith("group:"))
        self.messages.set_messages(kept)

    def message_group_flags(self) -> list[tuple[bool, bool, bool, str]]:
        return group_flags(self.messages.items())

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self._apply_responsive()
        self._place_overlays()
        if self.toast.isVisible():
            self.toast.move(
                max(16, (self.width() - self.toast.width()) // 2),
                max(48, self.height() - self.toast.height() - 96),
            )
        if self._fp is not None:
            self._fp.resize_to_parent()

    def _apply_responsive(self) -> None:
        compact = self.width() < 800
        self._compact = compact
        self.moment_board.back_button.setVisible(compact)
        self.rail.setVisible(not compact)
        self.menu_button.setVisible(compact and self._page_index == 0)
        self.side_back.setVisible(compact and self._page_index != 0)
        if not compact and self.side_stack.currentWidget() is self.menu_panel:
            self.side_stack.setCurrentWidget(self.pages)
        show_chat = bool(self.current_conv) and self._pane == "chat"
        self.back_button.setVisible(compact and show_chat)
        if compact:
            self.sidebar.setVisible(not show_chat)
            self.chat.setVisible(show_chat)
        else:
            self.sidebar.setVisible(True)
            self.chat.setVisible(True)
            self.back_button.setVisible(False)
        self._place_call_overlay()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._place_overlays()
        self.empty_state.setVisible(self.current_conv is None)
        self.messages.setVisible(self.current_conv is not None)

    def _stop_voice_playback(self) -> None:
        self.voice_player.stop()

    def keyPressEvent(self, event) -> None:
        if (event.key() == Qt.Key.Key_Escape and self._staged
                and self.file_preview.isVisible() and not self.composer.preedit_text()):
            if self.emoji_panel.isVisible():
                self.emoji_panel.hide()
            else:
                self._clear_staged()
            event.accept()
            return
        if event.key() == Qt.Key.Key_Escape and self._voice_active:
            self._cancel_voice()
            return
        super().keyPressEvent(event)

    def _call_title(self, peer: str) -> str:
        if (
            self.current_conv
            and self.current_conv.startswith("dm:")
            and self._dm_peer(self.current_conv) == peer
        ):
            return self.conv_title(self.current_conv)
        latest = self._latest_thread(peer)
        if latest:
            return self.conv_title(latest)
        return peer

    def _dial_call(self) -> None:
        if not self._connected:
            self.show_toast("未连接，暂时不能通话")
            return
        conv = self.current_conv or ""
        if not conv.startswith("dm:"):
            return
        if self._call_phase not in {"", "idle"}:
            self.show_toast("正在通话")
            return
        peer = self._dm_peer(conv)
        if not self._dm_allowed(peer):
            self.show_toast("需要对方同意好友申请后才能发消息", error=True)
            return
        if not self._microphone_allowed():
            return
        if self._voice_active:
            self._cancel_voice()
        self._stop_voice_playback()
        self.worker.submit("call_invite", peer=peer)

    def on_call_state(self, state: object) -> None:
        if not isinstance(state, dict):
            return
        phase = str(state.get("phase") or "idle")
        was = self._call_phase
        self._call_phase = phase
        self._call_peer = str(state.get("peer") or "")
        title = self._call_title(self._call_peer) if self._call_peer else ""
        online = self._call_peer in set(self.snapshot_data.get("online", []))
        self.call_overlay.set_call(state, self._palette, title, online)
        self._place_call_overlay()
        if phase == "active" and was != "active":
            self._start_call_media()
        elif phase != "active":
            self._stop_call_media()

    def on_call_audio(self, pcm: object) -> None:
        if self._call_phase != "active" or not isinstance(pcm, (bytes, bytearray)):
            return
        self._call_playback.push(bytes(pcm))

    def _on_call_pcm(self, pcm: bytes) -> None:
        if self.call_overlay.muted or self._call_phase != "active":
            return
        push = getattr(self.worker, "push_call_audio", None)
        if push is not None:
            push(pcm)

    def _start_call_media(self) -> None:
        self._stop_call_media()
        notes = []
        mic = self._call_capture.start(self._on_call_pcm)
        if mic:
            notes.append(mic)
        speaker = self._call_playback.start()
        if speaker:
            notes.append(speaker)
        if notes:
            self.show_toast("，".join(notes), error=True)

    def _stop_call_media(self) -> None:
        self._call_capture.stop()
        self._call_playback.stop()

    def _show_call_note(self, conv: str, body: str) -> None:
        if not body:
            return
        peer = self._dm_peer(conv) if conv.startswith("dm:") else ""
        viewing = bool(
            self.current_conv
            and self.current_conv.startswith("dm:")
            and peer
            and self._dm_peer(self.current_conv) == peer
        )
        if viewing:
            self.append_message("系统", body, time.time(), mine=False, kind="chat")
        if conv and conv != self.current_conv and conv not in self._mutes:
            self.unread[conv] = self.unread.get(conv, 0) + 1
            self.worker.submit("mark_read", unread=dict(self.unread))
            self.rebuild_conversations()

    def busy_for_update(self) -> bool:
        return (self._voice_active or self._call_phase not in {"", "idle"}
                or bool(self._sending_ids or self._receiving_ids))

    def closeEvent(self, event: QCloseEvent) -> None:
        self.portraits.clear()
        self._cancel_voice()
        self._stop_voice_playback()
        if self._call_phase not in {"", "idle"}:
            self.worker.submit("call_hangup")
        self._stop_call_media()
        self.worker.stop_async()
        self.worker.wait(3000)
        event.accept()


def _load_set(raw: object) -> set[str]:
    if not raw:
        return set()
    try:
        value = json.loads(str(raw))
    except json.JSONDecodeError:
        return set()
    if isinstance(value, list):
        return {str(item) for item in value}
    return set()
