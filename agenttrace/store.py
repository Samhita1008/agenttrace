import json, sqlite3, time
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / 'agenttrace.db'

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
            status TEXT NOT NULL, started_at REAL NOT NULL, finished_at REAL,
            error TEXT
        )''')
        con.execute('''CREATE TABLE IF NOT EXISTS steps (
            id INTEGER PRIMARY KEY AUTOINCREMENT, run_id INTEGER NOT NULL,
            step_index INTEGER NOT NULL, name TEXT NOT NULL, kind TEXT NOT NULL,
            status TEXT NOT NULL, input_json TEXT, output_json TEXT,
            duration_ms REAL, error TEXT,
            FOREIGN KEY(run_id) REFERENCES runs(id)
        )''')

def start_run(name):
    with connect() as con:
        cur = con.execute('INSERT INTO runs(name,status,started_at) VALUES(?,?,?)', (name,'running',time.time()))
        return cur.lastrowid

def add_step(run_id, name, kind='task', input_data=None, output_data=None, status='success', error=None, duration_ms=None):
    with connect() as con:
        n = con.execute('SELECT COUNT(*) FROM steps WHERE run_id=?', (run_id,)).fetchone()[0]
        con.execute('''INSERT INTO steps(run_id,step_index,name,kind,status,input_json,output_json,duration_ms,error)
            VALUES(?,?,?,?,?,?,?,?,?)''', (run_id,n+1,name,kind,status,json.dumps(input_data),json.dumps(output_data),duration_ms,error))

def finish_run(run_id, status='success', error=None):
    with connect() as con:
        con.execute('UPDATE runs SET status=?, finished_at=?, error=? WHERE id=?', (status,time.time(),error,run_id))

def list_runs():
    with connect() as con:
        return [dict(r) for r in con.execute('SELECT * FROM runs ORDER BY id DESC')]

def get_run(run_id):
    with connect() as con:
        run = con.execute('SELECT * FROM runs WHERE id=?',(run_id,)).fetchone()
        if not run: return None
        data = dict(run)
        data['steps'] = [dict(s) for s in con.execute('SELECT * FROM steps WHERE run_id=? ORDER BY step_index',(run_id,))]
        return data
