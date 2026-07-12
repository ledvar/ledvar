# Conformance vectors (core)

An implementation conforms to the core protocol iff it reproduces **every** hash below. These are
ground truth: same input, same canonical form ([`../SPEC.md` §6](../SPEC.md)), same SHA-256.

The vectors span many unrelated domains on purpose — a **database**, a **virtual machine**, a
**filesystem**, a **Bitcoin transaction**, a **retail product**, a **DNS record**, and a **SaaS
subscription** — most of which have nothing to do with security or infrastructure, to make the point
concrete: the protocol is domain-blind. The same hashing applies to anything you can write as a tree
(a wallet balance, a cloud resource, a table schema, an inventory item…). Each row points to the
example file it comes from.

All hashes are lowercase hex SHA-256 of the UTF-8 bytes of the canonical string shown. Reproduce any
of them from a shell:

```sh
printf '%s' '["mydb","user:app"]' | sha256sum
```

Or recompute **all** of them at once with the standalone verifier (stdlib-only Python, no Rust) — it
re-implements the canonical form and checks both that this table is internally consistent and that
every example file reproduces its published hash:

```sh
python3 tools/conformance_check.py
```

> **Reference one-liner (Python).** Given a `content` whose value sets are already sorted and
> de-duplicated, the canonical form is exactly:
> ```python
> json.dumps(content, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
> ```
> `sort_keys` orders the attribute names; `ensure_ascii=False` emits multi-byte text verbatim;
> `separators=(",", ":")` drops insignificant whitespace. Python's `json` already lower-cases `\u`
> escapes and orders over the raw values, matching [`../SPEC.md` §6.1](../SPEC.md). For a `path`, drop
> `sort_keys` (order is identity): `json.dumps(path, ensure_ascii=False, separators=(",", ":"))`.

## 1. `identity_key` = SHA-256( canonical(path) )

| domain | canonical(path) | identity_key | example |
|---|---|---|---|
| database | `["mydb","user:app"]` | `8e303e0e8139ff7d377e0eaf9097e2790071f9914bc7cf8b28020bb98a3cca95` | `node-mysql.*` |
| database | `["mydb","user:readonly"]` | `ec436ecae3905f435d58dedd58567bc836e746b787cab61f115ff033a0486b4c` | `snapshot-a.json` |
| database | `["mydb","user:backup"]` | `4cc4295c7e90074633e404c0568526ce1ef0f089664d1e7b33967f699acaae20` | `snapshot-b.json` |
| database | `["mydb","config:max_connections"]` | `4b5e58f4fe2553d0edda6fabeeee90856d4e51a7760c6897f4614dcf0409e0b4` | `snapshot-a/b.json` |
| virtual machine | `["vms","i-0abc123"]` | `d72ab71ebdd1b5ff01554e6a74f3c3ccc175b013e292aa92d6ddcc1fbb3099cb` | `node-vm.*` |
| filesystem | `["etc","ssh"]` | `d3764b2450fc1f3105851905fdcd3cff67bf3a2e481563abbb98940bf2216a9a` | `node-dir.*` |
| filesystem | `["etc","ssh","sshd_config"]` | `e47d6f8804bbe4c85dcbdabb2e93781bd95a0b39c36cc142b27cc24a28926227` | `node-file.*` |
| bitcoin tx | `["tx","3a1f9c0d7e2b48a6f5c1029384756abdfe0011223344556677889900aabbccdd"]` | `49a22f9cc0d6781b8847bfb9700109cd9ef279b77ae9621e5774e45508300924` | `node-btc.*` |
| e-commerce | `["catalog","sku:AX-42"]` | `40b6af8764108d36606126606c42d3e396a9e0778d7ad6a38e6bdc5804f6ad0c` | `node-product.json` |
| DNS | `["zone:example.com","www"]` | `a9bb35993049f79e5b23011af42c18a79aa833bece3925d4dc03e74f93ad17fc` | `node-dns.json` |
| SaaS billing | `["billing","subscription:acme"]` | `b4be902462c4d755f8d99d759a5721cdefb9324b865aba5d1950758d112f6cae` | `node-plan.json` |
| astral (set) | `["marks","astral"]` | `a6d2ade555180d7ceb19a5ae765fae0d091d398b555d70917c4fd9ca880b63bc` | `node-astral.json` |
| astral (keys) | `["marks","keys"]` | `5bf99ec92954653d469821863a057cfc7994d9e44589bbc0719b7f1594262985` | `node-astral-keys.json` |
| escaping | `["marks","esc"]` | `8cb6035133edf13224e5ec5557cf0f0c653f651c4fb9f8c069fb5b6485458597` | `node-escaping.json` |

## 2. `content_hash` = SHA-256( canonical(content) )

Note the canonicalization at work: attribute keys are sorted; each value set is sorted ascending and
de-duplicated (`{SELECT, INSERT}` → `["INSERT","SELECT"]`; the BTC `outputs` are written
recipient-first in the example, but canonicalize to `["bc1qchange…","bc1qrecipient…"]`).

| domain | canonical(content) | content_hash | example |
|---|---|---|---|
| database | `{"grants":["INSERT","SELECT"],"risk":["Medium"]}` | `296190489d577d410f0f7fa09dfa24660722227fe405daaf621f4e2666bf370f` | `node-mysql.*`, `snapshot-a.json` |
| database | `{"grants":["DROP","INSERT","SELECT"],"risk":["High"]}` | `a4ea211a06fa7e83010d7cb71c77ca48d050f897b103787cb9ee09da2d978ddc` | `snapshot-b.json` |
| database | `{"grants":["SELECT"],"risk":["Low"]}` | `a9637b4fa8419a1f4c3b3292d27ad3bb20f14c9bcfce08895b89ce95e346cbec` | `snapshot-a.json` |
| database | `{"grants":["LOCK TABLES","SELECT"],"risk":["Low"]}` | `67ba98a9f6787512be60a730792592b3f677bee0b448c190370227fc84db28cf` | `snapshot-b.json` |
| database | `{"value":["200"]}` | `efac8341a6f17322752a261ec982e30878092148d3ec32ccdb361bccee327fcb` | `snapshot-a/b.json` |
| virtual machine | `{"cloud_tag":["prod-api"],"cpu":["4"],"disk_gb":["100"],"mem_gb":["16"]}` | `d3922e9e2c770bade05c43f03231b9a179e4651e17b4da713a6c16de8e6a1bb9` | `node-vm.*` |
| filesystem | `{"mode":["0755"],"owner":["root"],"type":["directory"]}` | `a7309373916001839ac16a8b292ac5e4ba3496d7fb33f2098918c85f93b0ed6a` | `node-dir.*` |
| filesystem | `{"group":["root"],"mode":["0600"],"owner":["root"]}` | `8f15398b00de26622d255b3bfcf1ed79afc46308e80cfaa06c00d81af8640a82` | `node-file.*` |
| bitcoin tx | `{"amount_btc":["0.5"],"block_height":["840000"],"fee_btc":["0.00012"],"inputs":["bc1qsender0exampleaddr"],"outputs":["bc1qchange0exampleaddr","bc1qrecipient0exampleaddr"]}` | `153bce97fc1489cb45601409acf891044615471eb9b33aa2397265594bc3280b` | `node-btc.*` |
| e-commerce | `{"price_brl":["149.90"],"tags":["featured","sale"]}` | `63c1529881beb90df3a9865bea9cafe9bf1b4701932e0aa22ce980b7a387c5a2` | `node-product.json` |
| DNS | `{"addresses":["203.0.113.10","203.0.113.9"],"ttl":["300"],"type":["A"]}` | `db72019768e0d16335e6cbe7926d1cdfac7832ef9a3142e25bcd572d3990e9ed` | `node-dns.json` |
| SaaS billing | `{"features":["api","audit-log","sso"],"plan":["pro"],"seats":["25"],"status":["active"]}` | `84cf1f43a93bb25804cd70937f7f442c90617a1de641cdc0f974114973bac454` | `node-plan.json` |
| astral (set) | `{"glyphs":["ﬀ","😀"]}` | `3706a81fedc9a9bcf46139e9a71eee09cd01f0dbf028dbb3ccd2479bf58f3f87` | `node-astral.json` |
| astral (keys) | `{"ﬀ":["b"],"😀":["a"]}` | `c224a9bb341df29ad9e4613f0f53e4788b38b0d1233bf94626c887f30fc3870e` | `node-astral-keys.json` |

> Every example node ships in four formats — `.json`, `.yaml`, `.xml` and `.textproto` (so
> `node-mysql.*`, `node-vm.*`, `node-dir.*`, `node-file.*`, `node-btc.*`). **All four encodings of a
> node MUST yield the same `identity_key` and `content_hash`** — that is the whole point of the
> canonical form. Labels (e.g. the `description` on the VM, file and BTC nodes) are **not** hashed;
> only `content` is. (The cross-domain vectors `node-product`, `node-dns`, `node-plan` and the
> `node-astral*` vectors ship as `.json` only — their purpose is domain coverage and the ordering
> rule, not the multi-format round-trip.)

## 2b. Boundary and well-formedness vectors

**Empty content.** A node may have no attributes; its `content` canonicalizes to the empty object and
has a fixed hash. Every implementation touches this boundary, and none of the domain vectors above
covers it:

| domain | canonical(content) | content_hash | example |
|---|---|---|---|
| (empty) | `{}` | `44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a` | boundary (no file) |

**Escaping and ordering.** No domain vector above contains a quote, backslash, or control character, so
none exercises string escaping — nor the rule that ordering is over the **raw** values, *before*
escaping ([`../SPEC.md` §6.1](../SPEC.md)). This one does. The set `{U+0001, ", \, "a"+LF+"b", "a b"}`
sorts by raw code point (`U+0001 < " < \ < a`LF`b < a`SP`b`, because LF `0x0A` < space `0x20`), then
escapes — with **lowercase** `\u` hex:

| domain | canonical(content) | content_hash | example |
|---|---|---|---|
| escaping | `{"esc":["\u0001","\"","\\","a\nb","a b"]}` | `92bb41957314b17191bee0d949d75bcceaeb6b937071c5b30d82c0147b356bfd` | `node-escaping.json` |

An implementation that sorts the *escaped* forms, or emits uppercase hex in its `\u` escapes, produces a different
hash and fails this vector while passing every plain-ASCII one.

**Well-formedness rejections** (no hash — these MUST be rejected, [`../SPEC.md` §9](../SPEC.md)). A
conforming implementation must **not** hash any of these; it treats them as ill-formed:

- an attribute whose value set is **empty** (e.g. `{"a":[]}`) — distinct from a node with no attributes
  at all (`{}`, above); "no value" is encoded by omitting the attribute, never by an empty set;
- an **empty `path` segment** (`[""]`, or a path with an empty segment) or an **empty attribute name**
  (`{"":["x"]}`);
- a **`content` that is not an object** — an explicit `content: null`, or a `content` set to a string,
  number, or array; "no attributes" is expressed by omitting `content`, never by `null`;
- a **non-string value** in `content` (`{"max":[200]}` — a JSON number, boolean, null, object or array),
  or a **non-string `path` segment** (`["x",1]`); reducing to string is the producer's job before
  serializing (§4.4), not the consumer's;
- a **bad metadata value** — a `labels` value that is not a string (`{"env":42}`), a `timestamp` with a
  **non-zero fractional part** (`1718800000.5`), out of **signed 64-bit range** (`9223372036854775808`),
  or a quoted string, or a `ref` missing its string `target` (`{"relation":"configures"}`);
- a **duplicate `path`** within a Snapshot (two nodes sharing the same `path`);
- a **`protocol_version`** that is not `MAJOR.MINOR.PATCH` of digit-groups with no leading zeros and no
  suffix (`1.2.0-rc1`, `01.2.0`);
- the **same attribute name twice** in one serialization (`repeated` fields / duplicate object keys) —
  a merge is not defined; reject. **In JSON this needs a strict parser** (default `JSON.parse` /
  `json.loads` silently collapse duplicates before you can see them — see [`../SPEC.md` §9](../SPEC.md));
- any string **anywhere in the document** that is **not valid Unicode** (an unpaired UTF-16 surrogate,
  or a non-UTF-8 byte sequence such as some Linux filenames) — not only the *hashed* strings (`path`,
  attribute name, value) but also un-hashed ones like a `labels` value: a lone surrogate there is never
  hashed, yet it makes the whole document unparseable by a strict UTF-8 reader, so the Snapshot is
  ill-formed. The producer must encode such a value (hex/base64) before it enters the document.

These rejections are **machine-checked**, not just prose: the `reject-*.json` files in this directory
each carry **one** ill-formed case (nothing else wrong with them), and `tools/conformance_check.py`
(Check C) requires a conforming validator to **refuse every one** — so an implementation that silently
accepts a forbidden input fails the suite instead of passing it unnoticed. `conformance_check.py` itself
validates the `protocol_version` grammar and metadata typing, so these rules are executable, not
prose-only.

> **Refusing at parse time or at validation both conform.** For the lone-surrogate case, JSON parsers
> diverge: Python and JavaScript accept the `\ud800` escape and hand you a string carrying a lone
> surrogate (which your own validation then rejects), while Rust's `serde_json` rejects it at parse
> with an invalid-escape error. Either path counts as "refused". **But don't rely on the parser alone:**
> the same invalid value can reach `content` by another route — a misused Protocol Buffers `bytes`
> field, an internal API — so your **validation** must catch it regardless of how it entered.

## 3. Astral ordering — the vector that separates code point from UTF-16

Every other vector above is ASCII or BMP, where Unicode **code-point** order (SPEC §6.1) and UTF-16
code-unit order coincide — so they do **not** exercise the ordering rule. The `node-astral*` vectors
do: they mix an astral character `😀` (U+1F600) with a high-BMP character `ﬀ` (U+FB00).

- **By code point (correct):** `ﬀ` (U+FB00) < `😀` (U+1F600) → `["ﬀ","😀"]` / keys `{"ﬀ":…,"😀":…}`.
- **By UTF-16 (wrong):** `😀` becomes the surrogate pair `D83D DE00`; its first unit `D83D` < `FB00`,
  so UTF-16 sorts `😀` **first** → `["😀","ﬀ"]`.

An implementation that (incorrectly) sorts by UTF-16 code unit produces different hashes and **fails**
these two vectors while passing every ASCII/BMP one — which is exactly why they exist. For reference,
the **wrong** UTF-16 hashes are `content_hash` `a58e5125bf7937c38abb0da92b18fe1b5166bd09c00103edb27cc2a819d23556`
(set) and `82ddf5a3a2a1a6d95e272a19ba15179654a64bd89ecc5caef59d8c1f31aaae60` (keys); a conforming
implementation MUST **not** produce these.

---

These vectors cover the entire core protocol — it standardizes only these hashes. The **optional**
companion [`../DIFF.md`](../DIFF.md) defines its own, separate conformance (the `StateStatus`
classification of [`snapshot-a.json`](snapshot-a.json) → [`snapshot-b.json`](snapshot-b.json)) for
those who adopt it.
