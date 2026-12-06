"""Transient device-to-device typing hints, returned by ordinary inbox polls."""

import re
import time

from v2.relay.relay import ApiError, parse_address


class Typing:
    lifetime = 8
    max_senders = 512
    max_targets = 64

    def __init__(self, store):
        self.store = store
        self.active = {}

    def _expire(self, now):
        for sender in [key for key, row in self.active.items() if row["until"] <= now]:
            del self.active[sender]

    def _targets(self, sender):
        # Recheck the exact reciprocal device pairing, blocks, registration
        # and the sender's online-visibility preference on publication and read.
        user = sender.split(":")[0]
        return {r[0] for r in self.store.conn.execute("""
            SELECT f.other FROM social_devices f
            JOIN social_devices back ON back.device=f.other AND back.other=f.device
            JOIN devices s ON s.username||':'||s.device=f.device
            JOIN devices r ON r.username||':'||r.device=f.other
            WHERE f.device=? AND NOT EXISTS(SELECT 1 FROM social_profiles WHERE user=? AND show_online=0)
              AND NOT EXISTS(SELECT 1 FROM social_blocks WHERE
                (owner=? AND peer=f.peer) OR (owner=f.peer AND peer=?))
            """, (sender,user,user,user))}

    def clear(self, sender):
        with self.store._lock:
            row = self.active.get(sender)
            if row:
                row["boxes"] = {}

    def update(self, sender, body):
        targets, burst = body.get("targets"), body.get("id")
        if (set(body) != {"targets","id"} or not isinstance(burst,str) or not re.fullmatch(r"[0-9a-f]{32}",burst)
                or not isinstance(targets, list) or len(targets) > self.max_targets):
            raise ApiError(400, "INVALID_TYPING", "Invalid typing hint")
        boxes = {}
        for target in targets:
            if (not isinstance(target, dict) or set(target) != {"to","box"}
                    or not parse_address(target["to"]) or not isinstance(target["box"], str)
                    or not re.fullmatch(r"[A-Za-z0-9+/]{160,510}={0,2}", target["box"])):
                raise ApiError(400, "INVALID_TYPING", "Invalid typing hint")
            boxes[target["to"]] = target["box"]
        with self.store._lock:
            now = time.monotonic()
            self._expire(now)
            row = self.active.get(sender)
            if not boxes:
                # An idle tab must not clear a newer burst in another tab.
                if row and row["id"] == burst:
                    self.clear(sender)
                return
            recent = [t for t in row["times"] if now-t < 2] if row else []
            if len(recent) >= 3 or (not row and len(self.active) >= self.max_senders):
                raise ApiError(429, "TYPING_LIMIT", "Typing hint limit")
            eligible = self._targets(sender)
            self.active[sender] = {"id":burst,"until":now+self.lifetime,"times":[*recent,now],
                                   "boxes":{to:box for to,box in boxes.items() if to in eligible}}

    def inbox(self, recipient):
        with self.store._lock:
            now = time.monotonic()
            self._expire(now)
            return [{"from":sender,"box":row["boxes"][recipient],"ms":int((row["until"]-now)*1000)}
                    for sender,row in self.active.items() if recipient in row["boxes"] and recipient in self._targets(sender)]
