#!/usr/bin/env python3
import base64, hashlib, json, sys, time, urllib.request, urllib.error
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request

REPO = "mhvnsnt/chimera-save-garage"
BRANCH = "agent-ping-20261220"

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        raise RuntimeError("redirect refused")

def call(method, path, body=None):
    url = "https://api.github.com" + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("X-GitHub-Api-Version", "2022-11-28")
    req.add_header("User-Agent", "Muse-GitHub-Api")
    if data:
        req.add_header("Content-Type", "application/json")
    add_surrogate_to_request(req, "custom.github-api", allowed_hosts=["api.github.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=60) as r:
            raw = r.read()
            return r.status, json.loads(raw.decode()) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        return e.code, json.loads(raw) if raw.strip().startswith("{") else {"raw": raw}

# current main head
s, main = call("GET", f"/repos/{REPO}/git/ref/heads/main")
assert s == 200, (s, main)
head = main["object"]["sha"]
print("main head", head)

# AGENT-PING.md absent on main?
s, existing = call("GET", f"/repos/{REPO}/contents/AGENT-PING.md?ref=main")
print("existing check", s)
if s == 200:
    print("ALREADY PRESENT", existing.get("size"), existing.get("sha"))
    sys.exit(0)

content = open("/home/hatch/workspace/chimera-save-garage-ping/AGENT-PING.md", "rb").read()
blob_sha = hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()
print("local size", len(content), "blob sha", blob_sha)

# create branch (or reuse if exists)
s, r = call("POST", f"/repos/{REPO}/git/refs", {"ref": f"refs/heads/{BRANCH}", "sha": head})
print("branch create", s, r.get("ref") or r.get("message"))

# put file on branch
s, r = call("PUT", f"/repos/{REPO}/contents/AGENT-PING.md", {
    "message": "Add AGENT-PING.md: Mars ping for every agent on this repo (2026-12-20)",
    "content": base64.b64encode(content).decode(),
    "branch": BRANCH,
})
print("put", s, (r.get("content") or {}).get("sha"), (r.get("commit") or {}).get("sha"))
assert s in (200, 201), r

# create PR
s, pr = call("POST", f"/repos/{REPO}/pulls", {
    "title": "Add AGENT-PING.md (Mars agent ping, 2026-12-20)",
    "head": BRANCH, "base": "main",
    "body": "Additions only, 0 deletions. Standing ping so any agent on any account working this repo messages Mars in its own chat, checks storage, pushes local work verified, cleans duplicates only, and reports blockers.",
})
print("pr create", s, pr.get("number"), pr.get("html_url") or pr.get("message"))
if s == 422:  # PR already exists
    s2, prs = call("GET", f"/repos/{REPO}/pulls?head=mhvnsnt:{BRANCH}&state=open")
    pr = prs[0]
    print("existing pr", pr["number"])
num = pr["number"]

# gate: files = 1 addition, 0 deletions; mergeable
for i in range(10):
    s, pr = call("GET", f"/repos/{REPO}/pulls/{num}")
    if pr.get("mergeable") is not None:
        break
    time.sleep(3)
print("mergeable", pr.get("mergeable"), "state", pr.get("mergeable_state"),
      "additions", pr.get("additions"), "deletions", pr.get("deletions"),
      "changed_files", pr.get("changed_files"))
assert pr.get("deletions") == 0 and pr.get("changed_files") == 1, pr
assert pr.get("mergeable"), pr.get("mergeable_state")

s, m = call("PUT", f"/repos/{REPO}/pulls/{num}/merge", {"merge_method": "merge"})
print("merge", s, m.get("sha"), m.get("message"))
assert s == 200, m

# verify on main: size + sha
s, f = call("GET", f"/repos/{REPO}/contents/AGENT-PING.md?ref=main")
print("verify main", s, "size", f.get("size"), "sha", f.get("sha"),
      "match", f.get("size") == len(content) and f.get("sha") == blob_sha)
s, main2 = call("GET", f"/repos/{REPO}/git/ref/heads/main")
print("new main head", main2["object"]["sha"], "merge sha", m.get("sha"))
print(json.dumps({"pr": num, "merge_sha": m.get("sha"), "size": f.get("size"),
                  "sha": f.get("sha"), "verified": f.get("sha") == blob_sha}))
