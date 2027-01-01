#!/usr/bin/env python3
"""Check GTA6 tools registry live (GitHub API). No game files, no keys. Muse Fringe"""
import json, subprocess, pathlib
reg=json.loads((pathlib.Path(__file__).parent/"gta6_tools_registry.json").read_text())
for t in reg["tools"]:
    if "repo" in t:
        out=subprocess.run(["gh","api",f"repos/{t['repo']}","--jq",'.license.spdx_id // "none"'],capture_output=True,text=True)
        print(t["name"], "registry:",t["license"],"live:",out.stdout.strip() or "FAIL")
    else:
        print(t["name"], t["url"], t["license"])
