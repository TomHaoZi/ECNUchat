"""LAN profile, contact and moment state. Private chat payloads never enter this API."""

import time
import uuid

from src.protocol import ProtocolError
from src.social import (
    THREE_DAYS, clean_account_visibility, clean_avatar, clean_bio, clean_comment,
    clean_display_name, clean_greeting, clean_moment_body, clean_moment_image, clean_post_visibility,
)
from v2.relay.relay import ApiError, USERNAME_RE


def unavailable():
    return ApiError(404, "SOCIAL_UNAVAILABLE", "当前内容不可见或已删除")


class Social:
    def __init__(self, store):
        self.db = store.conn
        self.lock = store._lock
        self.seen = {}
        with self.lock, self.db:
            self.db.executescript("""
                CREATE TABLE IF NOT EXISTS social_profiles(
                    user TEXT PRIMARY KEY, display_name TEXT, bio TEXT, avatar TEXT,
                    approval INTEGER DEFAULT 1, searchable INTEGER DEFAULT 1, show_online INTEGER DEFAULT 1,
                    moments_visibility TEXT DEFAULT 'friends');
                CREATE TABLE IF NOT EXISTS social_devices(
                    device TEXT, other TEXT, peer TEXT, PRIMARY KEY(device,other));
                CREATE TABLE IF NOT EXISTS social_blocks(
                    owner TEXT, peer TEXT, PRIMARY KEY(owner,peer));
                CREATE TABLE IF NOT EXISTS social_removed(
                    a TEXT, b TEXT, PRIMARY KEY(a,b));
                CREATE TABLE IF NOT EXISTS social_requests(
                    sender TEXT, target TEXT, greeting TEXT, status TEXT, PRIMARY KEY(sender,target));
                CREATE TABLE IF NOT EXISTS social_posts(
                    id TEXT PRIMARY KEY, author TEXT, body TEXT, image TEXT, visibility TEXT, created REAL);
                CREATE INDEX IF NOT EXISTS social_post_author ON social_posts(author,created);
                CREATE TABLE IF NOT EXISTS social_likes(
                    post TEXT, author TEXT, PRIMARY KEY(post,author));
                CREATE TABLE IF NOT EXISTS social_comments(
                    id TEXT PRIMARY KEY, post TEXT, author TEXT, body TEXT, created REAL);
                CREATE INDEX IF NOT EXISTS social_comment_post ON social_comments(post,created);
                INSERT OR IGNORE INTO social_devices SELECT owner,guest,substr(guest,1,instr(guest,':')-1)
                    FROM pair_invites WHERE owner_ack=1 AND guest_ack=1 AND guest IS NOT NULL;
                INSERT OR IGNORE INTO social_devices SELECT guest,owner,substr(owner,1,instr(owner,':')-1)
                    FROM pair_invites WHERE owner_ack=1 AND guest_ack=1 AND guest IS NOT NULL;
            """)

    def paired(self, owner, guest):
        # Called in the same transaction as the second verified acknowledgment.
        left, right = owner.split(":")[0], guest.split(":")[0]
        self.db.executemany("INSERT OR IGNORE INTO social_devices VALUES (?,?,?)",
                            [(owner, guest, right), (guest, owner, left)])
        self.db.execute("DELETE FROM social_requests WHERE (sender=? AND target=?) OR (sender=? AND target=?)",
                        (left, right, right, left))

    def blocked(self, left, right):
        with self.lock:
            return bool(self.db.execute("SELECT 1 FROM social_blocks WHERE (owner=? AND peer=?) OR (owner=? AND peer=?)",
                                        (left, right, right, left)).fetchone())

    def friends(self, identity):
        # A second device on the viewer's account must complete its own verification.
        with self.lock:
            return {r[0] for r in self.db.execute("""
                SELECT DISTINCT f.peer FROM social_devices f JOIN devices d ON f.other=d.username||':'||d.device
                WHERE f.device=? AND NOT EXISTS (SELECT 1 FROM social_blocks s
                    WHERE (s.owner=? AND s.peer=f.peer) OR (s.owner=f.peer AND s.peer=?))
                """, (":".join(identity), identity[0], identity[0]))}

    def verified(self, identity, peer):
        return peer in self.friends(identity)

    def require_delivery(self, sender, recipient):
        left, right = sender.split(":")[0], recipient.split(":")[0]
        if self.blocked(left, right):
            raise ApiError(403, "CONTACT_UNAVAILABLE", "联系人不可用")
        if self.db.execute("SELECT 1 FROM social_removed WHERE a=? AND b=?", sorted((left,right))).fetchone():
            # Old locally pinned devices cannot resume sending after removal. A fresh claim allows
            # offline first messages to queue behind the existing pairing acknowledgement barrier.
            allowed = self.db.execute("""SELECT 1 FROM social_devices WHERE device=? AND other=?
                UNION ALL SELECT 1 FROM pair_invites WHERE (owner=? AND guest=?) OR (owner=? AND guest=?)""",
                                      (sender,recipient,sender,recipient,recipient,sender)).fetchone()
            if not allowed:
                raise ApiError(403, "CONTACT_UNAVAILABLE", "请重新配对联系人")

    def card(self, identity, user, friends=None):
        row = self.db.execute("SELECT * FROM social_profiles WHERE user=?", (user,)).fetchone()
        own = user == identity[0]
        show = own or (user in (self.friends(identity) if friends is None else friends) and
                       (not row or row["show_online"]))
        return dict(username=user, display_name=(row and row["display_name"]) or user,
                    bio=(row and row["bio"]) or "", avatar=(row and row["avatar"]) or "",
                    online=bool(show and time.monotonic()-self.seen.get(user, -1000) < 45))

    def discoverable(self, identity, user):
        if identity[0] == user:
            return True
        if self.blocked(identity[0], user):
            return False
        row = self.db.execute("SELECT searchable FROM social_profiles WHERE user=?", (user,)).fetchone()
        return not row or bool(row[0]) or self.verified(identity, user)

    def require_directory(self, identity, user):
        with self.lock:
            if self.discoverable(identity, user):
                return
            # A hidden user can still initiate an invitation. The named recipient must be
            # able to verify the offer and read the directory while processing that invitation.
            if not self.blocked(identity[0], user) and self.db.execute("""
                SELECT 1 FROM pair_invites WHERE target=? AND substr(owner,1,instr(owner,':')-1)=?
                AND (guest IS NOT NULL OR expires>?) UNION ALL
                SELECT 1 FROM pair_invites WHERE owner=? AND substr(guest,1,instr(guest,':')-1)=? UNION ALL
                SELECT 1 FROM social_requests WHERE status='approved' AND
                ((sender=? AND target=?) OR (sender=? AND target=?))""",
                    (":".join(identity),user,time.time(),":".join(identity),user,identity[0],user,user,identity[0])).fetchone():
                return
            raise unavailable()

    def presence(self, user):
        with self.lock:
            self.seen[user] = time.monotonic()

    def disconnected(self, identity):
        """Only explicit removals propagate. Older local-only pins have no matching server row."""
        me = identity[0]
        address = ":".join(identity)
        with self.lock:
            candidates = self.db.execute("SELECT b FROM social_removed WHERE a=? UNION SELECT a FROM social_removed WHERE b=?",
                                         (me,me))
            friends = self.friends(identity)
            active = {r[0] for r in self.db.execute("""
                SELECT substr(guest,1,instr(guest,':')-1) FROM pair_invites WHERE owner=? AND guest IS NOT NULL
                UNION SELECT substr(owner,1,instr(owner,':')-1) FROM pair_invites WHERE guest=?""", (address,address))}
            return [peer for (peer,) in candidates if peer not in friends and peer not in active]

    def _state(self, identity):
        me = identity[0]
        row = self.db.execute("SELECT * FROM social_profiles WHERE user=?", (me,)).fetchone()
        friends = self.friends(identity)
        return dict(profile=self.card(identity, me, friends),
                    privacy=dict(require_approval=bool(row["approval"]) if row else True,
                                 searchable=bool(row["searchable"]) if row else True,
                                 show_online=bool(row["show_online"]) if row else True,
                                 moments_visibility=row["moments_visibility"] if row else "friends"),
                    friends=[self.card(identity, f, friends) for f in sorted(friends)],
                    blocked=[r[0] for r in self.db.execute("SELECT peer FROM social_blocks WHERE owner=? ORDER BY peer",(me,))],
                    requests=[dict(r) for r in self.db.execute("SELECT * FROM social_requests WHERE sender=? OR target=?",
                                                               (me,me))])

    def _search(self, identity, query):
        if not isinstance(query, str) or not 1 <= len(query.strip()) <= 24:
            raise ApiError(400, "INVALID_QUERY", "请输入用户名或昵称")
        q = query.strip().lower()
        names = self.db.execute("""SELECT DISTINCT d.username FROM devices d
            LEFT JOIN social_profiles p ON p.user=d.username WHERE d.username<>?
            AND (instr(lower(d.username),?) OR instr(lower(p.display_name),?)) ORDER BY d.username""",
                                (identity[0],q,q))
        friends = self.friends(identity)
        results = []
        for (user,) in names:
            if self.discoverable(identity,user):
                results.append(self.card(identity,user,friends))
                if len(results) == 30:
                    break
        return {"users":results}

    def _contact(self, action, identity, body):
        me, peer = identity[0], body.get("peer")
        if not isinstance(peer,str) or not USERNAME_RE.fullmatch(peer) or me == peer:
            raise ApiError(400, "INVALID_PEER", "请选择其他联系人")
        key = sorted((me,peer))
        if action in ("remove","block"):
            if action == "block":
                self.db.execute("INSERT OR IGNORE INTO social_blocks VALUES (?,?)", (me,peer))
            self.db.execute("INSERT OR IGNORE INTO social_removed VALUES (?,?)",key)
            self.db.execute("""DELETE FROM social_devices WHERE (substr(device,1,instr(device,':')-1)=? AND peer=?)
                OR (substr(device,1,instr(device,':')-1)=? AND peer=?)""", (me,peer,peer,me))
            self.db.execute("""DELETE FROM pair_invites WHERE
                (substr(owner,1,instr(owner,':')-1)=? AND substr(target,1,instr(target,':')-1)=?)
                OR (substr(owner,1,instr(owner,':')-1)=? AND substr(target,1,instr(target,':')-1)=?)""",
                            (me,peer,peer,me))
            self.db.execute("""DELETE FROM envelopes WHERE
                (username=? AND json_extract(data,'$.sender_username')=?) OR
                (username=? AND json_extract(data,'$.sender_username')=?)""", (me,peer,peer,me))
            self.db.execute("DELETE FROM social_requests WHERE (sender=? AND target=?) OR (sender=? AND target=?)",
                            (me,peer,peer,me))
        elif action == "unblock":
            self.db.execute("DELETE FROM social_blocks WHERE owner=? AND peer=?",(me,peer))
        elif action == "request":
            if (not self.discoverable(identity,peer) or not self.db.execute("SELECT 1 FROM devices WHERE username=?",
                                                                            (peer,)).fetchone()):
                raise unavailable()
            if self.verified(identity,peer):
                raise ApiError(409, "ALREADY_PAIRED", "你们已经完成配对")
            approval = self.db.execute("SELECT approval FROM social_profiles WHERE user=?", (peer,)).fetchone()
            status = "approved" if approval and not approval[0] else "pending"
            self.db.execute("""INSERT INTO social_requests VALUES (?,?,?,?) ON CONFLICT(sender,target)
                DO UPDATE SET greeting=excluded.greeting,status=excluded.status WHERE status='rejected'""",
                            (me,peer,clean_greeting(body.get("greeting")),status))
        elif action == "cancel":
            self.db.execute("DELETE FROM social_requests WHERE sender=? AND target=?", (me,peer))
        elif action in ("approve","reject"):
            changed = self.db.execute("UPDATE social_requests SET status=? WHERE sender=? AND target=? AND status='pending'",
                                      ("approved" if action=="approve" else "rejected",peer,me))
            if not changed.rowcount:
                raise unavailable()
        return {"ok":True}

    def _visible_posts(self, identity, post=None):
        friends = self.friends(identity)
        names = ",".join("?" for _ in friends) or "NULL"
        sql = f"""SELECT m.* FROM social_posts m LEFT JOIN social_profiles p ON m.author=p.user
            WHERE (m.author=? OR (m.author IN ({names}) AND m.visibility='friends'
            AND coalesce(p.moments_visibility,'friends')<>'none'
            AND (coalesce(p.moments_visibility,'friends')<>'three_days' OR m.created>=?)))"""
        args = [identity[0],*friends,time.time()-THREE_DAYS]
        if post is not None:
            sql += " AND m.id=?"
            args.append(post)
        return self.db.execute(sql+" ORDER BY m.created DESC LIMIT 30", args).fetchall()

    def _moment(self, identity, row):
        author = self.card(identity, row["author"])
        likes = [r[0] for r in self.db.execute("SELECT author FROM social_likes WHERE post=? ORDER BY author",
                                                (row["id"],)) if not self.blocked(identity[0],r[0])]
        comments = [dict(r) for r in self.db.execute("""SELECT author,body,created FROM social_comments
                    WHERE post=? ORDER BY created DESC LIMIT 100""", (row["id"],)) if not self.blocked(identity[0],r[0])]
        return dict(**dict(row), display_name=author["display_name"], avatar=author["avatar"],
                    likes=likes, comments=comments[::-1], mine=identity[0]==row["author"])

    def request(self, method, action, identity, body):
        me = identity[0]
        with self.lock, self.db:
            try:
                if method == "GET":
                    if action == "removed":
                        return {"peers":self.disconnected(identity)}
                    if action == "state":
                        return self._state(identity)
                    if action == "search":
                        return self._search(identity,body.get("q"))
                    if action == "feed":
                        return {"moments":[self._moment(identity,r) for r in self._visible_posts(identity)]}
                elif action == "profile":
                    self.db.execute("""INSERT INTO social_profiles(user,display_name,bio,avatar) VALUES (?,?,?,?)
                        ON CONFLICT(user) DO UPDATE SET display_name=excluded.display_name,bio=excluded.bio,avatar=excluded.avatar""",
                        (me,clean_display_name(body.get("display_name"),me),clean_bio(body.get("bio")),clean_avatar(body.get("avatar"))))
                    return {"ok":True}
                elif action == "privacy":
                    switches = [body.get(k) for k in ("require_approval","searchable","show_online")]
                    if any(type(s) is not bool for s in switches):
                        raise ApiError(400, "INVALID_PRIVACY", "隐私设置无效")
                    self.db.execute("""INSERT INTO social_profiles(user,approval,searchable,show_online,moments_visibility)
                        VALUES (?,?,?,?,?) ON CONFLICT(user) DO UPDATE SET approval=excluded.approval,
                        searchable=excluded.searchable,show_online=excluded.show_online,moments_visibility=excluded.moments_visibility""",
                        (me,*switches,clean_account_visibility(body.get("moments_visibility"))))
                    return {"ok":True}
                elif action in ("block","unblock","remove","request","cancel","approve","reject"):
                    return self._contact(action,identity,body)
                elif action == "post":
                    content, image = clean_moment_body(body.get("body")), clean_moment_image(body.get("image"))
                    if not content and not image:
                        raise ProtocolError("写点字，或加一张图")
                    self.db.execute("INSERT INTO social_posts VALUES (?,?,?,?,?,?)",
                                    (uuid.uuid4().hex,me,content,image,clean_post_visibility(body.get("visibility")),time.time()))
                    return {"ok":True}
                elif action in ("like","comment","delete"):
                    post = body.get("id")
                    if not isinstance(post,str) or not (rows := self._visible_posts(identity,post)):
                        raise unavailable()
                    if action == "like":
                        if type(body.get("liked")) is not bool:
                            raise ProtocolError("点赞状态无效")
                        sql = "INSERT OR IGNORE INTO social_likes VALUES (?,?)" if body["liked"] else "DELETE FROM social_likes WHERE post=? AND author=?"
                        self.db.execute(sql,(post,me))
                    elif action == "comment":
                        self.db.execute("INSERT INTO social_comments VALUES (?,?,?,?,?)",
                                        (uuid.uuid4().hex,post,me,clean_comment(body.get("body")),time.time()))
                    else:
                        if rows[0]["author"] != me:
                            raise unavailable()
                        self.db.execute("DELETE FROM social_posts WHERE id=?",(post,))
                        self.db.execute("DELETE FROM social_comments WHERE post=?",(post,))
                        self.db.execute("DELETE FROM social_likes WHERE post=?",(post,))
                    return {"ok":True}
            except ProtocolError as error:
                raise ApiError(400, "INVALID_SOCIAL_INPUT", str(error)) from error
        raise unavailable()
