#!/usr/bin/env python3
"""Build a signed CRX3 package from an extension ZIP.

Only the Python standard library and the ``openssl`` CLI are required.
The layout follows Chromium's ``components/crx_file/crx3.proto``:

    "Cr24" | u32le version | u32le header_size | CrxFileHeader | ZIP archive
"""

from __future__ import annotations

import argparse
import hashlib
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

MAGIC = b"Cr24"
FORMAT_VERSION = 3
SIGNED_DATA_PREFIX = b"CRX3 SignedData\x00"


def varint(value: int) -> bytes:
    """Encode an unsigned integer as a protobuf varint."""
    encoded = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            encoded.append(byte | 0x80)
        else:
            encoded.append(byte)
            return bytes(encoded)


def bytes_field(field_number: int, payload: bytes) -> bytes:
    """Encode a length-delimited protobuf field."""
    return varint((field_number << 3) | 2) + varint(len(payload)) + payload


def openssl(*args: str, stdin: bytes | None = None) -> bytes:
    """Run openssl and return stdout, exiting with a readable error on failure."""
    try:
        result = subprocess.run(
            ["openssl", *args],
            input=stdin,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )
    except FileNotFoundError:
        sys.exit("openssl is required but was not found in PATH")
    except subprocess.CalledProcessError as exc:
        message = exc.stderr.decode("utf-8", errors="replace").strip()
        sys.exit(f"openssl {' '.join(args)} failed: {message}")
    return result.stdout


def encode_extension_id(crx_id: bytes) -> str:
    """Convert the 16-byte CRX ID into the 32-letter Chrome extension ID."""
    return "".join(chr(ord("a") + nibble) for byte in crx_id for nibble in (byte >> 4, byte & 0x0F))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zip", required=True, type=Path, help="Extension ZIP (manifest.json at its root)")
    parser.add_argument("--key", required=True, type=Path, help="RSA private key in PEM format")
    parser.add_argument("--output", required=True, type=Path, help="Output .crx file")
    args = parser.parse_args()

    archive = args.zip.read_bytes()
    if not archive.startswith(b"PK"):
        sys.exit(f"{args.zip} is not a ZIP archive")

    if not args.key.is_file():
        sys.exit(f"private key not found: {args.key}")

    # The public key in the proof is a DER-encoded X.509 SubjectPublicKeyInfo.
    public_key_der = openssl("rsa", "-in", str(args.key), "-pubout", "-outform", "DER")
    public_key_pem = openssl("rsa", "-in", str(args.key), "-pubout")

    # A developer proof's crx_id is the first 128 bits of SHA-256(public_key).
    crx_id = hashlib.sha256(public_key_der).digest()[:16]
    signed_header_data = bytes_field(1, crx_id)  # SignedData { crx_id: 1 }

    # Every proof signs this exact byte sequence, not just the ZIP.
    signed_bytes = (
        SIGNED_DATA_PREFIX
        + struct.pack("<I", len(signed_header_data))
        + signed_header_data
        + archive
    )

    with tempfile.TemporaryDirectory() as temp_dir:
        data_path = Path(temp_dir) / "signed.bin"
        signature_path = Path(temp_dir) / "signature.bin"
        public_path = Path(temp_dir) / "public.pem"
        data_path.write_bytes(signed_bytes)
        public_path.write_bytes(public_key_pem)

        signature = openssl("dgst", "-sha256", "-sign", str(args.key), str(data_path))
        signature_path.write_bytes(signature)

        # Self-check: make sure the signature validates before publishing anything.
        subprocess.run(
            [
                "openssl", "dgst", "-sha256",
                "-verify", str(public_path),
                "-signature", str(signature_path),
                str(data_path),
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=True,
        )

    proof = bytes_field(1, public_key_der) + bytes_field(2, signature)
    header = bytes_field(2, proof) + bytes_field(10000, signed_header_data)

    crx = MAGIC + struct.pack("<II", FORMAT_VERSION, len(header)) + header + archive
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(crx)

    print(f"CRX3 written to {args.output} ({len(crx)} bytes)")
    print(f"Extension ID: {encode_extension_id(crx_id)}")


if __name__ == "__main__":
    main()
