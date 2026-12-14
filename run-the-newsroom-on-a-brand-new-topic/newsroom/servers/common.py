from mcp.server.mcpserver.exceptions import ToolError
"""Shared storage and validation; no model calls or credentials."""
import json, re, sqlite3, time
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/'workspace'/'newsroom.sqlite3'
def connect():
    DB.parent.mkdir(exist_ok=True)
    c=sqlite3.connect(DB,timeout=10)
    c.execute('PRAGMA journal_mode=WAL')
    c.execute('CREATE TABLE IF NOT EXISTS notes (id TEXT PRIMARY KEY, topic TEXT, content TEXT, source_url TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS drafts (id TEXT PRIMARY KEY, markdown TEXT, note_ids TEXT)')
    c.execute('CREATE TABLE IF NOT EXISTS rate_limits (name TEXT PRIMARY KEY, next_at REAL)')
    c.commit();return c
def validate_url(url):
    p=urlparse(url)
    if p.scheme!='https' or not p.hostname or p.username or p.password:
        raise ToolError('Source must be an HTTPS URL without embedded credentials')
    return url
def slug(value):
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}',value):
        raise ToolError('Use 1-64 lowercase letters, numbers or hyphens, with no paths')
    return value
def arxiv_slot():
    with connect() as c:
        c.execute('BEGIN IMMEDIATE')
        row=c.execute('SELECT next_at FROM rate_limits WHERE name=?',('arxiv',)).fetchone()
        now=time.time();slot=max(now,row[0] if row else now)
        c.execute('INSERT OR REPLACE INTO rate_limits VALUES (?,?)',('arxiv',slot+3.1))
    time.sleep(max(0,slot-time.time()))
