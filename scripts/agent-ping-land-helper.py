#!/usr/bin/env python3
import base64, hashlib, json, sys, time, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request
REPO="mhvnsnt/chimera-save-garage"; BRANCH="agent-ping-helper-20261220"
TARGET="scripts/agent-ping-land.py"
SRC="/home/hatch/workspace/chimera-save-garage-ping/land_ping.py"
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(m,p,b=None):
    data=json.dumps(b).encode() if b is not None else None
    req=urllib.request.Request("https://api.github.com"+p,data=data,method=m)
    for k,v in [("Accept","application/vnd.github+json"),("X-GitHub-Api-Version","2022-11-28"),("User-Agent","Muse-GitHub-Api")]:
        req.add_header(k,v)
    if data: req.add_header("Content-Type","application/json")
    add_surrogate_to_request(req,"custom.github-api",allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NR()).open(req,timeout=60) as r:
            raw=r.read(); return r.status, json.loads(raw.decode()) if raw else {}
    except urllib.error.HTTPError as e:
        raw=e.read().decode("utf-8","replace")
        return e.code, json.loads(raw) if raw.strip().startswith("{") else {"raw":raw}
s,main=call("GET",f"/repos/{REPO}/git/ref/heads/main"); assert s==200,(s,main)
head=main["object"]["sha"]; print("main",head)
s,ex=call("GET",f"/repos/{REPO}/contents/{TARGET}?ref=main"); print("existing",s)
content=open(SRC,"rb").read()
blob=hashlib.sha1(b"blob %d\0"%len(content)+content).hexdigest()
print("local",len(content),blob)
if s==200 and ex.get("sha")==blob:
    print("ALREADY VERIFIED"); sys.exit(0)
assert s==404, ex
s,r=call("POST",f"/repos/{REPO}/git/refs",{"ref":f"refs/heads/{BRANCH}","sha":head})
print("branch",s,r.get("ref") or r.get("message"))
s,r=call("PUT",f"/repos/{REPO}/contents/{TARGET}",{
 "message":"Add scripts/agent-ping-land.py: helper that landed AGENT-PING.md (2026-12-20)",
 "content":base64.b64encode(content).decode(),"branch":BRANCH})
print("put",s,(r.get("content") or {}).get("sha")); assert s in (200,201),r
s,pr=call("POST",f"/repos/{REPO}/pulls",{"title":"Add agent-ping landing helper (2026-12-20)",
 "head":BRANCH,"base":"main","body":"Additions only, 0 deletions. Local helper script pushed per Mars ping order so no local work sits on disc."})
print("pr",s,pr.get("number"),pr.get("html_url") or pr.get("message"))
if s==422:
    s2,prs=call("GET",f"/repos/{REPO}/pulls?head=mhvnsnt:{BRANCH}&state=open"); pr=prs[0]
num=pr["number"]
for i in range(10):
    s,pr=call("GET",f"/repos/{REPO}/pulls/{num}")
    if pr.get("mergeable") is not None: break
    time.sleep(3)
print("mergeable",pr.get("mergeable"),pr.get("mergeable_state"),"add",pr.get("additions"),"del",pr.get("deletions"),"files",pr.get("changed_files"))
assert pr.get("deletions")==0 and pr.get("changed_files")==1 and pr.get("mergeable")
s,m=call("PUT",f"/repos/{REPO}/pulls/{num}/merge",{"merge_method":"merge"})
print("merge",s,m.get("sha"),m.get("message")); assert s==200,m
s,f=call("GET",f"/repos/{REPO}/contents/{TARGET}?ref=main")
print("verify",s,f.get("size"),f.get("sha"),"match",f.get("size")==len(content) and f.get("sha")==blob)
print(json.dumps({"pr":num,"merge_sha":m.get("sha"),"size":f.get("size"),"sha":f.get("sha"),"verified":f.get("sha")==blob}))
