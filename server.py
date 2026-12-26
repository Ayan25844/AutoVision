"""Local advisory prototype. Not a safety system or vehicle controller."""
import json
import os
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen
from core import brake_comparison, zone_advisory

PORT = 8000
ROOT = Path(__file__).resolve().parent
DB = os.environ.get("AUTOVISION_DB", "autovision.sqlite3")

def database():
  db = sqlite3.connect(DB)
  db.execute("CREATE TABLE IF NOT EXISTS brakes (id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, start_kmh REAL, end_kmh REAL, observed_s REAL, reference_s REAL, delta_s REAL)")
  return db

def explain(result):
  key = os.environ.get("OPENAI_API_KEY")
  model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
  if not key: raise ValueError("LLM not configured")
  import http.client
  messages = [{"role": "system", "content": "Explain this comparison briefly. It is not a diagnosis. Do not predict accident probability or tell the driver the vehicle is safe. Recommend a qualified inspection if concerning."}, {"role": "user", "content": json.dumps(result)}]
  payload = json.dumps({"model": model, "messages": messages, "max_tokens": 120})
  conn = http.client.HTTPSConnection("api.openai.com", timeout=15)
  conn.request("POST", "/v1/chat/completions", payload, {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
  response = conn.getresponse()
  if response.status != 200: raise ValueError("LLM request failed")
  data = json.loads(response.read(65536))
  conn.close()
  return data["choices"][0]["message"]["content"][:1000]

class Handler(BaseHTTPRequestHandler):
  def reply(self, status, body, content_type="application/json"):
    data = body if isinstance(body, bytes) else json.dumps(body).encode()
    self.send_response(status)
    self.send_header("Content-Type", content_type)
    self.send_header("Content-Length", str(len(data)))
    self.send_header("Cache-Control", "no-store")
    self.send_header("X-Content-Type-Options", "nosniff")
    self.end_headers()
    self.wfile.write(data)

  def trusted(self):
    host = self.headers.get("Host", "")
    origin = self.headers.get("Origin")
    return host in ("127.0.0.1:8000", "localhost:8000") and (origin is None or origin == "http://" + host)

  def log_message(self, *args): pass

  def do_GET(self):
    if not self.trusted(): return self.reply(403, {"error": "forbidden"})
    if self.path in ("/", "/index.html"): return self.reply(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
    if self.path == "/client.js": return self.reply(200, (ROOT / "client.js").read_bytes(), "text/javascript; charset=utf-8")
    if self.path == "/api/history":
      db = database()
      rows = db.execute("SELECT created, start_kmh, end_kmh, observed_s, reference_s, delta_s FROM brakes WHERE created >= datetime('now', '-7 days') ORDER BY id DESC LIMIT 100").fetchall()
      db.close()
      return self.reply(200, {"records": rows})
    return self.reply(404, {"error": "not found"})

  def clear_history(self): db = database(); db.execute("DELETE FROM brakes"); db.commit(); db.close(); return self.reply(200, {"deleted": True})
  def do_DELETE(self): return self.reply(403, {"error": "forbidden"}) if not self.trusted() else (self.clear_history() if self.path == "/api/history" else self.reply(404, {"error": "not found"}))
  def do_POST(self):
    if not self.trusted(): return self.reply(403, {"error": "forbidden"})
    if self.path not in ("/api/brake", "/api/zone", "/api/explain"): return self.reply(404, {"error": "not found"})
    if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json": return self.reply(415, {"error": "JSON required"})
    try:
      length = int(self.headers.get("Content-Length", "0"))
      if not 0 < length <= 8192: raise ValueError("invalid body size")
      body = json.loads(self.rfile.read(length))
      if not isinstance(body, dict): raise ValueError("object required")
      if self.path == "/api/zone":
        keys = ("lat", "lon", "accuracy_m", "speed_kmh", "zone_lat", "zone_lon", "radius_m", "limit_kmh")
        return self.reply(200, zone_advisory(*(body[k] for k in keys)))
      keys = ("start_kmh", "end_kmh", "observed_s", "reference_s")
      result = brake_comparison(*(body[k] for k in keys))
      if self.path == "/api/explain": return self.reply(200, {"explanation": explain(result)})
      db = database()
      db.execute("INSERT INTO brakes (start_kmh, end_kmh, observed_s, reference_s, delta_s) VALUES (?, ?, ?, ?, ?)", tuple(result[k] for k in keys) + (result["delta_s"],))
      db.commit()
      db.close()
      return self.reply(200, result)
    except (ValueError, TypeError, KeyError) as exc: return self.reply(400, {"error": str(exc)})
    except Exception: return self.reply(503, {"error": "service unavailable"})

if __name__ == "__main__":
  host = os.environ.get("AUTOVISION_HOST", "127.0.0.1")
  print(f"AutoVision prototype: http://{host}:{PORT}")
  ThreadingHTTPServer((host, PORT), Handler).serve_forever()
  
