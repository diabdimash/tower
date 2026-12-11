# backend/store/database.py
"""
v2's SQLite database. Each thread keeps one connection and reuses it: opening one costs about
4 ms (connect, the pragmas, and the checkpoint SQLite runs when the last connection closes),
against about 0.02 ms for a query, and a screen's overview runs a dozen reads or more. Worker
processes build their own Database, so they get their own connections. Transactions are explicit.
"""

import os
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterator, Tuple

DATABASE_FILE = 'tower2.db'


class Database:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.Lock()
        # thread id -> (the thread, its connection). A thread that has ended has its connection
        # closed when the next one opens, so short-lived job threads don't leave handles behind.
        self._by_thread: Dict[int, Tuple[threading.Thread, sqlite3.Connection]] = {}
        self._pid = os.getpid()

    def connect(self) -> sqlite3.Connection:
        """A new connection, owned by the caller."""
        # isolation_level=None: no implicit transactions, so DDL and DML are
        # only ever grouped by transaction() below.
        conn = sqlite3.connect(self.path, isolation_level=None, timeout=30, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA journal_mode = WAL')
        conn.execute('PRAGMA foreign_keys = ON')
        return conn

    def _mine(self) -> sqlite3.Connection:
        """This thread's connection, opened on first use."""
        me = threading.current_thread()
        with self._lock:
            if os.getpid() != self._pid:   # a copy of this object in another process: none of these are its own
                self._by_thread, self._pid = {}, os.getpid()
            found = self._by_thread.get(me.ident)
            if found is not None and found[0] is me:
                return found[1]
            ended = [k for k, (t, _) in self._by_thread.items() if not t.is_alive() or k == me.ident]
            for k in ended:
                _close(self._by_thread.pop(k)[1])
            conn = self.connect()
            self._by_thread[me.ident] = (me, conn)
            return conn

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        conn = self._mine()
        if conn.in_transaction:
            # Inside this thread's own transaction: read on a connection of its own, as before
            # connections were reused, so a read never sees writes that aren't committed yet
            with self._own() as other:
                yield other
            return
        yield conn

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """All statements inside commit together, or none do."""
        conn = self._mine()
        if conn.in_transaction:
            # This thread already has one open: the second waits for it on its own connection, as before
            with self._own() as other:
                yield from _transaction(other)
            return
        yield from _transaction(conn)

    @contextmanager
    def _own(self) -> Iterator[sqlite3.Connection]:
        conn = self.connect()
        try:
            yield conn
        finally:
            conn.close()

    def close(self) -> None:
        """Close every thread's connection, e.g. before the folder is deleted or moved. Later use reopens."""
        with self._lock:
            held, self._by_thread = self._by_thread, {}
        for _, conn in held.values():
            _close(conn)


def _transaction(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    conn.execute('BEGIN IMMEDIATE')
    try:
        yield conn
    except BaseException:
        conn.execute('ROLLBACK')
        raise
    conn.execute('COMMIT')


def _close(conn: sqlite3.Connection) -> None:
    try:
        conn.close()
    except sqlite3.Error:
        pass
