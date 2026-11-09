# Package format

A package carries work from one Tower to another (ADR 0009). There are two kinds of package, and both use the same layer:

| Kind | Extension | Carries | Models | Written and read by |
|---|---|---|---|---|
| `corr` | `.corr` | scans | `backend/domain/package.py` | `backend/services/packages.py` |
| `flaw` | `.flaw` | flaws | `backend/domain/flaw_package.py` | `backend/services/flaw_packages.py` |

This page says what's in each kind, how a package is checked on opening, and the rules a merge or a copy follows. The models are the exact definition. This page is the overview.

## The common layer

### The zip

A package is a zip whose first member to read is `manifest.json`.

- **Already-compressed members are stored, not compressed again:** parquet readings and `.npz` histogram bins. Everything else is deflated.
- **A package is written beside its target and then renamed.** So a half-written package never carries the real name.

### The header

Every manifest starts with the same header, `PackageHeader`:

| Field | Meaning |
|---|---|
| `format_version` | 3 for everything v2 writes. 1 and 2 are v1's `.corr`. |
| `kind` | `corr` or `flaw` |
| `history` | `current` or `full` (see below) |
| `origin` | `shared_at`, `engine_version`, `schema_version`, and the sending `machine` and Windows `user` (both empty in a package converted from v1) |

The format version counts for both kinds. A change to either kind's records that an older Tower couldn't read raises the version for both.

### History

- **`current`:** each item as it stands now, plus its newest assessment and whatever that assessment needs.
- **`full`:** every version and every assessment.

v1 results always travel.

### Checks on opening

Both kinds go through `package_header` first. A package is refused, with the reason, when:

- it isn't a zip, or it has no manifest or no format version;
- its format is newer than this Tower reads (`PackageTooNew`: "update Tower");
- its kind is one this Tower doesn't know (also `PackageTooNew`);
- it's the other kind. Opening a package reads its kind first and hands it to that kind's reader, so this only happens to a reader called directly: it refuses the package, naming its kind;
- its format is 1 or 2. Those are v1's. A `.corr` from v1 is converted to format 3 before it is read (`services/v1_packages.py`). A `.flaw` can't be format 1 or 2, because v1 never wrote one.

Then every record is validated against its model. Every packed piece of content is read and checked against its fingerprint before anything is written. Any mismatch refuses the whole package (`DamagedPackage`).

## `.corr`: scans

```
manifest.json                                    PackageManifest
scans/<scan id>/scan.json                        PackagedScan
scans/<scan id>/readings/<fingerprint>.parquet   a packed readings version, as the store keeps it
```

- **The manifest:** the header, `scan_ids` in the order shared, the `batch` (id, name, description, created, `scan_ids` in its order), the `presets` the scans were filled from, and `v1_format` for a converted v1 package.
- **Each scan:**
  - its `Scan` record and inputs;
  - its preset link;
  - its assessments with their window summary rows, and its v1 results;
  - every readings version, oldest first, each with its fingerprint and `made_from` and whether it is packed. `current` packs the current readings and those its newest assessment was made from. `full` packs every version.
  - v1 notes and the v1 dataset id, for a scan converted from v1.

## `.flaw`: flaws

```
manifest.json                    FlawManifest
flaws/<flaw id>/flaw.json        PackagedFlaw
histograms/<fingerprint>.npz     a stress histogram's bins, as the store keeps them
```

- **The manifest:** the header, `flaw_ids` in the order shared, the flaw `batch` (id, name, description, created, `flaw_ids` in its order), and the fatigue `presets` the flaws were filled from.
- **Each flaw:**
  - its `Flaw` record, including the record of the stress histogram it is assessed against: fingerprint, source folder, water depth, zone, when captured, bins, cycles per year;
  - its inputs (`FlawInputs`) and its preset link;
  - its fatigue assessments as stored, each with the inputs and histogram record it was made with. `current` carries the newest only; `full` carries every one.
  - its v1 fatigue results.
- **The histograms:**
  - A flaw has no readings versions: its stress histogram is a captured input (ADR 0003).
  - The bins of every histogram a record refers to travel, keyed by fingerprint: each flaw's current one and each packaged assessment's.
  - Flaws at the same depth and zone share one file.
  - The source folder is only a record. The receiving machine may not have it, and doesn't need it: a received flaw can be assessed, and its assessments checked, from the packed bins.
- **Checks on opening, beyond the common ones:**
  - a flaw listed twice, or a batch listing a flaw the package doesn't carry;
  - a flaw, assessment or v1 result filed under another flaw's id;
  - a preset link to a preset the manifest doesn't carry;
  - histogram bins missing, unreadable, or not matching their fingerprint and bin count. Bins are read without pickle, so a package can't run code.
- **Names:**
  - "<batch> <date>.flaw";
  - "<batch> (n flaws) <date>.flaw" for some of a batch's flaws;
  - "n flaws <date>.flaw";
  - "<flaw> <date>.flaw" (`package_filename(..., kind='flaw')`).

## Opening a package: merge or copy

A package's items keep their ids across machines. When some are already here, the import asks each time whether to merge or make copies (ADR 0009). The rules are the same for both kinds. Where a scan has readings, a flaw has its histogram:

| | `.corr` scan | `.flaw` flaw |
|---|---|---|
| Identity | scan id | flaw id |
| What builds on what | readings versions, by `made_from` | none: a histogram is chosen, not edited |
| Merge: the captured input | the package's current readings become current when made from this machine's; when both changed, the engineer chooses | when the current histograms differ, the flaw is listed with both (depth, zone, source), the package's ticked to apply |
| Merge: inputs | listed with what differs, the package's ticked | the same |
| Merge: assessments | the ones this machine lacks are added by id, each with its origin | the same; each brings its histogram's bins |
| Merge: v1 results | added by id | the same |
| Batch | add missing and keep this order (default), take the package's order, or take it as it is | the same, for flaw batches |
| Presets | one this machine lacks is added; a taken name becomes "<name> (from <package>)"; this machine's edits win | the same, for fatigue presets |
| Copies | new ids (uuid5 of the import and the package's id), a new batch | the same |

In both kinds:

- **A received assessment is shown as up to date** only when it matches the item's current inputs, the engine version, and the readings (for a scan) or the histogram (for a flaw), as for any assessment.
- **Opening the same package twice changes nothing.**

## Sharing and opening

Both kinds share and open the same way.

| | `.corr` | `.flaw` |
|---|---|---|
| Share | `POST /api/packages`, job `share` (`services/share.py`) | `POST /api/packages/flaws`, job `share_flaws` (`services/flaw_share.py`) |
| Receive and check | `POST /api/packages/received`, job `open_package`: the package's kind is read first | the same; a `.flaw` goes on to `services/flaw_package_import.py` |
| Preview | `ReceivedPackage.preview` | `ReceivedPackage.flaw_preview` (`kind: 'flaw'`) |
| Import | `POST /api/packages/received/{id}/import`, job `import_package` | `POST /api/packages/received/{id}/import-flaws`, job `import_flaw_package` |

- **The share is followed and fetched** at `/api/exports`, as any file a job writes.
- **An import refuses the other kind's package** (409), naming it.
- **The preset link and assessments' origin** come from M8 slice 1 (migrations 15 and 18).
- **Still to come:** the `.flaw` file association, with v2's installer.
