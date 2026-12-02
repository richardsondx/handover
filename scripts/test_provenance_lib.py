#!/usr/bin/env python3
"""Unit tests for scripts/provenance_lib.py. Stdlib only.

Run from the repo root: python3 scripts/test_provenance_lib.py
Exit 0 only when every test passes.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provenance_lib as pl

KEY = bytes(range(32))
OTHER_KEY = bytes(reversed(range(32)))

ENV_START = {
    "os": "linux", "arch": "x86_64", "pythonVersion": "3.12.3",
    "cwd": "/tmp/x", "envKeys": ["PATH"], "timeoutSec": 30,
}
ENV_FINISH = dict(ENV_START, durationMs=12)


def start_record(seq=0, prev=pl.GENESIS_HASH):
    return {
        "type": "start", "seq": seq, "prevHash": prev,
        "runId": "run-1", "testId": "t1", "author": "author-1",
        "specSha": "a" * 64, "graphSpecSha": "f" * 64, "inputSha": "b" * 64,
        "startedAt": "2026-12-02T00:00:00Z", "runnerVersion": "c" * 64,
        "isolationMode": "tempdir", "environment": dict(ENV_START),
    }


def finish_record(seq=1, prev="d" * 64):
    output = {
        "stdout": "ok\n", "exitCode": 0,
        "environment": dict(ENV_FINISH),
        "artifactHashes": {"out.txt": "e" * 64},
    }
    return {
        "type": "finish", "seq": seq, "prevHash": prev,
        "runId": "run-1", "testId": "t1", "startSeq": 0,
        "specSha": "a" * 64, "graphSpecSha": "f" * 64, "runnerOutputSha": pl.content_hash(output),
        "runnerOutput": output, "stderr": "",
        "finishedAt": "2026-12-02T00:00:01Z", "durationMs": 12,
    }


class HashTests(unittest.TestCase):
    def test_canonical_hash_ignores_key_order(self):
        self.assertEqual(pl.content_hash({"b": 1, "a": 2}),
                         pl.content_hash({"a": 2, "b": 1}))

    def test_canonical_hash_changes_with_content(self):
        self.assertNotEqual(pl.content_hash({"a": 1}), pl.content_hash({"a": 2}))


class SealTests(unittest.TestCase):
    def test_sealed_record_verifies(self):
        sealed = pl.seal_record(KEY, start_record())
        self.assertTrue(pl.verify_record(KEY, sealed))

    def test_one_bit_mutation_fails(self):
        sealed = pl.seal_record(KEY, start_record())
        sealed["author"] = "author-2"
        self.assertFalse(pl.verify_record(KEY, sealed))

    def test_wrong_key_fails(self):
        sealed = pl.seal_record(KEY, start_record())
        self.assertFalse(pl.verify_record(OTHER_KEY, sealed))

    def test_valid_sha_without_hmac_fails(self):
        record = start_record()
        record["recordHash"] = pl.content_hash(record)
        record["recordHmac"] = "0" * 64
        self.assertFalse(pl.verify_record(KEY, record))


class ChainTests(unittest.TestCase):
    def sealed_chain(self):
        first = pl.seal_record(KEY, start_record())
        second = pl.seal_record(KEY, finish_record(prev=first["recordHash"]))
        return [first, second]

    def test_intact_chain_passes(self):
        self.assertEqual(pl.verify_chain(KEY, self.sealed_chain()), [])

    def test_edited_line_fails(self):
        chain = self.sealed_chain()
        chain[1]["runnerOutput"]["stdout"] = "tampered\n"
        self.assertTrue(pl.verify_chain(KEY, chain))

    def test_reordered_lines_fail(self):
        chain = self.sealed_chain()
        self.assertTrue(pl.verify_chain(KEY, [chain[1], chain[0]]))

    def test_truncated_chain_still_verifies_but_head_changes(self):
        chain = self.sealed_chain()
        self.assertEqual(pl.verify_chain(KEY, chain[:1]), [])
        self.assertNotEqual(pl.chain_head(chain[:1]), pl.chain_head(chain))

    def test_head_of_empty_log_is_genesis(self):
        self.assertEqual(pl.chain_head([]), pl.GENESIS_HASH)

    def test_shape_errors_named(self):
        record = start_record()
        del record["environment"]["os"]
        errors = pl.validate_record_shape(record)
        self.assertTrue(any("os" in e for e in errors))


class KeyTests(unittest.TestCase):
    def test_short_key_rejected(self):
        with self.assertRaises(ValueError):
            pl.load_key(key_hex="ab" * 8)

    def test_hex_key_loads(self):
        self.assertEqual(pl.load_key(key_hex="ab" * 32), bytes.fromhex("ab" * 32))


if __name__ == "__main__":
    unittest.main(verbosity=1)
