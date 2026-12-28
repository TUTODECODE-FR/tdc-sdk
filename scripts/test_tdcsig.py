# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 TUTODECODE Association <contact@tutodecode.org>
"""Tests for scripts/tdcsig.py: python3 -m unittest scripts/test_tdcsig.py"""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import tdcsig
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ed25519, mldsa

DATA = b'course "demo" {\n  title "Demo"\n}\n'


class HybridSignatureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ed = ed25519.Ed25519PrivateKey.generate()
        cls.pq = mldsa.MLDSA87PrivateKey.generate()
        cls.ed_pub = cls.ed.public_key().public_bytes_raw()
        cls.pq_pub = cls.pq.public_key().public_bytes_raw()
        cls.doc = tdcsig.sign_bytes(DATA, "demo.tdc", cls.ed, cls.pq, issued=1765100000)

    def test_valid_hybrid(self):
        tdcsig.verify_bytes(DATA, self.doc, self.ed_pub, self.pq_pub, require_pq=True)

    def test_stage1_ignores_sig_pq_without_pq_key(self):
        doc = dict(self.doc, sig_pq="00")
        tdcsig.verify_bytes(DATA, doc, self.ed_pub)

    def test_bad_sig_pq_rejected_when_pq_key_set(self):
        doc = copy.deepcopy(self.doc)
        doc["sig_pq"] = ("ff" if doc["sig_pq"][:2] != "ff" else "00") + doc["sig_pq"][2:]
        with self.assertRaisesRegex(tdcsig.SignatureError, "post-quantique"):
            tdcsig.verify_bytes(DATA, doc, self.ed_pub, self.pq_pub)

    def test_require_pq_refuses_stripped_signature(self):
        doc = {k: v for k, v in self.doc.items() if k != "sig_pq"}
        tdcsig.verify_bytes(DATA, doc, self.ed_pub, self.pq_pub)  # stage 2 allows
        with self.assertRaisesRegex(tdcsig.SignatureError, "absente"):
            tdcsig.verify_bytes(DATA, doc, self.ed_pub, self.pq_pub, require_pq=True)

    def test_tampered_data_rejected(self):
        with self.assertRaisesRegex(tdcsig.SignatureError, "différent"):
            tdcsig.verify_bytes(DATA + b" ", self.doc, self.ed_pub, self.pq_pub)

    def test_downgrade_of_issued_breaks_signature(self):
        doc = dict(self.doc, issued=self.doc["issued"] + 1)
        with self.assertRaisesRegex(tdcsig.SignatureError, "Ed25519"):
            tdcsig.verify_bytes(DATA, doc, self.ed_pub, self.pq_pub)

    def test_wrong_ed_key_rejected(self):
        other = ed25519.Ed25519PrivateKey.generate().public_key().public_bytes_raw()
        with self.assertRaisesRegex(tdcsig.SignatureError, "Ed25519"):
            tdcsig.verify_bytes(DATA, self.doc, other, self.pq_pub)

    def test_pq_signature_uses_context(self):
        msg = tdcsig.sig_message(self.doc["sha256"], self.doc["size"], self.doc["issued"])
        sig = bytes.fromhex(self.doc["sig_pq"])
        self.pq.public_key().verify(sig, msg, tdcsig.PQ_CONTEXT)
        with self.assertRaises(InvalidSignature):
            self.pq.public_key().verify(sig, msg)  # no context -> must fail

    def test_bool_size_rejected(self):
        with self.assertRaises(tdcsig.SignatureError):
            tdcsig.verify_bytes(DATA, dict(self.doc, size=True), self.ed_pub)

    def test_go_vector_interop(self):
        """Signature produced by Go (filippo.io/mldsa, as in T2C Phantom)."""
        with open(os.path.join(HERE, "testdata", "go_hybrid_vector.json"), encoding="utf-8") as f:
            v = json.load(f)
        ed = ed25519.Ed25519PrivateKey.from_private_bytes(bytes.fromhex(v["ed_seed"]))
        pq = mldsa.MLDSA87PrivateKey.from_seed_bytes(bytes.fromhex(v["pq_seed"]))
        pq_pub = pq.public_key().public_bytes_raw()
        self.assertEqual(hashlib.sha256(pq_pub).hexdigest(), v["pq_pub_sha256"])
        tdcsig.verify_bytes(v["data"].encode(), v["sig"], ed.public_key().public_bytes_raw(),
                            pq_pub, require_pq=True)


class KeyFileAndCliTest(unittest.TestCase):
    def test_keygen_sign_verify_cli(self):
        with tempfile.TemporaryDirectory() as d:
            cli = [sys.executable, os.path.join(HERE, "..", "tdc")]
            base = os.path.join(d, "test")
            out = subprocess.run(cli + ["keygen", base], capture_output=True, text=True, check=True).stdout
            ed_pub = out.split("Ed25519   : ")[1].split()[0]
            for suffix in (".ed25519.key", ".mldsa87.key"):
                self.assertEqual(os.stat(base + suffix).st_mode & 0o777, 0o600)
            # keygen must never overwrite.
            self.assertNotEqual(subprocess.run(cli + ["keygen", base], capture_output=True, check=False).returncode, 0)

            course = os.path.join(d, "demo.tdc")
            with open(course, "wb") as f:
                f.write(DATA)
            subprocess.run(cli + ["sign", course, "--key", base + ".ed25519.key",
                                  "--pq-key", base + ".mldsa87.key"], check=True, capture_output=True)
            verify = cli + ["verify", course, "--pub", ed_pub, "--pq-pub", "@" + base + ".mldsa87.pub",
                            "--require-pq"]
            self.assertEqual(subprocess.run(verify, capture_output=True, check=False).returncode, 0)

            with open(course, "ab") as f:
                f.write(b"#")
            self.assertEqual(subprocess.run(verify, capture_output=True, check=False).returncode, 1)

    def test_world_readable_key_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "k")
            with open(p, "w") as f:
                f.write("ed25519:" + "00" * 32)
            os.chmod(p, 0o644)
            with self.assertRaisesRegex(tdcsig.SignatureError, "0600"):
                tdcsig.load_ed_private(p)

    def test_pq_key_rejected_as_ed_key(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "k")
            fd = os.open(p, os.O_WRONLY | os.O_CREAT, 0o600)
            os.write(fd, ("mldsa87:" + "00" * 32).encode())
            os.close(fd)
            with self.assertRaisesRegex(tdcsig.SignatureError, "préfixe"):
                tdcsig.load_ed_private(p)


if __name__ == "__main__":
    unittest.main()
