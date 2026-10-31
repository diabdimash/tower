# tests/regression/regress.py
"""
Build the regression corpus from a v1 data folder, record a baseline, and
check the current code against it.

    python tests/regression/regress.py build --v1-data <Tower/data>   # read-only on v1
    python tests/regression/regress.py determinism                     # quick tier twice, digests must match
    python tests/regression/regress.py baseline                        # record current results
    python tests/regression/regress.py check [--full]                  # compare (quick tier by default)

All commands use TOWER_REGRESSION_DIR as the corpus folder.
"""

import argparse
import contextlib
import io
import json
import os
import shutil
import sqlite3
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import harness  # noqa: E402

QUICK_SIZE = 30


def _corpus() -> Path:
    root = harness.corpus_dir()
    if root is None:
        sys.exit('TOWER_REGRESSION_DIR is not set')
    return root


# -------------------------------------------------------------------------- build
def build(v1_data: Path, out: Path) -> None:
    db = sqlite3.connect(f'file:{(v1_data / "metadata.db").as_posix()}?mode=ro', uri=True)
    db.row_factory = sqlite3.Row

    # Latest completed assessment per session / batch scan.
    rows = db.execute("""
        SELECT a.* FROM analyses a
        JOIN (SELECT COALESCE(batch_item_id, session_id) AS owner, MAX(started_at) AS latest
              FROM analyses WHERE status = 'complete' AND type = 'corrosion_lml'
              GROUP BY owner) last
          ON COALESCE(a.batch_item_id, a.session_id) = last.owner AND a.started_at = last.latest
        WHERE a.status = 'complete' AND a.type = 'corrosion_lml'
    """).fetchall()

    cases, skipped = [], 0
    for r in rows:
        src = v1_data / 'datasets' / r['dataset_id']
        if not (src / 'data.parquet').exists():
            skipped += 1
            continue
        case = out / 'corrosion' / r['id']
        case.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / 'data.parquet', case / 'data.parquet')
        shutil.copy2(src / 'meta.json', case / 'meta.json')
        inputs = json.loads(r['inputs'])
        (case / 'inputs.json').write_text(json.dumps(inputs, indent=1), encoding='utf-8')
        meta = json.loads((src / 'meta.json').read_text(encoding='utf-8'))
        cases.append({
            'case': r['id'], 'dataset_id': r['dataset_id'],
            'owner': 'batch_item' if r['batch_item_id'] else 'session',
            'pipe_type': inputs.get('pipe_type'), 'sensitivity': bool(inputs.get('run_cf_sensitivity')),
            'cells': meta.get('n_rows', 0) * meta.get('n_cols', 0) if 'n_rows' in meta else None,
            'filename': meta.get('source_filename'),
        })

    fatigue = build_fatigue(db, v1_data, out)
    (out / 'cases.json').write_text(json.dumps({'corrosion': cases, 'fatigue': fatigue}, indent=1), encoding='utf-8')
    print(f'OK corpus: {len(cases)} corrosion cases ({skipped} skipped, scan missing), {len(fatigue)} fatigue cases')


def build_fatigue(db, v1_data: Path, out: Path) -> list:
    """
    One case per v1 fatigue session, holding the histogram its run used.

    v1 runs loaded the histogram from the session's source folder for its zone
    and depth, ignoring the stored snapshot (which can be for an older zone), so
    the case's snapshot is re-taken from the source. v1's own snapshot is kept
    only when the source no longer loads.
    """
    from app.services.fatigue.fatigue_service import FatigueSession
    from app.services.fatigue.histogram_loader import HistogramLoader
    from app.services.fatigue.histogram_storage import HistogramStorage
    from engine.fatigue.types import Zone

    fatigue, retaken = [], 0
    for r in db.execute("SELECT * FROM fatigue_sessions WHERE histogram_snapshot_path IS NOT NULL").fetchall():
        snap = v1_data / 'fatigue' / Path(r['histogram_snapshot_path']).parent
        if not (snap / 'histogram.npz').exists():
            continue
        case = out / 'fatigue' / r['id']
        if case.exists():
            shutil.rmtree(case)
        session = FatigueSession.from_row(dict(r))
        zone = Zone.from_string(session.zone)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                histogram = HistogramLoader(None).load_histogram(
                    depth_ft=int(session.water_depth_ft), zone=zone, dataset_path=Path(session.histogram_dataset_id))
            HistogramStorage(base_path=case / 'histograms').snapshot_from_loaded_histogram(
                session.id, histogram, session.histogram_dataset_id, session.water_depth_ft, zone)
            retaken += 1
        except Exception:
            shutil.copytree(snap, case / 'histograms' / r['id'])
        (case / 'session.json').write_text(json.dumps(dict(r), indent=1, default=str), encoding='utf-8')
        fatigue.append({'case': r['id'], 'name': r['name']})
    print(f'OK fatigue: {len(fatigue)} cases, {retaken} histograms re-taken from source')
    return fatigue


def _sizes(out: Path, cases):
    import pyarrow.parquet as pq
    for c in cases:
        if not c.get('cells'):
            md = pq.ParquetFile(out / 'corrosion' / c['case'] / 'data.parquet').metadata
            c['cells'] = md.num_rows * (md.num_columns - 1)
    return cases


def pick_quick(out: Path) -> None:
    """Choose a quick tier spread across pipe types, sensitivity on/off, sizes and owners."""
    index = json.loads((out / 'cases.json').read_text(encoding='utf-8'))
    cases = _sizes(out, index['corrosion'])
    cases.sort(key=lambda c: c['cells'])
    strata = defaultdict(list)
    for c in cases:
        size = 'small' if c['cells'] < 100_000 else 'medium' if c['cells'] < 300_000 else 'large'
        strata[(c['pipe_type'], c['sensitivity'], size, c['owner'])].append(c)
    quick = [c['case'] for c in (cases[0], cases[-1])]
    for group in sorted(strata.values(), key=len, reverse=True):
        mid = group[len(group) // 2]['case']
        if mid not in quick:
            quick.append(mid)
        if len(quick) >= QUICK_SIZE:
            break
    index['quick'] = quick
    (out / 'cases.json').write_text(json.dumps(index, indent=1), encoding='utf-8')
    print(f'OK quick tier: {len(quick)} corrosion cases from {len(strata)} strata')


# ------------------------------------------------------------------ run / compare
def _jobs(out: Path, full: bool):
    index = json.loads((out / 'cases.json').read_text(encoding='utf-8'))
    ids = [c['case'] for c in index['corrosion']] if full else index['quick']
    jobs = [('corrosion', out / 'corrosion' / i) for i in ids]
    jobs += [('fatigue', out / 'fatigue' / c['case']) for c in index['fatigue']]
    return jobs


def _run(jobs, workers: int):
    results, errors = {}, {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(harness.run_case, kind, case): (kind, case.name) for kind, case in jobs}
        for n, fut in enumerate(as_completed(futures), 1):
            key = futures[fut]
            try:
                results[key] = fut.result()
            except Exception as e:  # a failing case is reported, never fatal
                errors[key] = f'{type(e).__name__}: {e}'
            if n % 50 == 0 or n == len(futures):
                print(f'  {n}/{len(futures)}', flush=True)
    return results, errors


def determinism(out: Path, workers: int) -> int:
    """Run the quick tier twice; any digest that differs means the engine is not deterministic."""
    import time
    jobs = _jobs(out, full=False)
    t = time.perf_counter()
    first, e1 = _run(jobs, workers)
    elapsed = time.perf_counter() - t
    second, e2 = _run(jobs, workers)
    differ = [k for k in first if k in second and first[k]['digest'] != second[k]['digest']]
    secs = sorted(r['seconds'] for r in first.values()) or [0]
    print(f'{len(jobs)} cases in {elapsed:.0f}s (median {secs[len(secs) // 2]}s, max {secs[-1]}s per case); '
          f'errors {len(e1)}/{len(e2)}; {len(differ)} digests differ between runs')
    for key, e in list(e1.items())[:10]:
        print(f'  ERROR {key[0]}/{key[1]}: {e}')
    for key in differ[:10]:
        print(f'  NONDETERMINISTIC {key[0]}/{key[1]}')
    return 1 if differ else 0


def baseline(out: Path, full: bool, workers: int) -> None:
    results, errors = _run(_jobs(out, full), workers)
    with open(out / 'baseline.jsonl', 'w', encoding='utf-8') as f:
        for (kind, case), r in sorted(results.items()):
            f.write(json.dumps(r, sort_keys=True) + '\n')
    (out / 'baseline_errors.json').write_text(json.dumps({f'{k}/{c}': e for (k, c), e in errors.items()}, indent=1), encoding='utf-8')
    print(f'OK baseline: {len(results)} cases recorded, {len(errors)} cases raised (recorded in baseline_errors.json)')


def check(out: Path, full: bool, workers: int) -> int:
    base = {}
    for line in open(out / 'baseline.jsonl', encoding='utf-8'):
        r = json.loads(line)
        base[(r['kind'], r['case'])] = r
    base_errors = json.loads((out / 'baseline_errors.json').read_text(encoding='utf-8'))
    jobs = [j for j in _jobs(out, full) if (j[0], j[1].name) in base or f'{j[0]}/{j[1].name}' in base_errors]
    results, errors = _run(jobs, workers)

    changed, headline_changed, new_errors = [], [], []
    for key, r in results.items():
        b = base.get(key)
        if b is None:
            new_errors.append((key, 'raised in baseline, passes now'))
        elif r['digest'] != b['digest']:
            changed.append(key)
            if r['summary'].get('headline') != b['summary'].get('headline'):
                headline_changed.append(key)
    for key, e in errors.items():
        if f'{key[0]}/{key[1]}' not in base_errors:
            new_errors.append((key, e))

    print(f'checked {len(jobs)} cases: {len(changed)} results differ '
          f'({len(headline_changed)} with headline changes), {len(new_errors)} new errors')
    for key in changed[:20]:
        print(f'  DIFF {key[0]}/{key[1]}' + ('  [headline]' if key in headline_changed else ''))
    for key, e in new_errors[:20]:
        print(f'  ERROR {key[0]}/{key[1]}: {e}')
    if not changed and not new_errors:
        print('OK identical to baseline')
    return 1 if changed or new_errors else 0


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    b = sub.add_parser('build')
    b.add_argument('--v1-data', type=Path, required=True)
    b.add_argument('--fatigue-only', action='store_true')
    bl = sub.add_parser('baseline')
    bl.add_argument('--full', action='store_true')
    bl.add_argument('--workers', type=int, default=6)
    sub.add_parser('determinism').add_argument('--workers', type=int, default=6)
    c = sub.add_parser('check')
    c.add_argument('--full', action='store_true')
    c.add_argument('--workers', type=int, default=6)
    args = ap.parse_args()

    out = _corpus()
    if args.cmd == 'build' and args.fatigue_only:
        db = sqlite3.connect(f'file:{(args.v1_data / "metadata.db").as_posix()}?mode=ro', uri=True)
        db.row_factory = sqlite3.Row
        index = json.loads((out / 'cases.json').read_text(encoding='utf-8'))
        index['fatigue'] = build_fatigue(db, args.v1_data, out)
        (out / 'cases.json').write_text(json.dumps(index, indent=1), encoding='utf-8')
    elif args.cmd == 'build':
        build(args.v1_data, out)
        pick_quick(out)
    elif args.cmd == 'baseline':
        baseline(out, args.full, args.workers)
    elif args.cmd == 'determinism':
        sys.exit(determinism(out, args.workers))
    else:
        sys.exit(check(out, args.full, args.workers))


if __name__ == '__main__':
    main()
