"""Desktop use cases. Explicit commands keep UI input away from arbitrary engine methods."""

from __future__ import annotations

from dataclasses import dataclass
from functools import partial
from typing import Any

from src.client_core.conversations import send_target
from src.client_core.engine import ChatEngine
from src.shared.wire import ProtocolError, fingerprint
from src.voice import wav_to_pcm

SEND_ACTIONS = frozenset({"send", "send_voice", "send_file"})


@dataclass(frozen=True, slots=True)
class Result:
    value: Any = ""
    refresh: bool = False


async def send_message(engine: ChatEngine, action: str, data: dict[str, Any]) -> str | None:
    """All message types share one target resolution and one persistent status transition."""
    local_id, conv = str(data["local_id"]), str(data["conv"])
    target = send_target(conv)
    if action == "send":
        label = str(data["text"])
        send = partial(engine.send_text, label, **target)
    elif action == "send_file":
        caption = str(data.get("caption") or "")
        label = caption or str(data.get("name") or "文件")
        send = partial(
            engine.send_file, data.get("path") or None, caption=caption, local_id=local_id,
            filename=data.get("name") or None, mime=data.get("mime") or None, **target,
        )
    elif action == "send_voice":
        wav = data.get("wav")
        if not isinstance(wav, (bytes, bytearray)) or not wav:
            raise ValueError("语音无效")
        label = "语音"
        send = partial(engine.send_voice, bytes(wav), local_id=local_id, **target)
    else:
        raise ValueError("无效的发送操作")

    engine.store.save_message_status(local_id, conv, label, "sending")
    try:
        body = await send()
    except Exception:
        engine.store.update_message_status(local_id, "failed")
        raise
    return body if isinstance(body, str) else None


async def _create_thread(engine: ChatEngine, data: dict[str, Any]) -> Result:
    username = str(data["username"])
    await engine.fetch_user(username)
    conv = engine.create_thread(username, str(data.get("level") or "low"))
    note = "新聊天已创建，对方也会在列表里看到"
    try:
        await engine.announce_thread(conv)
    except Exception:
        engine.last_error = "聊天已创建，通知将在下次连接重试"
        note = "聊天已在本机创建。通知对方会在下次连上时重试"
    return Result({"conv": conv, "note": note}, refresh=True)


async def perform(engine: ChatEngine, action: str, data: dict[str, Any]) -> Result:
    """An action returns its result first, followed by a new snapshot only if required."""
    match action:
        case "call_invite" | "call_accept" | "call_reject" | "call_hangup":
            if action == "call_invite":
                await engine.call_invite(str(data["peer"]))
            elif action == "call_accept":
                await engine.call_accept()
            elif action == "call_reject":
                await engine.call_reject()
            else:
                await engine.call_hangup()
            return Result(engine.call_view())
        case "open_chat":
            name = str(data["username"])
            await engine.fetch_user(name)
            return Result(name, refresh=True)
        case "create_thread":
            return await _create_thread(engine, data)
        case "fingerprint":
            name = str(data["username"])
            key = engine.identity.ik_sign_pub if name == engine.username else (await engine.fetch_user(name))[0]
            return Result({"username": name, "fingerprint": fingerprint(key)})
        case "users":
            return Result(await engine.list_users())
        case "refresh_social":
            await engine.refresh_social()
            return Result(refresh=True)
        case "friend_request" | "friend_respond" | "friend_remove" | "friend_block":
            name = str(data["username"])
            if action == "friend_request":
                await engine.friend_request(name, str(data.get("greeting") or ""))
            elif action == "friend_respond":
                await engine.friend_respond(name, bool(data.get("accept")))
            elif action == "friend_remove":
                await engine.friend_remove(name)
            else:
                await engine.friend_block(name)
            return Result(name, refresh=True)
        case "search_users" | "search_groups":
            query = str(data.get("query") or "")
            search = engine.search_users if action == "search_users" else engine.search_groups
            return Result({**await search(query), "query": query})
        case "rename_group":
            await engine.rename_group(str(data["group"]), str(data["title"]))
            return Result("群名已修改", refresh=True)
        case "delete_chat":
            conv = str(data["conv"])
            engine.delete_chat(conv)
            return Result({"conv": conv, "note": "已删除本机聊天记录"}, refresh=True)
        case "leave_group" | "dissolve_group":
            name = str(data["group"])
            dissolve = action == "dissolve_group"
            await engine.exit_group(name, dissolve=dissolve)
            return Result("已解散群聊" if dissolve else "已退出群聊", refresh=True)
        case "create_group":
            name = str(data["name"])
            await engine.create_group(name, list(data.get("members", [])))
            return Result(name, refresh=True)
        case "group_invite":
            message = await engine.invite_group_member(str(data["group"]), str(data["username"]))
            return Result(message, refresh=True)
        case "group_join":
            await engine.request_group(str(data["group"]))
            return Result("已申请加入，等待群主审批", refresh=True)
        case "group_respond" | "group_approve" | "group_deny":
            group = str(data["group"])
            invite_id = data.get("invite_id")
            accept = False if action == "group_deny" else data.get("accept")
            if not isinstance(invite_id, str) or not invite_id or type(accept) is not bool:
                raise ProtocolError("邀请信息不完整，请更新服务并刷新邀请")
            if action == "group_respond":
                message = await engine.respond_group(group, accept, invite_id=invite_id)
            else:
                message = await engine.approve_group(group, str(data["username"]), accept, invite_id=invite_id)
            return Result(message, refresh=True)
        case "profile_set":
            saved = await engine.profile_set(
                str(data.get("display_name") or ""), str(data.get("bio") or ""),
                str(data.get("avatar") or ""), avatar_hd=data.get("avatar_hd"),
            )
            return Result(saved, refresh=True)
        case "privacy_set":
            saved = await engine.privacy_set(
                require_approval=bool(data.get("require_approval", True)),
                moments_visibility=str(data.get("moments_visibility") or "friends"),
                show_online=bool(data.get("show_online", True)), searchable=bool(data.get("searchable", True)),
            )
            return Result(saved, refresh=True)
        case "moment_post":
            await engine.moment_post(
                str(data.get("body") or ""), str(data.get("image") or ""), str(data.get("visibility") or "friends"),
            )
            return Result(refresh=True)
        case "moment_delete" | "moment_like" | "moment_comment":
            post = str(data["id"])
            if action == "moment_delete":
                await engine.moment_delete(post)
            elif action == "moment_like":
                await engine.moment_like(post)
            else:
                await engine.moment_comment(post, str(data.get("body") or ""))
            return Result(post, refresh=True)
        case "save_attachment":
            return Result(engine.save_attachment(
                str(data.get("conv") or ""), str(data.get("body") or ""), str(data.get("dest") or ""),
                blob_id=str(data.get("id") or "") or None, mime=str(data.get("mime") or "") or None,
            ))
        case "open_image" | "open_voice":
            file_id = str(data.get("id") or "")
            raw = engine.media_plaintext(file_id)
            if action == "open_image":
                return Result({"title": str(data.get("title") or "图片"), "data": raw})
            pcm, rate = wav_to_pcm(raw)
            return Result({"pcm": pcm, "rate": rate, "id": file_id, "token": str(data.get("token") or "")})
        case "open_video_stream":
            file_id = str(data.get("file_id") or "")
            return Result({"stream": engine.open_video_stream(file_id), "file_id": file_id,
                           "title": str(data.get("title") or "视频")})
        case "export_video":
            await engine.export_video(str(data.get("file_id") or ""), str(data.get("dest") or ""))
            return Result("加密副本已保存")
        case _:
            raise ValueError(f"未知操作：{action}")
