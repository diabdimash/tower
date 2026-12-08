# M11 review: release

M11 slice 6 checked Tower 2 2.0.0 as an engineer will meet it. The setting was a Windows machine with v1 1.0.7 installed and used. On it, Tower 2 was:

- installed from its installer;
- used to bring in v1's work, assess and export;
- opened by double-clicking packages;
- updated, and offered as an update from v1;
- installed over itself, and uninstalled.

The opening times and memory were measured in its own window against M4's figures. Everything found was fixed before release.

## Where it ran

- **The plan:** a clean machine in Windows Sandbox. Turning the feature on failed twice with 0x800f0920 (`CBS_E_HANG_DETECTED`): Windows' servicing hung at boot and rolled back. Virtualisation itself was fine.
- **What ran instead:** the engineer's own laptop, which has v1 1.0.7 installed and in use (560 files, 632 MB of work). Safeguards:
  - **v1 is read, never written.** v1's install folder, its data (each file hashed), and its file types and Apps entry in the registry were recorded before Tower 2 went on. They were compared after Tower 2 came off.
  - **Scratch data.** Tower 2 ran on a scratch data folder, set through user variables (`TOWER2_DATA_ROOT`, `TOWER2_UPDATE_FILE`) that were removed afterwards. The real `%LOCALAPPDATA%\Tower2` was never made.
  - **v1's banner on a scratch copy.** v1's update banner was tested on a copy of v1's code whose `latest.json` path pointed at a test file, run on scratch folders. The real shared-drive `latest.json` was not touched.
  - **No Python.** Tower 2 ran with Python taken off its PATH and no `PYTHON*` variables.
  - **Every prompt answered by the engineer.** Tower 2 was installed for everyone, and the engineer answered each administrator prompt and Windows' app picker.
- **How it was driven:** by script over WebView2's debugging port, passed only in the environment of the launches the script made, never set user-wide.

## The checklist

| | Result |
|---|---|
| **Install** (for everyone, build 5) | Exit 0 in 38 s. Installed to `C:\Program Files\Tower 2` (2,243 files), with a Start-menu and a desktop shortcut. `.corr` and `.flaw` open in Tower 2. "Tower 2 2.0.0" sits beside "Tower 1.0.7" in Apps. |
| **Open** | From the Start menu, the window showed in 4.8 s, running from Program Files on the scratch folder. Health: app 2.0.0, engine 2.0.1, schema 18. |
| **Update banner in v2** | A test `latest.json` offering 2.0.1 showed "Tower 2 2.0.1 is available. Install it over this one: your data stays as it is. 54 MB." |
| **Bring in v1's work** | Home offered "26 scans, 4 batches, 12 presets, 1 flaw, 1 flaw batch and 4 fatigue presets". Bringing them in took 7 s, everything new, nothing failed. "26 scans and 1 flaw came across." v1's folder was unchanged afterwards (below). |
| **Assess** | A batch of 5 imported scans was assessed in about 10 s. Every scan was up to date on engine 2.0.1, with none failed: 4 red, 1 amber. |
| **Export** | Each file opens and is complete: <br>• the batch's Excel (7 sheets) in 3.1 s; <br>• one scan's readings (1.0 MB, in the standard measurement layout that Tower 2 reads back) in 4.1 s; <br>• the batch as a `.corr` (1.9 MB) in 3.1 s; <br>• the flaw as a `.flaw` in 2.1 s. |
| **`.flaw` double-clicked, Tower 2 open** | Its dialog opened in the open window in 4.9 s (merge or add as copies, nothing to decide). No second window. |
| **v1's `.corr` double-clicked, Tower 2 open** | Windows asked which app opens it (below). With Tower 2 chosen, the package opened in the open window: "a v1 package, read as the v1 import reads v1's data … Importing adds 2 scans". No second window. |
| **`.corr` double-clicked, Tower 2 closed** | Tower 2 started on the package: 1.9 s to running, and the package was read and ready in its dialog. |
| **v1's update banner** (scratch copy of v1 1.0.7) | "Tower v2.0.0 available. A new version is ready to install. Tower 2 is here. Installs beside Tower; your work comes across. 54 MB. Later / Install update." Install update started the Tower 2 setup. Once the administrator prompt was answered, its wizard installed Tower 2 and opened it. |
| **Install over itself, Tower 2 running** (build 6 over build 5, silent) | Exit 0 in 40 s, no restart. The installer closed Tower 2 gently first (its log ends "closed"). Started again, build 6 had everything: 31 scans, 5 batches, and a value the window had stored. |
| **Uninstall, Tower 2 running** | Exit 0; files gone in 31 s. It closed Tower 2 gently first. Afterwards: <br>• no install folder and no shortcuts; <br>• Tower 2's file types gone, and `.corr` back to v1's `Tower.Package`; <br>• only "Tower" in Apps; <br>• Tower 2's data folder kept, as intended. |
| **v1 before and after** | Unchanged: 6,566 install files the same, 560 data files with the same hashes, and v1's registry keys the same. The one difference was Explorer's own record of the apps that had opened a `.corr` on this account, which now included Tower 2. That record is stale once Tower 2 is gone, and Windows ignores it. It was put back to how it was. |

## Opening times and memory

Measured in build 5's own window (compiled, on the same machine as M4). Each scan was imported read-only from v1's data and opened four times, the first time just after the app started.

| | M4 (frame in the browser pane) | Build 5 (its own window) |
|---|---|---|
| Open the 674k grid, to readings shown | 0.12–0.17 s; coloured by 0.20 s | 0.14–0.16 s; coloured by 0.22 s |
| Open the 466k scan, to readings shown | 0.11–0.13 s; coloured by 0.19 s | 0.11–0.17 s; coloured by 0.21 s |
| First open after the app starts | 0.40–0.50 s | 0.64 s (coloured 0.72 s) |
| Start, launch to the window shown | – | 4.7–6.5 s (3.0–4.8 s from the Start menu once installed) |

- **Memory (working set) at rest after starting:** 590 MB. Tower 2's own process takes 200 MB and the window's six WebView2 processes 390 MB.
- **With both scans opened:** 1.0 GB, held while the screen is open, because the page holds the readings, as M4 chose.
- M4 recorded no memory to compare with.

## Found and fixed

1. **Fixed (found in slice 5): the window forgot what the page stored at each start.**
   - The cause: WebView2 ran in a private profile on a new port each time.
   - The fix: its profile is now in the data folder (`window/`), and the window serves on a port fixed by the data folder (47000–47999, from its path, or a free one when that is taken). So the page's origin, and with it its storage, is the same at each start.
   - Checked: a stored value was still there after closing and starting again. Home's "Not now" on the v1 offer is remembered.
2. **Fixed (found in slice 5): each double-click opened another Tower 2.**
   - The fix: the running app records its process and port in `window/instance.json`. A second start that finds it alive and serving the same folder hands over its package (`POST /api/window/show`) and exits. The package opens in the first window's dialog.
   - Checked in build 5: a second start with a `.corr` exited in 2.4 s and its dialog opened in the first window. A start with nothing exited in 2.5 s.
3. **Fixed (found here): Tower 2 froze when a hand-over came while its window was loading.**
   - The trigger: a package double-clicked while Tower 2 is still starting, for example.
   - What went wrong: the window and the API both stopped answering, and Tower 2 could only be ended from Task Manager.
   - The cause: the hand-over raised the window by setting it on top and back. pywebview 6.0 sets that from the calling thread, not the window's. While the page loaded, the two threads waited on each other.
   - The fix: the hand-over now only restores and shows the window. pywebview runs both on the window's thread, and its show also brings the window forward. The start that hands over lets the running Tower 2 come to the front, because Windows gives the foreground only to the process the user just started.
   - Checked:
     - From source, about 65 hand-overs during loading froze Tower 2 in 3 of 3 starts before the fix, and in none after it, each closing gently.
     - The same held in the installed build 6: 3 of 3 starts answered, and each closed gently.
     - The hand-over test now asserts that only those two calls are made.

## For the release notes

- **The first `.corr` asks which app.** On a machine with v1, both v1 and Tower 2 open `.corr` files, so Windows asks once which app should open them. No installer can answer that question for the user: Windows protects the choice. The release note should say: "The first time you open a `.corr`, choose Tower 2 and Always." A `.flaw` is Tower 2's alone and opens without asking.
- **Uninstalling hands `.corr` back.** After Tower 2 is uninstalled, `.corr` goes back to v1 if v1 is still installed.
