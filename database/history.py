import sqlite3
from pathlib import Path
DB=Path(__file__).resolve().parent/"vigilant.db"
def _connect(): return sqlite3.connect(DB)
def init_db():
    with _connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS operations(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
            algorithm TEXT, operation TEXT, input_preview TEXT, output_preview TEXT)""")
def save_operation(algorithm,operation,source,result):
    with _connect() as con:
        con.execute("INSERT INTO operations(algorithm,operation,input_preview,output_preview) VALUES(?,?,?,?)",
                    (algorithm,operation,source[:500],result[:500]))
def get_history():
    with _connect() as con:
        return con.execute("SELECT id,timestamp,algorithm,operation,input_preview,output_preview FROM operations ORDER BY id DESC LIMIT 200").fetchall()
