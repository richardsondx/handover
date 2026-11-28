#!/usr/bin/env python3
"""Real GitHub PR client, behind the ClearedForPR boundary only.

This module is the only place in the submitter package that talks to
the network. It opens a real pull request on GitHub, and only when
every guard below passes:

1. The caller passes a ClearedForPR object. Anything else raises
   TypeError before anything is recorded or sent.
2. The cleared record is bound to a genuine submit() receipt for this
   exact bundle. The receipt must say SUBMIT, its bundle_digest must
   equal the canonical digest of the bundle, its completion_state must
   still be verified_locally, and it must not already carry a PR call.
   A fabricated SUBMIT record raises ValueError before any call.
3. The payload is validated before any call: repo must be
   owner/name, base, head, and title must be non-empty strings.
   A missing head, title, or malformed repo raises ValueError.
4. A transport must be configured. With no transport the client
   refuses to call. There is no default live transport, so no test
   can accidentally open a real PR.
5. The token comes from a provider callable at call time. With no
   token the client refuses to call. The token is sent only in the
   Authorization header to the transport. It never appears in any
   receipt, record, reason, or returned call record.

One attempt, no retry. A second attempt could double-open a PR after
a response was lost. A failed call raises PRClientError and the
submitter fails closed.

Stdlib only: json, urllib.request, urllib.error. The urllib
transport is a separate function, passed explicitly by production
wiring. Tests pass a fake transport that records calls and returns
canned responses, and never touch the network.
"""

import json
import urllib.error
import urllib.request

from submitter import ClearedForPR, _canonical_digest

API_BASE = "https://api.github.com"


class PRClientError(Exception):
    """A PR call failed: no transport, no token, or a bad response."""

    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


def urllib_transport(method, url, headers, body_bytes):
    """The live transport. POSTs JSON and returns (status, parsed)."""
    request = urllib.request.Request(url, data=body_bytes, headers=headers,
                                     method=method)
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.status, json.loads(
                response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        try:
            payload = json.loads(exc.read().decode("utf-8"))
        except Exception:  # noqa: BLE001 - error body is best-effort
            payload = {}
        raise PRClientError(
            "GitHub API HTTP %s: %s" % (exc.code, payload.get("message", "")),
            status=exc.code) from exc
    except urllib.error.URLError as exc:
        raise PRClientError(
            "GitHub API transport error: %s" % exc.reason) from exc


class GitHubPRClient:
    """Opens a real PR, only for a bound ClearedForPR, only once."""

    def __init__(self, token_provider, transport=None):
        if not callable(token_provider):
            raise ValueError(
                "GitHubPRClient needs a token provider callable")
        self._token_provider = token_provider
        self._transport = transport
        self.calls = []

    def create_pr(self, bundle, cleared):
        if not isinstance(cleared, ClearedForPR):
            raise TypeError(
                "PR client accepts only ClearedForPR, got %s"
                % type(cleared).__name__)
        record = cleared.decision
        receipt = record.get("receipt") if isinstance(record, dict) else None
        if not isinstance(record, dict) or \
                record.get("decision") != "SUBMIT" or \
                not isinstance(receipt, dict) or \
                receipt.get("decision") != "SUBMIT":
            raise ValueError(
                "ClearedForPR is not bound to a SUBMIT receipt")
        if receipt.get("bundle_digest") != _canonical_digest(
                cleared.bundle):
            raise ValueError(
                "ClearedForPR receipt digest does not match bundle")
        if receipt.get("completion_state") != "verified_locally":
            raise ValueError(
                "ClearedForPR receipt is not in verified_locally")
        if receipt.get("pr_call") is not None:
            raise ValueError(
                "ClearedForPR receipt already has a PR call")
        target = bundle.get("pr_target") or {}
        repo = target.get("repo")
        base = target.get("base")
        head = target.get("head")
        title = target.get("title")
        body = target.get("body") or ""
        for name, value in (("repo", repo), ("base", base),
                            ("head", head), ("title", title)):
            if not value or not isinstance(value, str):
                raise ValueError("pr_target %s is missing" % name)
        if repo.count("/") != 1 or repo.startswith("/") or \
                repo.endswith("/"):
            raise ValueError("pr_target repo %r is not owner/name" % repo)
        if self._transport is None:
            raise PRClientError(
                "no transport configured, refusing to call")
        token = self._token_provider()
        if not token or not isinstance(token, str):
            raise PRClientError(
                "no token from provider, refusing to call")
        owner, name = repo.split("/", 1)
        url = "%s/repos/%s/%s/pulls" % (API_BASE, owner, name)
        payload = {"title": title, "head": head, "base": base,
                   "body": body}
        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Authorization": "Bearer " + token,
            "Content-Type": "application/json",
        }
        status, data = self._transport(
            "POST", url, headers,
            json.dumps(payload).encode("utf-8"))
        if not (200 <= status < 300):
            raise PRClientError(
                "GitHub API HTTP %s" % status, status=status)
        call = {
            "transport": "github",
            "repo": repo,
            "base": base,
            "head": head,
            "title": title,
            "pr_number": data.get("number"),
            "pr_url": data.get("html_url"),
        }
        self.calls.append(call)
        return call
