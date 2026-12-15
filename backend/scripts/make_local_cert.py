#!/usr/bin/env python
"""Phase 12.3: make a local TLS certificate for a phone on the overlay network.

Browsers allow the microphone only on HTTPS (or localhost), so a phone needs a
certificate it trusts. Two ways to get one:

1. The private overlay network (ADR-011) can issue one, for example Tailscale's
   `tailscale cert <name>.ts.net`. Point SKYLAR_TLS_CERT and SKYLAR_TLS_KEY at it.
2. Or make a self-signed one here with the overlay address in its subject names:

       uv run python scripts/make_local_cert.py --host 100.64.0.5 --host 127.0.0.1

   Then install `data/tls/cert.pem` on the phone as a trusted certificate, and
   set SKYLAR_TLS_CERT=data/tls/cert.pem and SKYLAR_TLS_KEY=data/tls/key.pem.

The files are written under `backend/data/tls/`, which Git ignores. The private
key is never printed or logged.
"""

from __future__ import annotations

import argparse
import contextlib
import ipaddress
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "data" / "tls"


def _subject_name(host: str) -> x509.GeneralName:
    try:
        return x509.IPAddress(ipaddress.ip_address(host))
    except ValueError:
        return x509.DNSName(host)


def make_certificate(
    hosts: list[str],
    out_dir: Path = DEFAULT_DIR,
    *,
    days: int = 365,
    force: bool = False,
) -> tuple[Path, Path]:
    """Write a self-signed certificate and key, valid for the given hosts."""
    if not hosts:
        raise ValueError("name at least one host, for example 127.0.0.1")
    cert_path = out_dir / "cert.pem"
    key_path = out_dir / "key.pem"
    if not force and (cert_path.exists() or key_path.exists()):
        raise FileExistsError(f"{out_dir} already has a certificate; pass --force to replace it")
    out_dir.mkdir(parents=True, exist_ok=True)

    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, hosts[0])])
    now = datetime.now(UTC)
    # The certificate is its own issuer, so trusting it on the phone is enough.
    # It is a CA only so a phone will accept it as a trusted root; it signs nothing else.
    certificate = (
        x509.CertificateBuilder()
        .subject_name(name)
        .issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - timedelta(minutes=5))
        .not_valid_after(now + timedelta(days=days))
        .add_extension(
            x509.SubjectAlternativeName([_subject_name(host) for host in hosts]),
            critical=False,
        )
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=False,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=True,
                crl_sign=True,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .add_extension(
            x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),
            critical=False,
        )
        .sign(key, hashes.SHA256())
    )
    key_path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        )
    )
    with contextlib.suppress(OSError):
        key_path.chmod(0o600)
    cert_path.write_bytes(certificate.public_bytes(serialization.Encoding.PEM))
    return cert_path, key_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--host",
        action="append",
        dest="hosts",
        help="IP address or DNS name to include; repeatable (default: 127.0.0.1, localhost)",
    )
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_DIR)
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--force", action="store_true", help="replace an existing certificate")
    options = parser.parse_args(argv)
    try:
        cert, key = make_certificate(
            options.hosts or ["127.0.0.1", "localhost"],
            options.out_dir,
            days=options.days,
            force=options.force,
        )
    except (FileExistsError, ValueError) as error:
        print(f"!! {error}", file=sys.stderr)
        return 1
    print(f"certificate: {cert}")
    print(f"key:         {key}")
    print("Set these in backend/.env:")
    print(f"SKYLAR_TLS_CERT={cert}")
    print(f"SKYLAR_TLS_KEY={key}")
    print("Install cert.pem on the phone as a trusted certificate, or use the overlay's own cert.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
