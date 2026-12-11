"""Create a server certificate per LAN IP or fixed DNS name, without saving CA keys."""

import ipaddress
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID
from v2.lan.discovery import is_site_name


def certificate_directory(state: Path, host: str):
    if is_site_name(host):
        # Prefix DNS names to avoid Windows device names such as con.local.
        return state / ("site-" + host)
    return state / str(ipaddress.IPv4Address(host))


def certificates(state: Path, host: str):
    folder = certificate_directory(state, host)
    ca_file, cert_file, key_file = (folder / name for name in ("ECNUchat-LAN.cer", "server.pem", "server.key"))
    if folder.exists():
        if not all(path.is_file() for path in (ca_file, cert_file, key_file)):
            raise RuntimeError(f"Incomplete certificate set in {folder}")
        return ca_file, cert_file, key_file
    root = ec.generate_private_key(ec.SECP256R1())
    leaf = ec.generate_private_key(ec.SECP256R1())
    dns = is_site_name(host)
    san = x509.DNSName(host) if dns else x509.IPAddress(ipaddress.IPv4Address(host))
    issuer = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, ("ECNUchat LAN " + host)[:64])])
    now = datetime.now(timezone.utc)
    def builder(name, key, days):
        return (x509.CertificateBuilder().issuer_name(issuer).subject_name(name)
                .public_key(key.public_key()).serial_number(x509.random_serial_number())
                .not_valid_before(now - timedelta(minutes=10)).not_valid_after(now + timedelta(days=days)))
    ca = (builder(issuer, root, 365)
          .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
          .add_extension(x509.KeyUsage(False, False, False, False, False, True, True, False, False), critical=True)
          .add_extension(x509.SubjectKeyIdentifier.from_public_key(root.public_key()), critical=False)
          .sign(root, hashes.SHA256()))
    cert = (builder(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, host[:64])]), leaf, 180)
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .add_extension(x509.SubjectAlternativeName([san]), critical=False)
            .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(root.public_key()), critical=False)
            .sign(root, hashes.SHA256()))
    # Two listeners may start against the same state. Publish a complete set
    # at once so both will load the same cert and key.
    with TemporaryDirectory(dir=state) as staging:
        ready = Path(staging) / "certs"
        ready.mkdir(mode=0o700)
        key_path = ready / key_file.name
        key_path.touch(mode=0o600)
        key_path.write_bytes(leaf.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                serialization.NoEncryption()))
        (ready / ca_file.name).write_bytes(ca.public_bytes(serialization.Encoding.DER))
        (ready / cert_file.name).write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        for attempt in range(6):
            try:
                ready.rename(folder)
                break
            except OSError as error:
                if all(path.is_file() for path in (ca_file, cert_file, key_file)):
                    break
                # Windows scanners may briefly hold a new file without
                # delete sharing, which also prevents renaming its directory.
                if getattr(error, "winerror", None) not in (5, 32) or attempt == 5:
                    raise
                sleep(0.05 * (attempt + 1))
    return ca_file, cert_file, key_file
