"""好友申请、资料、隐私和朋友圈的服务器入口。

聊天信封仍由 ChatServer.on_envelope 转发。这里只处理社交状态。
朋友圈正文存在服务器上，点赞和评论才能对所有好友一致；
这和单聊的端到端加密不是同一层。
"""

from __future__ import annotations

import time
import uuid
from typing import Any

from src.backend.accounts import AccountService
from src.shared.wire import ProtocolError, dumps, validate_username
from src.social import (
    THREE_DAYS,
    clean_account_visibility,
    clean_avatar,
    clean_portrait,
    clean_bio,
    clean_comment,
    clean_display_name,
    clean_greeting,
    clean_moment_body,
    clean_moment_image,
    clean_post_visibility,
)


def _card(server: AccountService, username: str, *, friend: bool = False) -> dict[str, Any]:
    profile = server.store.get_profile(username)
    privacy = server.store.get_privacy(username)
    online = username in server.online and privacy["show_online"]
    return {
        "username": username,
        "display_name": profile["display_name"],
        "bio": profile["bio"],
        "avatar": profile["avatar"],
        **({"avatar_ref": profile["avatar_ref"]} if friend and profile.get("avatar_ref") else {}),
        "online": online,
    }


def friend_state(server: AccountService, username: str) -> dict[str, Any]:
    friends: list[dict[str, Any]] = []
    incoming: list[dict[str, Any]] = []
    outgoing: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for rel in server.store.relations_of(username):
        item = _card(server, rel["username"], friend=rel["status"] == "accepted")
        item["greeting"] = rel["greeting"]
        status = rel["status"]
        if status == "accepted":
            friends.append(item)
        elif status == "pending" and rel["requested_by"] == rel["username"]:
            incoming.append(item)
        elif status == "pending" and rel["requested_by"] == username:
            outgoing.append(item)
        elif status == "blocked" and rel["requested_by"] == username:
            blocked.append(item)
        elif status == "rejected" and rel["requested_by"] == username:
            rejected.append(item)
    friends.sort(key=lambda item: item["username"])
    rejected.sort(key=lambda item: item["username"])
    return {
        "type": "friend_state",
        "friends": friends,
        "incoming": incoming,
        "outgoing": outgoing,
        "blocked": blocked,
        "rejected": rejected,
    }


async def push_social(server: AccountService, username: str) -> None:
    sock = server.online.get(username)
    if sock is None:
        return
    state = friend_state(server, username)
    state["type"] = "social_update"
    try:
        await sock.send(dumps(state))
    except Exception:
        pass


def _can_see_moment(server: AccountService, viewer: str, moment: dict[str, Any], now: float | None = None) -> bool:
    if moment["deleted"]:
        return False
    author = moment["author"]
    if viewer == author:
        return True
    if moment["visibility"] != "friends":
        return False
    if not server.store.are_friends(viewer, author):
        return False
    privacy = server.store.get_privacy(author)
    visibility = privacy["moments_visibility"]
    if visibility == "none":
        return False
    if visibility == "three_days":
        current = time.time() if now is None else now
        if current - float(moment["created"]) > THREE_DAYS:
            return False
    return True


def _public_moment(
    server: AccountService, viewer: str, moment: dict[str, Any], *, include_image: bool,
    profiles: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    # Scope profile reuse to one response. Never cache access decisions.
    cache = {} if profiles is None else profiles

    def profile_for(name: str) -> dict[str, Any]:
        if name not in cache:
            cache[name] = server.store.get_profile(name)
        return cache[name]

    profile = profile_for(moment["author"])
    likes = server.store.moment_likes(moment["id"])
    comments = []
    for comment in server.store.moment_comments(moment["id"]):
        author_profile = profile_for(comment["author"])
        comments.append(
            {
                "id": comment["id"],
                "author": comment["author"],
                "display_name": author_profile["display_name"],
                "body": comment["body"],
                "created": comment["created"],
            }
        )
    image = moment["image"] if include_image else ""
    return {
        "id": moment["id"],
        "author": moment["author"],
        "display_name": profile["display_name"],
        "avatar": profile["avatar"],
        "body": moment["body"],
        "has_image": bool(moment.get("has_image", moment.get("image"))),
        "image": image,
        "visibility": moment["visibility"],
        "created": moment["created"],
        "likes": likes,
        "liked": viewer in likes,
        "comments": comments,
        "mine": viewer == moment["author"],
    }


def _require_visible(
    server: AccountService, viewer: str, moment_id: str, *, include_image: bool = False
) -> dict[str, Any]:
    moment = server.store.get_moment_row(moment_id, include_image=include_image)
    if moment is None or not _can_see_moment(server, viewer, moment):
        raise ProtocolError("看不到这条朋友圈")
    return moment


async def _notify_moment(server: AccountService, author: str, *, actor: str) -> None:
    targets = set(server.store.friend_names(author))
    targets.add(author)
    # The initiating client already refreshes on moment_ok.
    targets.discard(actor)
    for username in targets:
        sock = server.online.get(username)
        if sock is None:
            continue
        try:
            await sock.send(dumps({"type": "moment_update"}))
        except Exception:
            pass


async def on_profile_get(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    target = msg.get("username") or username
    validate_username(target)
    if not server.store.user_exists(target):
        raise ProtocolError("用户不存在")
    permitted = target == username or server.store.are_friends(username, target)
    if "avatar_ref" in msg:
        version = msg["avatar_ref"]
        # Re-check the current relationship for every fetch, including cached references.
        if not permitted or not isinstance(version, str) or len(version) != 64:
            raise ProtocolError("无法读取高清头像")
        photo = server.store.get_portrait(target, version)
        await ws.send(dumps({"type": "profile", "avatar_hd": photo, "avatar_ref": version}))
        return
    if not permitted:
        privacy = server.store.get_privacy(target)
        if not privacy["searchable"]:
            raise ProtocolError("对方不允许被搜索")
    profile = server.store.get_profile(target)
    if not permitted:
        profile.pop("avatar_ref", None)
    await ws.send(dumps({"type": "profile", "profile": profile, "avatar_hd_supported": True}))


async def on_profile_set(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    display_name = clean_display_name(msg.get("display_name"), username)
    bio = clean_bio(msg.get("bio"))
    avatar = clean_avatar(msg.get("avatar"))
    portrait = clean_portrait(msg["avatar_hd"]) if "avatar_hd" in msg else None
    if portrait and not avatar.startswith("jpeg:"):
        raise ProtocolError("高清头像需要配套的缩略图")
    profile = server.store.set_profile(username, display_name, bio, avatar, portrait=portrait)
    await ws.send(dumps({"type": "profile", "profile": profile, "avatar_hd_supported": True}))
    await push_social(server, username)
    for friend in server.store.friend_names(username):
        await push_social(server, friend)


async def on_privacy_get(server: AccountService, ws: Any, username: str, _msg: dict[str, Any]) -> None:
    await ws.send(dumps({"type": "privacy", "privacy": server.store.get_privacy(username)}))


async def on_privacy_set(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    visibility = clean_account_visibility(msg.get("moments_visibility"))
    previous = server.store.get_privacy(username)["moments_visibility"]
    privacy = server.store.set_privacy(
        username,
        require_approval=bool(msg.get("require_approval", True)),
        moments_visibility=visibility,
        show_online=bool(msg.get("show_online", True)),
        searchable=bool(msg.get("searchable", True)),
    )
    await ws.send(dumps({"type": "privacy", "privacy": privacy}))
    if visibility != previous:
        await _notify_moment(server, username, actor=username)
    await server.broadcast_presence()


async def on_friend_list(server: AccountService, ws: Any, username: str, _msg: dict[str, Any]) -> None:
    await ws.send(dumps(friend_state(server, username)))


async def on_user_search(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    query = str(msg.get("query") or "").strip()
    if len(query) > 20:
        raise ProtocolError("搜索太长")
    users = []
    for name in server.store.directory_for(username, query)[:30]:
        card = _card(server, name)
        rel = server.store.relation(username, name)
        if rel is None:
            card["relation"] = "none"
        elif rel["status"] == "accepted":
            card["relation"] = "friend"
        elif rel["status"] == "blocked":
            card["relation"] = "blocked" if rel["requested_by"] == username else "unavailable"
        elif rel["requested_by"] == username:
            card["relation"] = "outgoing"
        else:
            card["relation"] = "incoming"
        users.append(card)
    await ws.send(dumps({"type": "user_search", "users": users}))


async def on_friend_request(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    target = str(msg.get("to") or "")
    validate_username(target)
    greeting = clean_greeting(msg.get("greeting"))
    if target == username:
        raise ProtocolError("不能添加自己")
    if not server.store.user_exists(target):
        raise ProtocolError("用户不存在")
    rel = server.store.relation(username, target)
    if rel and rel["status"] == "blocked":
        if rel["requested_by"] == username:
            raise ProtocolError("你已拉黑对方，先取消拉黑")
        raise ProtocolError("无法向对方发送好友申请")
    if rel and rel["status"] == "accepted":
        raise ProtocolError("你们已经是好友")
    if rel and rel["status"] == "pending" and rel["requested_by"] == username:
        raise ProtocolError("好友申请已发送，等待对方同意")
    if rel and rel["status"] == "pending" and rel["requested_by"] == target:
        server.store.save_relation(
            username, target, status="accepted", requested_by=target, greeting=rel["greeting"]
        )
    else:
        privacy = server.store.get_privacy(target)
        if not privacy["require_approval"]:
            server.store.save_relation(
                username, target, status="accepted", requested_by=username, greeting=greeting
            )
        else:
            server.store.save_relation(
                username, target, status="pending", requested_by=username, greeting=greeting
            )
    await ws.send(dumps(friend_state(server, username)))
    await push_social(server, target)


async def on_friend_respond(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    target = str(msg.get("username") or "")
    validate_username(target)
    rel = server.store.relation(username, target)
    if rel is None or rel["status"] != "pending" or rel["requested_by"] != target:
        raise ProtocolError("没有待处理的好友申请")
    if bool(msg.get("accept")):
        server.store.save_relation(
            username,
            target,
            status="accepted",
            requested_by=rel["requested_by"],
            greeting=rel["greeting"],
        )
    else:
        server.store.save_relation(
            username,
            target,
            status="rejected",
            requested_by=rel["requested_by"],
            greeting=rel["greeting"],
        )
    await ws.send(dumps(friend_state(server, username)))
    await push_social(server, target)


async def on_friend_remove(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    target = str(msg.get("username") or "")
    validate_username(target)
    rel = server.store.relation(username, target)
    if rel and rel["status"] == "blocked" and rel["requested_by"] != username:
        raise ProtocolError("无法解除对方的拉黑")
    if rel:
        server.store.delete_relation(username, target)
    await ws.send(dumps(friend_state(server, username)))
    await push_social(server, target)


async def on_friend_block(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    target = str(msg.get("username") or "")
    validate_username(target)
    server.store.save_relation(
        username, target, status="blocked", requested_by=username, greeting=""
    )
    await ws.send(dumps(friend_state(server, username)))
    await push_social(server, target)


async def on_moment_post(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    body = clean_moment_body(msg.get("body"))
    image = clean_moment_image(msg.get("image"))
    visibility = clean_post_visibility(msg.get("visibility"))
    if not body and not image:
        raise ProtocolError("朋友圈至少要有文字或图片")
    moment_id = uuid.uuid4().hex
    server.store.insert_moment(moment_id, username, body, image, visibility)
    moment = server.store.get_moment_row(moment_id, include_image=False)
    assert moment is not None
    await ws.send(
        dumps(
            {
                "type": "moment_ok",
                "moment": _public_moment(server, username, moment, include_image=False),
            }
        )
    )
    if visibility == "friends":
        await _notify_moment(server, username, actor=username)


async def on_moment_delete(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    moment_id = str(msg.get("id") or "")
    moment = server.store.get_moment_row(moment_id, include_image=False)
    if moment is None or moment["author"] != username:
        raise ProtocolError("只能删除自己的朋友圈")
    server.store.mark_moment_deleted(moment_id)
    await ws.send(dumps({"type": "moment_ok", "id": moment_id, "deleted": True}))
    if moment["visibility"] == "friends":
        await _notify_moment(server, username, actor=username)


async def on_moment_like(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    moment_id = str(msg.get("id") or "")
    moment = _require_visible(server, username, moment_id)
    server.store.toggle_like(moment_id, username)
    await ws.send(
        dumps(
            {
                "type": "moment_ok",
                "moment": _public_moment(server, username, moment, include_image=False),
            }
        )
    )
    if moment["visibility"] == "friends":
        await _notify_moment(server, moment["author"], actor=username)


async def on_moment_comment(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    moment_id = str(msg.get("id") or "")
    moment = _require_visible(server, username, moment_id)
    body = clean_comment(msg.get("body"))
    server.store.add_comment(uuid.uuid4().hex, moment_id, username, body)
    await ws.send(
        dumps(
            {
                "type": "moment_ok",
                "moment": _public_moment(server, username, moment, include_image=False),
            }
        )
    )
    if moment["visibility"] == "friends":
        await _notify_moment(server, moment["author"], actor=username)


async def on_moment_feed(server: AccountService, ws: Any, username: str, _msg: dict[str, Any]) -> None:
    moments = []
    profiles: dict[str, dict[str, Any]] = {}
    for moment in server.store.recent_moments(40, include_images=False):
        if not _can_see_moment(server, username, moment):
            continue
        moments.append(_public_moment(server, username, moment, include_image=False, profiles=profiles))
        if len(moments) == 20:
            break
    await ws.send(dumps({"type": "moment_feed", "moments": moments}))


async def on_moment_get(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> None:
    moment_id = str(msg.get("id") or "")
    moment = _require_visible(server, username, moment_id, include_image=True)
    if msg.get("image_only") is True:
        detail = {key: moment[key] for key in ("id", "author", "created", "image")}
    else:
        detail = _public_moment(server, username, moment, include_image=True)
    await ws.send(dumps({"type": "moment_item", "moment": detail}))


SOCIAL_HANDLERS = {
    "profile_get": on_profile_get,
    "profile_set": on_profile_set,
    "privacy_get": on_privacy_get,
    "privacy_set": on_privacy_set,
    "friend_request": on_friend_request,
    "friend_respond": on_friend_respond,
    "friend_remove": on_friend_remove,
    "friend_block": on_friend_block,
    "friend_list": on_friend_list,
    "user_search": on_user_search,
    "moment_post": on_moment_post,
    "moment_delete": on_moment_delete,
    "moment_like": on_moment_like,
    "moment_comment": on_moment_comment,
    "moment_feed": on_moment_feed,
    "moment_get": on_moment_get,
}
SOCIAL_TYPES = SOCIAL_HANDLERS.keys()


async def handle_social(server: AccountService, ws: Any, username: str, msg: dict[str, Any]) -> bool:
    handler = SOCIAL_HANDLERS.get(msg.get("type"))
    if handler is None:
        return False
    await handler(server, ws, username, msg)
    return True
