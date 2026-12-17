#!/usr/bin/env python3
"""Shared provenance primitives for Handover research mode.

Used by scripts/run-test.py (the isolated runner) and by
scripts/check-research-mode.py (the checker). Stdlib only.

A run log is a JSONL file. Each line is one sealed record:

  core fields   the record content (type, seq, prevHash, run fields)
  recordHash    sha256 of the canonical JSON of the core fields
  recordHmac    HMAC-SHA256 of recordHash under the per-run key

Records form a chain: seq counts from 0, and each record's prevHash is
the previous record's recordHash. The first record's prevHash is the
genesis hash, 64 zero characters.

What this proves, and what it does not: a sealed chain proves the log
was not edited, reordered, or truncated by anyone who never held the
key, once the final head is anchored outside the log. It does not prove
anything against whoever holds the key or controls the machine. See
README.md, "Provenance and statement fidelity", for the trust limits.
"""

import hashlib
import hmac
import json

GENESIS_HASH = "0" * 64

RECORD_TYPES = {"start", "finish"}

# Environment fields every runner output must carry. The checker
# requires their presence. It does not treat them as verified fact
# beyond the runner's own report.
REQUIRED_ENV_KEYS = ("os", "arch", "pythonVersion", "cwd", "envKeys", "timeoutSec")
FINISH_ENV_KEYS = REQUIRED_ENV_KEYS + ("durationMs",)

START_FIELDS = (
    "type", "seq", "prevHash", "runId", "testId", "author",
    "specSha", "graphSpecSha", "inputSha", "startedAt", "runnerVersion",
    "isolationMode", "environment",
)

FINISH_FIELDS = (
    "type", "seq", "prevHash", "runId", "testId", "startSeq",
    "specSha", "graphSpecSha", "runnerOutputSha", "runnerOutput", "stderr",
    "finishedAt", "durationMs",
)


def canonical_json(obj):
    """One canonical byte form for hashing: sorted keys, no spaces.
    Matches the canonical form in check-research-mode.py."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def content_hash(obj):
    """sha256 hex of the canonical JSON of obj."""
    return hashlib.sha256(canonical_json(obj)).hexdigest()


def file_hash(path):
    """sha256 hex of a file's raw bytes."""
    digest = hashlib.sha256()
    with open(path, "rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_key(key_file=None, key_hex=None):
    """Return the per-run HMAC key as bytes. The key file holds hex
    text (64 characters for a 32-byte key). Raises ValueError on a
    missing or malformed key."""
    if key_hex is None:
        if key_file is None:
            raise ValueError("no key file and no key given")
        with open(key_file, "r", encoding="utf-8") as fh:
            key_hex = fh.read().strip()
    try:
        key = bytes.fromhex(key_hex)
    except ValueError:
        raise ValueError("key is not valid hex")
    if len(key) < 16:
        raise ValueError("key is shorter than 16 bytes")
    return key


def record_core(record):
    """The record without its seal fields. Hashing and HMAC cover
    exactly this dict."""
    return {k: v for k, v in record.items() if k not in ("recordHash", "recordHmac")}


def seal_record(key, record):
    """Return a copy of record with recordHash and recordHmac set.
    The input record must not carry seal fields already."""
    sealed = dict(record)
    sealed.pop("recordHash", None)
    sealed.pop("recordHmac", None)
    digest = content_hash(sealed)
    sealed["recordHash"] = digest
    sealed["recordHmac"] = hmac.new(key, digest.encode("utf-8"), hashlib.sha256).hexdigest()
    return sealed


def verify_record(key, record):
    """True when recordHash matches the core fields and recordHmac
    matches recordHash under key."""
    if not isinstance(record, dict):
        return False
    digest = record.get("recordHash")
    mac = record.get("recordHmac")
    if not isinstance(digest, str) or not isinstance(mac, str):
        return False
    if content_hash(record_core(record)) != digest:
        return False
    expected = hmac.new(key, digest.encode("utf-8"), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, mac)


def validate_record_shape(record):
    """Return a list of shape errors for one record (no seal or chain
    checks). An empty list means the record carries every field its
    type requires."""
    errors = []
    if not isinstance(record, dict):
        return ["a log record is not an object"]
    rtype = record.get("type")
    if rtype not in RECORD_TYPES:
        return [f"a log record has type {rtype!r}, not start or finish"]
    fields = START_FIELDS if rtype == "start" else FINISH_FIELDS
    for field in fields:
        if field not in record:
            errors.append(f"{rtype} record for {record.get('testId', '?')!r} has no {field}")
    if not isinstance(record.get("seq"), int) or isinstance(record.get("seq"), bool):
        errors.append(f"{rtype} record for {record.get('testId', '?')!r} has no integer seq")
    env = record.get("environment") if rtype == "start" else (record.get("runnerOutput") or {}).get("environment")
    if rtype == "start":
        if not isinstance(env, dict):
            errors.append(f"start record for {record.get('testId', '?')!r} environment is not an object")
        else:
            for k in REQUIRED_ENV_KEYS:
                if k not in env:
                    errors.append(f"start record for {record.get('testId', '?')!r} environment has no {k}")
        if record.get("isolationMode") != "tempdir":
            errors.append(f"start record for {record.get('testId', '?')!r} isolationMode is not tempdir")
    else:
        output = record.get("runnerOutput")
        if not isinstance(output, dict):
            errors.append(f"finish record for {record.get('testId', '?')!r} runnerOutput is not an object")
        else:
            if not isinstance(output.get("stdout"), str):
                errors.append(f"finish record for {record.get('testId', '?')!r} runnerOutput has no stdout")
            if not isinstance(output.get("exitCode"), int) or isinstance(output.get("exitCode"), bool):
                errors.append(f"finish record for {record.get('testId', '?')!r} runnerOutput has no integer exitCode")
            if not isinstance(output.get("artifactHashes"), dict):
                errors.append(f"finish record for {record.get('testId', '?')!r} runnerOutput has no artifactHashes")
            if not isinstance(env, dict):
                errors.append(f"finish record for {record.get('testId', '?')!r} runnerOutput environment is not an object")
            else:
                for k in FINISH_ENV_KEYS:
                    if k not in env:
                        errors.append(f"finish record for {record.get('testId', '?')!r} environment has no {k}")
            if isinstance(output, dict) and "runnerOutputSha" not in record:
                pass  # covered by FINISH_FIELDS above
            if record.get("runnerOutputSha") != content_hash(output):
                errors.append(f"finish record for {record.get('testId', '?')!r} runnerOutputSha does not match its runnerOutput")
    return errors


def verify_chain(key, records):
    """Verify a whole log: shape, contiguous seq from 0, prevHash
    chain from the genesis hash, and every seal. Returns a list of
    error strings; an empty list means the chain is intact."""
    errors = []
    prev = GENESIS_HASH
    for i, record in enumerate(records):
        if not isinstance(record, dict):
            errors.append(f"log line {i} is not an object")
            prev = None
            continue
        errors.extend(f"log line {i}: {e}" for e in validate_record_shape(record))
        if record.get("seq") != i:
            errors.append(f"log line {i} has seq {record.get('seq')!r}, expected {i}")
        if prev is not None and record.get("prevHash") != prev:
            errors.append(f"log line {i} prevHash does not match the previous recordHash")
        if not verify_record(key, record):
            errors.append(f"log line {i} has an invalid recordHash or recordHmac")
        prev = record.get("recordHash") if isinstance(record.get("recordHash"), str) else None
    return errors


def chain_head(records):
    """The recordHash of the last record, or the genesis hash for an
    empty log."""
    if not records:
        return GENESIS_HASH
    return records[-1].get("recordHash", GENESIS_HASH)
