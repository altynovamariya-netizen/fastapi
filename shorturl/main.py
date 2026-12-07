import os
import random
import sqlite3
import string

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

app = FastAPI(title="URL Shortener with SQLite")

DB_DIR = "/app/data"
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "urls.db")

class URLItem(BaseModel):
    url: str

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS urls (
    short_id TEXT PRIMARY KEY,
    full_url TEXT NOT NULL,
    clicks INTEGER DEFAULT 0
)
""")
conn.commit()

def generate_short_id(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    while True:
        short_id = "".join(random.choice(chars) for _ in range(length))
        cur.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,))
        if cur.fetchone() is None:
            return short_id

@app.post("/shorten")
def shorten_url(item: URLItem):
    short_id = generate_short_id()
    cur.execute(
        "INSERT INTO urls (short_id, full_url, clicks) VALUES (?, ?, ?)",
        (short_id, item.url, 0),
    )
    conn.commit()
    return {"short_id": short_id, "short_url": f"http://localhost:8002/{short_id}"}

@app.get("/{short_id}")
def redirect_to_url(short_id: str):
    cur.execute("SELECT full_url, clicks FROM urls WHERE short_id = ?", (short_id,))
    row = cur.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short URL not found")

    full_url, clicks = row
    clicks += 1
    cur.execute("UPDATE urls SET clicks = ? WHERE short_id = ?", (clicks, short_id))
    conn.commit()
    return RedirectResponse(full_url)

@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    cur.execute("SELECT full_url, clicks FROM urls WHERE short_id = ?", (short_id,))
    row = cur.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short URL not found")
    full_url, clicks = row
    return {"url": full_url, "clicks": clicks}


