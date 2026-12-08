#!/usr/bin/env python3
"""Lab MCP client: call a Paseo agent MCP tool as a given caller agent.
usage: mcp.py <callerAgentId|-> <tool> '<json args>'   ('-' = top-level, no caller)
       mcp.py <callerAgentId|-> --list
The lab daemon listens on 127.0.0.1:$MW_LAB_PORT (default 6868); see docs/experiments.md §6.1.
Calling as an agent does not depend on a model following instructions.
"""
import json, os, sys, urllib.request

BASE = f"http://127.0.0.1:{os.environ.get('MW_LAB_PORT','6868')}/mcp/agents"


def post(url, payload, session=None):
    headers = {"content-type": "application/json", "accept": "application/json, text/event-stream"}
    if session:
        headers["mcp-session-id"] = session
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        resp = urllib.request.urlopen(req, timeout=300)
    except urllib.error.HTTPError as e:
        return None, {"http_error": e.code, "body": e.read().decode()[:2000]}
    sid = resp.headers.get("mcp-session-id") or session
    body = resp.read().decode()
    if not body.strip():
        return sid, None
    if resp.headers.get("content-type", "").startswith("text/event-stream"):
        msgs = [json.loads(l[5:].strip()) for l in body.splitlines() if l.startswith("data:") and l[5:].strip()]
        return sid, msgs[-1] if msgs else None
    return sid, json.loads(body)


def main():
    caller, tool = sys.argv[1], sys.argv[2]
    url = BASE if caller == "-" else f"{BASE}?callerAgentId={caller}"
    sid, init = post(url, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "mw-lab", "version": "0"}}})
    if init and "http_error" in init:
        print(json.dumps(init)); return
    post(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    if tool == "--list":
        _, r = post(url, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)
        print(json.dumps(sorted(t["name"] for t in r["result"]["tools"])))
        return
    args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
    _, r = post(url, {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": tool, "arguments": args}}, sid)
    if r and "result" in r:
        res = r["result"]
        out = {"isError": res.get("isError", False)}
        if res.get("structuredContent") is not None:
            out["structured"] = res["structuredContent"]
        else:
            out["text"] = " ".join(c.get("text", "") for c in res.get("content", []))[:3000]
        print(json.dumps(out, ensure_ascii=False))
    else:
        print(json.dumps(r, ensure_ascii=False)[:3000])


main()
