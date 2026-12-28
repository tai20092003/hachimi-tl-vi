# Home source-wave pilot (local verification; not an epoch transition)

Source repository: Hachimi-Hachimi/tl-zh-cn, pinned commit `67f8551f77807292cebd2b20b2c752b652393835`.
Initial source queue: `e7776e4e30a54a2cbc8cd85cf8a59684d70523ee`. Neither ref nor
any existing receipt was edited. This audit contains no translated asset,
source text, audio, lyrics, production state changes, or release artifacts.

## Measured results

- The existing 1,645 batches contain 131,560 distinct UIDs and distinct
  source locators: 1,644 × 80, then 40 entries in batch 1645. There are only
  81,731 unique source-text fingerprints: identical text at multiple locations
  is not duplicate coverage.
- One pinned Home source template (blob `a866843acf7e03da01e2f685e17477ffdd656d40`)
  provided four ordered dialogue blocks and eight distinct entries (five text
  fingerprints). Disposable global batch 1646 had no UID or locator overlap
  with the old queue. Its new queue commit was local only.
- Native aggregation refused that shard without a source template. In a
  disposable copy, the exact metadata/array structure was seeded, all eight
  entries from that file were applied together, all other metadata and two
  existing fixture dictionary files were preserved, and a repeat applied zero
  entries. Native project validation was clean; a local preview index included
  the exact translated Home asset. No game client load, public index or
  release was tested or performed.
- The read-only review-slice proof joins 80 entries from one real legacy
  receipt, 20 from one real old parallel shard and 8 from the disposable
  Home shard. It preserves the source and per-entry ordering of each receipt.
  Wrong source ref, source identity and receipt cardinality were rejected.

## Safe production design

Do not modify the live first epoch, current queue ref or existing receipts.
The repository-owned transition is serial and waits for the current wave
and higher-priority audit/UI gates. First prepare a staged template pilot,
then verify game-client loading before enabling Home claims. Stage source
template shape outside published assets; publish the repaired asset only
once all of its exact nonempty source locators have verified targets. For
a multi-shard file, whole-file staged completion is required before exposing
the asset; current production aggregates per task and does not implement
this staging rule. Use coherent scenes/neighboring shards for speaker,
pronoun, choices and timeline context.

An all-Home wave would append 223 globally new batches (1646–1868) for
17,818 entries; the last batch has 58, while the still-sealed old tail has
40. Cumulative planned entries would be 149,378, deferred Story entries
1,009,447. Opt-in `source_wave_spans` carries each wave's real final batch
size and rejects duplicate epochs, overlapping numbers or malformed
canonical receipt sizes. Existing single-wave progress remains unchanged
when the optional metadata is absent. Source text memory can suggest a
translation for repeated fingerprints, but coverage deduplicates only the
stable locator UID and verifies the immutable exact source fingerprint.

The reusable review iterator is deliberately not wired to the live review
planner in this change. A future full-corpus audit must opt into the
canonical legacy + parallel iterator with applicable review ranges after
proving fixture results, source ref compatibility, completed template
admission, and an actual game-client load. It is not enough to declare the
initial wave fully reviewed based only on the current legacy marker scan.

The pinned initial denominator is the current collector's 1,158,825
recognized text leaves. Story+Home account for all 1,027,265 deferred
recognized entries; zero counted race-story or lyric entries does not mean
no such files exist. Metadata shows 33 race-story JSON root arrays and 53
lyric JSON files. A shape-only race-story inventory found 1,043 nonempty
strings (1,015 containing CJK); that separate source scope needs explicit
classification/testing and must not silently inflate earlier progress.
No lyric contents or musical assets were read for this pilot.
