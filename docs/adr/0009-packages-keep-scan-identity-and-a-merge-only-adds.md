# Packages keep a scan's identity across machines, and a merge only adds

A `.corr` package (and fatigue's `.flaw`) carries each scan with the id it has, its readings versions by fingerprint, and its assessments as stored. When a package holds scans the receiving machine already has, the import asks each time whether to merge into them or make copies.

A merge only adds:
- readings versions and assessments the machine lacks come in, each recording where it came from (the package, when it was shared, the app and engine versions, the sending machine and Windows user);
- nothing already here is overwritten;
- importing the same package twice changes nothing.

Where a merge can't simply add, the engineer chooses in the import dialog:
- **Readings:** the package's current readings become current when they were made from this machine's current ones. When both changed, the dialog asks, and the other stays as a version.
- **Inputs:** scans whose inputs differ are listed with what differs, the package's ticked to apply.
- **Batch:** an existing batch takes its missing scans, keeping its own order unless the engineer chooses the package's.

v1 made every import a new "(imported)" copy, so a batch sent to a colleague and back came home as a second, unrelated batch, and re-exports of re-imports piled up.

## Considered Options

- **Always a copy, as v1 did.** Rejected as the only way: round trips duplicate scans, and nothing ties a returned assessment to the scan it answers. It stays available, chosen at import.
- **The package wins.** Rejected: one stale package would silently replace edits, inputs and answers made since.
- **Merging readings reading by reading across machines.** Rejected: readings changed on both sides are rare, and a merged grid nobody saved is not a version anyone assessed. Whole versions are kept, and the engineer picks the current one.

## Consequences

- **A version records the fingerprint it was made from.** Each readings version stores it (a migration, existing versions taking the one numbered before them). A package lists every version's fingerprint even when it carries only the current readings. So "theirs builds on mine" can be told from "both changed" without moving every version.
- **Integrity:** a readings version is identified by its content, so a package's readings are checked against their fingerprints on opening, and a damaged one is refused.
- **Received assessments are not trusted blindly.** They are shown as up to date only when their readings, inputs and engine match the scan's current ones, as for any assessment (ADR 0003, 0008).
- **v1 packages** open by the v1 import's rules (ADR 0004): v1's analyses become read-only v1 results, and their scans take the ids the folder import gives, so a package of something already imported is recognised.
- **Packages carry the sender's machine name and Windows user.** An engineer sending one outside the company sends those too.
