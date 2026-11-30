"""Local registrar prototype. Standard library only; no production deployment."""
import hashlib
import hmac
import json
import os
import sqlite3
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LIMIT = 1024 * 1024
DOCKET = json.loads((ROOT / "docket.json").read_text())
ASSIGNMENTS = {a["id"]: a for a in DOCKET["assignments"]}
DB = os.environ.get("REGISTRAR_DB", "registrar-local.sqlite3")
TOKEN = os.environ.get("REGISTRAR_TOKEN", "")
RESEARCHER = os.environ.get("REGISTRAR_RESEARCHER", "")

def connect():
    db = sqlite3.connect(DB, timeout=5)
    db.execute("PRAGMA foreign_keys=ON")
    return db

def initialize():
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS claims(
          id TEXT PRIMARY KEY, assignment TEXT UNIQUE NOT NULL,
          researcher TEXT NOT NULL, scope TEXT NOT NULL, created INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS submissions(
          id TEXT PRIMARY KEY, claim_id TEXT NOT NULL REFERENCES claims(id),
          digest TEXT NOT NULL, package BLOB NOT NULL, created INTEGER NOT NULL,
          UNIQUE(claim_id,digest));
        """)

def claim(assignment, scope):
    a = ASSIGNMENTS.get(assignment)
    if not a or a["specialist_commission_required"] or a["programme"] != "I":
        raise ValueError("Assignment unavailable in prototype")
    if not isinstance(scope,str) or not scope.strip() or len(scope)>4000:
        raise ValueError("Invalid scope")
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        old = db.execute("SELECT id,researcher,scope FROM claims WHERE assignment=?", (assignment,)).fetchone()
        if old:
            if old[1:] == (RESEARCHER,scope):
                return {"claim_id":old[0],"status":"local_claim"}
            raise ValueError("Assignment already reserved locally")
        cid = str(uuid.uuid4())
        db.execute("INSERT INTO claims VALUES(?,?,?,?,?)",(cid,assignment,RESEARCHER,scope,int(time.time())))
        return {"claim_id":cid,"status":"local_claim"}

def submit(cid, raw):
    digest = hashlib.sha256(raw).hexdigest()
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        owner = db.execute("SELECT researcher FROM claims WHERE id=?", (cid,)).fetchone()
        if not owner or owner[0]!=RESEARCHER:
            raise ValueError("Unknown claim")
        old = db.execute("SELECT id FROM submissions WHERE claim_id=? AND digest=?", (cid,digest)).fetchone()
        sid = old[0] if old else str(uuid.uuid4())
        if not old:
            db.execute("INSERT INTO submissions VALUES(?,?,?,?,?)",(sid,cid,digest,raw,int(time.time())))
        return {"submission_id":sid,"sha256":digest,"status":"received_unreviewed"}

FORM = """<!doctype html><meta charset=utf-8><title>Streeling Registrar prototype</title>
<h1>Candidate research deposit</h1><p>Local prototype only. Files are preserved as opaque bytes, not executed or published.</p>
<label>Local token <input id=t type=password></label><p><label>Assignment <input id=a placeholder=AQ-0011></label></p>
<label>Scope <textarea id=s></textarea></label><button id=c>Reserve locally</button>
<p><label>Claim ID <input id=i></label></p><input id=f type=file><button id=u>Deposit file</button><pre id=o></pre>
<script>
const el=id=>document.getElementById(id);
async function send(path,body){const r=await fetch(path,{method:'POST',headers:{Authorization:'Bearer '+el('t').value},body});const j=await r.json();el('o').textContent=JSON.stringify(j,null,2);return j;}
el('c').onclick=async()=>{const j=await send('/claims',JSON.stringify({assignment:el('a').value,scope:el('s').value}));if(j.claim_id)el('i').value=j.claim_id;};
el('u').onclick=()=>{if(el('f').files[0])send('/submissions/'+encodeURIComponent(el('i').value),el('f').files[0]);};
</script>"""

class Handler(BaseHTTPRequestHandler):
    def reply(self,status,obj):
        raw=json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)
    def do_GET(self):
        if self.path=="/docket":
            return self.reply(200,DOCKET)
        if self.path=="/":
            raw=FORM.encode()
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Length",str(len(raw)))
            self.end_headers()
            return self.wfile.write(raw)
        self.reply(404,{"error":"Not found"})
    def do_POST(self):
        if not hmac.compare_digest(self.headers.get("Authorization","").encode(),("Bearer "+TOKEN).encode()):
            return self.reply(401,{"error":"Unauthorized"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=LIMIT:
                return self.reply(413,{"error":"Invalid size"})
            raw=self.rfile.read(n)
            if len(raw)!=n:
                raise ValueError("Incomplete body")
            if self.path=="/claims":
                data=json.loads(raw)
                return self.reply(200,claim(data["assignment"],data["scope"]))
            if self.path.startswith("/submissions/"):
                return self.reply(200,submit(self.path.split("/")[-1],raw))
            self.reply(404,{"error":"Not found"})
        except (ValueError,KeyError,TypeError):
            self.reply(400,{"error":"Invalid request or conflicting local claim"})
        except sqlite3.Error:
            self.reply(503,{"error":"Storage unavailable"})

if __name__=="__main__":
    if len(TOKEN)<32 or not RESEARCHER:
        raise SystemExit("Set REGISTRAR_TOKEN (32+ characters) and REGISTRAR_RESEARCHER")
    os.umask(0o077)
    initialize()
    ThreadingHTTPServer(("127.0.0.1",8765),Handler).serve_forever()
