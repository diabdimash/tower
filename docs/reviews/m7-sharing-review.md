# M7 sharing review: v2's packages against v1's

M7's last slice sends v1's largest batch between data folders and back, and opens every v1 package on this machine in both apps.

**Verdict: in each comparison below, nothing that should match differed:**
- **Full history, merged into a fresh data folder:** every readings version, assessment and window row equals the original.
- **Current, imported as copies:** every scan's readings and newest assessment equal the original.
- **Merging back:**
  - readings, inputs and batch were left as chosen;
  - all 345 assessments made on the other side arrived;
  - merging the same package again changed nothing.
- **v1's own packages:** for each of the 12, v2's opening and v1's own import give the same readings, inputs and v1 result for every scan.
- **Size:** the 340-scan package is 213 MB. v1's would be about 7.1 GB.

The review found one thing to fix in v2, fixed in this slice: a scan whose current readings were missing from the data folder would have been left out of a package without a word, as v1 does. It also noted:
- one cost every job pays: about 2 s to start its worker processes;
- one consequence of the design: a copy holds only the versions the package carried.

Both are described below, with v1's sharing flaws side by side.

## How it was checked (8 Nov 2026)

- **Machine:** the same as for M4 to M6. Intel Core i7-1355U (12 logical cores), 64 GB RAM, Windows 11. It had 12-16 GB of disk free.
- **v2:** this slice's code, driven through `backend` as the jobs and routes drive it: `packages.write`, `package_import.receive`, then the `open_package` job, `start`, and the `import_package` job. The dialog itself was checked against the same batch in slice 6.
- **v1:** a fresh scratch copy of v1 1.0.7's code, with its own `SharingService`. It used scratch data folders, and `%LOCALAPPDATA%` was pointed at scratch. v1's own folder was only read (file sizes, from a read-only, immutable connection), and so were the packages in Downloads. Neither was written to, and nor was the installed v1's data.
- **Data folders:**

  | Folder | What it is |
  |---|---|
  | H | the folder M6 imported from v1 and assessed. The 340-scan HMH-BRAZIL batch (87 million readings) is compressed and assessed on every scan, with two or three readings versions and one or two assessments each. Only shared from. |
  | M | "home": H's Full package merged into a fresh folder |
  | C | copies of H's Current package in a fresh folder |
  | K | "the colleague": M's Current package merged into a fresh folder |

- **Compared:**
  - readings value by value, with their row and column labels, for every version both sides should have;
  - the scan record and version list (number, fingerprint, what it was made from, readings changed, compression);
  - inputs and the preset;
  - every assessment field but its id and origin;
  - every window row;
  - every v1 result.

## Results

### The 340-scan batch, round trip

| Step | Time | Checked | Differs |
|---|---:|---|---:|
| H shares Current | 16.4 s, 213 MB | | |
| H shares Full history | 17.4 s, 218 MB | | |
| M merges Full into a fresh folder | opened 13.5 s, merged 38.4 s | 154,575,699 readings (every version); every assessment and its id; 409,352 window rows; inputs, presets, v1 results, batch order | **0** |
| C imports Current as copies | opened 13.6 s, copied 32.9 s | 151,266,133 readings (current, and what the newest assessment used); the newest assessment; 395,104 window rows; inputs, presets, v1 results; every scan a new id | **0** (13 version lists: by design, below) |
| M shares Current to K; K merges it | 17.0 s; opened 13.7 s, merged 40.4 s | | |
| K edits | | 3 scans edited and assessed; 20 compressed (16.2 s) and 2 of them assessed; inputs changed on 2 | |
| K shares Current back | 18.1 s, 212 MB (Full: 18.0 s, 216 MB) | | |
| Meanwhile, at M | | one of K's edited scans edited here too; another scan edited only here; one of K's input changes made differently here | |
| M opens K's package | 22.9 s | the preview: 1 changed on both sides, 22 newer in the package (2 edited, 20 compressed), 1 newer here; inputs differ on 2, with what differs (years in service 16 here, 15 in the package; 13 here, 15 in the package) | as made |
| M merges, taking the package's readings where both changed and one of the two input changes | 37.3 s | 67,165,020 readings | **0** (details below) |
| M merges the same package again | opened 23.4 s, merged 29.0 s | every scan's readings, versions, inputs, preset and assessments | nothing changed |

After the merge back, at M:
- **Readings:**
  - every scan's current readings are what they should be: K's on 339, and this folder's own on the scan changed only here;
  - every version K has is here, and every version M had is kept;
  - the scan changed on both sides lists versions 1 to 3 (received from H, with their origin), 4 (made here) and 5 (K's, now current).
- **Inputs:** the change chosen was taken (15 years). The one not ticked kept this folder's value (13 here, 15 at K).
- **Assessments:** all 345 of K's are here, equal field by field and window by window, each with its origin. The 5 made at K show as up to date here.
- **The batch:** the 20 compressed scans are compressed here, and the batch keeps its order.

**Copies hold only what the package carried.** A Current package packs each scan's current readings and those its newest assessment was made from, and lists every version's fingerprint. A copy is a new scan, so it gets only the packed versions, keeping their numbers.
- **327 of the 340:** the newest assessment is on the as-imported readings, so the copy has both versions.
- **The other 13:** the newest assessment is on the current readings, so the copy has that one version, listed as "version 2" or "version 3" alone.

This is the slice 4 rule ("Readings v3 means the same on both machines"). A merge lists every version, because it builds on the scan already here.

### v1's 12 packages: v2 opening them against v1's own import

Each package in Downloads was imported by v1's `SharingService.import_package` into an empty scratch v1 folder. Each was also opened and merged by v2 into an empty folder. Then each scan was compared: the readings v1's import stored against those v2 opened, value by value; inputs; v1's analysis.

| Package | Format | v1 items | v2 scans (new, here) | Readings | Inputs | v1 result | v1 import | v2 open + merge |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| Analysis 11:17 (session) | 2 | 1 | 1 (1, 0) | equal | equal | equal | 0.3 s | 2.0 + 2.0 s |
| Brava Reruns, BVS-024-KL (session) | 2 | 1 | 1 (1, 0) | equal | equal | equal | 0.1 s | 2.0 + 2.3 s |
| Brava Reruns, BVS-024-KL again (session) | 2 | 1 | 1 (0, 1: recognised) | equal | equal | equal | 0.4 s | 2.0 + 1.9 s |
| Brava Reruns Batch | 2 | 4 | 4 (3, 1: recognised) | equal | equal | equal | 1.2 s | 2.3 + 2.7 s |
| CatD-Kill | 2 | 2 | 2 (2, 0) | equal | equal | equal | 0.2 s | 2.1 + 2.4 s |
| Debug Batch (imported) | 1 | 2 | 2 (2, 0) | equal | equal | equal | 0.4 s | 2.2 + 2.3 s |
| Debug Batch | 1 | 2 | 2 (2, 0) | equal | equal | equal | 0.4 s | 2.2 + 2.2 s |
| New Regates Batch | 2 | 5 | 5 (5, 0) | equal | equal | equal | 1.3 s | 2.4 + 3.2 s |
| Test Batch, AMS-043-BR (session) | 2 | 1 | 1 (1, 0) | equal | equal | equal | 0.1 s | 2.1 + 2.1 s |
| test Batch (imported) | 2 | 4 | 4 (4, 0) | equal | equal | equal | 0.4 s | 2.2 + 2.8 s |
| test Batch | 2 | 4 | 4 (4, 0) | equal | equal | equal | 0.4 s | 2.2 + 2.8 s |
| test Session | 2 | 1 | 1 (1, 0) | equal | equal | equal | 0.1 s | 2.0 + 2.1 s |
| **Total** | | **28** | **28; 26 kept** | **4,861,367 readings: 0 differ** | **28 equal** | **28 equal** | | |

What was compared:
- **Readings:** v1's imported dataset (its frame, as v1's grid shows it) against v2's.
- **Inputs:** v1 stored each item's or session's inputs as the package had them (for format 1, from the package's preset table). v2's are those values by the v1 import's rules (ADR 0004).
- **v1 result:** every single-value result of v1's analysis, its summary's lowest remaining life, and the inputs it was made with.

Where the two imports differ is by design:
- **Recognising a scan:** v1 makes a new "(imported)" dataset, session and batch for every package. Opening all 12 left v1 with 28 new datasets and batches named like "test Batch 2026-02-05 12:09 (imported) (imported)". v2 recognised BVS-024-KL, which arrives in three packages, as one scan, so it kept 26 scans.
- **Re-exports:** the "(imported)" packages are re-exports of earlier v1 imports, made from new v1 dataset ids. Nothing in them ties them to the scans they came from, so v2 opens them as new scans too, in a batch of their own.

### Package sizes and times against v1

On the same content (the three batches v1's import made from Downloads; v1 exported each, and v2 shared each from the folder that had opened them):

| Batch | v1 export | v2 share (Full) | v1's package is | v1 import | v2 open + import |
|---|---|---|---|---:|---:|
| New Regates (5 scans) | 2.4 s, 49.2 MB | 0.6 s, 1.6 MB | 1.2 MB readings, 48.0 MB window tables | 1.3 s | 2.1 + 3.0 s |
| Brava Reruns (4) | 4.1 s, 87.5 MB | 0.1 s, 1.3 MB | 0.9 MB readings, 86.6 MB window tables | 1.2 s | 2.2 + 2.8 s |
| test Batch (4) | 0.2 s, 2.2 MB | 0.1 s, 0.2 MB | 0.2 MB readings, 1.9 MB window tables | 0.3 s | 2.1 + 3.4 s |

v1 packs every window table of every analysis, which is 98% of its packages. v2 packs the window summary rows and recomputes a window's detail on request (ADR 0003). On readings alone the two are close.

**The 340-scan batch could not be exported by v1 here.** Its package would be about 7.1 GB, with the machine at 12 GB free:
- 99.6 MB of readings;
- 6,994 MB of window tables, by the file sizes in v1's folder.

At the rate v1 exported the batches above (about 21 MB/s), that is about 5½ minutes, against v2's 16 s for 213 MB. v2's 340-scan package carries 2 readings versions for 327 scans (the compressed current readings, and the as-imported ones their assessment used), which is why its readings are twice v1's.

v1's import of a few scans is quicker than v2's: 0.1-1.3 s against about 4 s. **Every v2 job spends about 2 s starting its worker processes** (profiled: the time is in the pool's start and shutdown). A package takes two jobs, opening and importing, so even a one-scan package takes about 4 s. The dialog shows its progress throughout, and the cost doesn't grow with size: the 340-scan batch takes 14 s to open and 33-40 s to import. It is the job runner's (M3), not sharing's. It is noted here, and not changed in a review slice.

## Not compared

- **v1's export of the 340-scan batch**, for the disk space above. Its size is from v1's files.
- **The review's earlier v1 scratch folder** (M6's) had lost most of its readings files since M6, to the system's temporary-file clean-up. v1's export of its New Regates batch packed none of them and still wrote a package (0 MB, no items), and v1's import of it logged a database error. That is v1's "left out silently" flaw (below) shown by accident. The times above come from v1 folders filled by v1's own import of the real packages instead.

## Fixed in this slice

- **A scan without its current readings is no longer shared.** A package packs only the versions whose files are there, because a version saved before ADR 0008 may have none, and it lists the rest. That rule also let the current readings go missing silently. The share now fails, naming the scan, and nothing is written (a test deletes a scan's readings file and shares it).

## Side by side

| | v1 sharing | v2 sharing |
|---|---|---|
| What can be shared | a batch or a session | a batch, a selection of scans, or one scan |
| Where it is written | a temporary folder, then downloaded | where the engineer chooses (Save As), by a job, the screen usable |
| What it carries | every window table of the newest analysis: about 7.1 GB for the 340-scan batch | Current (current readings, newest assessment and the readings it used) or Full history: 213 / 218 MB |
| A dataset or analysis that can't be packed | left out silently; the package is still written | the share fails and says why; nothing half-written keeps the name |
| Who shared it | when only | when, the app and engine versions, and the computer and Windows user |
| Opening | every import a new "(imported)" copy; a round trip duplicates, and re-imports pile up ("(imported) (imported)") | merge or copies, asked each time; a scan already here is recognised, including one arriving in a v1 package |
| Checks on opening | none of the readings | every packed reading against its fingerprint, and the format; a damaged or newer package is refused, and nothing is written until confirmed |
| Both sides changed | not known | listed: readings changed on both sides, with a choice; inputs that differ, with what differs, ticked to take |
| Merging again | another copy | changes nothing |
| v1's packages | | formats 1 and 2, by the v1 import's rules; v1's analysis kept as a read-only v1 result |
| Fatigue | can't be shared | `.flaw`, the same format and rules (`docs/package-format.md`); its screens come with the fatigue screens milestone |
