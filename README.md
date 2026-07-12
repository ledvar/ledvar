<p align="center">
  <img src="brand/png/ledvar-256.png" alt="Ledvar" width="88">
</p>

# Ledvar

> An open protocol for remembering what changed.

**Documentation:** [ledvar.org](https://ledvar.org)

Ledvar represents the state of a system as a canonical, content-addressed tree, so that two such
trees can be compared — exactly and reproducibly — to reveal what changed. Like a ledger where every
entry is kept and nothing is erased, it records each day's state over the last and shows exactly what
moved.

## Background

I've administered IT infrastructure for more than two decades, and one problem followed me the whole
way — at my own company and everywhere I worked: **drift**. Environments change quietly, and the
changes get lost in time. A firewall port opened "just for a test" that stays open forever because
everyone forgot it. An application no longer used that lingers for months on a machine nobody logs
into. None of it is malicious; it's just the natural entropy of real systems.

For years I fought it with scripts and manual checks. They helped — the drift got smaller — but it
never stopped, because the hard part was never *collecting* the state; it was **remembering** it and
comparing it honestly against yesterday.

I'm a long-time Rust enthusiast and have built several personal projects in it. With more experience
behind me, and with AI as a tool for both the coding and the analysis, I went back at the problem. My
first attempt was a single monolithic application that solved it for me; iterating on that — testing,
discarding, simplifying — is how I arrived at Ledvar: not an app, but a small protocol that any
tool can speak.

This is a real story, and I want to be plain about it: I'm an ordinary practitioner who has lived the
same problems as everyone else in this field. Ledvar is one attempt to solve a piece of it — an
old itch paired with the tools available today. It is almost certainly wrong in places, and the most
useful thing you can do is tell me where.

There are two choices in here I want to explain. The first is why this is open. For most of my life
this ecosystem — open tools, open knowledge, people freely sharing what they worked out — has paid my
bills and my family's. Releasing this is the thank-you I'm able to give back.

The second is why it's a protocol and not a monolith. Decentralization was something I only
half-grasped, by reasoning about it, until Bitcoin showed me how powerful it can be: a thing nobody
owns, that anyone can run, verify, and reimplement. I wanted to take that idea at its word. So
Ledvar is a contract, not a product — run my implementation, or write your own and ignore mine
entirely. If it's useful and it makes sense, take the idea and make it better. Thank you, Satoshi
Nakamoto.

**This repository is the protocol — the definition, not an implementation.** (The only executable
here is [`tools/conformance_check.py`](tools/conformance_check.py), a verifier that checks the
conformance vectors — not a Ledvar implementation.) It defines **nouns, not verbs**:
what a piece of state *is* and how it is hashed. What you *do* with it — compare, store, alert,
display — is the job of independent implementations, each its own repository.

## What's here

| File | What it is |
|---|---|
| [`SPEC.md`](SPEC.md) | The core specification: data model, canonical hashing, well-formedness, versioning, conformance |
| [`DIFF.md`](DIFF.md) | An **optional** companion standard: how to represent a comparison of two snapshots |
| [`GUIDE.md`](GUIDE.md) | A non-normative **modeling guide** for collector authors |
| [`MANIFESTO.md`](MANIFESTO.md) | Why Ledvar exists — the principles it commits to |
| [`examples/`](examples/) | The same node in several formats + a fictitious snapshot pair and the conformance vectors |
| `LICENSE`, `NOTICE` | Apache-2.0 |
| [`TRADEMARKS.md`](TRADEMARKS.md) | How the **name** "Ledvar" may be used (the license covers the code; this covers the name) |
| [`CHANGELOG.md`](CHANGELOG.md) | Version history of the protocol |

## The whole protocol in one paragraph

A **Snapshot** is a list of **Nodes**. A node is **identity** (`path`) + **content** (a map of
attributes, where every value is a string). The protocol computes exactly two hashes per node —
`identity_key` from the path, `content_hash` from the content — and that is *all* it standardizes.
Comparing two snapshots (added / removed / modified / unchanged) is a forced consequence of those
hashes, not part of the core: any correct implementation reaches the same answer, so the protocol
doesn't prescribe it. A separate, **optional** standard ([`DIFF.md`](DIFF.md)) fixes how to
*represent* a comparison, for those who want results to interoperate — the way JSON Patch is a
separate standard from JSON.

## Encoding-agnostic

Carry a snapshot as JSON, YAML, XML, Protocol Buffers, or a binary packing — the protocol takes no
position. The **only** fixed encoding is the canonical form used to compute hashes
([`SPEC.md` §6](SPEC.md)), so the same state hashes identically in any language.

## Implementations

- **[`ledvar-rs`](https://github.com/ledvar/ledvar-rs)** — the official reference implementation
  (Rust), a workspace of three crates *(separate repository)*:
  - **`ledvar-core`** — the data model + canonical content-addressed hashing (SPEC §6) + well-formedness.
  - **`ledvar-diff`** — the optional snapshot comparison (`StateStatus`) from the companion `DIFF.md`.
  - **`ledvar`** — a library + CLI (`hash`, `canon`, `diff`, `validate`) over the two.
- **Protocol version ≠ crate versions.** The protocol has its own MAJOR (this spec); the crates
  version independently (a crate release never implies a protocol change, and vice-versa).
- A conforming implementation in **any** language is welcome. Prove it against
  [`examples/CONFORMANCE.md`](examples/CONFORMANCE.md): same inputs, same hashes.

## Status

Draft, protocol **MAJOR 0**. The data model and canonical form are still open to change until a
non-zero MAJOR is published — after that, the canonical hashing form is permanent for that MAJOR.

Project home: <https://ledvar.org>

## Signing key

Releases and tags across the Ledvar repositories are signed with this key:

```
750F 73CA 0EC5 9FB3 D945  CA12 911C CB7A 80D3 49FB
```

The public key is in this repository ([`ledvar-public-key.asc`](ledvar-public-key.asc)) and on the
site at <https://ledvar.org/ledvar-public-key.asc>. **Check that both agree** — that is the point of
publishing it twice. Verification steps are in the
[`ledvar-rs` README](https://github.com/ledvar/ledvar-rs#verifying-a-release).

## License and name

The specification, examples, and tools are **Apache-2.0** — free to use, implement, and redistribute.
See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).

The **name** "Ledvar" is handled separately, as is standard for open specifications: the license
covers the *work*, not the *name* (Apache-2.0 §6). You may freely say your software is "compatible
with Ledvar" when it passes the conformance vectors; crediting Ledvar ("uses Ledvar", "based on
Ledvar") is welcome but never required — see [`TRADEMARKS.md`](TRADEMARKS.md).
