

def test_two_threads_saving_the_same_histogram_both_succeed(tmp_path):
    import threading
    from backend.domain.flaw import HistogramData
    from backend.store.database import Database
    from backend.store.flaws import FlawStore
    from backend.store.migrations import migrate
    db = Database(tmp_path / 'f.db')
    migrate(db)
    store = FlawStore(db, tmp_path / 'histograms')
    data = HistogramData.build([10.0, 20.0, 30.0], [1e6, 1e5, 1e4])
    errors = []

    def save():
        try:
            store.save_histogram(data)
        except Exception as e:   # noqa: BLE001 - the test reports any
            errors.append(e)
    threads = [threading.Thread(target=save) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == [] and store.histogram_data(data.fingerprint).fingerprint == data.fingerprint
    assert not list((tmp_path / 'histograms').glob('*.tmp'))
