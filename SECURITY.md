# Security policy

## Reporting a vulnerability

**Do not open a public issue.**

Report privately through GitHub: **[Security → Report a vulnerability](https://github.com/ledvar/ledvar/security/advisories/new)**.
If that is unavailable to you, email **maykon.lma@gmail.com** — encrypted with the
[project signing key](ledvar-public-key.asc) if you prefer
(fingerprint `750F 73CA 0EC5 9FB3 D945  CA12 911C CB7A 80D3 49FB`).

Please include what you found, how to reproduce it, and — if the finding concerns the canonical form —
the exact input bytes. A snapshot that hashes two ways is worth more than a paragraph describing one.

You will get an acknowledgement within **7 days**. There is no bounty; there is credit, if you want it.

## What counts as a vulnerability *in a specification*

This repository holds no executable code — the risk here is not memory corruption, it is **ambiguity**.
The protocol's entire promise is that the same state hashes to the same digest everywhere. Anything
that breaks that promise is a security issue, even though nothing crashes:

- **A canonical form that admits two readings.** If two conforming implementations can derive
  different bytes from the same input, the hash is no longer an identity — and a drift check that
  cannot agree with itself detects nothing.
- **A collision made reachable by the spec.** Not SHA-256 itself — the *encoding*. If two genuinely
  different states can be made to canonicalise to the same bytes (say, by injecting a separator that
  the escaping rules fail to distinguish), an attacker can make a change look like no change.
- **A well-formedness rule that lets malformed input through.** Ill-formed input must be *refused*,
  never hashed. A rule that permits what it meant to forbid is a hole.
- **A conformance vector whose stated hash is wrong.** Implementers trust those vectors to prove
  themselves correct. A wrong vector propagates the error into every implementation that "passes".

Wording bugs, unclear prose and missing examples are *not* security issues — they are ordinary issues,
and very welcome as such. Open them publicly.

## Supported versions

The protocol is at **MAJOR 0**: the canonical form may still change between MINOR versions
(see [`SPEC.md` §10](SPEC.md)). Only the **latest** published version is supported.

Once a non-zero MAJOR is published, the canonical hashing form is frozen for that MAJOR — and from
then on a hash-affecting fix cannot be a patch. It would require a new MAJOR, because every hash ever
computed under the old one would change. That is the whole reason the form is nailed down before 1.0.

## Signatures

Release artifacts and tags are signed. How to verify them:
**[ledvar.org — Verifying releases](https://ledvar.org/verifying.html)**.
