# Examples

These files illustrate the protocol. They are **not** normative — the normative text is
[`../SPEC.md`](../SPEC.md) (and the optional [`../DIFF.md`](../DIFF.md)). The one piece of ground
truth here is [`CONFORMANCE.md`](CONFORMANCE.md): hashes every implementation must reproduce.

## One node — several domains, four formats each

Every example node comes as `.json`, `.yaml`, `.xml` and `.textproto`: the **same** node in four
serializations. The point is concrete — the format is just a wrapper. All four encodings of a node
produce the same `identity_key` and `content_hash` (see [`CONFORMANCE.md`](CONFORMANCE.md)), because
hashing is defined over the canonical form ([`../SPEC.md` §6](../SPEC.md)), not the transport.

| domain | files | what it shows |
|---|---|---|
| database (MySQL) | `node-mysql.*` | a grant on a DB user; also carries `labels` and a `ref` |
| virtual machine | `node-vm.*` | VM specs; `cloud_tag` in `content` (a change is drift) vs `description` in a `label` (never hashed) |
| filesystem — directory | `node-dir.*` | a directory, `etc/ssh` |
| filesystem — file | `node-file.*` | a file, `etc/ssh/sshd_config` — a child of the directory, showing the path **tree** |
| bitcoin transaction | `node-btc.*` | completely outside infrastructure — proof the protocol is domain-blind: anything writable as a tree hashes the same way |

`ledvar.proto` is the (non-normative) Protocol Buffers schema the `.textproto` files follow.

Additional single-format (JSON) example nodes extend the [`CONFORMANCE.md`](CONFORMANCE.md) vectors
across more domains: `node-product` (e-commerce), `node-dns` (a DNS record), `node-plan` (SaaS
billing), `node-escaping`, which pins the minimal-escaping rules (lowercase `\uXXXX`, ordering over
raw values), and the `node-astral` / `node-astral-keys` pair, which pin the code-point vs UTF-16
ordering difference ([`../SPEC.md` §6.1](../SPEC.md)).

## A snapshot pair

`snapshot-a.json` and `snapshot-b.json` are two observations of the same (fictitious) database, a
day apart. The core protocol only hashes their nodes; *comparing* them — `user:app` modified,
`config` unchanged, `user:backup` added, `user:readonly` removed — is the job of the optional
companion [`../DIFF.md`](../DIFF.md), where that classification is the conformance example.

> All data here is fictitious and uses neutral placeholders.
