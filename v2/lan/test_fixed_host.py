import base64
import hashlib
import http.client
import json
import socket
import sqlite3
import ssl
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from v2.lan.host import make_server
from v2.lan.tls import certificates


NAME = "study-room.local"
IP = "127.0.0.1"


@contextmanager
def serving(state, address=IP, port=0, name=NAME):
    server, ca = make_server(address, port, state, site_name=name)
    with server:
        worker = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        worker.start()
        try:
            yield server, ca
        finally:
            server.shutdown()
            worker.join()


def request(server, ca, name, path, body=None, headers=None):
    ip, port = server.server_address
    context = ssl.create_default_context(cadata=ca.read_bytes())
    with socket.create_connection((ip, port), timeout=5) as sock:
        with context.wrap_socket(sock, server_hostname=name) as tls:
            with closing(http.client.HTTPConnection(name, port)) as client:
                client.sock = tls
                fields = {"Host": f"{name}:{port}", **(headers or {})}
                if body is None:
                    client.request("GET", path, headers=fields)
                else:
                    fields.setdefault("Origin", f"https://{name}:{port}")
                    fields["Content-Type"] = "application/json"
                    client.request("POST", path, json.dumps(body), fields)
                reply = client.getresponse()
                data = reply.read()
                if reply.headers.get_content_type() == "application/json":
                    data = json.loads(data)
                return reply.status, data, reply.getheader("Set-Cookie")


def proof(key, challenge):
    return {"challenge": challenge["challenge"],
            "publicKey": base64.b64encode(key.public_key().public_bytes_raw()).decode(),
            "signature": base64.b64encode(key.sign(challenge["message"].encode())).decode()}


def test_verified_site_survives_rebinding_and_keeps_original_ip_cert(tmp_path):
    with serving(tmp_path, name=None) as (old, old_ca):
        port = old.server_port
        old_der = old_ca.read_bytes()
        device, password = old.devices.issue("student")
        credentials = {"username": "student", "password": password}
        key = Ed25519PrivateKey.generate()
        _, challenge, _ = request(old, old_ca, IP, "/auth/login", credentials)
        status, _, cookie = request(old, old_ca, IP, "/auth/finish", proof(key, challenge))
        assert status == 200
        headers = {"Cookie": cookie.split(";")[0], "X-ECNU-Device": device}
        # An actual pre-upgrade session row has no recorded origin and uses
        # the unqualified SHA-256 token digest.
        old_token = "a" * 43
        with closing(sqlite3.connect(old.devices.path)) as db, db:
            db.execute("INSERT INTO browser_sessions VALUES (?,?,?,?)",
                       (hashlib.sha256(old_token.encode()).digest(), "student", device, time.time() + 600))
        old_headers = {"Cookie": f"__Host-ecnu-lan-{port}={old_token}", "X-ECNU-Device": device}
    with serving(tmp_path, port=port) as (first, ca):
        canonical = f"https://{NAME}:{port}"
        site = {"origin": canonical, "legacy_origin": f"https://{IP}:{port}"}
        assert old_ca.read_bytes() == old_der
        assert request(first, old_ca, IP, "/lan-site.json")[:2] == (200, site)
        assert request(first, ca, NAME, "/lan-site.json")[:2] == (200, site)
        assert request(first, old_ca, IP, "/")[0] == 200
        assert request(first, old_ca, IP, "/v1/pair/active", headers=headers)[0] == 200
        assert request(first, old_ca, IP, "/v1/pair/active", headers=old_headers)[0] == 200
        assert request(first, ca, NAME, "/v1/pair/active", headers=headers)[0] == 401
        assert request(first, ca, NAME, "/", headers={"Host": "other.local"})[0] == 400
        assert request(first, ca, NAME, "/", headers={"Host": f"{IP}:{port}"})[0] == 400
        assert request(first, ca, NAME, "/", headers={"Origin": site["legacy_origin"]})[0] == 403
        site_ca = ca.read_bytes()
        site_cert = ca.with_name("server.pem").read_bytes()
        _, challenge, _ = request(first, ca, NAME, "/auth/login", credentials)
        status, _, fixed_cookie = request(first, ca, NAME, "/auth/finish", proof(key, challenge))
        assert status == 200
        move = {"moveFrom": site["legacy_origin"]}
        _, sealed_challenge, _ = request(first, ca, NAME, "/auth/login", credentials | move)
    with serving(tmp_path, "127.0.0.2", port) as (second, new_ca):
        assert (new_ca.read_bytes(), new_ca.with_name("server.pem").read_bytes()) == (site_ca, site_cert)
        assert request(second, ca, NAME, "/lan-site.json")[:2] == (
            200, {"origin": canonical, "legacy_origin": f"https://127.0.0.2:{port}"})
        new_ip_ca = tmp_path / "127.0.0.2" / "ECNUchat-LAN.cer"
        for ip_cookie in (headers, old_headers):
            assert request(second, new_ip_ca, "127.0.0.2", "/v1/pair/active", headers=ip_cookie)[0] == 401
        headers["Cookie"] = fixed_cookie.split(";")[0]
        assert request(second, ca, NAME, "/v1/pair/active", headers=headers)[0] == 200
        page = request(second, ca, NAME, "/", headers=headers)[1]
        assert f'data-legacy-origins="https://{IP}:{port} https://127.0.0.2:{port}"'.encode() in page
        unknown = {"moveFrom": f"https://127.0.0.99:{port}"}
        assert request(second, ca, NAME, "/auth/login", credentials | unknown)[0] == 403
        assert request(second, ca, NAME, "/auth/login", credentials | move)[0] == 200
        assert request(second, ca, NAME, "/auth/finish", proof(key, sealed_challenge) | move)[0] == 200


def test_move_is_signed_and_fences_the_original_browser_after_restart(tmp_path):
    key = Ed25519PrivateKey.generate()
    with serving(tmp_path) as (server, ca):
        port = server.server_port
        ip_ca = tmp_path / IP / "ECNUchat-LAN.cer"
        device, password = server.devices.issue("student")
        credentials = {"username": "student", "password": password}
        old_site, new_site = f"https://{IP}:{port}", f"https://{NAME}:{port}"
        move = {"moveFrom": old_site}
        def old(path, body=None, headers=None):
            return request(server, ip_ca, IP, path, body, headers)
        def new(path, body=None, headers=None):
            return request(server, ca, NAME, path, body, headers)
        assert new("/auth/login", credentials | move)[0] == 403  # no bound identity yet
        _, pending, _ = old("/auth/login", credentials)
        assert pending["message"].splitlines()[1] == old_site
        assert new("/auth/finish", proof(key, pending))[0] == 401
        status, _, old_cookie = old("/auth/finish", proof(key, pending))
        assert status == 200
        headers = {"Cookie": old_cookie.split(";")[0], "X-ECNU-Device": device}
        api = "/v1/pair/active"
        _, pending_ip, _ = old("/auth/login", credentials)
        _, login, _ = new("/auth/login", credentials)
        assert new("/auth/finish", proof(key, login) | move)[0] == 401
        assert new("/auth/login", credentials | {"moveFrom": "https://untrusted.local"})[0] == 403
        _, migration, _ = new("/auth/login", credentials | move)
        assert migration["message"].splitlines() == [
            "ECNUchat-LAN device login v1", new_site, "student", device,
            migration["challenge"], "move-from", old_site]
        assert new("/auth/finish", proof(Ed25519PrivateKey.generate(), migration) | move)[0] == 403
        assert old(api, headers=headers)[0] == 200
        _, other_password = server.devices.issue("second")
        _, other_login, _ = new("/auth/login", {"username": "second", "password": other_password})
        _, _, other_cookie = new("/auth/finish", proof(Ed25519PrivateKey.generate(), other_login))
        _, migration, _ = new("/auth/login", credentials | move)
        assert new("/auth/finish", proof(key, migration) | move, {"Cookie": other_cookie.split(";")[0]})[0] == 409
        status, _, new_cookie = new("/auth/finish", proof(key, migration) | move)
        assert status == 200
        assert old(api, headers=headers)[1]["error"] == "DEVICE_MOVED"
        assert old("/auth/finish", proof(key, pending_ip))[1]["error"] == "DEVICE_MOVED"
        page = new("/", headers={"Cookie": new_cookie.split(";")[0]})[1]
        assert f'data-site-origin="{new_site}"'.encode() in page
        assert old_site.encode() in page
    with serving(tmp_path, port=port, name=None) as (old_server, old_ca):
        assert request(old_server, old_ca, IP, "/auth/login", credentials)[1]["error"] == "DEVICE_MOVED"
        assert request(old_server, old_ca, IP, api, headers=headers)[0] == 403


def test_move_waits_for_in_flight_old_origin_operation(tmp_path, monkeypatch):
    with closing(sqlite3.connect(tmp_path / "access.sqlite3")) as db:
        db.execute("PRAGMA journal_mode=WAL")
    with serving(tmp_path) as (server, ca), ThreadPoolExecutor(2) as workers:
        ip_ca = tmp_path / IP / "ECNUchat-LAN.cer"
        device, password = server.devices.issue("student")
        credentials = {"username": "student", "password": password}
        key = Ed25519PrivateKey.generate()
        _, challenge, _ = request(server, ip_ca, IP, "/auth/login", credentials)
        _, _, cookie = request(server, ip_ca, IP, "/auth/finish", proof(key, challenge))
        move = {"moveFrom": f"https://{IP}:{server.server_port}"}
        _, migration, _ = request(server, ca, NAME, "/auth/login", credentials | move)
        entered, release, finishing = threading.Event(), threading.Event(), threading.Event()
        read_ids, finish = server.relay.store.active_ids, server.auth.finish

        def paused_read(identity):
            entered.set()
            assert release.wait(5)
            return read_ids(identity)

        def observe_finish(*args):
            finishing.set()
            return finish(*args)

        monkeypatch.setattr(server.relay.store, "active_ids", paused_read)
        monkeypatch.setattr(server.auth, "finish", observe_finish)
        headers = {"Cookie": cookie.split(";")[0], "X-ECNU-Device": device}
        active = workers.submit(request, server, ip_ca, IP, "/v1/pair/active", headers=headers)
        try:
            assert entered.wait(5)
            cutover = workers.submit(request, server, ca, NAME, "/auth/finish", proof(key, migration) | move)
            assert finishing.wait(5)
            with pytest.raises(TimeoutError):
                cutover.result(timeout=0.2)
        finally:
            release.set()
        assert active.result()[0] == 200
        assert cutover.result()[0] == 200
        assert request(server, ip_ca, IP, "/v1/pair/active", headers=headers)[0] == 403


def test_both_sites_share_the_login_attempt_limit(tmp_path, monkeypatch):
    monkeypatch.setattr("v2.lan.auth.time", SimpleNamespace(monotonic=lambda: 100, time=time.time))
    with serving(tmp_path) as (server, ca):
        ip_ca = tmp_path / IP / "ECNUchat-LAN.cer"
        for index in range(25):
            cert, name = (ca, NAME) if index % 2 else (ip_ca, IP)
            response = request(server, cert, name, "/auth/login", {"username": "nobody", "password": "abc"})
            assert response[0] == (401 if index < 24 else 429)


@pytest.mark.parametrize("site", ["UPPER.local", "a.b.local", "-a.local", "demo.local/", "demo.example"])
def test_site_name_must_be_a_lowercase_local_label(tmp_path, site):
    with pytest.raises(ValueError):
        make_server(IP, 0, tmp_path, site_name=site)


def test_cert_publication_recovers_from_temporary_windows_sharing_error(tmp_path, monkeypatch):
    rename = Path.rename
    blocked = True

    def transient_lock(path, destination):
        nonlocal blocked
        if blocked and path.name == "certs":
            blocked = False
            error = PermissionError("Folder temporarily open by another program")
            error.winerror = 5
            raise error
        return rename(path, destination)

    monkeypatch.setattr(Path, "rename", transient_lock)
    ca, cert, key = certificates(tmp_path, NAME)
    assert ca.is_file()
    ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(cert, key)
