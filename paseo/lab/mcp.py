#!/usr/bin/env python3
"""Legacy lab MCP client for the tested Paseo 0.20.2 daemon.
usage: mcp.py <callerAgentId|-> <tool> '<json args>'   ('-' = top-level, no caller)
       mcp.py <callerAgentId|-> --list
The lab daemon listens on 127.0.0.1:$MW_LAB_PORT (default 6868); see docs/experiments.md §6.1.
On 0.21.3 this client received HTTP 401 at initialization. Use a lab-managed agent for in-session checks
(docs/runbook.md §7); an agent ID does not grant access.
"""
import json, os, sys, urllib.request

PORT = os.environ.get("MW_LAB_PORT", "6868")
if not PORT.isdecimal() or len(PORT) > 5 or not 1 <= int(PORT) <= 65535:
    sys.exit("MW_LAB_PORT must be a port number from 1 to 65535")
LISTEN = f"127.0.0.1:{int(PORT)}"
BASE = f"http://{LISTEN}/mcp/agents"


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


def failure(stage, reply):
    # Report where the exchange stopped, not the server's response body.
    result = {"isError": True, "stage": stage}
    if isinstance(reply, dict):
        if "http_error" in reply:
            result["http_error"] = reply["http_error"]
        if isinstance(reply.get("error"), dict):
            result["rpc_error"] = reply["error"].get("code")
    return result


def call(caller, tool, args=None):
    """One MCP call as caller ('-' = top-level): tool result or a failed protocol stage."""
    url = BASE if caller == "-" else f"{BASE}?callerAgentId={caller}"
    sid, init = post(url, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "mw-lab", "version": "0"}}})
    if not isinstance(init, dict) or "error" in init or not isinstance(init.get("result"), dict):
        return failure("initialize", init)
    _, notice = post(url, {"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    if notice:
        return failure("notifications/initialized", notice)
    method = "tools/list" if tool == "--list" else "tools/call"
    request = {"jsonrpc": "2.0", "id": 2, "method": method}
    if tool != "--list":
        request["params"] = {"name": tool, "arguments": args or {}}
    _, r = post(url, request, sid)
    if not isinstance(r, dict) or "error" in r or not isinstance(r.get("result"), dict):
        return failure(method, r)
    res = r["result"]
    if tool == "--list":
        return sorted(t["name"] for t in res["tools"])
    out = {"isError": res.get("isError", False)}
    if res.get("structuredContent") is not None:
        out["structured"] = res["structuredContent"]
    else:
        out["text"] = " ".join(c.get("text", "") for c in res.get("content", []))
    return out


def main():
    args = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
    print(json.dumps(call(sys.argv[1], sys.argv[2], args), ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
