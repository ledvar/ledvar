# Changelog

All notable changes to the **Ledvar protocol** are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). This project versions
the **protocol** (`SPEC.md` / `DIFF.md`), not any implementation — the reference crates version
independently (see [`README.md`](README.md#implementations)). Only a change in **protocol MAJOR**
begins a new hash universe. While MAJOR is `0`, a **MINOR** bump MAY change the canonical form (and
therefore hashes) and a **PATCH** MUST NOT; from MAJOR ≥ 1 onward, MINOR and PATCH never change a hash
(see [`SPEC.md` §10](SPEC.md)).

## [Unreleased]

### Fixed
- **The `LICENSE` file is now the verbatim text of the Apache License 2.0. This is not a change of
  licence.** The specification, examples and tools have been under the Apache License 2.0 since the
  first release, and the README and `NOTICE` have said so all along. The `LICENSE` file, though, was
  not a faithful copy of that licence: several clauses were worded differently from the official
  text. It is now the official text, byte for byte, as published at
  <https://www.apache.org/licenses/LICENSE-2.0.txt> (SHA-256
  `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30`). The copyright notice is where
  it has always been, in `NOTICE`. **The protocol itself is unchanged**: no rule, no canonical form
  and no hash moves. Versions published before this one carry the earlier file; they are offered
  under the Apache License 2.0 all the same.

## [0.1.0] — 2026-07-12

Initial public draft of the Ledvar protocol (**MAJOR 0**).

### Added
- **Core specification** ([`SPEC.md`](SPEC.md)): the data model (Snapshot, Node, Ref); node identity
  and content hashing over a fixed canonical form (SHA-256 of a JCS-derived JSON, ordered by Unicode
  code point); well-formedness rules; protocol versioning; and conformance.
- **Optional companion standard** ([`DIFF.md`](DIFF.md)): the `StateStatus` vocabulary
  (`Baseline` / `Added` / `Removed` / `Unchanged` / `Modified`) for *representing* a comparison of two
  snapshots. Not part of core conformance.
- **Modeling guide** ([`GUIDE.md`](GUIDE.md)): non-normative guidance for collector authors
  (identity choice, value normalization, ordering, non-Unicode bytes, snapshot scope).
- **Manifesto** ([`MANIFESTO.md`](MANIFESTO.md)): the principles the project commits to.
- **Conformance vectors** ([`examples/CONFORMANCE.md`](examples/CONFORMANCE.md)): ground-truth
  `identity_key` / `content_hash` values across multiple domains, example nodes in four serializations
  (JSON, YAML, XML, textproto), the `reject-*` ill-formedness vectors, and a standalone stdlib-only
  verifier ([`tools/conformance_check.py`](tools/conformance_check.py)).
- **Licensing and name policy**: Apache-2.0 ([`LICENSE`](LICENSE), [`NOTICE`](NOTICE)) for the
  specification, examples, and tools; a separate name/trademark policy ([`TRADEMARKS.md`](TRADEMARKS.md)).

### Status
Draft, protocol **MAJOR 0**. The data model and canonical form remain open to change until a non-zero
MAJOR is published; after that, the canonical hashing form is **permanent** for that MAJOR.

[0.1.0]: https://github.com/ledvar/ledvar/releases/tag/v0.1.0
