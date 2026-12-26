"""Terminal commands and the non-interactive input loop."""

from __future__ import annotations

import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from src import PROJECT_ABSTRACT, PROJECT_NAME
from src.client_core.conversations import Incoming
from src.client_core.engine import ChatEngine
from src.attachments import display_text
from src.double_ratchet import RatchetError
from src.protocol import (
    ProtocolError,
    fingerprint,
    fingerprint_short,
    validate_username,
)
from src.x3dh import X3DHError

HELP_TEXT = """命令
  /friend add 名字 [验证]  发好友申请。对方同意后才能单聊
  /friend accept 名字      同意申请
  /friend reject 名字      拒绝申请
  /friend remove 名字      删除好友，或取消自己发出的申请
  /friend block 名字       拉黑。取消拉黑用 /friend remove
  /friends                 好友、申请、未通过、黑名单
  /search 关键字           按用户名、昵称或群名搜索
  /chat 名字              打开单聊
  /file 路径              加密发送图片、视频或文件，最大 8GiB
  /moment 正文            发一条朋友圈。/moment 查看
  /profile 昵称           改昵称。/bio 正文 改简介
  /privacy approval on|off 是否需要同意才加好友
  /privacy moments friends|three_days|none
  /privacy online on|off  是否对好友显示在线
  /privacy search on|off  是否允许被搜索
  /fingerprint 名字       16 组身份指纹，线下核对
  /pq status 名字         混合握手与 PQ 棘轮状态
  /group create 群名 成员…  建群并邀请。对方同意后才进群
  /group add 群名 新成员   邀请好友，等待对方同意
  /group accept 群名       同意入群邀请
  /group reject 群名       拒绝入群邀请
  /group approve 群名 名字 同意别人的入群申请
  /group deny 群名 名字    拒绝别人的入群申请
  /group 群名             打开已加入的群
  /users                  在线列表
  /history                当前会话记录
  /theme telegram|wechat  切换蓝色/微信绿色风格
  /help                   本页
  /quit                   退出

按键
  Enter 发送    Esc 关闭浮层
  Tab / ↑↓      切换会话（输入框为空时 ↑↓ 也切换）
  Ctrl-U        清空输入
"""

console = Console()


@dataclass
class CommandResult:
    notice: str | None = None
    overlay: str | None = None


def status_line(engine: ChatEngine) -> str:
    if engine.current_group:
        members = ",".join(engine.groups.get(engine.current_group, []))
        gens = []
        for m in engine.groups.get(engine.current_group, []):
            if m != engine.username and m in engine.sessions:
                gens.append(f"{m}:{engine.sessions[m].dh_ratchet_count}")
        return (
            f"用户 {engine.username} | 群 {engine.current_group} [{members}] "
            f"| 棘轮代数 {','.join(gens) or '-'} | {engine.last_error or '就绪'}"
        )
    if engine.current_peer:
        fp = "-"
        keys = engine.peer_keys.get(engine.current_peer)
        if keys:
            fp = fingerprint_short(keys[0])
        gen = engine.sessions[engine.current_peer].dh_ratchet_count if engine.current_peer in engine.sessions else 0
        return (
            f"用户 {engine.username} | 对端 {engine.current_peer} | 指纹 {fp} "
            f"| 棘轮代数 {gen} | {engine.last_error or '就绪'}"
        )
    return f"用户 {engine.username} | 未选择会话 | {engine.last_error or '就绪'}"


def print_banner(engine: ChatEngine) -> None:
    body = Text()
    body.append(PROJECT_NAME + "\n", style="bold cyan")
    body.append(PROJECT_ABSTRACT + "\n\n", style="dim")
    body.append(status_line(engine))
    console.print(Panel(body, title=PROJECT_NAME, border_style="cyan"))
    console.print(
        "[dim]/chat 名字  /fingerprint 名字  /group create 群名 成员…  "
        "/group add 群名 新成员  /group accept 群名  /file 路径  /history  /help  /quit[/dim]"
    )


def _history_text(engine: ChatEngine) -> str:
    if engine.current_group:
        conv = f"group:{engine.current_group}"
    elif engine.current_peer:
        conv = f"dm:{engine.current_peer}"
    else:
        return "先选择会话"
    lines = []
    for sender, body, _ts in engine.store.get_history(conv):
        lines.append(f"{sender}: {display_text(body, engine.store.path)}")
    return "\n".join(lines) if lines else "这个会话还没有消息"


async def legacy_command_loop(engine: ChatEngine) -> None:
    print_banner(engine)

    def render_incoming(item: Incoming) -> None:
        if item.kind == "presence":
            return
        if item.error:
            console.print(Text(item.error, style="bold red"))
            return
        if item.kind in {"sys", "group_meta"} or item.sender == "系统":
            console.print(Text(item.text, style="yellow"))
            return
        where = f"#{item.group} " if item.group else ""
        style = "green" if item.sender == engine.username else "white"
        console.print(Text(f"{where}{item.sender}: {item.text}", style=style))

    async def printer() -> None:
        while True:
            item = await engine.inbox.get()
            render_incoming(item)
            console.print(f"[dim]{status_line(engine)}[/dim]")

    printer_task = asyncio.create_task(printer())
    loop = asyncio.get_event_loop()
    try:
        while True:
            line = await loop.run_in_executor(None, sys.stdin.readline)
            if line == "":
                break
            line = line.rstrip("\n")
            if not line:
                continue
            try:
                result = await handle_line(engine, line)
            except (ProtocolError, X3DHError, RatchetError) as exc:
                engine.last_error = str(exc)
                console.print(f"[bold red]{exc}[/bold red]")
                continue
            except Exception as exc:
                engine.last_error = str(exc)
                console.print(f"[bold red]{exc}[/bold red]")
                continue
            if result.overlay:
                console.print(Panel(result.overlay, border_style="cyan"))
            elif result.notice:
                console.print(result.notice)
            elif not line.startswith("/"):
                who = f"#{engine.current_group} " if engine.current_group else ""
                console.print(f"[green]{who}{engine.username}: {line}[/green]")
            console.print(f"[dim]{status_line(engine)}[/dim]")
    finally:
        printer_task.cancel()
        await engine.close()


async def handle_line(engine: ChatEngine, line: str) -> CommandResult:
    if not line.startswith("/"):
        if engine.current_group:
            await engine.send_text(line, group=engine.current_group)
        else:
            await engine.send_text(line)
        engine.last_error = None
        return CommandResult()
    parts = line.split()
    cmd = parts[0]
    if cmd in {"/quit", "/exit"}:
        raise SystemExit(0)
    if cmd == "/help":
        return CommandResult(overlay=HELP_TEXT)
    if cmd == "/theme":
        if len(parts) != 2 or parts[1] not in {"telegram", "wechat"}:
            raise ProtocolError("用法：/theme telegram 或 /theme wechat")
        engine.ui_theme = parts[1]
        return CommandResult(notice=f"已切换到 {parts[1]} 风格")
    if cmd == "/users":
        info = await engine.list_users()
        engine.directory = list(info.get("users") or [])
        engine.online_users = set(info.get("online") or [])
        rows = ["用户          状态"]
        for u in engine.directory:
            rows.append(f"{u:<14}{'在线' if u in engine.online_users else '离线'}")
        return CommandResult(overlay="\n".join(rows))
    if cmd == "/chat" and len(parts) == 2:
        validate_username(parts[1])
        if parts[1] == engine.username:
            raise ProtocolError("不能和自己建立会话")
        await engine.fetch_user(parts[1])
        engine.current_peer = parts[1]
        engine.current_group = None
        return CommandResult(notice=f"已打开与 {parts[1]} 的会话")
    if cmd == "/fingerprint" and len(parts) == 2:
        name = parts[1]
        if name == engine.username:
            ik = engine.identity.ik_sign_pub
        else:
            ik, *_ = await engine.fetch_user(name)
        groups = fingerprint(ik).split()
        grid = "\n".join("  ".join(groups[i : i + 4]) for i in range(0, 16, 4))
        body = f"{name} 的 IK_sign 指纹\n用线下渠道核对这 16 组。不一致就不要继续聊。\n\n{grid}"
        return CommandResult(overlay=body, notice=f"{name} 指纹已显示")
    if cmd == "/friend" and len(parts) >= 3:
        action, name = parts[1], parts[2]
        validate_username(name)
        if action == "add":
            greeting = line.split(maxsplit=3)[3] if len(parts) > 3 else ""
            await engine.friend_request(name, greeting)
            if name in engine.friend_names():
                return CommandResult(notice=f"{name} 已是好友")
            return CommandResult(notice=f"已向 {name} 发出好友申请")
        if action == "accept":
            await engine.friend_respond(name, True)
            return CommandResult(notice=f"已同意 {name}")
        if action == "reject":
            await engine.friend_respond(name, False)
            return CommandResult(notice=f"已拒绝 {name}")
        if action in {"remove", "cancel"}:
            await engine.friend_remove(name)
            return CommandResult(notice=f"已解除与 {name} 的关系")
        if action == "block":
            await engine.friend_block(name)
            return CommandResult(notice=f"已拉黑 {name}")
        raise ProtocolError("用法：/friend add|accept|reject|remove|block 名字")
    if cmd == "/friends":
        rows = ["好友"]
        rows.extend(
            f"  {item['username']}  {item.get('display_name') or ''}" for item in engine.friends
        )
        if engine.incoming_requests:
            rows.append("待我同意")
            rows.extend(
                f"  {item['username']}  {item.get('greeting') or ''}"
                for item in engine.incoming_requests
            )
        if engine.outgoing_requests:
            rows.append("等待对方同意")
            rows.extend(f"  {item['username']}" for item in engine.outgoing_requests)
        if engine.rejected_requests:
            rows.append("对方未通过")
            rows.extend(f"  {item['username']}" for item in engine.rejected_requests)
        if engine.blocked_users:
            rows.append("已拉黑")
            rows.extend(f"  {item['username']}" for item in engine.blocked_users)
        return CommandResult(overlay="\n".join(rows))
    if cmd == "/search" and len(parts) >= 2:
        query = line.split(maxsplit=1)[1]
        found = await engine.search_users(query)
        groups = await engine.search_groups(query)
        rows: list[str] = []
        users = list(found.get("users") or [])
        if users:
            rows.append("用户          关系")
            for item in users:
                rows.append(f"{item['username']:<14}{item.get('relation') or ''}")
        labels = {
            "member": "已加入",
            "invited": "邀请你",
            "requested": "已申请",
            "joining": "正在加入",
            "discover": "可申请",
        }
        found_groups = list(groups.get("groups") or [])
        if found_groups:
            rows.append("群聊          关系")
            for item in found_groups:
                rows.append(f"{item.get('name') or '':<14}{labels.get(item.get('relation'), '')}")
        return CommandResult(overlay="\n".join(rows) if rows else "没有匹配的用户或群")
    if cmd == "/profile":
        if len(parts) == 1:
            profile = engine.profile
            body = (
                f"{profile.get('display_name') or engine.username}\n"
                f"{profile.get('bio') or '还没有简介'}"
            )
            return CommandResult(overlay=body)
        name = line.split(maxsplit=1)[1]
        await engine.profile_set(name, str(engine.profile.get("bio") or ""), str(engine.profile.get("avatar") or ""))
        return CommandResult(notice=f"昵称已改为 {engine.profile.get('display_name')}")
    if cmd == "/bio":
        bio = line.split(maxsplit=1)[1] if len(parts) > 1 else ""
        await engine.profile_set(
            str(engine.profile.get("display_name") or engine.username),
            bio,
            str(engine.profile.get("avatar") or ""),
        )
        return CommandResult(notice="简介已更新")
    if cmd == "/privacy" and len(parts) == 3:
        privacy = {
            "require_approval": bool(engine.privacy.get("require_approval", True)),
            "moments_visibility": str(engine.privacy.get("moments_visibility") or "friends"),
            "show_online": bool(engine.privacy.get("show_online", True)),
            "searchable": bool(engine.privacy.get("searchable", True)),
        }
        key, value = parts[1], parts[2]
        flag = value in {"on", "1", "true", "yes"}
        if key == "approval":
            privacy["require_approval"] = flag
        elif key == "online":
            privacy["show_online"] = flag
        elif key == "search":
            privacy["searchable"] = flag
        elif key == "moments" and value in {"friends", "three_days", "none"}:
            privacy["moments_visibility"] = value
        else:
            raise ProtocolError("用法：/privacy approval|online|search on|off，或 /privacy moments friends|three_days|none")
        await engine.privacy_set(**privacy)
        return CommandResult(notice="隐私设置已保存")
    if cmd == "/moment":
        if len(parts) == 1:
            await engine.refresh_moments()
            if not engine.moments:
                return CommandResult(notice="朋友圈还是空的")
            rows = []
            for item in engine.moments:
                rows.append(
                    f"{item.get('display_name') or item.get('author')}  {item.get('body') or '[图片]'}"
                )
            return CommandResult(overlay="\n".join(rows))
        await engine.moment_post(line.split(maxsplit=1)[1])
        return CommandResult(notice="已发布到朋友圈")
    if cmd == "/file":
        pieces = line.split(maxsplit=1)
        if len(pieces) != 2 or not pieces[1].strip():
            raise ProtocolError("用法：/file 路径")
        file_path = pieces[1].strip()
        if engine.current_group:
            await engine.send_file(file_path, group=engine.current_group)
        else:
            await engine.send_file(file_path)
        engine.last_error = None
        return CommandResult(notice=f"已发送文件 {Path(file_path).name}")
    if cmd == "/pq" and len(parts) == 3 and parts[1] == "status":
        name = parts[2]
        if name == engine.username:
            if engine.identity.pq_pub:
                row = (
                    "本机 PQK：已生成 (ML-KEM-768)，长期封装公钥\n"
                    f"一次性 PQ 预密钥剩余 {len(engine.identity.pq_opks)} 把"
                )
            else:
                row = "本机 PQK：无"
            return CommandResult(overlay=row)
        if name not in engine.sessions:
            raise ProtocolError(f"还没有与 {name} 的会话")
        state = engine.sessions[name]
        if state.remote_pq_pk is None:
            upgraded = await engine._upgrade_pq_key(name)
            if upgraded is None:
                return CommandResult(
                    overlay=f"{name}：经典 X3DH，对端没有 PQK，无法迁移"
                )
            state.remote_pq_pk = upgraded
            engine.store.save_session(name, state)
        if state.handshake_pq == "pqopk":
            handshake = "一次性 PQ 预密钥（首条认证成功后私钥已删除）"
        elif state.handshake_pq == "pqk":
            handshake = "签过名的长期 PQK（服务器未提供一次性钥）"
        else:
            handshake = "经典 X3DH，棘轮侧已补上长期 PQK"
        return CommandResult(
            overlay=(
                f"{name}：混合 PQXDH\n"
                f"握手封装：{handshake}\n"
                f"棘轮已混入 PQ：{'是' if state.dhs_pq_ct else '否（下一次换链起生效）'}\n"
                f"棘轮代数 {state.dh_ratchet_count}"
            )
        )
    if cmd == "/history":
        return CommandResult(overlay=_history_text(engine))
    if cmd == "/group" and len(parts) >= 2:
        if parts[1] == "create" and len(parts) >= 4:
            await engine.create_group(parts[2], parts[3:])
            return CommandResult(notice=f"已创建群 {parts[2]}，等待对方同意")
        if parts[1] == "add" and len(parts) == 4:
            await engine.invite_group_member(parts[2], parts[3])
            return CommandResult(notice=f"已邀请 {parts[3]}，等待对方同意")
        if parts[1] == "accept" and len(parts) == 3:
            await engine.respond_group(parts[2], True)
            return CommandResult(notice=f"已同意加入 {parts[2]}")
        if parts[1] == "reject" and len(parts) == 3:
            await engine.respond_group(parts[2], False)
            return CommandResult(notice=f"已拒绝加入 {parts[2]}")
        if parts[1] == "approve" and len(parts) == 4:
            await engine.approve_group(parts[2], parts[3], True)
            return CommandResult(notice=f"已同意 {parts[3]} 加入 {parts[2]}")
        if parts[1] == "deny" and len(parts) == 4:
            await engine.approve_group(parts[2], parts[3], False)
            return CommandResult(notice=f"已拒绝 {parts[3]} 加入 {parts[2]}")
        if parts[1] not in engine.groups:
            raise ProtocolError(f"群 {parts[1]} 不存在")
        if parts[1] not in engine.group_chain:
            await engine.sync_group(parts[1])
        engine.current_group = parts[1]
        engine.current_peer = None
        return CommandResult(notice=f"已打开群 {parts[1]}")
    raise ProtocolError("无法识别的命令，输入 /help 查看")
