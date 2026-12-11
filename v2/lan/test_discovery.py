import http.client
import os
import socket
import ssl
import subprocess
import time
import uuid
from contextlib import closing, contextmanager
from pathlib import Path

import pytest


def test_stable_name_depends_on_machine_not_current_ip(monkeypatch):
    from v2.lan import discovery
    monkeypatch.setattr(socket, "gethostname", lambda: "Studio-PC.campus.example")
    assert discovery.default_site_name() == "ecnuchat-studio-pc.local"
    for hostname in ("实验室", "a" * 80):
        monkeypatch.setattr(socket, "gethostname", lambda: hostname)
        name = discovery.default_site_name()
        assert discovery.is_site_name(name)
        assert discovery.default_site_name() == name


@pytest.mark.parametrize("name", ["a.local", "ecnuchat-studio-pc.local", "a" * 63 + ".local"])
def test_single_local_label(name):
    from v2.lan.discovery import is_site_name
    assert is_site_name(name)


@pytest.mark.parametrize("name", ["pc", "pc.example", "pc.one.local", "-x.local", "x-.local",
                                  "x_.local", "x.local.", "a" * 64 + ".local", "x.local\n"])
def test_invalid_names(name):
    from v2.lan.discovery import is_site_name
    assert not is_site_name(name)


def test_change_or_loss_of_selected_interface(monkeypatch):
    import ifaddr
    from v2.lan.discovery import current_interface_address
    def adapter(index, *addresses):
        return ifaddr.Adapter(str(index), str(index), [ifaddr.IP(a, 24, "adapter") for a in addresses], index)
    attached = [adapter(7, "192.168.2.5"), adapter(8, "10.1.0.2")]
    monkeypatch.setattr(ifaddr, "get_adapters", lambda: attached)
    assert current_interface_address(7, "192.168.2.5") == "192.168.2.5"
    attached[0] = adapter(7, "169.254.6.2")
    assert current_interface_address(7, "192.168.2.5") is None
    attached[0] = adapter(7, "172.28.0.9")
    assert current_interface_address(7, "192.168.2.5") == "172.28.0.9"
    attached.pop(0)
    assert current_interface_address(7, "172.28.0.9") is None


def test_rebinds_and_readvertises_after_disconnect(monkeypatch):
    from v2.lan import discovery
    old, new = "10.2.0.3", "192.168.5.8"
    addresses = iter([old, None, new, new])
    monkeypatch.setattr(discovery, "current_interface_address", lambda index, previous: next(addresses))
    times = iter(range(0, 1000, 4))
    monkeypatch.setattr(discovery, "monotonic", lambda: next(times))
    monkeypatch.setattr(discovery, "sleep", lambda seconds: None)
    events = []
    class Server:
        server_port = 8443
        def handle_request(self):
            events.append("request")
    @contextmanager
    def open_server(addr):
        events.append(("listen", addr))
        yield Server()
        events.append(("close", addr))
    @contextmanager
    def announce(name, addr, port):
        events.append(("announce", name, addr, port))
        yield
        events.append(("withdraw", addr))
    monkeypatch.setattr(discovery, "announce_site", announce)
    def stop_requested(addr):
        return addr == new and events[-1:] == ["request"]
    discovery.serve_site("test-laptop.local", old, 7, open_server, stop_requested)
    assert events == [("listen", old), ("announce", "test-laptop.local", old, 8443), "request",
                      ("withdraw", old), ("close", old), ("listen", new),
                      ("announce", "test-laptop.local", new, 8443), "request", ("withdraw", new), ("close", new)]


def test_qt_fixed_origin_and_legacy_ip():
    pytest.importorskip("PySide6")
    from src.gui.lan_window import lan_origin
    assert lan_origin("https://Studio-PC.local:8443/") == "https://studio-pc.local:8443"
    assert lan_origin("https://192.168.1.5:8443") == "https://192.168.1.5:8443"
    for value in ("https://test.local.example", "http://test.local", "https://user@test.local",
                  "https://test.local:99999", "https://test.local/path", "https://one.two.local"):
        with pytest.raises(ValueError):
            lan_origin(value)


@pytest.mark.skipif(not os.getenv("ECNU_TEST_MDNS_ADDRESS"), reason="select an IPv4 interface to test multicast DNS")
def test_system_resolves_announced_address():
    from v2.lan.discovery import announce_site
    address = os.environ["ECNU_TEST_MDNS_ADDRESS"]
    name = f"ecnuchat-check-{uuid.uuid4().hex[:12]}.local"
    with announce_site(name, address, 8443):
        answers = socket.getaddrinfo(name, 8443, socket.AF_INET, socket.SOCK_STREAM)
        assert {answer[4][0] for answer in answers} == {address}


@pytest.mark.skipif(os.name != "nt" or not os.getenv("ECNU_TEST_MDNS_ADDRESS"),
                    reason="uses the active Windows LAN adapter and a temporary service")
def test_windows_launcher_serves_and_stops_named_site(tmp_path):
    address = os.environ["ECNU_TEST_MDNS_ADDRESS"]
    name = f"ecnuchat-check-{uuid.uuid4().hex[:12]}.local"
    with socket.socket() as probe:
        probe.bind((address, 0))
        port = probe.getsockname()[1]
    script = Path(__file__).with_name("Start-Lan.ps1")
    args = ["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
            "-File", str(script), "-State", str(tmp_path), "-SiteName", name, "-Port", str(port)]
    ca = tmp_path / f"site-{name}" / "ECNUchat-LAN.cer"
    with subprocess.Popen(args, creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        try:
            deadline = time.monotonic() + 25
            while True:
                assert proc.poll() is None, "Launcher exited before HTTPS was ready"
                try:
                    context = ssl.create_default_context(cadata=ca.read_bytes())
                    with closing(http.client.HTTPSConnection(name, port, context=context, timeout=3)) as client:
                        client.request("GET", "/")
                        assert client.sock.getpeername()[0] == address
                        assert client.getresponse().status == 200
                    break
                except (FileNotFoundError, socket.gaierror, ConnectionRefusedError, TimeoutError):
                    if time.monotonic() >= deadline:
                        raise
                    time.sleep(0.25)
        finally:
            if proc.poll() is None:
                subprocess.run([*args, "-StopServer"], timeout=15, check=True,
                               creationflags=subprocess.CREATE_NO_WINDOW)
                assert proc.wait(timeout=10) == 0
