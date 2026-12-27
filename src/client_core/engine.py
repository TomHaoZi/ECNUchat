"""Account lifecycle, encrypted messaging and the public ChatEngine API."""

from __future__ import annotations

import asyncio
import json
import ssl
import time
import uuid
from copy import deepcopy
from dataclasses import InitVar, dataclass, field
from typing import Any

from websockets.exceptions import ConnectionClosed
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from src.client_core.calls import CallController
from src.client_core.feed import MomentFeed
from src.client_core.group_history import GroupHistory
from src.client_core.group_invites import GroupApprovals, InviteKey, find_invite, invite_key
from src.client_core.media import MediaLibrary
from src.client_core.transfers import FileTransfers
from src.client_core.conversations import Incoming, _thread_token, latest_thread, split_dm_conv
from src.client_core.transport import RequestChannel, open_socket
from src.call import CallSession, parse_call_body
from src.attachments import (
    AttachmentError,
    attachment_root,
    clear_playback_files,
    display_text,
    guess_mime,
    media_kind,
    meta_from_dict,
    meta_to_dict,
)
from src.client_core.device import sign_proof
from src.voice import (
    MAX_VOICE_MS,
    MIN_VOICE_MS,
    duration_ms,
    peaks_from_pcm,
    read_voice,
    wav_to_pcm,
)
from src.double_ratchet import (
    GCMError,
    RatchetError,
    RatchetState,
    ReplayError,
    decrypt,
    encrypt,
    init_receiver,
    init_sender,
)
from src.groups import (
    GroupState,
    GroupStateError,
    build_add_state,
    build_exit_state,
    build_genesis_state,
    sign_group_title,
)
from src.prekeys import (
    MLKEM768_PUB_LEN,
    PqOneTimePrekey,
    generate_identity,
    generate_x25519,
    sign_bytes,
    verify_pq,
    verify_pq_opk,
    verify_spk,
)
from src.protocol import (
    ProtocolError,
    b64d,
    b64e,
    check_size,
    decode_ratchet_payload,
    dumps,
    encode_group_state,
    encode_ratchet_payload,
    validate_username,
)
from src.social import clean_portrait, portrait_id
from src.client_core.store import ClientStore
from src.x3dh import (
    X3DHError,
    build_initial_message,
    initiator_hybrid_secret,
    initiator_secret,
    responder_hybrid_secret,
    responder_secret,
    verify_initial,
)


@dataclass(repr=False)
class ChatEngine:
    username: str
    password: InitVar[str]  # Constructor compatibility, never keep a second copy.
    store: ClientStore
    identity: Any
    sessions: dict[str, RatchetState] = field(default_factory=dict)
    groups: dict[str, list[str]] = field(default_factory=dict)
    threads: dict[str, dict[str, Any]] = field(default_factory=dict)
    group_chain: dict[str, list[GroupState]] = field(default_factory=dict)
    group_history: GroupHistory = field(init=False)
    peer_keys: dict[str, tuple[bytes, bytes, bytes | None]] = field(default_factory=dict)
    current_peer: str | None = None
    current_group: str | None = None
    last_error: str | None = None
    inbox: asyncio.Queue[Incoming] = field(default_factory=asyncio.Queue)
    pending_x3dh: dict[str, Any] = field(default_factory=dict)
    online_users: set[str] = field(default_factory=set)
    directory: list[str] = field(default_factory=list)
    connected: bool = False
    ui_theme: str = "telegram"
    friends: list[dict[str, Any]] = field(default_factory=list)
    incoming_requests: list[dict[str, Any]] = field(default_factory=list)
    outgoing_requests: list[dict[str, Any]] = field(default_factory=list)
    blocked_users: list[dict[str, Any]] = field(default_factory=list)
    rejected_requests: list[dict[str, Any]] = field(default_factory=list)
    profile: dict[str, Any] = field(default_factory=dict)
    privacy: dict[str, Any] = field(default_factory=dict)
    moments: list[dict[str, Any]] = field(default_factory=list)
    feed: MomentFeed = field(init=False, repr=False)
    group_incoming: list[dict[str, Any]] = field(default_factory=list)
    group_outgoing: list[dict[str, Any]] = field(default_factory=list)
    group_requests: list[dict[str, Any]] = field(default_factory=list)
    group_joining: list[dict[str, Any]] = field(default_factory=list)
    _approvals: GroupApprovals = field(init=False, repr=False)
    _approval_supported: bool | None = field(default=None, init=False)
    _group_locks: dict[str, asyncio.Lock] = field(default_factory=dict)
    _channel: RequestChannel = field(default_factory=RequestChannel, init=False)
    _incoming_raw: asyncio.Queue = field(default_factory=asyncio.Queue)
    _tasks: list[asyncio.Task] = field(default_factory=list)
    _closed: bool = field(default=False, init=False, repr=False)
    _peer_locks: dict[str, asyncio.Lock] = field(default_factory=dict)
    _incoming_lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    _incoming_done: set[str] = field(default_factory=set)
    on_file_progress: Any = None
    on_call: Any = None
    on_call_audio: Any = None
    calls: CallController = field(init=False)
    media: MediaLibrary = field(init=False)
    transfers: FileTransfers = field(init=False)

    def __post_init__(self, password: str) -> None:
        self.group_history = GroupHistory(self.store, self.groups, self.group_chain, self.username)
        self._approvals = GroupApprovals(self.store, self.username)
        self.calls = CallController(self)
        self.feed = MomentFeed(self.username, self.moments, self.request, self.friend_names, self.inbox.put_nowait)
        self.media = MediaLibrary(self.store)
        self.transfers = FileTransfers(self.store.path, self._channel, self.request, self._progress)

    @classmethod
    def open(cls, username: str, password: str, db_path: str) -> ChatEngine:
        validate_username(username)
        store = ClientStore(db_path)
        try:
            if store.exists():
                identity = store.unlock(password)
                if identity.username != username:
                    raise RuntimeError("本地身份与所选账号不一致")
            else:
                identity = generate_identity(username)
                store.create(password, identity)
            engine = cls(
                username=username,
                password=password,
                store=store,
                identity=identity,
            )
            engine.group_history.restore()
            engine.threads = store.load_threads()
            clear_playback_files(store.path)
            for peer in store.list_sessions():
                state = store.load_session(peer)
                if state:
                    engine.sessions[peer] = state
            return engine
        except Exception:
            store.close()
            raise

    def persist(self) -> None:
        self.store.save_identity(self.identity)
        for peer, state in self.sessions.items():
            self.store.save_session(peer, state)

    @property
    def ws(self):
        return self._channel.ws

    async def request(self, obj: dict[str, Any], *expect: str,
                      timeout: float | None = None, blob: bool | None = None) -> dict[str, Any]:
        if not self.connected and obj.get("type") not in {"register", "login"}:
            raise ProtocolError("连接已断开")
        return await self._channel.request(obj, *expect, timeout=timeout, blob=blob)

    async def connect(self, uri: str, *, device: Ed25519PrivateKey | None = None,
                      extra_code: str = "", tls: ssl.SSLContext | None = None) -> None:
        if self._closed or self._channel.ws is not None:
            raise ProtocolError("请先重新打开本地账号")
        self._channel.ws = await open_socket(uri, authenticated_device=device is not None, tls=tls)
        self.connected = True
        self._tasks.append(asyncio.create_task(self._reader()))
        self._tasks.append(asyncio.create_task(self._processor()))
        registered = self.store.load_peer("__registered__")
        if registered:
            await self._login(device)
        else:
            try:
                await self._register(device, extra_code)
            except ProtocolError as exc:
                if "已存在" in str(exc):
                    await self._login(device)
                else:
                    raise
            self.store.save_peer(
                "__registered__",
                self.identity.ik_sign_pub,
                self.identity.ik_dh_pub,
                self.identity.pq_pub,
            )
        await self._retry_outboxes()
        # The desktop must be able to open a resumed video before it finishes.
        self._tasks.append(asyncio.create_task(self._resume_files()))
        try:
            await self._retry_pending_prekeys()
            await self._ensure_local_prekey_pools()
        except Exception:
            self.last_error = "预密钥补充将在下次登录重试"
        try:
            await self.refresh_social()
        except Exception:
            self.last_error = "好友和朋友圈将在下次同步"
        try:
            await self.refresh_group_invites()
        except Exception:
            self.last_error = "群邀请将在下次同步"

    async def _retry_outboxes(self) -> None:
        """重连后重发原始加密信封，不再次推进双棘轮。"""
        for peer in self.store.list_outbox_peers():
            lock = self._peer_locks.setdefault(peer, asyncio.Lock())
            try:
                async with lock:
                    await self._flush_outbox(peer)
            except Exception:
                self.last_error = "待发加密信封将在下次重连重试"

    async def _flush_outbox(self, peer: str) -> None:
        pending_payload = self.store.load_outbox(peer)
        if pending_payload is not None:
            group = pending_payload.get("group")
            digest = pending_payload.pop("_local_group_state", None)
            if group and (peer not in self.groups.get(group, ()) or
                          (digest and not self.group_history.includes(group, digest, peer))):
                # Skip revoked delivery. An unconfirmed initial handshake is reused
                # until the next permitted send replaces this outbox atomically.
                if pending_payload.get("x3dh"):
                    _, initial = decode_ratchet_payload(pending_payload)
                    self.pending_x3dh[peer] = initial
                else:
                    self.store.delete_outbox(peer)
                return
            await self._transmit_outbox(peer, pending_payload)

    def _stage_envelope(
        self,
        peer: str,
        state: RatchetState,
        inner: dict[str, Any],
        *,
        file_job: tuple[str, dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """发送链与可原样重发的信封一起落盘，成功后才更新内存。"""
        if (state.local_user, state.remote_user) != (self.username, peer):
            raise ProtocolError("发送会话与收发双方不一致")
        group = inner.get("group")
        if group and not self.group_history.includes(group, inner.get("gstate") or "", peer):
            raise ProtocolError("群成员已变化，请重新发送")
        candidate = RatchetState.from_record(state.to_record())
        plaintext = json.dumps(inner, ensure_ascii=False, separators=(",", ":")).encode()
        msg, message_key = encrypt(candidate, plaintext)
        del message_key
        payload = encode_ratchet_payload(
            msg, x3dh=self.pending_x3dh.get(peer), group=inner.get("group"), kind=inner["kind"]
        )
        check_size(dumps({
            "type": "envelope", "from": self.username, "to": peer,
            "payload": payload, "request_id": "0" * 32,
        }))
        # The membership digest stays in the encrypted local outbox, never on the wire.
        stored = {**payload, "_local_group_state": inner["gstate"]} if group else payload
        self.store.save_session_with_outbox(peer, candidate, stored, file_job=file_job)
        self.sessions[peer] = candidate
        return payload

    async def _transmit_outbox(self, peer: str, pending_payload: dict[str, Any]) -> None:
        await self.request(
            {
                "type": "envelope",
                "from": self.username,
                "to": peer,
                "payload": pending_payload,
            },
            "envelope_ok",
        )
        self.store.delete_outbox(peer)
        if pending_payload.get("x3dh") is not None:
            self.pending_x3dh.pop(peer, None)

    def _progress(self, local_id: str, done: int, total: int) -> None:
        callback = self.on_file_progress
        if callback is not None:
            callback(local_id, done, total)

    async def _retry_pending_prekeys(self) -> None:
        pending = self.store.load_pending_prekeys()
        pending_pq = self.store.load_pending_pq_opks()
        if not pending and not pending_pq:
            return
        payload: dict[str, Any] = {"type": "upload_prekeys"}
        if pending:
            payload["opks"] = [b64e(pub) for pub in pending]
        if pending_pq:
            payload["pq_opks"] = [
                {"pub": b64e(pub), "sig": b64e(sig)} for pub, sig in pending_pq
            ]
        await self.request(payload, "upload_prekeys_ok")
        if pending:
            self.store.clear_pending_prekeys()
        if pending_pq:
            self.store.clear_pending_pq_opks()

    async def _push_prekeys(
        self, opks: list[Any], pq_opks: list[PqOneTimePrekey]
    ) -> None:
        """先把待上传公钥写入保险库，再发给服务器。失败则下次登录重试。"""
        if not opks and not pq_opks:
            return
        if opks:
            self.store.save_pending_prekeys([item.pub for item in opks])
        if pq_opks:
            self.store.save_pending_pq_opks(
                [(item.pub, item.signature) for item in pq_opks]
            )
        payload: dict[str, Any] = {"type": "upload_prekeys"}
        if opks:
            payload["opks"] = [b64e(item.pub) for item in opks]
        if pq_opks:
            payload["pq_opks"] = [
                {"pub": b64e(item.pub), "sig": b64e(item.signature)} for item in pq_opks
            ]
        await self.request(payload, "upload_prekeys_ok")
        if opks:
            self.store.clear_pending_prekeys()
        if pq_opks:
            self.store.clear_pending_pq_opks()

    async def _ensure_local_prekey_pools(self) -> None:
        """旧保险库没有一次性 PQ 预密钥时，登录后补池并上传。"""
        opk_created = self.identity.refill_opks() if self.identity.needs_refill() else []
        pq_created = (
            self.identity.refill_pq_opks() if self.identity.needs_pq_refill() else []
        )
        if not opk_created and not pq_created:
            return
        self.store.save_identity(self.identity)
        await self._push_prekeys(opk_created, pq_created)

    async def _register(self, device: Ed25519PrivateKey | None = None, extra_code: str = "") -> None:
        packet = {
            "type": "register",
            "video_stream_v1": True,
            "username": self.username,
            "ik_sign_pub": b64e(self.identity.ik_sign_pub),
            "ik_dh_pub": b64e(self.identity.ik_dh_pub),
            "spk_pub": b64e(self.identity.spk.pub),
            "spk_sig": b64e(self.identity.spk.signature),
            "spk_created": self.identity.spk.created,
            "opks": [b64e(o.pub) for o in self.identity.opks],
            "pq_pub": b64e(self.identity.pq_pub),
            "pq_sig": b64e(self.identity.pq_sig),
            "pq_opks": [
                {"pub": b64e(item.pub), "sig": b64e(item.signature)}
                for item in self.identity.pq_opks
            ],
        }
        if device is not None:
            challenge = await self.request({"type": "device_nonce", "username": self.username}, "device_nonce_ok")
            if extra_code:
                packet["extra_code"] = extra_code
            packet = sign_proof(packet, b64d(challenge["nonce"]) or b"", device, self.identity.ik_sign_priv)
        reply = await self.request(packet, "register_ok")
        self.transfers.stream_supported = reply.get("video_stream_v1") is True

    async def _login(self, device: Ed25519PrivateKey | None = None) -> None:
        chal = await self.request({"type": "login", "username": self.username}, "login_challenge")
        challenge = b64d(chal["challenge"]) or b""
        sig = sign_bytes(self.identity.ik_sign_priv, challenge)
        packet = {"type": "login", "username": self.username, "signature": b64e(sig)}
        packet["video_stream_v1"] = True
        packet["group_epochs_v1"] = True
        if device is not None:
            packet = sign_proof(packet, challenge, device, self.identity.ik_sign_priv)
        reply = await self.request(packet, "login_ok")
        self.transfers.stream_supported = reply.get("video_stream_v1") is True
        epochs = reply.get("group_epochs")
        versions = reply.get("title_versions") or {}
        if isinstance(epochs, dict):
            # A missed push is recoverable. Hints never alter a roster without the signed chain.
            for name in set(self.groups) | set(epochs):
                chain = self.group_chain.get(name)
                if (chain and chain[-1].epoch == epochs.get(name)
                        and self.group_history.title_version(name) == versions.get(name, 0)):
                    continue
                try:
                    await self.sync_group(name)
                except Exception:
                    self.last_error = "群成员变化将在下次连接同步"

    async def _reader(self) -> None:
        try:
            await self._channel.listen(self._incoming_raw, self.calls.receive_audio)
        except Exception:
            # The session reports a single disconnect to both desktop and CLI.
            pass
        finally:
            self.connected = False
            self.online_users.clear()
            if not self._closed:
                self.last_error = "连接断开"
                await self.inbox.put(Incoming("系统", "连接断开", None, "sys", "连接断开"))

    async def _processor(self) -> None:
        while True:
            msg = await self._incoming_raw.get()
            try:
                await self._on_server(msg)
            except Exception:
                continue

    async def _on_server(self, msg: dict[str, Any]) -> None:
        typ = msg.get("type")
        if typ == "envelope":
            await self._on_envelope(msg)
        elif typ == "group_title":
            name = msg.get("group", "")
            if name in self.groups:
                await self._receive_title(name, msg.get("record"))
                await self.inbox.put(Incoming("系统", "", name, "presence"))
        elif typ == "group_update":
            name = msg.get("group", "")
            if msg.get("state"):
                await self._on_group_update(name, msg["state"])
            else:
                self._fail("", name, "群状态缺少签名，已拒绝未受保护的成员表")
            await self.inbox.put(Incoming("系统", "", name, "presence"))
        elif typ == "presence":
            self.online_users = set(msg.get("online") or [])
            await self.inbox.put(Incoming("", "", None, "presence"))
        elif typ == "social_update":
            self._apply_social(msg)
            await self.inbox.put(Incoming("系统", "", None, "social"))
        elif typ == "moment_update":
            # Photo downloads must not block processing chat envelopes or calls.
            if self.feed.visible:
                self.feed.schedule(notify=True)
        elif typ in {"group_invite", "group_join_ready"}:
            # Even a delayed pre-upgrade notification only triggers a fresh read.
            await self._refresh_group_invites_quietly()
            await self.inbox.put(Incoming("系统", "", None, "presence"))
        elif typ == "error":
            self.last_error = msg.get("message")
            await self.inbox.put(Incoming("", "", None, "sys", self.last_error))

    async def _on_group_update(self, name: str, raw_state: dict[str, Any]) -> None:
        try:
            if not await self.group_history.receive(name, [raw_state], self.fetch_user):
                return
        except (GroupStateError, ProtocolError, X3DHError, InvalidSignature) as exc:
            # A newly invited member may be missing earlier epochs. Verify the full chain.
            try:
                await self.sync_group(name)
                latest = self.group_history.latest(name)
                if latest.epoch < raw_state.get("epoch", 0) or name != raw_state.get("name"):
                    raise GroupStateError("群状态无法同步")
            except Exception:
                self._fail("", name, f"群状态签名无效，已拒绝：{exc}")
                return
        await self._refresh_group_invites_quietly()

    async def sync_group(self, name: str) -> None:
        result = await self.request({"type": "group_sync", "group": name}, "group_states")
        await self.group_history.receive(name, result.get("states") or [], self.fetch_user, full=True)
        if name in self.groups and result.get("title_record") is not None:
            await self._receive_title(name, result["title_record"])

    async def _receive_title(self, name: str, record: dict) -> None:
        owner = self.group_chain[name][0].signer
        public = self.identity.ik_sign_pub if owner == self.username else (await self.fetch_user(owner))[0]
        self.group_history.apply_title(name, record, public)

    async def fetch_user(self, name: str) -> tuple[bytes, bytes, bytes | None]:
        if name in self.peer_keys:
            return self.peer_keys[name]
        cached = self.store.load_peer(name)
        if cached:
            self.peer_keys[name] = cached
            return cached
        info = await self.request({"type": "fetch_user", "username": name}, "user")
        keys = (
            b64d(info["ik_sign_pub"]) or b"",
            b64d(info["ik_dh_pub"]) or b"",
            b64d(info.get("ik_pq_pub")),
        )
        self.peer_keys[name] = keys
        self.store.save_peer(name, keys[0], keys[1], keys[2])
        return keys

    async def start_session(self, peer: str) -> RatchetState:
        if peer in self.sessions:
            return self.sessions[peer]
        bundle = await self.request(
            {"type": "fetch_bundle", "username": peer, "consume_pq_opk": True},
            "bundle",
        )
        ik_sign = b64d(bundle["ik_sign_pub"]) or b""
        ik_dh = b64d(bundle["ik_dh_pub"]) or b""
        spk_pub = b64d(bundle["spk_pub"]) or b""
        spk_sig = b64d(bundle["spk_sig"]) or b""
        pq_pub = b64d(bundle.get("pq_pub"))
        pq_sig = b64d(bundle.get("pq_sig"))
        try:
            verify_spk(ik_sign, spk_pub, peer, spk_sig)
        except InvalidSignature as exc:
            self.last_error = "对方预密钥签名无效"
            raise X3DHError("对方预密钥签名无效") from exc
        if pq_pub is not None and pq_sig is not None:
            try:
                verify_pq(ik_sign, pq_pub, peer, pq_sig)
            except InvalidSignature as exc:
                self.last_error = "对方 PQ 密钥签名无效"
                raise X3DHError("对方 PQ 密钥签名无效") from exc
        if (pq_pub is None) != (pq_sig is None):
            raise X3DHError("对方预密钥包里的 PQK 公钥与签名不配套")
        pinned = self.store.load_peer(peer)
        if pinned is not None:
            p_sign, p_dh, p_pq = pinned
            if (
                p_sign != ik_sign
                or p_dh != ik_dh
                or (p_pq is not None and p_pq != pq_pub)
            ):
                self.last_error = "身份密钥发生变化"
                raise X3DHError("身份密钥发生变化：已拒绝覆盖已核对的指纹")
        self.peer_keys[peer] = (ik_sign, ik_dh, pq_pub)
        if pinned is None:
            self.store.save_peer(peer, ik_sign, ik_dh, pq_pub)
        ek_priv, ek_pub = generate_x25519()
        opk = b64d(bundle.get("opk"))
        pq_opk = b64d(bundle.get("pq_opk"))
        pq_opk_sig = b64d(bundle.get("pq_opk_sig"))
        if (pq_opk is None) != (pq_opk_sig is None):
            raise X3DHError("对方一次性 PQ 预密钥与签名不配套")
        if pq_opk is not None and (
            len(pq_opk) != MLKEM768_PUB_LEN or pq_opk_sig is None or len(pq_opk_sig) != 64
        ):
            raise X3DHError("对方一次性 PQ 预密钥长度无效")
        if pq_pub is not None and self.identity.pq_pub is not None:
            # 有签过名的一次性钥就用它；服务器扣留时才落到长期 PQK。
            # 棘轮封装目标始终是长期 PQK，不用这把一次性钥。
            ek_target = pq_pub
            handshake_pq = "pqk"
            if pq_opk is not None and pq_opk_sig is not None:
                try:
                    verify_pq_opk(ik_sign, pq_opk, peer, pq_opk_sig)
                except InvalidSignature as exc:
                    self.last_error = "对方一次性 PQ 预密钥签名无效"
                    raise X3DHError("对方一次性 PQ 预密钥签名无效") from exc
                ek_target = pq_opk
                handshake_pq = "pqopk"
            sk, pq_ct = initiator_hybrid_secret(
                self.identity.ik_dh_priv,
                ek_priv,
                spk_pub,
                ik_dh,
                opk,
                ek_target,
            )
            state = init_sender(
                sk,
                spk_pub,
                self.username,
                peer,
                remote_pq_pk=pq_pub,
                handshake_pq=handshake_pq,
            )
            self.pending_x3dh[peer] = build_initial_message(
                self.identity.ik_sign_priv,
                self.identity.ik_dh_pub,
                ek_pub,
                opk,
                ik_pq_pub_a=self.identity.pq_pub,
                pq_ek_pub=ek_target,
                pq_ct=pq_ct,
            )
        else:
            sk = initiator_secret(
                self.identity.ik_dh_priv, ek_priv, spk_pub, ik_dh, opk
            )
            state = init_sender(sk, spk_pub, self.username, peer)
            self.pending_x3dh[peer] = build_initial_message(
                self.identity.ik_sign_priv, self.identity.ik_dh_pub, ek_pub, opk
            )
        self.sessions[peer] = state
        return state

    async def _ensure_session_for_send(self, peer: str) -> RatchetState:
        if peer not in self.sessions:
            return await self.start_session(peer)
        state = self.sessions[peer]
        # 旧会话迁移：状态里没有对端 PQK 公钥时补拉 bundle。
        # 之后这条会话换出的每条新链都混入 PQ，升级前的旧消息仍是经典密文。
        if state.remote_pq_pk is None:
            pq_pub = await self._upgrade_pq_key(peer)
            if pq_pub is not None:
                state.remote_pq_pk = pq_pub
                self.store.save_session(peer, state)
        return state

    async def _upgrade_pq_key(self, peer: str) -> bytes | None:
        """拉取对端 bundle 并核验 PQK 签名，返回已固定的 PQK 公钥。"""
        try:
            bundle = await self.request(
                {"type": "fetch_bundle", "username": peer}, "bundle"
            )
        except ProtocolError:
            return None
        pq_pub = b64d(bundle.get("pq_pub"))
        pq_sig = b64d(bundle.get("pq_sig"))
        if pq_pub is None or pq_sig is None:
            return None
        ik_sign = b64d(bundle["ik_sign_pub"]) or b""
        verify_pq(ik_sign, pq_pub, peer, pq_sig)
        keys = self.store.load_peer(peer)
        if keys and keys[2] is not None and keys[2] != pq_pub:
            raise X3DHError("对端 PQK 发生变化，已拒绝降级")
        self.store.save_peer(peer, ik_sign, b64d(bundle["ik_dh_pub"]) or b"", pq_pub)
        self.peer_keys[peer] = (ik_sign, b64d(bundle["ik_dh_pub"]) or b"", pq_pub)
        return pq_pub

    async def send_text(
        self,
        text: str,
        *,
        peer: str | None = None,
        group: str | None = None,
        conv: str | None = None,
    ) -> None:
        """发送一条聊天正文。群消息按成员扇出，每人一封双棘轮信封。

        对每个其他成员调用一次 `_send_one`，走已经建立的那一对双棘轮。
        没有全群共用的发送者钥匙，也没有一条群对称链。桌面端和终端端
        都走这里。

        Rösler、Mainka、Schwenk 在 EuroS&P 2018 分析的 Signal / WhatsApp
        群，先用两人会话分发一把 Sender Key，群正文再走这把钥匙自己的
        对称链。两人双棘轮上的 future secrecy 不会自动继承到那条群链。
        逐人信封把每一封留在那一对的 `kdf_ck` 和回复触发的 DH 棘轮上。
        正式题名是 *More is Less: On the End-to-End Security of Group
        Chats in Signal, WhatsApp, and Threema*。

        成员名单来自已验签的哈希链，不听服务器口头宣布。每封群消息的
        内层 JSON 带上 `gstate`。`group_meta` 用同一套逐人信封。
        """
        if group:
            state = self.group_history.latest(group)
            if self.username not in state.members:
                raise ProtocolError("你已退出或群聊已解散")
            members = list(state.members)
            others = [m for m in members if m != self.username]
            if not others:
                raise ProtocolError("群里没有其他成员")
            gstate = state.state_hash().hex()
            self.store.add_history(f"group:{group}", self.username, text)
            delivered = 0
            try:
                for other in others:
                    await self._send_one(
                        other, text, group=group, kind="chat", gstate=gstate
                    )
                    delivered += 1
            except Exception:
                self.store.add_history(
                    f"group:{group}",
                    "系统",
                    f"群消息仅送达 {delivered}/{len(others)} 人，可稍后重试",
                )
                raise
            return
        dest = peer or self.current_peer
        thread: str | None = None
        thread_title: str | None = None
        if conv and conv.startswith("dm:"):
            dest, thread = split_dm_conv(conv)
            thread_title = (self.threads.get(conv) or {}).get("title")
        if not dest:
            raise ProtocolError("先用 /chat 名字 选择对端")
        conv_key = conv or f"dm:{dest}"
        await self._send_one(
            dest,
            text,
            group=None,
            kind="chat",
            gstate=None,
            thread=thread,
            thread_title=str(thread_title) if thread_title else None,
        )
        self.store.add_history(conv_key, self.username, text)

    @property
    def _call(self) -> CallSession | None:
        return self.calls.session

    def call_view(self) -> dict[str, Any]:
        return self.calls.view()

    async def call_invite(self, peer: str) -> None:
        await self.calls.invite(peer)

    async def call_accept(self) -> None:
        await self.calls.accept()

    async def call_reject(self) -> None:
        await self.calls.reject()

    async def call_hangup(self) -> None:
        await self.calls.hangup()

    def offer_call_audio(self, pcm: bytes) -> None:
        self.calls.offer_audio(pcm)

    async def _call_timer(self, session: CallSession, seconds: float, outcome: str) -> None:
        await self.calls.expire(session, seconds, outcome)

    async def _on_call_signal(self, sender: str, raw: object) -> None:
        await self.calls.receive_signal(sender, raw)

    def record_call(self, peer: str, text: str) -> None:
        conv = latest_thread(self.threads, peer) or f"dm:{peer}"
        self.store.add_history(conv, "系统", text)
        self.inbox.put_nowait(Incoming("系统", text, None, "call_note", conv=conv))

    async def send_call_frame(self, frame: bytes) -> None:
        await self._channel.send(frame)

    def _rollback_call_send(self, peer: str, prior: dict[str, Any] | None) -> None:
        self.store.delete_outbox(peer)
        if prior is None:
            self.sessions.pop(peer, None)
            self.pending_x3dh.pop(peer, None)
            return
        state = RatchetState.from_record(prior)
        self.sessions[peer] = state
        self.store.save_session(peer, state)

    async def send_call_signal(
        self,
        peer: str,
        op: str,
        call_id: bytes,
        key: bytes | None = None,
    ) -> None:
        body: dict[str, Any] = {"op": op, "id": call_id.hex(), "ts": int(time.time())}
        if op == "invite":
            if key is None or len(key) != 32:
                raise ProtocolError("通话钥匙无效")
            body["key"] = b64e(key)
        lock = self._peer_locks.setdefault(peer, asyncio.Lock())
        async with lock:
            await self._flush_outbox(peer)
            established = peer in self.sessions
            state = await self._ensure_session_for_send(peer)
            prior = state.to_record() if established else None
            payload = self._stage_envelope(
                peer,
                state,
                {
                    "v": 1,
                    "text": "",
                    "group": None,
                    "kind": "call",
                    "gstate": None,
                    "call": body,
                },
            )
            staged = self.sessions[peer]
            try:
                await self._transmit_outbox(peer, payload)
            except ProtocolError:
                # 等待中继回复时可能已收到新消息，不能退回旧会话。
                if self.sessions.get(peer) is staged:
                    self._rollback_call_send(peer, prior)
                else:
                    self.store.delete_outbox(peer)
                raise

    async def send_voice(
        self,
        wav: bytes,
        *,
        peer: str | None = None,
        group: str | None = None,
        conv: str | None = None,
        local_id: str | None = None,
    ) -> str:
        """语音和文字走同一条棘轮。字节先封成密文分片，钥匙留在信封里。"""
        try:
            pcm, rate = wav_to_pcm(wav)
        except ValueError as exc:
            raise ProtocolError("语音无效") from exc
        length = duration_ms(pcm, rate)
        if length < MIN_VOICE_MS:
            raise ProtocolError("语音太短")
        if length > MAX_VOICE_MS:
            raise ProtocolError("语音最长 3 分钟")
        return await self.send_file(
            data=wav,
            filename="voice.wav",
            mime="audio/wav",
            peer=peer,
            group=group,
            conv=conv,
            local_id=local_id,
            voice={"ms": length, "peaks": peaks_from_pcm(pcm)},
        )

    async def send_file(
        self,
        path: str | None = None,
        *,
        peer: str | None = None,
        group: str | None = None,
        conv: str | None = None,
        caption: str = "",
        local_id: str | None = None,
        data: bytes | None = None,
        filename: str | None = None,
        mime: str | None = None,
        voice: dict | None = None,
    ) -> str:
        """上传一份密文，再给每个收件人发一封带文件钥匙的棘轮信封。"""
        if not isinstance(caption, str) or len(caption) > 2000:
            raise ProtocolError("附件说明过长")
        local_id = local_id or uuid.uuid4().hex
        gstate = None
        thread: str | None = None
        thread_title: str | None = None
        if group:
            state = self.group_history.latest(group)
            if self.username not in state.members:
                raise ProtocolError("你已退出或群聊已解散")
            members = list(state.members)
            recipients = sorted(member for member in members if member != self.username)
            if not recipients:
                raise ProtocolError("群里没有其他成员")
            conv_key = f"group:{group}"
            target_group: str | None = group
            gstate = state.state_hash().hex()
        else:
            dest = peer or self.current_peer
            if conv and conv.startswith("dm:"):
                dest, thread = split_dm_conv(conv)
                thread_title = (self.threads.get(conv) or {}).get("title")
            if not dest:
                raise ProtocolError("先用 /chat 名字 选择对端")
            if dest == self.username:
                raise ProtocolError("不能给自己发文件")
            recipients = [dest]
            conv_key = conv or f"dm:{dest}"
            target_group = None
        record = self.store.load_file_job(local_id)
        if record is None:
            streaming = False
            if self.transfers.stream_supported and media_kind(mime or guess_mime(filename or path or "")) == "video":
                plan = await self.request({"type": "blob_plan", "recipients": recipients}, "blob_plan_ok")
                streaming = plan.get("video_stream_v1") is True
            record = await asyncio.to_thread(
                self.media.new_job,
                streaming=streaming,
                local_id=local_id,
                conv=conv_key,
                group=target_group,
                recipients=recipients,
                caption=caption,
                path=path,
                data=data,
                filename=filename,
                mime=mime,
                voice=voice,
            )
            record["gstate"] = gstate
            record["thread"] = thread
            record["thread_title"] = thread_title
            record["privacy"] = self.privacy_level(conv_key)
        else:
            recipients = list(record["recipients"])
            conv_key = str(record["conv"])
            target_group = record.get("group")
        if target_group and any(
            not self.group_history.includes(target_group, record.get("gstate") or "", dest)
            for dest in recipients
        ):
            raise ProtocolError("群成员已变化，请重新选择文件")
        if record.get("media") or record.get("sealed"):
            blob = str(record["meta"]["id"])
            self.store.save_media_meta(blob, dict(record["meta"]))
        if not record.get("uploaded"):
            self.store.save_file_job(local_id, record)
            await self.transfers.upload(record)
            record["uploaded"] = True
            record.pop("history", None)
        if not record.get("history"):
            record["history"] = self.media.history_body(record)
        self.store.save_file_job(local_id, record)
        self.store.save_message_status(local_id, conv_key, str(record["history"]), "sending")
        if not record.get("logged"):
            self.store.add_history(conv_key, self.username, str(record["history"]))
            record["logged"] = True
            self.store.save_file_job(local_id, record)
        delivered = 0
        try:
            for other in recipients:
                await self._deliver_file_envelope(other, record)
                delivered += 1
        except Exception:
            if target_group:
                self.store.add_history(
                    conv_key,
                    "系统",
                    f"文件仅送达 {delivered}/{len(recipients)} 人，可稍后重试",
                )
            raise
        size = max(int(record["meta"]["size"]), 1)
        self._progress(local_id, size, size)
        return str(record["history"])

    def _new_file_job(self, **options: Any) -> dict[str, Any]:
        # Older CLI callers supplied this flag. Saving is decided at export time.
        options.pop("save_allowed", None)
        return self.media.new_job(**options)

    def open_video_stream(self, file_id: str):
        source = self.transfers.receiving_videos.get(file_id)
        if source is None:
            source = self.media.video_source(file_id)
        return source.reader()

    async def export_video(self, file_id: str, dest: str) -> None:
        await self.media.export_video(file_id, dest)

    async def _deliver_file_envelope(self, peer: str, record: dict[str, Any]) -> None:
        lock = self._peer_locks.setdefault(peer, asyncio.Lock())
        async with lock:
            if peer in (record.get("enveloped") or []):
                await self._flush_outbox(peer)
                return
            await self._flush_outbox(peer)
            state = await self._ensure_session_for_send(peer)
            inner_body: dict[str, Any] = {
                "v": 1,
                "text": record.get("caption") or "",
                "group": record.get("group"),
                "kind": "file",
                "gstate": record.get("gstate"),
                "file": record["meta"],
                "thread": record.get("thread"),
                "thread_title": record.get("thread_title"),
                "privacy": record.get("privacy") or "low",
            }
            if record.get("voice"):
                inner_body["voice"] = record["voice"]
            inner = json.dumps(
                inner_body,
                ensure_ascii=False,
                separators=(",", ":"),
            ).encode("utf-8")
            if len(inner) > 12 * 1024:
                raise ProtocolError("附件说明过长")
            updated = dict(record)
            updated["enveloped"] = list(record.get("enveloped") or []) + [peer]
            payload = self._stage_envelope(
                peer,
                state,
                inner_body,
                file_job=(str(record["local_id"]), updated),
            )
            record["enveloped"] = updated["enveloped"]
            await self._transmit_outbox(peer, payload)

    async def _send_one(
        self,
        peer: str,
        text: str,
        *,
        group: str | None,
        kind: str,
        gstate: str | None = None,
        thread: str | None = None,
        thread_title: str | None = None,
    ) -> dict[str, Any]:
        lock = self._peer_locks.setdefault(peer, asyncio.Lock())
        async with lock:
            await self._flush_outbox(peer)
            state = await self._ensure_session_for_send(peer)
            conv = (
                f"group:{group}"
                if group
                else (f"dm:{peer}#{thread}" if thread else f"dm:{peer}")
            )
            payload = self._stage_envelope(
                peer,
                state,
                {
                    "v": 1,
                    "text": text,
                    "group": group,
                    "kind": kind,
                    "gstate": gstate,
                    "thread": thread,
                    "thread_title": thread_title,
                    "privacy": self.privacy_level(conv),
                },
            )
            await self._transmit_outbox(peer, payload)
            return payload

    async def _on_envelope(self, env: dict[str, Any]) -> None:
        sender = env["from"]
        payload = env["payload"]
        if (
            env.get("to") != self.username or not isinstance(sender, str)
            or not isinstance(payload, dict)
        ):
            return
        group = payload.get("group")
        try:
            text, verified_group, verified_kind, file_meta, extra = await self._decrypt_envelope(
                sender, payload
            )
            group = verified_group
        except ReplayError:
            self._fail(sender, group, "重放拒绝")
            return
        except GCMError:
            self._fail(sender, group, "GCM 失败")
            return
        except X3DHError as exc:
            self._fail(sender, group, str(exc) or "验签失败")
            return
        except RatchetError as exc:
            self._fail(sender, group, exc.kind)
            return
        except Exception as exc:
            self._fail(sender, group, str(exc))
            return
        self.last_error = None
        if verified_kind == "call":
            await self._on_call_signal(sender, extra.get("call"))
            return
        conv, new_thread = self._accept_thread(sender, verified_group, extra)
        if verified_kind == "thread_init":
            if new_thread:
                self.store.add_history(conv, "系统", "对方创建了这个聊天")
            await self.inbox.put(
                Incoming(sender, f"{sender} 开了一个新聊天", None, "presence", conv=conv)
            )
            return
        if verified_kind == "file" and file_meta is not None:
            record = {
                "meta": meta_to_dict(file_meta),
                "sender": sender,
                "group": verified_group,
                "conv": conv,
                "caption": text,
                "logged": False,
                "voice": extra.get("voice"),
            }
            try:
                await self._accept_incoming(record)
            except AttachmentError:
                self._fail(sender, verified_group, "GCM 失败")
            except Exception:
                self._fail(sender, verified_group, "文件下载失败")
            return
        who = "系统" if verified_kind == "group_meta" else sender
        self.store.add_history(conv, who, text)
        await self.inbox.put(Incoming(who, text, group, verified_kind, conv=conv))

    def _fail(self, sender: str, group: str | None, phrase: str) -> None:
        self.last_error = phrase
        conv = f"group:{group}" if group else (f"dm:{sender}" if sender else None)
        if conv:
            self.store.add_history(conv, "系统", phrase)
        self.inbox.put_nowait(Incoming(sender, "", group, "error", phrase))

    async def _resume_files(self) -> None:
        try:
            await self._retry_incoming_files()
        except Exception:
            self.last_error = "文件下载将在下次连接重试"

    async def _retry_incoming_files(self) -> None:
        for _blob_id in self.store.incoming_file_ids():
            # A different chat may have been deleted while the prior file was loading.
            record = self.store.load_incoming_file(_blob_id)
            if record is None:
                continue
            try:
                await self._accept_incoming(record)
            except AttachmentError:
                blob_id = str(record.get("meta", {}).get("id") or _blob_id)
                self.store.delete_incoming_file(blob_id)
                self._fail(str(record.get("sender") or ""), record.get("group"), "GCM 失败")
            except Exception:
                self.last_error = "文件下载将在下次连接重试"

    async def _accept_incoming(self, record: dict[str, Any]) -> None:
        """同一份文件只下载一次。登录补拉和实时信封可能撞在一起。"""
        blob_id = str(record.get("meta", {}).get("id") or "")
        async with self._incoming_lock:
            if blob_id in self._incoming_done:
                return
            self._incoming_done.add(blob_id)
        try:
            await self._finish_incoming(record)
        except Exception:
            async with self._incoming_lock:
                self._incoming_done.discard(blob_id)
            raise

    async def _finish_incoming(self, record: dict[str, Any]) -> None:
        if record.get("discarded"):
            await self._confirm_file(record["meta"]["id"])
            return
        meta = meta_from_dict(record["meta"])
        blob_id = meta.file_id.hex()
        if record.get("logged"):
            await self._confirm_file(blob_id)
            return

        sender, group = str(record["sender"]), record.get("group")
        conv = str(record.get("conv") or (f"group:{group}" if group else f"dm:{sender}"))
        local_id = f"in:{blob_id}"
        voice = read_voice(record.get("voice"), meta.mime)
        media = media_kind(meta.mime) in {"image", "video"} or voice is not None
        rel = f"files/{blob_id}/{meta.name}"
        record["voice"] = voice
        self.store.save_incoming_file(blob_id, record)
        body = self.media.history_body({**record, "media": media, "rel": rel})

        def notify(kind: str, text: str = "", view: dict | None = None) -> None:
            self.inbox.put_nowait(Incoming(sender, text, group, kind, local_id=local_id,
                                          attachment=view, conv=conv))

        pending_view = self.media.view(conv, body, pending=True)
        if pending_view and pending_view.get("media") == "video":
            pending_view["streamable"] = meta.chunks > 1
        notify("file_progress", str(record.get("caption") or ""), pending_view)
        try:
            if media:
                await self._download_to_cache(meta, local_id)
                self.store.save_media_meta(blob_id, meta_to_dict(meta))
            else:
                await self.transfers.download_file(meta, attachment_root(self.store.path) / rel, local_id)
            self.store.record_received_file(blob_id, record, conv, body)
        except Exception as exc:
            if isinstance(exc, AttachmentError):
                self.store.delete_incoming_file(blob_id)
            notify("file_abort")
            raise
        notify("file", display_text(body, self.store.path), self.media.view(conv, body))
        await self._confirm_file(blob_id)

    async def _confirm_file(self, blob_id: str) -> None:
        try:
            await self.request({"type": "blob_done", "id": blob_id}, "blob_done_ok")
        except Exception:
            self.last_error = "文件已收下，服务器清理将在下次重试"
        else:
            self.store.delete_incoming_file(blob_id)

    async def _download_to_cache(self, meta: Any, local_id: str) -> None:
        await self.transfers.download_to_cache(meta, local_id)

    async def _decrypt_envelope(
        self, sender: str, payload: dict[str, Any]
    ) -> tuple[str, str | None, str, Any, dict[str, Any]]:
        ratchet_msg, init = decode_ratchet_payload(payload)
        new_identity = False
        consumed_opk: bytes | None = None
        consumed_pq: bytes | None = None
        handshake_pq: str | None = None
        if sender not in self.sessions:
            if init is None:
                raise X3DHError("没有会话且缺少 X3DH 初始消息")
            ik_sign, ik_dh, server_pq = await self.fetch_user(sender)
            try:
                verify_initial(
                    ik_sign,
                    init.ik_dh_pub,
                    init.ek_pub,
                    init.opk_pub,
                    init.signature,
                    init.ik_pq_pub,
                    init.pq_ek_pub,
                    init.pq_ct,
                )
            except X3DHError:
                self.last_error = "验签失败"
                raise
            if init.ik_dh_pub != ik_dh:
                raise X3DHError("验签失败：身份协商公钥与服务器登记不一致")
            hybrid = (
                init.pq_ct is not None
                and init.ik_pq_pub is not None
                and init.pq_ek_pub is not None
            )
            if self.identity.pq_priv is not None and not hybrid:
                # 本机支持 PQ 却收到不完整或经典的初始消息：拒绝静默降级。
                raise X3DHError("缺少 PQ 握手，已拒绝降级")
            if server_pq is not None and init.ik_pq_pub != server_pq:
                raise X3DHError("验签失败：PQ 公钥与服务器登记不一致")
            opk_priv = None
            if init.opk_pub:
                matching = next(
                    (item for item in self.identity.opks if item.pub == init.opk_pub),
                    None,
                )
                if matching is None:
                    raise X3DHError("本地没有对应的一次性预密钥私钥")
                opk_priv = matching.priv
                consumed_opk = init.opk_pub
            if hybrid:
                if self.identity.pq_priv is None or self.identity.pq_pub is None:
                    raise X3DHError("本机身份没有 PQK 私钥，无法完成混合握手")
                if init.pq_ek_pub is None or init.pq_ct is None:
                    raise X3DHError("混合握手缺少封装公钥")
                match = next(
                    (
                        item
                        for item in self.identity.pq_opks
                        if item.pub == init.pq_ek_pub
                    ),
                    None,
                )
                if match is not None:
                    pq_priv_hs = match.priv
                    consumed_pq = init.pq_ek_pub
                    handshake_pq = "pqopk"
                elif init.pq_ek_pub == self.identity.pq_pub:
                    pq_priv_hs = self.identity.pq_priv
                    handshake_pq = "pqk"
                else:
                    raise X3DHError("本地没有对应的一次性 PQ 预密钥")
                sk = responder_hybrid_secret(
                    self.identity.spk.priv,
                    self.identity.ik_dh_priv,
                    init.ik_dh_pub,
                    init.ek_pub,
                    opk_priv,
                    pq_priv_hs,
                    init.pq_ct,
                    init.pq_ek_pub,
                )
            else:
                sk = responder_secret(
                    self.identity.spk.priv,
                    self.identity.ik_dh_priv,
                    init.ik_dh_pub,
                    init.ek_pub,
                    opk_priv,
                )
            state = init_receiver(
                sk,
                self.identity.spk.priv,
                ratchet_msg.header.dh_pub,
                self.username,
                sender,
                remote_pq_pk=init.ik_pq_pub if hybrid else None,
                pq_ct=ratchet_msg.pq_ct if hybrid else None,
                local_pq_priv=self.identity.pq_priv if hybrid else None,
                handshake_pq=handshake_pq,
            )
            new_identity = True
        else:
            # 路由、内层字段和密文都验证通过并保存后，才替换当前会话。
            state = RatchetState.from_record(self.sessions[sender].to_record())
            if (state.local_user, state.remote_user) != (self.username, sender):
                raise ProtocolError("接收会话与收发双方不一致")
            if state.remote_pq_pk is None and ratchet_msg.pq_ct is not None:
                # 旧会话收到带 PQ 的链：补拉对端 PQK 并固定，完成迁移。
                state.remote_pq_pk = await self._upgrade_pq_key(sender)
                if state.remote_pq_pk is None:
                    raise RatchetError("协议错误", "对端没有 PQK，无法迁移该会话")
        plaintext, mk = decrypt(
            state, ratchet_msg, pq_priv=self.identity.pq_priv
        )
        # 解开后的 MK 立即丢掉。跳过缓存里的那一把已在 decrypt 内弹出。
        del mk
        file_meta = None
        try:
            inner = json.loads(plaintext.decode("utf-8"))
            if not isinstance(inner, dict) or inner.get("v") != 1:
                raise ValueError
            text = inner["text"]
            verified_group = inner.get("group")
            verified_kind = inner.get("kind", "chat")
            verified_gstate = inner.get("gstate")
            if verified_kind not in {"chat", "group_meta", "file", "thread_init", "call"}:
                raise ValueError
            if verified_kind == "thread_init" and verified_group:
                raise ValueError
            if verified_kind == "call" and verified_group:
                raise ValueError
            thread = _thread_token(inner.get("thread"))
            thread_title = inner.get("thread_title")
            if thread_title is not None and not isinstance(thread_title, str):
                raise ValueError
            if isinstance(thread_title, str):
                thread_title = thread_title[:80]
            privacy = inner.get("privacy")
            if privacy not in {None, "low", "high"}:
                privacy = None
            if not isinstance(text, str) or verified_group != payload.get("group"):
                raise ValueError
            if verified_kind != (payload.get("kind") or "chat"):
                raise ValueError
            if verified_group:
                if not verified_gstate or not self.group_history.includes(
                    verified_group, verified_gstate, sender
                ):
                    raise ValueError
            elif verified_gstate:
                raise ValueError
            file_payload = inner.get("file")
            voice = None
            call = None
            if verified_kind == "file":
                if not isinstance(file_payload, dict):
                    raise ValueError
                file_meta = meta_from_dict(file_payload)
                voice = read_voice(inner.get("voice"), file_meta.mime) if "voice" in inner else None
            elif file_payload is not None:
                raise ValueError
            if verified_kind == "call":
                call = parse_call_body(inner.get("call"))
            elif inner.get("call") is not None:
                raise ValueError
        except (
            UnicodeDecodeError,
            json.JSONDecodeError,
            KeyError,
            ValueError,
            AttachmentError,
        ) as exc:
            raise GCMError("GCM 失败：消息语义元数据不一致") from exc
        identity = None
        if new_identity:
            identity = deepcopy(self.identity)
            if consumed_opk is not None:
                identity.take_opk(consumed_opk)
            if consumed_pq is not None:
                identity.take_pq_opk(consumed_pq)
        self.store.save_session(sender, state, identity=identity)
        self.sessions[sender] = state
        if identity is not None:
            self.identity = identity
        if new_identity and (
            self.identity.needs_refill() or self.identity.needs_pq_refill()
        ):
            created = (
                self.identity.refill_opks() if self.identity.needs_refill() else []
            )
            created_pq = (
                self.identity.refill_pq_opks() if self.identity.needs_pq_refill() else []
            )
            if created or created_pq:
                self.store.save_identity(self.identity)
                try:
                    await self._push_prekeys(created, created_pq)
                except Exception:
                    # 明文已经认证成功且状态已提交；补池失败不能把消息伪装成解密失败。
                    self.last_error = "预密钥补充将在下次登录重试"
        return text, verified_group, verified_kind, file_meta, {
            "thread": thread,
            "thread_title": thread_title,
            "privacy": privacy,
            "voice": voice,
            "call": call,
        }

    def _apply_social(self, msg: dict[str, Any]) -> None:
        previous = self.friend_names()
        self.friends = list(msg.get("friends") or [])
        self.incoming_requests = list(msg.get("incoming") or [])
        self.outgoing_requests = list(msg.get("outgoing") or [])
        self.blocked_users = list(msg.get("blocked") or [])
        self.rejected_requests = list(msg.get("rejected") or [])
        current = self.friend_names()
        if previous != current:
            self.feed.friends_changed(current)

    def friend_names(self) -> set[str]:
        return {str(item.get("username")) for item in self.friends}

    async def refresh_social(self) -> None:
        await self._friend_state("friend_list")
        profile = await self.request({"type": "profile_get"}, "profile")
        self.profile = await self._own_profile(profile)
        privacy = await self.request({"type": "privacy_get"}, "privacy")
        self.privacy = dict(privacy.get("privacy") or {})
        if self.feed.visible:
            await self.refresh_moments()

    def show_moments(self, visible: bool) -> None:
        self.feed.show(visible)

    async def refresh_moments(self) -> None:
        await self.feed.refresh()

    async def _friend_state(self, action: str, **payload: Any) -> dict[str, Any]:
        state = await self.request({"type": action, **payload}, "friend_state")
        self._apply_social(state)
        return state

    async def friend_request(self, username: str, greeting: str = "") -> dict[str, Any]:
        return await self._friend_state("friend_request", to=username, greeting=greeting)

    async def friend_respond(self, username: str, accept: bool) -> dict[str, Any]:
        return await self._friend_state("friend_respond", username=username, accept=bool(accept))

    async def friend_remove(self, username: str) -> dict[str, Any]:
        return await self._friend_state("friend_remove", username=username)

    async def friend_block(self, username: str) -> dict[str, Any]:
        return await self._friend_state("friend_block", username=username)

    async def search_users(self, query: str) -> dict[str, Any]:
        return await self.request({"type": "user_search", "query": query}, "user_search")

    async def fetch_portrait(self, username: str, version: str) -> str:
        """Only retrieve a current portrait. Stale results must not outlive a friendship."""
        def allowed() -> bool:
            return username == self.username or any(
                card.get("username") == username and card.get("avatar_ref") == version
                for card in self.friends
            )
        if len(version) != 64 or not allowed():
            return ""
        reply = await self.request(
            {"type": "profile_get", "username": username, "avatar_ref": version},
            "profile", timeout=8,
        )
        if not allowed() or reply.get("avatar_ref") != version or not reply.get("avatar_hd"):
            return ""
        photo = clean_portrait(reply["avatar_hd"])
        return photo if portrait_id(photo) == version else ""

    async def _own_profile(self, reply: dict[str, Any], selected: str | None = None) -> dict[str, Any]:
        profile = dict(reply.get("profile") or {})
        if not profile:
            return {}
        thumb = str(profile.get("avatar") or "")
        version = str(profile.get("avatar_ref") or "")
        profile["avatar_hd_supported"] = reply.get("avatar_hd_supported") is True
        profile.pop("avatar_hd", None)
        if not thumb.startswith("jpeg:"):
            if self.profile.get("avatar_hd") or selected is not None:
                self.store.save_own_portrait(self.username, thumb, "")
            return profile
        photo = selected or self.store.load_own_portrait(self.username, thumb)
        cached = photo
        if version and (not photo or portrait_id(photo) != version):
            try:
                photo = await self.fetch_portrait(self.username, version)
            except (ProtocolError, TimeoutError, OSError, ConnectionClosed):
                # An optional photo download must not prevent logging in.
                photo = ""
        if photo:
            profile["avatar_hd"] = photo
            if selected or photo != cached:
                self.store.save_own_portrait(self.username, thumb, photo)
        return profile

    async def profile_set(self, display_name: str, bio: str, avatar: str,
                          *, avatar_hd: str | None = None) -> dict[str, Any]:
        request = {"type": "profile_set", "display_name": display_name, "bio": bio, "avatar": avatar}
        if avatar_hd is not None:
            avatar_hd = clean_portrait(avatar_hd)
            if not avatar.startswith("jpeg:"):
                raise ProtocolError("高清头像需要配套的缩略图")
            # Older servers receive the original, small profile_set unchanged.
            if self.profile.get("avatar_hd_supported"):
                request["avatar_hd"] = avatar_hd
        result = await self.request(request, "profile")
        if avatar_hd is not None and (result.get("profile") or {}).get("avatar") != avatar:
            raise ProtocolError("头像未同步，请重新保存")
        self.profile = await self._own_profile(result, selected=avatar_hd)
        return self.profile

    async def privacy_set(
        self,
        *,
        require_approval: bool,
        moments_visibility: str,
        show_online: bool,
        searchable: bool,
    ) -> dict[str, Any]:
        result = await self.request(
            {
                "type": "privacy_set",
                "require_approval": bool(require_approval),
                "moments_visibility": moments_visibility,
                "show_online": bool(show_online),
                "searchable": bool(searchable),
            },
            "privacy",
        )
        self.privacy = dict(result.get("privacy") or {})
        return self.privacy

    async def moment_post(
        self, body: str, image: str = "", visibility: str = "friends"
    ) -> dict[str, Any]:
        return await self.feed.change("moment_post", body=body, image=image, visibility=visibility)

    async def moment_delete(self, moment_id: str) -> None:
        await self.feed.change("moment_delete", id=moment_id)

    async def moment_like(self, moment_id: str) -> None:
        await self.feed.change("moment_like", id=moment_id)

    async def moment_comment(self, moment_id: str, body: str) -> None:
        await self.feed.change("moment_comment", id=moment_id, body=body)

    async def list_users(self) -> dict[str, Any]:
        return await self.request({"type": "list_users"}, "users")

    async def _apply_group_invites(self, msg: dict[str, Any], *,
                                   sent: tuple[str, list[str]] | None = None,
                                   approved: InviteKey | None = None) -> None:
        self._approval_supported = msg.get("approval_version") == 2
        if not self._approval_supported:
            # An older service lets members admit one another. Never use that path.
            self.last_error = "群聊服务需要升级，暂时无法处理入群邀请"
            return
        confirm = self._approvals.reconcile(msg, sent=sent, approved=approved)
        self.group_incoming = list(msg.get("incoming") or [])
        self.group_outgoing = list(msg.get("outgoing") or [])
        self.group_requests = [*(msg.get("requests") or []), *confirm]
        self.group_joining = list(msg.get("joining") or [])
        for key in sorted(self._approvals.ready):
            await self._complete_join(key)

    async def _require_group_approval(self) -> None:
        if self._approval_supported is None:
            await self.refresh_group_invites()
        if not self._approval_supported:
            raise ProtocolError("请先升级群聊服务，当前版本不支持群主与被邀请人分别确认")

    async def _pending_invite(self, group: str, target: str, invite_id: str | None) -> dict[str, Any]:
        """The terminal can act immediately after creation, before the push arrives."""
        await self._require_group_approval()
        for attempt in range(2):
            items = self.group_incoming if target == self.username else self.group_requests
            item = find_invite(items, group, target, invite_id)
            if item:
                return item
            if not attempt:
                await self.refresh_group_invites()
        if target == self.username:
            raise ProtocolError("没有待处理的群邀请")
        raise ProtocolError("只有群主能处理当前待审批的入群申请")

    async def _refresh_group_invites_quietly(self) -> None:
        try:
            await self.refresh_group_invites()
        except Exception:
            self.last_error = "群邀请刷新失败"

    async def refresh_group_invites(self) -> None:
        state = await self.request({"type": "group_invite_sync"}, "group_invites")
        await self._apply_group_invites(state)

    async def _complete_join(self, key: InviteKey) -> None:
        """Serialize roster changes and recheck that this exact round still has consent."""
        group, username, invite_id = key
        lock = self._group_locks.setdefault(group, asyncio.Lock())
        async with lock:
            if key not in self._approvals.ready:
                return
            try:
                if group not in self.group_chain:
                    await self.sync_group(group)
                if username not in self.groups.get(group, []):
                    await self.add_group_member(group, username, invite_id=invite_id)
                self._approvals.finish(key)
            except ProtocolError as exc:
                self.last_error = str(exc)
                await self.inbox.put(Incoming("", "", group, "sys", str(exc)))

    def _accept_thread(
        self, sender: str, group: str | None, extra: dict[str, Any]
    ) -> tuple[str, bool]:
        thread = extra.get("thread") if not group else None
        privacy = extra.get("privacy")
        new_thread = False
        if isinstance(thread, str) and thread:
            conv = f"dm:{sender}#{thread}"
            if conv not in self.threads:
                new_thread = True
                count = sum(1 for item in self.threads.values() if item.get("peer") == sender)
                title = sender if count == 0 else f"{sender} · {count + 1}"
                self.threads[conv] = {
                    "peer": sender,
                    "tid": thread,
                    "title": title,
                    "created": time.time(),
                }
                self.store.save_thread(conv, sender, thread, title)
        else:
            conv = f"group:{group}" if group else f"dm:{sender}"
        if privacy in {"low", "high"}:
            self.store.set_conversation_privacy(conv, privacy)
        return conv, new_thread

    def privacy_level(self, conv: str) -> str:
        return self.media.privacy_level(conv)

    def create_thread(self, peer: str, level: str = "low", title: str = "") -> str:
        """同一个好友可以有多条聊天，每条聊天自己的私密等级。"""
        count = sum(1 for item in self.threads.values() if item.get("peer") == peer)
        tid = uuid.uuid4().hex[:8]
        conv = f"dm:{peer}#{tid}"
        name = (title or "").strip() or (peer if count == 0 else f"{peer} · {count + 1}")
        self.threads[conv] = {
            "peer": peer,
            "tid": tid,
            "title": name,
            "created": time.time(),
        }
        self.store.save_thread(conv, peer, tid, name)
        self.store.set_conversation_privacy(conv, level if level in {"low", "high"} else "low")
        self.store.add_history(conv, "系统", "聊天已创建")
        return conv

    async def announce_thread(self, conv: str) -> None:
        """新聊天用棘轮通知对方，对方不发言也能在列表里看到。"""
        peer, tid = split_dm_conv(conv)
        info = self.threads.get(conv) or {}
        if not peer or not tid or not info:
            raise ProtocolError("聊天线程无效")
        await self._send_one(
            peer,
            "",
            group=None,
            kind="thread_init",
            gstate=None,
            thread=tid,
            thread_title=str(info.get("title") or peer),
        )

    def media_save_allowed(self, conv: str, mime: str) -> bool:
        return self.media.media_save_allowed(conv, mime)

    _media_save_allowed = media_save_allowed
    _privacy_level = privacy_level

    def media_plaintext(self, blob_id: str) -> bytes:
        return self.media.media_plaintext(blob_id)

    def save_attachment(self, conv: str, body: str, dest_path: str,
                        blob_id: str | None = None, mime: str | None = None) -> str:
        return self.media.save_attachment(conv, body, dest_path, blob_id, mime)

    async def create_group(self, name: str, members: list[str]) -> None:
        await self._require_group_approval()
        invites = [member for member in dict.fromkeys(members) if member and member != self.username]
        state = build_genesis_state(
            self.identity.ik_sign_priv, name, self.username, [self.username]
        )
        await self.request(
            {
                "type": "group_create",
                "group": name,
                "invites": invites,
                "state": encode_group_state(state),
            },
            "group_update",
        )
        self.group_history.commit([state])
        self.current_group = name
        self.current_peer = None
        notice = f"你创建了群 {name}"
        if invites:
            notice += f"，已邀请 {'、'.join(invites)}，等待同意"
        self.store.add_history(f"group:{name}", "系统", notice)
        result = await self.request({"type": "group_invite_sync"}, "group_invites")
        await self._apply_group_invites(result, sent=(name, invites))

    def delete_chat(self, conv: str) -> None:
        self.store.delete_chat(conv, active_downloads=self._incoming_done)

    async def rename_group(self, name: str, title: str) -> None:
        async with self._group_locks.setdefault(name, asyncio.Lock()):
            chain = self.group_chain.get(name)
            if name not in self.groups or not chain or chain[0].signer != self.username:
                raise ProtocolError("只有群主可以修改群名")
            await self.sync_group(name)
            if name not in self.groups:
                raise ProtocolError("群聊已解散")
            version = self.group_history.title_version(name) + 1
            record = sign_group_title(self.identity.ik_sign_priv, chain[0], title.strip(), version)
            result = await self.request(
                {"type": "group_rename", "group": name, "record": record}, "group_renamed"
            )
            if result.get("group") != name or result.get("record") != record:
                raise ProtocolError("群名回执不一致，请重新同步")
            await self._receive_title(name, record)

    async def exit_group(self, name: str, *, dissolve: bool) -> None:
        async with self._group_locks.setdefault(name, asyncio.Lock()):
            previous = self.group_history.latest(name)
            owner = self.group_chain[name][0].signer
            try:
                state = build_exit_state(
                    self.identity.ik_sign_priv, previous, self.username, owner, dissolve=dissolve
                )
            except GroupStateError as exc:
                raise ProtocolError(str(exc)) from exc
            encoded = encode_group_state(state)
            result = await self.request({
                "type": "group_dissolve" if dissolve else "group_leave",
                "group": name, "state": encoded,
            }, "group_update")
            if result.get("group") != name or result.get("state") != encoded:
                raise ProtocolError("群状态回执不一致，请重新同步")
            self.group_history.commit([state])
        await self._refresh_group_invites_quietly()

    async def invite_group_member(self, name: str, member: str) -> str:
        await self._require_group_approval()
        result = await self.request(
            {"type": "group_invite", "group": name, "username": member},
            "group_invites",
        )
        await self._apply_group_invites(result, sent=(name, [member]))
        owner = self.group_chain.get(name)
        waiting = "等待对方同意" if owner and owner[0].signer == self.username else "等待群主和对方同意"
        return f"已邀请 {member}，{waiting}"

    async def respond_group(self, name: str, accept: bool, *, invite_id: str | None = None) -> str:
        item = await self._pending_invite(name, self.username, invite_id)
        result = await self.request(
            {"type": "group_respond", "group": name, "accept": accept, "invite_id": item["invite_id"]},
            "group_invites",
        )
        await self._apply_group_invites(result)
        if not accept:
            return "已拒绝群邀请"
        if any(i["group"] == name and not i["owner_approved"] for i in self.group_joining):
            return "已同意邀请，等待群主审批"
        return "已同意邀请，正在同步群名单"

    async def request_group(self, name: str) -> None:
        await self._require_group_approval()
        result = await self.request(
            {"type": "group_join_request", "group": name},
            "group_invites",
        )
        await self._apply_group_invites(result)

    async def approve_group(self, name: str, member: str, accept: bool, *, invite_id: str | None = None) -> str:
        item = await self._pending_invite(name, member, invite_id)
        if item.get("owner") != self.username or member == self.username:
            raise ProtocolError("只有群主能审批入群")
        if item.get("confirm") and accept is True:
            # The server has both decisions but this device lacks the original signing job.
            result = await self.request({"type": "group_invite_sync"}, "group_invites")
        else:
            result = await self.request(
                {"type": "group_approve", "group": name, "username": member,
                 "invite_id": item["invite_id"], "accept": accept},
                "group_invites",
            )
        await self._apply_group_invites(result, approved=invite_key(item) if accept is True else None)
        if not accept:
            return "已拒绝入群"
        if member in self.groups.get(name, []):
            return f"{member} 已加入群聊"
        if any(i["invite_id"] == item["invite_id"] for i in self.group_outgoing):
            return "群主已同意，等待被邀请人确认"
        return "请查看最新群名单"

    async def search_groups(self, query: str) -> dict[str, Any]:
        return await self.request({"type": "group_search", "query": query}, "group_search")

    async def add_group_member(self, name: str, member: str, *, invite_id: str = "") -> None:
        if (name, member, invite_id) not in self._approvals.ready:
            raise ProtocolError("需要群主和被邀请人都同意才能入群")
        previous = self.group_history.latest(name)
        if self.group_chain[name][0].signer != self.username:
            raise ProtocolError("只有群主能签署新名单")
        state = build_add_state(
            self.identity.ik_sign_priv, previous, member, self.username
        )
        await self.request(
            {
                "type": "group_add",
                "invite_id": invite_id,
                "group": name,
                "member": member,
                "state": encode_group_state(state),
            },
            "group_update",
        )
        members = list(state.members)
        self.group_history.commit([state])
        notice = f"{self.username} 将 {member} 加入 {name}"
        self.store.add_history(f"group:{name}", "系统", notice)
        gstate = state.state_hash().hex()
        for other in members:
            if other == self.username:
                continue
            await self._send_one(
                other, notice, group=name, kind="group_meta", gstate=gstate
            )

    async def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self.connected = False
        try:
            if self.feed.task is not None:
                self._tasks.append(self.feed.task)
            for task in self._tasks:
                task.cancel()
            await asyncio.gather(*self._tasks, return_exceptions=True)
            self._tasks.clear()
            await self.calls.close()
            self.moments.clear()
            self.persist()
        finally:
            try:
                if self.ws is not None:
                    await self.ws.close()
            finally:
                self._channel.ws = None
                self.store.close()
