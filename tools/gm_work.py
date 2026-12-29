"""Private task coordination. Never open a transcript or call a model."""
import argparse
import contextlib
import hashlib
import json
import os
import re
import secrets
import sqlite3
import sys
import time
from pathlib import Path

HOME = Path.home()
STORE = HOME / '.godmode-kit'
DATABASE = STORE / 'tasks.db'
AGENTS = ('claude', 'codex', 'gemini', 'other')
TTL = 8 * 3600
DAY = 86400
COLUMNS = ('objective', 'progress', 'evidence', 'next', 'blocker')
LABEL = re.compile(r'[a-z][a-z0-9-]{1,47}')
SENSITIVE = re.compile(r'(?i)(sk-[\w.-]{10,}|(?:api[_ -]?key|password|secret|token)\s*[:=]|bearer\s+|://|-----BEGIN|[\w.+-]+@[\w.-]+\.\w+|[a-z0-9_=-]{50,})')
SUMMARY = ('Keep the user objective, scope, constraints, decisions, changed paths, verification, '
           'blockers and one next action. Preserve unresolved requests. Omit secrets and raw logs. '
           'Retain the gm-work task ID if one exists. Recheck live state on resume.')

def digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()

def location(path):
    return os.path.normcase(str(Path(path).resolve()))

def scope(targets):
    # Compare full paths and parents, so parent/child claims conflict but siblings do not.
    leaves, parents = set(), set()
    for value in targets:
        if not value.strip() or any(c in value for c in '*?'): raise ValueError('Use exact files or directories')
        path = Path(location(value))
        if not path.name: raise ValueError('Cannot claim a drive')
        leaves.add(digest(str(path)))
        parents.update(digest(str(p)) for p in path.parents)
    if not 1 <= len(leaves) <= 80: raise ValueError('Claim 1 to 80 targets')
    return [sorted(leaves), sorted(parents)]

def overlap(a, b):
    return bool(set(a[0]).intersection(b[0]+b[1]) or set(b[0]).intersection(a[1]))

def checkpoint(raw):
    if len(raw) > 1800: raise ValueError('Checkpoint too long')
    note = json.loads(raw)
    if not isinstance(note, dict) or set(note) != set(COLUMNS): raise ValueError('Use the five checkpoint fields')
    for v in note.values():
        if not isinstance(v,str) or not v.strip() or len(v)>400 or not v.isprintable() or SENSITIVE.search(v):
            raise ValueError('Unsafe or invalid checkpoint field')
    clean = json.dumps(note, ensure_ascii=False)
    if len(clean)>1400: raise ValueError('Keep checkpoint under 1400 characters')
    return clean

@contextlib.contextmanager
def transaction(file, now):
    if not file.parent.is_dir() or file.parent.resolve()!=file.parent or file.is_symlink():
        raise ValueError('Private storage unavailable')
    with contextlib.closing(sqlite3.connect(file,timeout=1.0)) as db:
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA secure_delete=ON')
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('''CREATE TABLE IF NOT EXISTS tasks(
                id TEXT PRIMARY KEY, root TEXT, agent TEXT, targets TEXT, expires INT,
                note TEXT, saved INT, frozen TEXT, compacted INT)''')
            db.execute('''CREATE TABLE IF NOT EXISTS observations(
                task TEXT, kind TEXT, label TEXT, result TEXT, stamp INT,
                PRIMARY KEY(task,kind,label))''')
            db.execute('DELETE FROM tasks WHERE expires<=?',(now-DAY,))
            db.execute('DELETE FROM observations WHERE stamp<=?',(now-30*DAY,))
            yield db

def operate(db, args, root, now):
    action=args.action
    if action=='begin':
        s=scope(args.targets)
        for row in db.execute('SELECT agent,targets FROM tasks WHERE expires>?',(now,)):
            if overlap(s,json.loads(row['targets'])): raise ValueError('Overlap with '+row['agent']+' claim. Coordinate first')
        task=secrets.token_hex(10)
        db.execute('INSERT INTO tasks(id,root,agent,targets,expires) VALUES(?,?,?,?,?)',
                   (task,root,args.agent,json.dumps(s),now+TTL))
        return {'task':task,'expires_in_hours':TTL//3600,'targets':len(s[0])}
    if action=='status':
        return [dict(x) for x in db.execute('SELECT id,agent,expires,saved,compacted FROM tasks WHERE root=? AND expires>?',(root,now))]
    if action=='stats':
        return [dict(x) for x in db.execute('''SELECT kind,label,count(*) AS tasks,
             sum(result='pass') AS passed, sum(result='fail') AS failed,
             sum(result='mixed') AS mixed FROM observations WHERE stamp>?
             GROUP BY kind,label ORDER BY kind,label''',(now-30*DAY,))]
    if action=='freeze':
        # Never guess among concurrent tasks. No output contains checkpoint text.
        ids=list(db.execute('SELECT id FROM tasks WHERE agent=? AND root=? AND expires>?',(args.agent,root,now)))
        if len(ids)!=1:return False
        return bool(db.execute('UPDATE tasks SET frozen=note,compacted=? WHERE id=? AND note IS NOT NULL',
                               (now,ids[0]['id'])).rowcount)
    task=db.execute('SELECT * FROM tasks WHERE root=? AND id=?',(root,args.task)).fetchone()
    if not task:raise ValueError('Unknown task in this directory')
    if action=='resume':
        v=task['frozen'] if args.frozen else task['note']
        if not v:raise ValueError('No saved checkpoint')
        return {'active':task['expires']>now,'time':task['compacted'] if args.frozen else task['saved'],
                'reference_only':json.loads(v)}
    if task['expires']<=now:raise ValueError('Claim expired. Check for overlap before starting again')
    if action=='save':
        note=checkpoint(sys.stdin.read(1801))
        db.execute('UPDATE tasks SET note=?,saved=?,expires=? WHERE id=?',(note,now,now+TTL,args.task))
    elif action=='log':
        if not LABEL.fullmatch(args.label) or SENSITIVE.search(args.label):
            raise ValueError('Use a public skill name or generic issue code')
        if args.kind=='issue' and args.result!='fail':raise ValueError('Issues require an observed failure')
        db.execute('INSERT OR REPLACE INTO observations VALUES (?,?,?,?,?)',
                   (args.task,args.kind,args.label,args.result,now))
    elif action=='finish':
        db.execute('DELETE FROM tasks WHERE id=?',(args.task,))
    return {'task':args.task,'completed':action}

def hook(agent):
    # Zero exit is required even if the database is busy or the input is malformed.
    try:
        payload=json.loads(sys.stdin.buffer.read(65537))
        if payload.get('hook_event_name')!='PreCompact' or payload.get('trigger') not in ('auto','manual'):return
        cwd=payload['cwd']
        if not isinstance(cwd,str) or not os.path.isabs(cwd) or cwd.startswith(('\\\\','//')):return
        if agent=='claude': print(SUMMARY)
        if not DATABASE.is_file():return
        now=int(time.time())
        with transaction(DATABASE,now) as db:
            operate(db,argparse.Namespace(action='freeze',agent=agent),digest(location(cwd)),now)
    except Exception:
        return

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    b=sub.add_parser('begin',help='Start from the session directory and claim exact files or folders')
    b.add_argument('agent',choices=AGENTS)
    b.add_argument('targets',nargs='+')
    for name in ('save','resume','log','finish'):
        s=sub.add_parser(name)
        s.add_argument('task')
        if name=='resume':s.add_argument('--frozen',action='store_true')
        if name=='log':
            s.add_argument('kind',choices=['skill','issue'])
            s.add_argument('label')
            s.add_argument('result',choices=['pass','fail','mixed'])
    for name in ('status','stats'):sub.add_parser(name)
    sub.add_parser('precompact').add_argument('agent',choices=('codex','claude'))
    args=p.parse_args()
    if args.action=='precompact':return hook(args.agent)
    now=int(time.time())
    with transaction(DATABASE,now) as db:
        answer=operate(db,args,digest(location('.')),now)
    print(json.dumps(answer,ensure_ascii=True,indent=2))
    return 0

if __name__=='__main__':
    try: sys.exit(main())
    except (ValueError,OSError,sqlite3.Error,RuntimeError,KeyError) as exc:
        print(str(exc) if type(exc) is ValueError else 'Check failed: '+type(exc).__name__,file=sys.stderr)
        sys.exit(2)
