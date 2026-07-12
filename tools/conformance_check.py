#!/usr/bin/env python3
"""Ledvar core conformance verifier — standalone, stdlib only, independent of the Rust impl.

It re-implements the canonical form (SPEC §6.1) from scratch and proves three things:

  A. CONFORMANCE.md is internally honest — for every table row, SHA-256(canonical string shown)
     equals the hash shown. (Pure SHA-256; doesn't touch the example files or our canonicalizer.)
  B. The example files conform — recompute the canonical string AND its hash for every node in
     examples/*.json (except reject-*.json) with OUR canonicalizer, and require the resulting
     (canonical, hash) PAIR to be a table row. Matching the *pair against a row* — not "does this
     hash appear somewhere in the doc" — is what gives the check teeth: a wrong ordering (e.g. UTF-16)
     yields a canonical string + hash that is no row, so it fails, even though CONFORMANCE.md
     deliberately prints the wrong UTF-16 hashes in prose as a teaching counter-example (that prose is
     not a row, so it never creates an escape).
  C. The protection rules bite — every examples/reject-*.json is ill-formed per SPEC §9, and a
     conforming validator MUST refuse each one (the "red light" the happy-path vectors never test).

Together: the rule, the vectors, and the table all agree. Exit 0 on success, 1 on any mismatch.

This is the executable contract: a reimplementer in any language can port `canonical_content` /
`canonical_path` below, run this, and prove conformance without any Rust toolchain.

    python3 tools/conformance_check.py            # from the repo root (or anywhere)

Canonical form (SPEC §6.1), reproduced here as the single source of truth:
  - object keys and set elements sorted ascending by Unicode CODE POINT (== UTF-8 byte order),
    NOT UTF-16 code unit (Ledvar's deliberate departure from JCS);
  - sets de-duplicated; paths NOT sorted (order is identity);
  - strings escaped minimally (RFC 8259 §7): only ", \\, and U+0000..U+001F;
  - no insignificant whitespace; all output bytes UTF-8.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
EXAMPLES = REPO / "examples"
CONFORMANCE = EXAMPLES / "CONFORMANCE.md"

_ESCAPES = {'"': '\\"', "\\": "\\\\", "\b": "\\b", "\t": "\\t", "\n": "\\n", "\f": "\\f", "\r": "\\r"}


def json_string(s: str) -> str:
    """A JSON string (quotes included) with RFC 8259 §7 minimal escaping — matches JCS/the impl."""
    out = ['"']
    for ch in s:
        if ch in _ESCAPES:
            out.append(_ESCAPES[ch])
        elif ord(ch) < 0x20:
            out.append("\\u%04x" % ord(ch))
        else:
            out.append(ch)  # everything else, incl. multi-byte UTF-8, verbatim
    out.append('"')
    return "".join(out)


def canonical_path(path: list[str]) -> str:
    """canonical(path): a JSON array of segments IN ORDER (never sorted — order is identity)."""
    return "[" + ",".join(json_string(seg) for seg in path) + "]"


def canonical_content(content: dict[str, list[str]]) -> str:
    """canonical(content): object keyed by attribute, keys and each value-set sorted by CODE POINT
    (Python's default string ordering is code point), sets de-duplicated."""
    parts = []
    for key in sorted(content):  # keys ascending by code point
        values = sorted(set(content[key]))  # set: dedup + ascending by code point
        parts.append(json_string(key) + ":[" + ",".join(json_string(v) for v in values) + "]")
    return "{" + ",".join(parts) + "}"


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def iter_nodes(doc: dict):
    """Yield the node(s) in a loaded JSON doc — a single node, or every node in a snapshot's tree."""
    if isinstance(doc, dict) and "tree" in doc:
        yield from doc["tree"]
    else:
        yield doc


def _has_lone_surrogate(s: str) -> bool:
    """A code point in U+D800..U+DFFF cannot be encoded as UTF-8 — not a valid Unicode scalar value."""
    return any(0xD800 <= ord(c) <= 0xDFFF for c in s)


# SPEC §9: MAJOR.MINOR.PATCH, each 0 or a non-zero digit followed by digits (no leading zeros), no suffix.
_VERSION_RE = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")


def _labels_well_formed(labels) -> tuple[bool, str]:
    """SPEC §9: labels, if present, map string names to string values, all valid Unicode."""
    if labels is None:
        return True, ""
    if not isinstance(labels, dict):
        return False, "labels is not an object"
    for k, v in labels.items():
        if not isinstance(k, str) or not isinstance(v, str):
            return False, "label name/value is not a string"  # §9: metadata is typed, e.g. {"env":42} is ill-formed
        if _has_lone_surrogate(k) or _has_lone_surrogate(v):
            return False, "label string is not valid Unicode"  # §9: even un-hashed strings must be representable
    return True, ""


def _refs_well_formed(refs) -> tuple[bool, str]:
    """SPEC §9/§4.3: each ref, if present, carries a string `relation` and a string `target`, both
    valid Unicode. A ref missing `target` (or `relation`) is ill-formed."""
    if refs is None:
        return True, ""
    if not isinstance(refs, list):
        return False, "refs is not a list"
    for r in refs:
        if not isinstance(r, dict):
            return False, "ref is not an object"
        for field in ("relation", "target"):
            v = r.get(field)
            if not isinstance(v, str):
                return False, f"ref {field} is missing or not a string"
            if _has_lone_surrogate(v):
                return False, f"ref {field} is not valid Unicode"
    return True, ""


def well_formed(node: dict) -> tuple[bool, str]:
    """SPEC §9 well-formedness for a single node. Returns (ok, reason)."""
    path = node.get("path")
    if not isinstance(path, list) or len(path) == 0:
        return False, "empty path"
    for seg in path:
        if not isinstance(seg, str):
            return False, "path segment is not a string"
        if seg == "":
            return False, "empty path segment"
        if _has_lone_surrogate(seg):
            return False, "path segment is not valid Unicode"
    content = node.get("content", {})
    if not isinstance(content, dict):
        return False, "content is not an object"  # §9: content:null or a non-object is ill-formed (never coerced to {})
    for name, values in content.items():
        if not isinstance(name, str):
            return False, "attribute name is not a string"
        if name == "":
            return False, "empty attribute name"
        if _has_lone_surrogate(name):
            return False, "attribute name is not valid Unicode"
        if not isinstance(values, list) or len(values) == 0:
            return False, "empty attribute set"
        for v in values:
            if not isinstance(v, str):
                return False, "value is not a string"  # §4.4: non-string is the collector's to reduce, before serializing
            if _has_lone_surrogate(v):
                return False, "value is not valid Unicode"
    ok, reason = _labels_well_formed(node.get("labels"))
    if not ok:
        return False, reason
    return _refs_well_formed(node.get("refs"))


def load_flagging_dupes(text: str):
    """json.loads, but flags any duplicate object key — SPEC §9 forbids them in objects the protocol
    interprets, yet a default parser silently collapses them (last-wins), so we look with
    object_pairs_hook to actually see them. Note: this flags duplicates document-wide, a conservative
    superset of §9 (which exempts the interior of ignored unknown fields) — harmless here, since no
    conformance vector carries a duplicate key inside an unrecognized field, so it never over-rejects a
    real vector."""
    seen_dupe = []

    def hook(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            seen_dupe.append(True)
        return dict(pairs)

    return json.loads(text, object_pairs_hook=hook), bool(seen_dupe)


def main() -> int:
    if not CONFORMANCE.exists():
        print(f"FAIL: {CONFORMANCE} not found", file=sys.stderr)
        return 1
    text = CONFORMANCE.read_text(encoding="utf-8")
    ok = True
    checked_a = 0

    # --- Parse the vector rows into (canonical, hash) pairs. ---
    # Rows look like:  | domain | `<canonical>` | `<64-hex>` | `<example>` |
    # A real vector's canonical is a JSON array (path) or object (content); prose/shell rows are skipped.
    row = re.compile(r"^\|[^|]*\|\s*`(.+?)`\s*\|\s*`([0-9a-f]{64})`\s*\|", re.M)
    rows = set()  # {(canonical_string, hash)} — the executable contract
    for m in row.finditer(text):
        canon, want = m.group(1), m.group(2)
        if not (canon.startswith("[") or canon.startswith("{")):
            continue
        rows.add((canon, want))
        # Check A: the row is internally consistent.
        got = sha256_hex(canon)
        checked_a += 1
        if got != want:
            ok = False
            print(f"A MISMATCH: sha256({canon}) = {got}  but table says {want}")
    if checked_a == 0:
        ok = False
        print("A FAIL: no vector rows parsed from CONFORMANCE.md")

    # --- Check B: every example node's recomputed (canonical, hash) PAIR must BE a table row. ---
    # Distinct nodes recomputed (a node repeated across snapshots recomputes to the same pair, which is
    # one row — so we track pairs, not per-file occurrences).
    seen_pairs = set()
    for path in sorted(p for p in EXAMPLES.glob("*.json") if not p.name.startswith("reject-")):
        doc = json.loads(path.read_text(encoding="utf-8"))
        for node in iter_nodes(doc):
            pc = canonical_path(node["path"])
            cc = canonical_content(node.get("content", {}))
            for kind, canon, h in (("identity", pc, sha256_hex(pc)), ("content", cc, sha256_hex(cc))):
                seen_pairs.add((canon, h))
                if (canon, h) not in rows:
                    ok = False
                    print(f"B MISMATCH: {path.name} {kind} {canon} -> {h} is not a CONFORMANCE.md row")

    # --- Check C: every reject-*.json is ill-formed (SPEC §9) and MUST be rejected. ---
    # These are the protection rules — a "red light" the happy-path vectors never test. An
    # implementation that quietly accepts one of these hashes a document the spec forbids.
    checked_c = 0
    for path in sorted(EXAMPLES.glob("reject-*.json")):
        checked_c += 1
        doc, had_dupe = load_flagging_dupes(path.read_text(encoding="utf-8"))
        rejected, reason = (had_dupe, "duplicate object key" if had_dupe else "")
        if not rejected:
            for node in iter_nodes(doc):
                good, why = well_formed(node)
                if not good:
                    rejected, reason = True, why
                    break
        if not rejected and isinstance(doc, dict) and "tree" in doc:
            paths = [tuple(n.get("path", [])) for n in doc["tree"]]
            if len(paths) != len(set(paths)):
                rejected, reason = True, "duplicate path in snapshot"
        if not rejected and isinstance(doc, dict) and "tree" in doc:
            pv = doc.get("protocol_version")
            if not isinstance(pv, str) or not _VERSION_RE.match(pv):
                rejected, reason = True, "invalid protocol_version"  # SPEC §9 version grammar
        if not rejected and isinstance(doc, dict) and "tree" in doc:
            ts = doc.get("timestamp")
            # isinstance(True, int) is True in Python — exclude bool explicitly. A non-zero fractional
            # part (a non-integral float) is ill-formed; the N.0 boundary is producer-obligation
            # territory (SPEC §9), so only .5-style values appear as vectors. Python ints are unbounded,
            # so also enforce the signed 64-bit range the spec pins.
            if isinstance(ts, bool) or not isinstance(ts, int):
                rejected, reason = True, "timestamp is not an integer"
            elif not (-(2 ** 63) <= ts <= 2 ** 63 - 1):
                rejected, reason = True, "timestamp out of signed 64-bit range"
        if not rejected and isinstance(doc, dict):
            ok_l, why_l = _labels_well_formed(doc.get("labels"))  # snapshot-level labels (SPEC §9)
            if not ok_l:
                rejected, reason = True, why_l
        if not rejected:
            ok = False
            print(f"C MISMATCH: {path.name} was NOT rejected — SPEC §9 says it must be ill-formed")

    if ok:
        print(f"OK: {checked_a} table rows self-consistent; {len(seen_pairs)} distinct example "
              f"(canonical,hash) pairs each match a row; {checked_c} reject-*.json each correctly refused.")
        return 0
    print("CONFORMANCE CHECK FAILED", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
