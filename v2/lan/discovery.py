"""Publish a stable HTTPS hostname on the selected LAN interface."""
import hashlib
import ipaddress
import re
import socket
from contextlib import contextmanager
from time import monotonic, sleep


_LOCAL_NAME = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.local")
_LAN_NETWORKS = tuple(map(ipaddress.IPv4Network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))


def is_site_name(name: str) -> bool:
    return bool(_LOCAL_NAME.fullmatch(name))


def default_site_name() -> str:
    machine = socket.gethostname().split(".", 1)[0].lower()
    name = f"ecnuchat-{machine}.local"
    if is_site_name(name):
        return name
    # Give machines with non-DNS names a repeatable, valid label.
    digest = hashlib.sha256(machine.encode()).hexdigest()[:16]
    return f"ecnuchat-{digest}.local"


def current_interface_address(index: int, previous: str) -> str | None:
    import ifaddr
    for adapter in ifaddr.get_adapters():
        if adapter.index == index:
            ipv4 = (ipaddress.IPv4Address(ip.ip) for ip in adapter.ips if ip.is_IPv4)
            addresses = [str(ip) for ip in ipv4 if any(ip in net for net in _LAN_NETWORKS)]
            return previous if previous in addresses else next(iter(addresses), None)
    return None


@contextmanager
def announce_site(site_name: str, address: str, port: int):
    # The Qt client and legacy IP host can use name validation without installing a publisher.
    from zeroconf import IPVersion, NonUniqueNameException, ServiceInfo, Zeroconf
    if not is_site_name(site_name):
        raise ValueError("Choose one DNS label followed by .local")
    kind = "_https._tcp.local."
    info = ServiceInfo(kind, site_name.removesuffix(".local") + "." + kind,
                       server=site_name + ".", parsed_addresses=[address], port=port, host_ttl=30)
    # close() sends goodbye records for registered services and releases the sockets.
    with Zeroconf(interfaces=[address], ip_version=IPVersion.V4Only) as publisher:
        try:
            publisher.register_service(info)
        except NonUniqueNameException as error:
            raise ValueError(f"{site_name} is already in use on this LAN") from error
        yield


def serve_site(site_name, initial_address, interface_index, open_server, stop_requested):
    """Reopen the HTTPS listener and multicast sockets when the selected adapter moves."""
    last_address = initial_address
    try:
        while not stop_requested(last_address):
            address = (initial_address if interface_index is None else
                       current_interface_address(interface_index, last_address))
            if address is None:
                sleep(0.5)
                continue
            last_address = address
            try:
                with open_server(address) as server, announce_site(site_name, address, server.server_port):
                    server.timeout = 0.5
                    next_check = monotonic() + 2
                    while not stop_requested(address):
                        server.handle_request()
                        if interface_index is not None and monotonic() >= next_check:
                            if current_interface_address(interface_index, address) != address:
                                break
                            next_check = monotonic() + 2
                    else:
                        return
            except OSError:
                # DHCP can remove an address between enumeration and socket bind.
                if interface_index is None or current_interface_address(interface_index, address) == address:
                    raise
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    print(default_site_name())
