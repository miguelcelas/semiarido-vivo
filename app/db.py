import sqlite3
from .config import DB_PATH, DATA_DIR

SCHEMA = '''
CREATE TABLE IF NOT EXISTS sources (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT NOT NULL UNIQUE,
  url TEXT NOT NULL,
  state TEXT,
  region TEXT,
  type TEXT,
  paywall INTEGER DEFAULT 0,
  active INTEGER DEFAULT 1
);
CREATE TABLE IF NOT EXISTS news (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  summary TEXT,
  source_name TEXT,
  url TEXT NOT NULL UNIQUE,
  published_at TEXT,
  state TEXT,
  theme TEXT,
  relevance_score INTEGER DEFAULT 0,
  paywall INTEGER DEFAULT 0,
  collected_at TEXT DEFAULT CURRENT_TIMESTAMP
);
'''

def connect():
    DATA_DIR.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = connect()
    con.executescript(SCHEMA)
    con.commit()
    con.close()

def upsert_source(source):
    con = connect()
    con.execute('''INSERT INTO sources(name,url,state,region,type,paywall,active)
                   VALUES(?,?,?,?,?,?,1)
                   ON CONFLICT(name) DO UPDATE SET url=excluded.url,state=excluded.state,region=excluded.region,type=excluded.type,paywall=excluded.paywall,active=1''',
                (source['name'], source['url'], source.get('state'), source.get('region'), source.get('type'), int(source.get('paywall', False))))
    con.commit(); con.close()

def insert_news(item):
    con = connect()
    con.execute('''INSERT OR IGNORE INTO news(title,summary,source_name,url,published_at,state,theme,relevance_score,paywall)
                   VALUES(?,?,?,?,?,?,?,?,?)''',
                (item['title'], item.get('summary',''), item.get('source_name'), item['url'], item.get('published_at'), item.get('state'), item.get('theme'), item.get('relevance_score',0), int(item.get('paywall', False))))
    con.commit(); con.close()
