import re, sqlite3
from pathlib import Path
import pandas as pd
DB_PATH=Path(__file__).resolve().parent.parent/'data'/'sales.db'
BLOCKED={'insert','update','delete','drop','alter','create','replace','truncate','attach','detach','pragma','vacuum'}
def get_schema(db_path=None):
    path=Path(db_path or DB_PATH)
    with sqlite3.connect(path) as conn:
        tables=[r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        out=[]
        for t in tables:
            cols=conn.execute(f'PRAGMA table_info("{t}")').fetchall()
            out.append(t+'('+', '.join(f'{c[1]} {c[2]}' for c in cols)+')')
    return '\n'.join(out)
def validate_sql(sql):
    clean=sql.strip().rstrip(';')
    words=set(re.findall(r'[a-z_]+',clean.lower()))
    if not clean.lower().startswith('select'): raise ValueError('Only SELECT queries are allowed.')
    if ';' in clean: raise ValueError('Only one query is allowed.')
    bad=words & BLOCKED
    if bad: raise ValueError('Blocked SQL keyword: '+', '.join(sorted(bad)))
    return clean
def query_database(sql,db_path=None):
    clean=validate_sql(sql); path=Path(db_path or DB_PATH)
    with sqlite3.connect(f'file:{path}?mode=ro',uri=True) as conn:
        return pd.read_sql_query(clean,conn)
