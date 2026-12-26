# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 TUTODECODE Association <contact@tutodecode.org>
"""
Detached hybrid signatures for .tdc course files (Ed25519 + ML-DSA-87).

Wire format (<file>.sig.json), identical to t2c-serv pkg/tdc and checked by
T2DECODE (PhantomCoursesService):

    {"file": "cours.tdc", "sha256": "<hex>", "size": <int>,
     "issued": <unix>, "sig": "<ed25519 hex>", "sig_pq": "<ml-dsa-87 hex>"}

Signed bytes (both algorithms sign the SAME bytes):

    t2c/cours/v1\\n<sha256 hex>\\n<size>\\n<issued>

ML-DSA-87 uses the FIPS 204 context "t2c/hybrid/ed25519+mldsa87/v1", as in
T2C Phantom pkg/trust/pq.go. Verification rules mirror the Go code:
  - no PQ public key given  -> "sig_pq" is ignored (stage 1);
  - PQ public key given     -> a present "sig_pq" MUST verify;
  - require_pq              -> "sig_pq" is mandatory.

Key files are 0600 text files: "ed25519:<32-byte seed hex>" and
"mldsa87:<32-byte seed hex>" (same format as T2C Phantom GeneratePQKey).
The Ed25519 signature is always required.
"""

import hashlib
import json
import os
import stat
import time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ed25519, mldsa

DOMAIN = "t2c/cours/v1"
PQ_CONTEXT = b"t2c/hybrid/ed25519+mldsa87/v1"
ED_PREFIX = "ed25519:"
PQ_PREFIX = "mldsa87:"
ED_SIG_SIZE = 64
PQ_SIG_SIZE = 4627
PQ_PUB_SIZE = 2592
MAX_FILE_SIZE = 16 << 20  # same cap as T2DECODE


class SignatureError(Exception):
    """Raised when a file or its signature is rejected."""


def sig_message(sha256_hex, size, issued):
    return f"{DOMAIN}\n{sha256_hex}\n{size}\n{issued}".encode()


# ─── Keys ────────────────────────────────────────────────────

def _write_secret(path, text):
    # O_EXCL: never overwrite an existing key.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(text + "\n")


def _read_secret(path, prefix):
    mode = os.stat(path).st_mode
    if mode & (stat.S_IRWXG | stat.S_IRWXO):
        raise SignatureError(f"{path} doit être en 0600 (actuel {oct(mode & 0o777)})")
    with open(path, encoding="utf-8") as f:
        text = f.read().strip()
    if not text.startswith(prefix):
        raise SignatureError(f"{path} : préfixe « {prefix} » attendu")
    try:
        seed = bytes.fromhex(text[len(prefix):])
    except ValueError as exc:
        raise SignatureError(f"{path} : graine hexadécimale invalide") from exc
    if len(seed) != 32:
        raise SignatureError(f"{path} : graine de 32 octets attendue")
    return seed


def generate_keys(base):
    """Writes <base>.ed25519.key and <base>.mldsa87.key; returns public hexes."""
    ed = ed25519.Ed25519PrivateKey.generate()
    pq = mldsa.MLDSA87PrivateKey.generate()
    ed_path, pq_path = base + ".ed25519.key", base + ".mldsa87.key"
    for p in (ed_path, pq_path):
        if os.path.exists(p):
            raise SignatureError(f"{p} existe déjà (refus d'écraser)")
    _write_secret(ed_path, ED_PREFIX + ed.private_bytes_raw().hex())
    try:
        _write_secret(pq_path, PQ_PREFIX + pq.private_bytes_raw().hex())
    except Exception:
        os.remove(ed_path)
        raise
    return (ed.public_key().public_bytes_raw().hex(),
            pq.public_key().public_bytes_raw().hex())


def load_ed_private(path):
    return ed25519.Ed25519PrivateKey.from_private_bytes(_read_secret(path, ED_PREFIX))


def load_pq_private(path):
    return mldsa.MLDSA87PrivateKey.from_seed_bytes(_read_secret(path, PQ_PREFIX))


def parse_public_hex(value):
    """Accepts a hex string or "@path" to a file holding it."""
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8") as f:
            value = f.read()
    value = value.strip().lower()
    try:
        return bytes.fromhex(value)
    except ValueError as exc:
        raise SignatureError("clé publique hexadécimale invalide") from exc


# ─── Sign / verify ───────────────────────────────────────────

def sign_bytes(data, name, ed_key, pq_key=None, issued=None):
    if not data or len(data) > MAX_FILE_SIZE:
        raise SignatureError("fichier vide ou trop gros (> 16 Mo)")
    sha = hashlib.sha256(data).hexdigest()
    issued = int(time.time()) if issued is None else int(issued)
    msg = sig_message(sha, len(data), issued)
    doc = {"file": name, "sha256": sha, "size": len(data),
           "issued": issued, "sig": ed_key.sign(msg).hex()}
    if pq_key is not None:
        doc["sig_pq"] = pq_key.sign(msg, PQ_CONTEXT).hex()
    return doc


def verify_bytes(data, doc, ed_pub, pq_pub=None, require_pq=False):
    """Raises SignatureError unless doc is a valid signature of data."""
    if not isinstance(doc, dict):
        raise SignatureError("signature : objet JSON attendu")
    sha, size, issued, sig = (doc.get(k) for k in ("sha256", "size", "issued", "sig"))
    if not (isinstance(sha, str) and isinstance(size, int) and not isinstance(size, bool)
            and isinstance(issued, int) and not isinstance(issued, bool)
            and isinstance(sig, str)):
        raise SignatureError("signature : champs manquants ou mal typés")
    if len(data) != size or hashlib.sha256(data).hexdigest() != sha.lower():
        raise SignatureError("fichier différent de celui signé")
    msg = sig_message(sha, size, issued)

    try:
        ed_sig = bytes.fromhex(sig)
        if len(ed_sig) != ED_SIG_SIZE:
            raise ValueError
        ed25519.Ed25519PublicKey.from_public_bytes(ed_pub).verify(ed_sig, msg)
    except (ValueError, InvalidSignature) as exc:
        raise SignatureError("signature Ed25519 invalide") from exc

    sig_pq = doc.get("sig_pq")
    if sig_pq is None:
        if require_pq:
            raise SignatureError("signature post-quantique absente")
        return
    if pq_pub is None:
        if require_pq:
            raise SignatureError("clé publique ML-DSA-87 requise")
        return  # stage 1: PQ key not deployed, sig_pq ignored
    if not isinstance(sig_pq, str):
        raise SignatureError("signature post-quantique invalide")
    try:
        pq_sig = bytes.fromhex(sig_pq)
        if len(pq_sig) != PQ_SIG_SIZE or len(pq_pub) != PQ_PUB_SIZE:
            raise ValueError
        mldsa.MLDSA87PublicKey.from_public_bytes(pq_pub).verify(pq_sig, msg, PQ_CONTEXT)
    except (ValueError, InvalidSignature) as exc:
        raise SignatureError("signature post-quantique invalide") from exc


def sign_file(path, ed_key_path, pq_key_path=None, issued=None, out=None):
    with open(path, "rb") as f:
        data = f.read(MAX_FILE_SIZE + 1)
    pq = load_pq_private(pq_key_path) if pq_key_path else None
    doc = sign_bytes(data, os.path.basename(path), load_ed_private(ed_key_path), pq, issued)
    out = out or path + ".sig.json"
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, indent=2)
        f.write("\n")
    return out


def verify_file(path, ed_pub_hex, pq_pub_hex=None, require_pq=False, sig_path=None):
    with open(path, "rb") as f:
        data = f.read(MAX_FILE_SIZE + 1)
    with open(sig_path or path + ".sig.json", encoding="utf-8") as f:
        doc = json.load(f)
    pq_pub = parse_public_hex(pq_pub_hex) if pq_pub_hex else None
    verify_bytes(data, doc, parse_public_hex(ed_pub_hex), pq_pub, require_pq)
    return doc
