"""SQLite transactions and private immutable content storage.

JSON payloads keep each entity together; every table additionally carries an owner
column, and every lookup includes that column. secure_delete erases old SQLite
payloads on deletion; rollback journals are removed on commit (no retained WAL).
"""
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3
import stat
import threading
import uuid
from .errors import ServiceError


TABLES = ('documents', 'history', 'jobs', 'search_index', 'lifecycle', 'snapshots')


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_clock(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if parsed.tzinfo is None or parsed.utcoffset().total_seconds() != 0 or parsed.microsecond:
        raise ValueError('Clock must be an integer UTC instant')
    return int(parsed.timestamp())


class Repository:
    def __init__(self, state_dir, clock):
        self.root = Path(state_dir).resolve()
        self.state_dir = self.root
        self.root.mkdir(parents=True, exist_ok=True)
        for name in ('blobs', 'snapshots', 'tmp'):
            self.checked_path(self.root / name).mkdir(exist_ok=True)
        self.lock = threading.RLock()
        self.depth = 0
        self.commits = []
        self.rollbacks = []
        self._cleaning = False
        self._rolling_back = False
        self.connection = sqlite3.connect(self.checked_path(self.root / 'service.sqlite3'), isolation_level=None)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute('PRAGMA secure_delete=ON')
        self.connection.execute('PRAGMA journal_mode=DELETE')
        self.connection.execute('PRAGMA synchronous=FULL')
        for table in TABLES:
            self.connection.execute(f'CREATE TABLE IF NOT EXISTS {table} (owner_id TEXT NOT NULL, entity_id TEXT NOT NULL, doc_id TEXT, data TEXT NOT NULL, PRIMARY KEY(owner_id,entity_id))')
        self.connection.executescript('''
            CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS revocations (token TEXT PRIMARY KEY, revoked_at INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS requests (owner_id TEXT NOT NULL, request_id TEXT NOT NULL,
                payload_hash TEXT NOT NULL, response TEXT, refs TEXT NOT NULL DEFAULT '[]',
                operation TEXT NOT NULL, snapshot_name TEXT, succeeded INTEGER NOT NULL DEFAULT 0,
                receipt TEXT, PRIMARY KEY(owner_id,request_id));
            CREATE TABLE IF NOT EXISTS usage (owner_id TEXT NOT NULL, month TEXT NOT NULL,
                documents INTEGER NOT NULL DEFAULT 0, queries INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(owner_id,month));
            CREATE TABLE IF NOT EXISTS query_receipts (owner_id TEXT NOT NULL, request_id TEXT NOT NULL, PRIMARY KEY(owner_id,request_id));
        ''')
        columns = {r['name'] for r in self.connection.execute('PRAGMA table_info(requests)')}
        if 'succeeded' not in columns:
            self.connection.execute('ALTER TABLE requests ADD COLUMN succeeded INTEGER NOT NULL DEFAULT 0')
            # Retained references unambiguously identify already-successful legacy
            # document mutations even when their content-bearing response was erased.
            self.connection.execute("UPDATE requests SET succeeded=1 WHERE response IS NOT NULL OR refs!='[]'")
        if 'receipt' not in columns:
            self.connection.execute('ALTER TABLE requests ADD COLUMN receipt TEXT')
        self.connection.execute('INSERT OR IGNORE INTO settings VALUES (?,?)', ('clock', str(parse_clock(clock))))
        self.closed = False
        # Single-process ownership makes abandoned temporary staging safe to clear.
        for item in (self.root / 'tmp').iterdir():
            self.remove_path(item)
        self.collect_orphan_blobs()
        self.collect_orphan_snapshots()

    def close(self):
        if not self.closed:
            self.connection.close()
            self.closed = True

    @contextmanager
    def transaction(self):
        with self.lock:
            outer = self.depth == 0
            savepoint = 'sp_' + uuid.uuid4().hex
            ci, ri = len(self.commits), len(self.rollbacks)
            self.connection.execute('BEGIN IMMEDIATE' if outer else f'SAVEPOINT {savepoint}')
            self.depth += 1
            try:
                yield
                if outer:
                    # File removals happen before the database commit. Keep their
                    # bytes/modes only in memory until commit, so a physical removal
                    # failure rolls back both SQLite and previously removed files.
                    self._cleaning = True
                    try:
                        for callback in self.commits:
                            callback()
                    finally:
                        self._cleaning = False
                self.connection.execute('COMMIT' if outer else f'RELEASE {savepoint}')
            except BaseException:
                self.connection.execute('ROLLBACK' if outer else f'ROLLBACK TO {savepoint}')
                if not outer:
                    self.connection.execute(f'RELEASE {savepoint}')
                callbacks = self.rollbacks[ri:]
                del self.rollbacks[ri:]
                del self.commits[ci:]
                self._rolling_back = True
                try:
                    for callback in reversed(callbacks):
                        callback()
                finally:
                    self._rolling_back = False
                raise
            finally:
                self.depth -= 1
            if outer:
                self.commits = []
                self.rollbacks = []

    def put(self, table, owner, key, value, doc_id=None):
        assert table in TABLES
        self.connection.execute(f'INSERT INTO {table}(owner_id,entity_id,doc_id,data) VALUES (?,?,?,?) ON CONFLICT(owner_id,entity_id) DO UPDATE SET doc_id=excluded.doc_id,data=excluded.data',
                                (owner, key, doc_id or value.get('doc_id'), encode(value)))

    def get(self, table, owner, key):
        assert table in TABLES
        row = self.connection.execute(f'SELECT data FROM {table} WHERE owner_id=? AND entity_id=?', (owner, key)).fetchone()
        return json.loads(row[0]) if row else None

    def rows(self, table, owner=None, doc_id=None):
        assert table in TABLES
        conditions, params = [], []
        if owner is not None:
            conditions.append('owner_id=?'); params.append(owner)
        if doc_id is not None:
            conditions.append('doc_id=?'); params.append(doc_id)
        where = ' WHERE ' + ' AND '.join(conditions) if conditions else ''
        return [json.loads(r[0]) for r in self.connection.execute(f'SELECT data FROM {table}{where} ORDER BY rowid', params)]

    def remove(self, table, owner, key):
        assert table in TABLES
        self.connection.execute(f'DELETE FROM {table} WHERE owner_id=? AND entity_id=?', (owner, key))

    def remove_for_document(self, table, owner, doc_id):
        assert table in TABLES
        self.connection.execute(f'DELETE FROM {table} WHERE owner_id=? AND doc_id=?', (owner, doc_id))

    def get_document(self, owner_id, doc_id):
        return self.get('documents', owner_id, doc_id)

    def now(self):
        return int(self.connection.execute("SELECT value FROM settings WHERE key='clock'").fetchone()[0])

    def month(self):
        return datetime.fromtimestamp(self.now(), timezone.utc).strftime('%Y-%m')

    def blob_path(self, owner, digest):
        return self.checked_path(self.root / 'blobs' / owner / (digest + '.pdf'))

    def snapshot_path(self, owner, name):
        return self.checked_path(self.root / 'snapshots' / owner / name)

    def checked_path(self, path):
        path = Path(path)
        try:
            relative = path.relative_to(self.root)
        except ValueError as exc:
            raise ServiceError('INVALID_PATH') from exc
        cursor = self.root
        for part in relative.parts:
            cursor /= part
            if cursor.is_symlink() or cursor.is_junction():
                raise ServiceError('INVALID_PATH')
        resolved = path.resolve()
        if not resolved.is_relative_to(self.root): raise ServiceError('INVALID_PATH')
        return resolved

    def temp_path(self, name):
        return self.checked_path(self.root / 'tmp' / name)

    def remove_path(self, path):
        path = self.checked_path(path)
        if path == self.root:
            raise ValueError('Path escaped state root')
        if self._cleaning and not self._rolling_back and path.exists():
            directories = [path] + sorted((p for p in path.rglob('*') if p.is_dir()), key=lambda p: len(p.parts)) if path.is_dir() else []
            files = sorted(p for p in path.rglob('*') if p.is_file()) if path.is_dir() else [path]
            directory_modes = [(self.checked_path(p), stat.S_IMODE(p.stat().st_mode)) for p in directories]
            contents = [(self.checked_path(p), p.read_bytes(), stat.S_IMODE(p.stat().st_mode)) for p in files]

            def restore_removed_files():
                for directory, _ in directory_modes:
                    self.checked_path(directory).mkdir(parents=True, exist_ok=True)
                for filename, data, mode in contents:
                    filename = self.checked_path(filename)
                    if not filename.exists():
                        filename.parent.mkdir(parents=True, exist_ok=True)
                        filename.write_bytes(data)
                    filename.chmod(mode)
                for directory, mode in reversed(directory_modes):
                    directory.chmod(mode)

            self.rollbacks.append(restore_removed_files)
        if path.is_dir(): shutil.rmtree(path)
        elif path.exists(): path.unlink()

    def collect_orphan_blobs(self):
        wanted = {self.blob_path(d['owner_id'], d['original_sha256']).resolve() for d in self.rows('documents')}
        for path in sorted(self.checked_path(self.root / 'blobs').rglob('*.pdf')):
            path = self.checked_path(path)
            if path not in wanted: self.remove_path(path)

    def collect_orphan_snapshots(self):
        wanted = {self.snapshot_path(s['owner_id'], s['snapshot_name']).resolve()
                  for s in self.rows('snapshots') if s['state'] == 'active'}
        for owner_dir in (self.root / 'snapshots').iterdir():
            owner_dir = self.checked_path(owner_dir)
            if not owner_dir.is_dir(): continue
            for path in owner_dir.iterdir():
                if path.resolve() not in wanted: self.remove_path(path)

    def inspect(self, owner_id=None, doc_id=None):
        result = {('index' if name == 'search_index' else name): self.rows(name, owner_id, doc_id if name != 'snapshots' else None) for name in TABLES}
        documents = result['documents']
        paths = {self.blob_path(d['owner_id'], d['original_sha256']) for d in documents}
        if owner_id is None and doc_id is None:
            paths = set((self.root / 'blobs').rglob('*.pdf'))
        result['blobs'] = {p.relative_to(self.root).as_posix(): sha(self.checked_path(p)) for p in sorted(paths) if p.is_file()}
        snapshot_root = self.root / 'snapshots'
        if owner_id: snapshot_root /= owner_id
        snapshot_root = self.checked_path(snapshot_root)
        result['snapshot_files'] = {p.relative_to(self.root).as_posix(): sha(self.checked_path(p)) for p in sorted(snapshot_root.rglob('*')) if p.is_file()}
        result['temp_files'] = [p.relative_to(self.root).as_posix() for p in sorted((self.root / 'tmp').rglob('*')) if p.is_file()]
        result['clock'] = self.now()
        return result

    def scrub_cached_document(self, owner, doc_id):
        for row in self.connection.execute('SELECT request_id,refs FROM requests WHERE owner_id=? AND response IS NOT NULL', (owner,)).fetchall():
            if doc_id in json.loads(row['refs']):
                self.connection.execute('UPDATE requests SET response=NULL WHERE owner_id=? AND request_id=?', (owner, row['request_id']))

    def usage(self, owner):
        row = self.connection.execute('SELECT documents,queries FROM usage WHERE owner_id=? AND month=?', (owner, self.month())).fetchone()
        digests = {d['original_sha256']: d['size_bytes'] for d in self.rows('documents', owner)}
        return {'monthly_documents': row['documents'] if row else 0, 'monthly_queries': row['queries'] if row else 0,
                'storage_bytes': sum(digests.values()), 'backup_bytes': sum(self.checked_path(p).stat().st_size for p in self.checked_path(self.root / 'snapshots' / owner).rglob('*') if p.is_file())}

    def count_usage(self, owner, kind):
        assert kind in ('documents', 'queries')
        self.connection.execute('INSERT OR IGNORE INTO usage(owner_id,month) VALUES (?,?)', (owner, self.month()))
        self.connection.execute(f'UPDATE usage SET {kind}={kind}+1 WHERE owner_id=? AND month=?', (owner, self.month()))
