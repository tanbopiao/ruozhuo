#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""若拙 ruozhuo 端到端测试：本地假模型服务器跑通完整循环。"""
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUOZHUO = os.path.join(WORK, "ruozhuo.py")
TMP = os.path.join(WORK, "test-tmp")
os.makedirs(TMP, exist_ok=True)

# 假模型剧本：三次调用
# 1) 发起 bash 工具调用（echo）
# 2) 用 bash 编辑 transcript（删除 user 任务行，验证自编辑生效）
# 3) 给出最终答案
SCRIPT = [
    {"message": {"role": "assistant", "content": None, "tool_calls": [
        {"id": "c1", "type": "function",
         "function": {"name": "bash", "arguments": json.dumps({"command": "echo hello-ruozhuo"})}}
    ]}, "usage": {"prompt_tokens": 100, "completion_tokens": 20}},
    {"message": {"role": "assistant", "content": None, "tool_calls": [
        {"id": "c2", "type": "function",
         "function": {"name": "bash", "arguments": json.dumps(
             {"command": "python3 -c \"import json;p='%s';d=json.load(open(p));"
                         "d['messages']=[m for m in d['messages'] if not (m.get('role')=='user' and 'fake-task-marker' in m.get('content',''))];"
                         "json.dump(d,open(p,'w'),ensure_ascii=False)\"" % os.path.join(TMP, "transcript.json")})}}
    ]}, "usage": {"prompt_tokens": 200, "completion_tokens": 40}},
    {"message": {"role": "assistant", "content": "FINAL: task complete, 1 file listed."},
     "usage": {"prompt_tokens": 300, "completion_tokens": 60}},
]
seen_prompts = []


class FakeAPI(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        seen_prompts.append(body)
        idx = min(len(seen_prompts) - 1, len(SCRIPT) - 1)
        resp = SCRIPT[idx]
        out = json.dumps({"choices": [{"message": resp["message"]}], "usage": resp["usage"]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


def start_server():
    srv = HTTPServer(("127.0.0.1", 0), FakeAPI)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def check(name, cond, detail=""):
    print("%s %s %s" % ("PASS" if cond else "FAIL", name, detail))
    return cond


def main():
    srv = start_server()
    port = srv.server_address[1]
    env = dict(os.environ, RUOZHUO_API_KEY="test-key-not-real",
               RUOZHUO_BASE_URL="http://127.0.0.1:%d/v1" % port,
               RUOZHUO_MODEL="fake-model")
    tpath = os.path.join(TMP, "transcript.json")
    if os.path.exists(tpath):
        os.remove(tpath)

    proc = subprocess.run(
        [sys.executable, RUOZHUO, "do the fake task fake-task-marker", "--workdir", TMP],
        env=env, capture_output=True, text=True, timeout=60, cwd=TMP)
    ok = True

    # 1. 完整循环跑通，最终答案输出
    ok &= check("full-loop-exit-0", proc.returncode == 0, "rc=%d" % proc.returncode)
    ok &= check("final-answer", "FINAL: task complete" in proc.stdout)
    ok &= check("meter-summary", "turns=3" in proc.stderr and "bash=2" in proc.stderr, proc.stderr.strip()[-120:])

    # 2. 工具结果回填：第二次请求应包含 echo 的输出
    ok &= check("tool-result-backfilled",
                len(seen_prompts) >= 2 and "hello-ruozhuo" in json.dumps(seen_prompts[1]))

    # 3. transcript 自编辑生效：第三次请求里 fake-task-marker 的 user 行应已被模型删掉
    #    （编辑命令自身的过滤条件里合法地含该字面量，故只检查 user 角色消息）
    third = seen_prompts[2] if len(seen_prompts) >= 3 else {"messages": []}
    ok &= check("transcript-self-edit",
                not any("fake-task-marker" in (m.get("content") or "")
                        for m in third["messages"] if m.get("role") == "user"),
                "model-edited transcript is what got sent")

    # 4. 计量行写入 transcript
    with open(tpath) as fh:
        disk = json.load(fh)
    meters = [m for m in disk["messages"] if m.get("role") == "user" and m["content"].startswith("[meter]")]
    ok &= check("meter-lines-in-transcript", len(meters) == 2, "found %d meter lines" % len(meters))

    # 5. MCP 握手：initialize → tools/list → tools/call(bash)
    inp = "\n".join([
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                    "params": {"protocolVersion": "2024-11-05"}}),
        json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
        json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
        json.dumps({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                    "params": {"name": "bash", "arguments": {"command": "echo mcp-ok"}}}),
    ]) + "\n"
    mcp = subprocess.run([sys.executable, RUOZHUO, "--mcp"], input=inp,
                         capture_output=True, text=True, timeout=30, cwd=TMP)
    lines = [json.loads(l) for l in mcp.stdout.strip().splitlines() if l.strip()]
    by_id = {r.get("id"): r for r in lines}
    ok &= check("mcp-initialize", by_id.get(1, {}).get("result", {}).get("serverInfo", {}).get("name") == "ruozhuo")
    ok &= check("mcp-tools-list", any(t["name"] == "run_task" for t in
                                      by_id.get(2, {}).get("result", {}).get("tools", [])))
    ok &= check("mcp-tools-call", "mcp-ok" in json.dumps(by_id.get(3, {})))

    srv.shutdown()
    print("\n%s" % ("ALL PASS" if ok else "SOME FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
