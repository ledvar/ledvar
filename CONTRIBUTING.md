# Contributing to the Ledvar protocol

This repository holds a **specification**, not a program. Contributing here means changing the rules
that other people's software has to obey — so the bar is different from a normal codebase, and it is
worth knowing where it sits before you write anything.

## Start with an issue, not a pull request

For anything touching `SPEC.md` or `DIFF.md`: **open an issue first**. Describe the problem, not the
patch. A change to the canonical form can change every hash ever computed — that conversation is worth
having before either of us spends an evening on a diff.

Typos, broken links, unclear prose, better examples: send the PR straight away. No ceremony.

## The one rule that matters

**A change to the canonical form is a change to every hash in the world.**

Ledvar's only promise is that the same state hashes to the same digest in every language, on every
platform, forever. Everything else in the spec exists to protect that. So a proposal that alters how
bytes are derived — key ordering, escaping, separators, the version pin — is not a tweak. It needs:

1. **A reason a reader cannot dismiss.** Ambiguity, a reachable collision, an unimplementable rule.
   "Cleaner" is not a reason.
2. **Conformance vectors.** New or updated, in `examples/`, with the hashes recomputed. A rule with no
   vector cannot be proven, and an implementer has no way to know they got it right.
3. **The version consequence, stated.** While MAJOR is `0`, a hash-affecting change is a **MINOR**
   bump. From MAJOR ≥ 1, it is a **MAJOR** bump — a new hash universe, and nothing else. Say which one
   you are proposing ([`SPEC.md` §10](SPEC.md)).

## Conformance vectors

`examples/` is the contract. The hashes there are what implementations prove themselves against, and
the reference implementation ([`ledvar-rs`](https://github.com/ledvar/ledvar-rs)) mirrors them into
its test suite. A wrong vector is worse than a missing one: it propagates the error into every
implementation that "passes".

If you touch a vector, recompute the hashes with an implementation you trust and say which one you
used. `tools/` holds a small independent reference for exactly this — it exists so a vector can be
checked against something other than `ledvar-rs`.

## The spec is written in English, and only in English

Not because English is better — because a normative text with a translation beside it has **two**
texts, and the day they disagree, someone implements from the wrong one and ships a non-conformant
build. There is one normative text, and it is this one.

Explanatory material, guides and articles in any language are welcome, and they belong on the site.

## Scope — what this protocol will not become

Read [`MANIFESTO.md`](MANIFESTO.md) before proposing a feature. Ledvar is **domain-blind**: nothing in
the specification knows what a database, a firewall rule or a Bitcoin transaction is, and that is the
point. Proposals that teach the protocol about a specific domain are the ones most likely to be
declined — not for lack of merit, but because that knowledge belongs in the collector, one layer up.

## Pull requests

The `main` branch is protected: work on a branch, open a PR, merge when it is green. Keep the diff to
one idea. Nothing else is required — no CLA, no sign-off ritual.

## Reporting a security issue

Do not open a public issue. See [`SECURITY.md`](SECURITY.md).

## License

By contributing, you agree that your contribution is licensed under **Apache-2.0**, like the rest of
this repository ([`LICENSE`](LICENSE)). Nothing is assigned to anyone — you keep your copyright.

The **name** "Ledvar" is handled separately: see [`TRADEMARKS.md`](TRADEMARKS.md).
