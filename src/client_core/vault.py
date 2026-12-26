"""Encoding and sealing local identities and ratchet state."""

from __future__ import annotations

import json
import os

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from src.double_ratchet import RatchetState
from src.prekeys import IdentityKeys, OneTimePrekey, PqOneTimePrekey, SignedPrekey
from src.shared.wire import b64d, b64e

PBKDF2_ITERS = 600_000
SALT_LEN = 16
KEY_LEN = 32
NONCE_LEN = 12


def derive_vault_key(password: str, salt: bytes) -> bytes:
    return PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LEN,
        salt=salt,
        iterations=PBKDF2_ITERS,
    ).derive(password.encode("utf-8"))


def encrypt_blob(key: bytes, plaintext: bytes) -> bytes:
    nonce = os.urandom(NONCE_LEN)
    return nonce + AESGCM(key).encrypt(nonce, plaintext, None)


def decrypt_blob(key: bytes, blob: bytes) -> bytes:
    return AESGCM(key).decrypt(blob[:NONCE_LEN], blob[NONCE_LEN:], None)


def _identity_to_json(identity: IdentityKeys) -> bytes:
    obj = {
        "username": identity.username,
        "ik_sign_priv": b64e(identity.ik_sign_priv),
        "ik_sign_pub": b64e(identity.ik_sign_pub),
        "ik_dh_priv": b64e(identity.ik_dh_priv),
        "ik_dh_pub": b64e(identity.ik_dh_pub),
        "pq_priv": b64e(identity.pq_priv),
        "pq_pub": b64e(identity.pq_pub),
        "pq_sig": b64e(identity.pq_sig),
        "spk": {
            "priv": b64e(identity.spk.priv),
            "pub": b64e(identity.spk.pub),
            "signature": b64e(identity.spk.signature),
            "created": identity.spk.created,
        },
        "opks": [{"priv": b64e(o.priv), "pub": b64e(o.pub)} for o in identity.opks],
        "pq_opks": [
            {"priv": b64e(o.priv), "pub": b64e(o.pub), "sig": b64e(o.signature)}
            for o in identity.pq_opks
        ],
    }
    return json.dumps(obj, separators=(",", ":")).encode("utf-8")


def _identity_from_json(raw: bytes) -> IdentityKeys:
    obj = json.loads(raw.decode("utf-8"))
    spk = obj["spk"]
    return IdentityKeys(
        username=obj["username"],
        ik_sign_priv=b64d(obj["ik_sign_priv"]) or b"",
        ik_sign_pub=b64d(obj["ik_sign_pub"]) or b"",
        ik_dh_priv=b64d(obj["ik_dh_priv"]) or b"",
        ik_dh_pub=b64d(obj["ik_dh_pub"]) or b"",
        spk=SignedPrekey(
            priv=b64d(spk["priv"]) or b"",
            pub=b64d(spk["pub"]) or b"",
            signature=b64d(spk["signature"]) or b"",
            created=float(spk["created"]),
        ),
        pq_priv=b64d(obj.get("pq_priv")),
        pq_pub=b64d(obj.get("pq_pub")),
        pq_sig=b64d(obj.get("pq_sig")),
        opks=[
            OneTimePrekey(priv=b64d(o["priv"]) or b"", pub=b64d(o["pub"]) or b"")
            for o in obj.get("opks") or []
        ],
        pq_opks=[
            PqOneTimePrekey(
                priv=b64d(o["priv"]) or b"",
                pub=b64d(o["pub"]) or b"",
                signature=b64d(o["sig"]) or b"",
            )
            for o in obj.get("pq_opks") or []
        ],
    )


def _state_to_json(state: RatchetState) -> bytes:
    rec = state.to_record()
    obj = {
        "rk": b64e(rec["rk"]),
        "local_user": rec["local_user"],
        "remote_user": rec["remote_user"],
        "dhs_priv": b64e(rec["dhs_priv"]),
        "dhs_pub": b64e(rec["dhs_pub"]),
        "dhs_pq_ct": b64e(rec["dhs_pq_ct"]),
        "dhr_pub": b64e(rec["dhr_pub"]),
        "remote_pq_pk": b64e(rec["remote_pq_pk"]),
        "cks": b64e(rec["cks"]),
        "ckr": b64e(rec["ckr"]),
        "ns": rec["ns"],
        "nr": rec["nr"],
        "pns": rec["pns"],
        "skipped": [[b64e(k), b64e(v)] for k, v in rec["skipped"].items()],
        "seen": [b64e(k) for k in rec["seen"]],
        "retired_dh": [b64e(k) for k in rec["retired_dh"]],
        "dh_ratchet_count": rec["dh_ratchet_count"],
        "handshake_pq": rec.get("handshake_pq"),
    }
    return json.dumps(obj, separators=(",", ":")).encode("utf-8")


def _state_from_json(raw: bytes) -> RatchetState:
    obj = json.loads(raw.decode("utf-8"))
    skipped = {b64d(k) or b"": b64d(v) or b"" for k, v in obj.get("skipped") or []}
    seen = {b64d(k) or b"" for k in obj.get("seen") or []}
    retired_dh = {b64d(k) or b"" for k in obj.get("retired_dh") or []}
    return RatchetState.from_record(
        {
            "rk": b64d(obj["rk"]) or b"",
            "local_user": obj["local_user"],
            "remote_user": obj["remote_user"],
            "dhs_priv": b64d(obj.get("dhs_priv")),
            "dhs_pub": b64d(obj.get("dhs_pub")),
            "dhs_pq_ct": b64d(obj.get("dhs_pq_ct")),
            "dhr_pub": b64d(obj.get("dhr_pub")),
            "remote_pq_pk": b64d(obj.get("remote_pq_pk")),
            "cks": b64d(obj.get("cks")),
            "ckr": b64d(obj.get("ckr")),
            "ns": obj.get("ns", 0),
            "nr": obj.get("nr", 0),
            "pns": obj.get("pns", 0),
            "skipped": skipped,
            "seen": seen,
            "retired_dh": retired_dh,
            "dh_ratchet_count": obj.get("dh_ratchet_count", 0),
            "handshake_pq": obj.get("handshake_pq"),
        }
    )
