"""Persistencia local con permisos restrictivos, retención y transacciones SQLite."""
import json, os, sqlite3
from pathlib import Path
from .core import DEFAULTS, validate_thresholds
class Store:
    def __init__(self, directory=None):
        self.dir=Path(directory) if directory else Path(os.environ.get('XDG_STATE_HOME',str(Path.home()/'.local/state')))/'rootcause-linux-inspector'
        self.dir.mkdir(mode=0o700,parents=True,exist_ok=True)
        if self.dir.is_symlink() or self.dir.stat().st_uid != os.getuid(): raise PermissionError('Directorio inseguro')
        self.dir.chmod(0o700)
        path=self.dir/'history.sqlite3'
        if path.is_symlink(): raise PermissionError('Archivo inseguro')
        fd=os.open(path,os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW,0o600); os.fchmod(fd,0o600);os.close(fd)
        self.db=sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS snapshots (id INTEGER PRIMARY KEY, data TEXT NOT NULL)')
        self.db.execute('CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id=1), data TEXT NOT NULL)'); self.db.commit()
    def add(self,s):
        with self.db:
            self.db.execute('INSERT INTO snapshots(data) VALUES(?)',(json.dumps(s,ensure_ascii=False),))
            self.db.execute('DELETE FROM snapshots WHERE id NOT IN (SELECT id FROM snapshots ORDER BY id DESC LIMIT 100)')
    def history(self): return [json.loads(r[0]) for r in self.db.execute('SELECT data FROM snapshots ORDER BY id DESC')]
    def clear(self):
        with self.db: self.db.execute('DELETE FROM snapshots')
    def settings(self):
        row=self.db.execute('SELECT data FROM settings WHERE id=1').fetchone()
        if not row:return DEFAULTS.copy()
        d=json.loads(row[0]);return validate_thresholds(d['warning'],d['critical'])
    def save(self,w,c):
        d=validate_thresholds(w,c)
        with self.db:self.db.execute('INSERT OR REPLACE INTO settings VALUES(1,?)',(json.dumps(d),))
    def close(self): self.db.close()

def export(path,s):
    # Exclusive create: never overwrite prior evidence.
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,'w',encoding='utf-8') as out:json.dump(s,out,ensure_ascii=False,indent=2)
