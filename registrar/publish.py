"""Explicit operator-driven candidate deposit. Never applies submitted patches."""
import base64
import hashlib
import json
import os
import re
import subprocess
import time
import urllib.request
import urllib.error
import urllib.parse
from pathlib import Path
import argparse

REPO = "Vermont-Secure-Computing/LOOM"
APP = "5997874"
INSTALLATION = "187611000"
KEY = "/srv/streeling/registrar/custody/github.pem"

def b64(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=")

def request(path, token, data=None, method=None):
    req = urllib.request.Request("https://api.github.com"+path,
        data=None if data is None else json.dumps(data).encode(), method=method,
        headers={"Authorization":"Bearer "+token,"Accept":"application/vnd.github+json",
                 "X-GitHub-Api-Version":"2022-11-28","Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as response:
        return json.load(response)

def token():
    now=int(time.time())
    message=b64(b'{"alg":"RS256","typ":"JWT"}')+b"."+b64(json.dumps(
        {"iat":now-60,"exp":now+540,"iss":APP}).encode())
    signature=subprocess.check_output(["openssl","dgst","-sha256","-sign",KEY],input=message)
    jwt=(message+b"."+b64(signature)).decode()
    return request("/app/installations/"+INSTALLATION+"/access_tokens",jwt,
        {"repositories":["LOOM"],"permissions":{"contents":"write","pull_requests":"write"}})["token"]

def publish(path, assignment, researcher, execute=False):
    if not re.fullmatch(r"AQ-[0-9]{4}",assignment):
        raise ValueError("Invalid assignment")
    if not researcher.strip() or len(researcher)>200 or any(ord(c)<32 for c in researcher):
        raise ValueError("Invalid researcher reference")
    with Path(path).open("rb") as f:
        raw=f.read(1048577)
    if not 0<len(raw)<=1048576:
        raise ValueError("Invalid package size")
    digest=hashlib.sha256(raw).hexdigest()
    branch="registrar/candidate/"+assignment.lower()+"/"+digest
    prefix="registrar/deposits/"+assignment+"/"+digest
    manifest={"assignment":assignment,"declared_researcher":researcher,
              "sha256":digest,"bytes":len(raw),"status":"unreviewed",
              "authentication":"operator-supplied attribution; not a researcher signature"}
    print(json.dumps({"branch":branch,"manifest":manifest,"execute":execute},indent=2))
    if not execute:
        return
    t=token()
    root="/repos/"+REPO
    base=request(root+"/git/ref/heads/main",t)["object"]["sha"]
    try:
        existing=request(root+"/git/ref/heads/"+branch,t)["object"]["sha"]
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
        request(root+"/git/refs",t,{"ref":"refs/heads/"+branch,"sha":base})
    else:
        if existing != base:
            raise ValueError("Existing branch differs from main; inspect manually before retry")
    for name,content in [("package.bin",raw),("receipt.json",(json.dumps(manifest,indent=2)+"\n").encode())]:
        request(root+"/contents/"+prefix+"/"+name,t,{"message":"Registrar: preserve candidate "+name,
            "content":base64.b64encode(content).decode(),"branch":branch},method="PUT")
    pr=request(root+"/pulls",t,{"title":"Candidate deposit "+assignment,
        "head":branch,"base":"main","draft":True,
        "body":"Unreviewed opaque research package. Attribution and digest are in receipt.json. Do not execute or admit without independent review."})
    print(json.dumps({"pull_request":pr["html_url"],"sha256":digest}))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("package")
    p.add_argument("assignment")
    p.add_argument("researcher")
    p.add_argument("--execute",action="store_true")
    a=p.parse_args()
    publish(a.package,a.assignment,a.researcher,a.execute)
