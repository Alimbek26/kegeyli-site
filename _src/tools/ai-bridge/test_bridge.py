"""Test of qb_bridge.py with a pretend portal and a pretend Ollama (no network, invented questions).
Checks: setup with a code (only the sha256 leaves the computer), heartbeat with models, a 'pull' command, taking jobs,
answers sent back with the right letter, pause from the portal (no new jobs), working hours outside = no jobs,
pause stops an answer being worked out at once, jobs the portal took back ('held') are dropped and never sent,
live view while solving (tokens, last lines, memory; every second when watched) and cleared after,
working memory from the portal's setting, "free memory", update only with the approved fingerprint (wrong one changes nothing).
Usage: python3 _src/tools/ai-bridge/test_bridge.py"""
import hashlib, http.server, json, os, shutil, socketserver, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
HERE_T = os.path.dirname(os.path.abspath(__file__))
S = {"hash": None, "claims": 0, "finished": [], "done_cmds": [], "pulled": [], "paused": False, "hours": "", "hello": [], "sent_cmd": False,
     "slow": False, "stopped": 0, "held": None, "jobs2": None, "live": [], "chat": [], "cmds": [], "unloaded": [], "upd": b"", "num_ctx": None, "tags": None, "rates": None, "rate_done": [], "tag_done": [], "tag_chat": [], "chatjob": None, "chat_put": [], "chat_body": None}
problems = []


def expect(c, m):
    if not c: problems.append(m)


class Fake(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def reply(self, obj, code=200):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path == "/api/tags": return self.reply({"models": [{"name": "m:1", "size": 6 * 2**30}]})
        if self.path == "/update.py":
            self.send_response(200); self.send_header("Content-Length", str(len(S["upd"]))); self.end_headers(); self.wfile.write(S["upd"]); return
        if self.path == "/api/ps": return self.reply({"models": [{"name": "m:1", "size": 6 * 2**30, "size_vram": 6 * 2**30}]})
        self.reply({}, 404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
        p = self.path
        if p == "/api/generate" and body.get("keep_alive") == 0: S["unloaded"].append(body.get("model")); return self.reply({"done": True})
        if p == "/api/chat": S["chat"].append(body.get("options") or {})
        if p == "/api/chat" and (body.get("messages") or [{}])[0].get("role") == "system":   # chat (2.8): streamed in 3 pieces
            S["chat_body"] = body
            self.send_response(200); self.send_header("Content-Type", "application/x-ndjson"); self.end_headers()
            for part in ("Sa", "lem", "!"):
                self.wfile.write(json.dumps({"message": {"content": part}, "done": False}).encode() + b"\n"); self.wfile.flush(); time.sleep(0.5)
            self.wfile.write(json.dumps({"message": {"content": ""}, "done": True, "eval_count": 3}).encode() + b"\n"); return
        if p == "/api/chat" and S["slow"]:              # streams one word every 0.1 s for 20 s
            self.send_response(200); self.send_header("Content-Type", "application/x-ndjson"); self.end_headers()
            try:
                for i in range(200):
                    self.wfile.write(json.dumps({"message": {"content": "", "thinking": "hmm "}, "done": False}).encode() + b"\n"); self.wfile.flush(); time.sleep(0.1)
                self.wfile.write(json.dumps({"message": {"content": "ANSWER: B"}, "done": True, "eval_count": 201}).encode() + b"\n")
            except (BrokenPipeError, ConnectionResetError):
                S["stopped"] += 1
            return
        if p == "/api/chat" and body.get("think") is False:
            S["tag_chat"].append(body)
            if "LEVEL: <1-5>" in body["messages"][0]["content"]: return self.reply({"message": {"content": "**LEVEL:** 4"}, "eval_count": 3})
            return self.reply({"message": {"content": "TOPIC: 2"}, "eval_count": 3})
        if p == "/api/chat":
            time.sleep(0.3); return self.reply({"message": {"content": "thinking...\nANSWER: B"}, "eval_count": 42})
        if p == "/api/pull": S["pulled"].append(body["model"]); return self.reply({"status": "success"})
        name = p.rsplit("/", 1)[-1]
        tok_ok = S["hash"] and hashlib.sha256(str(body.get("p_token", "")).encode()).hexdigest() == S["hash"]
        if name == "qb_ai_enrol":
            if body["p_code"] != "GOODCODE12": return self.reply({"message": "code not valid"}, 400)
            S["hash"] = body["p_hash"]; return self.reply("box-a")
        if not tok_ok: return self.reply({"message": "bad token"}, 400)
        if name == "qb_ai_hello":
            S["hello"].append(body["p_info"])
            cmds = [] if S["sent_cmd"] else [{"id": 7, "cmd": "pull", "arg": "m:2"}]; S["sent_cmd"] = True
            cmds, S["cmds"] = cmds + S["cmds"], []
            return self.reply({"name": "box-a", "paused": S["paused"], "settings": {"workers": 2, "hours": S["hours"], **({"num_ctx": S["num_ctx"]} if S["num_ctx"] else {})}, "commands": cmds,
                               **({"held": S["held"]} if S["held"] is not None else {})})
        if name == "qb_ai_claim":
            S["claims"] += 1
            if S["jobs2"]: j, S["jobs2"] = S["jobs2"], None; return self.reply(j)
            if S["claims"] > 1: return self.reply([])
            return self.reply([{"job_id": i, "question_id": 100 + i, "model": "m:1", "max_tokens": 1000, "lang": "uz",
                                "prompt": f"{i}+{i}=?", "options": ["1", str(2 * i), "3", "4"]} for i in (1, 2, 3)])
        if name == "qb_tag_claim":
            if S["tags"] is None: return self.reply({"message": "unknown"}, 404)   # portal before sql/160
            j, S["tags"] = S["tags"], []; return self.reply(j)
        if name == "qb_rate_claim":
            if S["rates"] is None: return self.reply({"message": "unknown"}, 404)   # portal before sql/170
            j, S["rates"] = S["rates"], []; return self.reply(j)
        if name == "qb_rate_finish": S["rate_done"].append(body); return self.reply(True)
        if name == "qb_ai_chat_claim":
            j, S["chatjob"] = S["chatjob"], None; return self.reply({"watch": True, "job": j})
        if name == "qb_ai_chat_put": S["chat_put"].append(body); return self.reply(True)
        if name == "qb_tag_finish": S["tag_done"].append(body); return self.reply(True)
        if name == "qb_ai_live": S["live"].append((time.time(), body["p_live"])); return self.reply({"watched": True, "paused": S["paused"]})
        if name == "qb_ai_finish": S["finished"].append(body); return self.reply(None)
        if name == "qb_ai_cmd_done": S["done_cmds"].append(body); return self.reply(None)
        self.reply({"message": "unknown"}, 404)


socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), Fake); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
tmp = tempfile.mkdtemp(); shutil.copy(os.path.join(HERE, "qb_bridge.py"), tmp)
json.dump({"supabase_url": f"http://127.0.0.1:{port}", "ollama_url": f"http://127.0.0.1:{port}", "publishable_key": "x"}, open(os.path.join(tmp, "bridge_config.json"), "w"))
env = dict(os.environ, BRIDGE_TICK="1", NO_PROXY="127.0.0.1", no_proxy="127.0.0.1", BRIDGE_UPDATE_URL_FOR_TESTS=f"http://127.0.0.1:{port}/update.py")
run = lambda *a: subprocess.run([sys.executable, os.path.join(tmp, "qb_bridge.py"), *a], capture_output=True, text=True, env=env, timeout=30)

r = run("--setup", "WRONG"); expect(r.returncode != 0 and S["hash"] is None, "a wrong code was accepted")
r = run(); expect(r.returncode != 0 and "Not set up" in (r.stdout + r.stderr), "started without setup")
r = run("--setup", "GOODCODE12"); cfg = json.load(open(os.path.join(tmp, "bridge_config.json")))
expect(r.returncode == 0 and cfg.get("token") and hashlib.sha256(cfg["token"].encode()).hexdigest() == S["hash"], "setup did not save the password")

p = subprocess.Popen([sys.executable, os.path.join(tmp, "qb_bridge.py")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
time.sleep(6)
expect(len(S["finished"]) == 3 and all(f["p_answer"] == 1 and f["p_tokens"] == 42 for f in S["finished"]), f"answers {S['finished']}")
expect(S["pulled"] == ["m:2"] and S["done_cmds"] and S["done_cmds"][0]["p_ok"] is True and S["done_cmds"][0]["p_id"] == 7, f"pull command {S['pulled']} {S['done_cmds']}")
expect(S["hello"] and S["hello"][-1]["models"][0]["name"] == "m:1" and S["hello"][-1]["ollama"] is True and S["hello"][-1]["workers"] == 2, f"heartbeat info {S['hello'][-1:]}")
expect(not any("p_token" in json.dumps(h) for h in S["hello"]), "the password went into the info")
expect(S["chat"] and all(o.get("num_ctx") == 20480 and o.get("num_predict") == 1000 for o in S["chat"]), f"working memory / limit sent to Ollama {S['chat'][:2]}")
S["paused"] = True; S["claims"] = 0; time.sleep(3)
expect(S["claims"] == 0, "a paused bridge still asked for work")
S["paused"] = False; S["hours"] = "%02d-%02d" % ((time.localtime().tm_hour + 2) % 24, (time.localtime().tm_hour + 3) % 24); time.sleep(3)
expect(S["claims"] == 0, "the bridge asked for work outside its hours")
S["hours"] = ""; time.sleep(3)
expect(S["claims"] >= 1, "the bridge did not ask for work again after the pause")
# pause stops the answer being worked out, and taken-back jobs are dropped
S["slow"] = True; n0 = len(S["finished"]); S["held"] = [10, 11]
S["jobs2"] = [{"job_id": i, "question_id": 200 + i, "model": "m:1", "max_tokens": 1000, "lang": "uz",
               "prompt": "slow?", "options": ["1", "2", "3", "4"]} for i in (10, 11)]
time.sleep(4)
L = [x for x in S["live"] if x[1]]
expect(L and L[-1][1]["jobs"][0]["q"] in (210, 211) and L[-1][1]["jobs"][0]["tok"] > 5 and "hmm" in L[-1][1]["jobs"][0]["tail"]
       and L[-1][1]["jobs"][0]["phase"] == "think" and L[-1][1]["sys"].get("models", [{}])[0].get("vram") == 6.0, f"live view {L[-1:]}")
expect(len(L) >= 2 and L[-1][0] - L[-2][0] < 2.5, "live view not sent every second while watched")
expect(not any("p_token" in json.dumps(x[1]) for x in S["live"]), "the password went into the live view")
S["paused"] = True; S["held"] = []; time.sleep(4)
expect(S["live"] and S["live"][-1][1] is None, "the live view was not cleared after stopping")
expect(S["stopped"] >= 1, "pause did not stop the answer being worked out")
expect(not any(f["p_job_id"] in (10, 11) for f in S["finished"][n0:]), "a stopped job was sent back")
expect(not any(n.startswith("job_00000001") and n.endswith(".json") for n in os.listdir(os.path.join(tmp, "inbox"))), "taken-back jobs stayed in the inbox")
S["paused"] = False; time.sleep(4)
expect(not any(f["p_job_id"] in (10, 11) for f in S["finished"][n0:]), "a taken-back job was solved after resuming")
# free memory, working memory from the portal, update with a wrong and a right fingerprint
S["slow"] = False; S["num_ctx"] = 8192; S["held"] = None
S["cmds"] = [{"id": 21, "cmd": "unload", "arg": "m:1"}]; time.sleep(3)
expect(S["unloaded"] == ["m:1"] and any(d["p_id"] == 21 and d["p_ok"] and d["p_result"] == "freed" for d in S["done_cmds"]), f"free memory {S['unloaded']} {S['done_cmds'][-1:]}")
expect(S["hello"][-1].get("loaded") and S["hello"][-1]["loaded"][0]["name"] == "m:1", f"models in memory not reported {S['hello'][-1].get('loaded')}")
src = open(os.path.join(tmp, "qb_bridge.py"), encoding="utf-8").read()
S["upd"] = src.replace('VERSION = "', 'VERSION = "9.9-test-', 1).encode()
good = hashlib.sha256(S["upd"]).hexdigest()
S["cmds"] = [{"id": 22, "cmd": "update", "arg": "0" * 64}]; time.sleep(4)
expect(open(os.path.join(tmp, "qb_bridge.py"), encoding="utf-8").read() == src, "a file with the wrong fingerprint was installed")
S["cmds"] = [{"id": 23, "cmd": "update", "arg": good}]; time.sleep(5)
expect(any(d["p_id"] == 23 and d["p_ok"] and d["p_result"].startswith("updated to 9.9-test") for d in S["done_cmds"]), f"update not reported {S['done_cmds'][-2:]}")
expect(S["hello"][-1].get("version", "").startswith("9.9-test") and os.path.exists(os.path.join(tmp, "qb_bridge.py.bak")), f"new version not running {S['hello'][-1].get('version')}")
S["paused"] = False; S["claims"] = 0; S["jobs2"] = [{"job_id": 31, "question_id": 331, "model": "m:1", "max_tokens": 1000, "lang": "uz", "prompt": "1+1?", "options": ["1", "2", "3", "4"]}]
time.sleep(4)
expect(S["chat"] and S["chat"][-1].get("num_ctx") == 8192, f"working memory from the portal not used {S['chat'][-1:]}")
# topic tagging (2.5): tag jobs first, no thinking, a number back
n0 = S["claims"]; S["tags"] = [{"job_id": 41, "question_id": 441, "model": "m:1", "lang": "uz", "prompt": "x^2=4?", "options": ["1", "2", "3", "4"],
                                "topics": [{"id": 9001, "name": "Linear", "sec": "Eq"}, {"id": 9002, "name": "Quadratic", "sec": "Eq"}]}]
time.sleep(4)
expect([d["p_pick"] for d in S["tag_done"]] == [2] and S["tag_done"][0]["p_job_id"] == 41, f"tag answer {S['tag_done']}")
expect(S["tag_chat"] and S["tag_chat"][0]["think"] is False and "2. Eq / Quadratic" in S["tag_chat"][0]["messages"][0]["content"], "tag prompt / no thinking")
expect(not any(f.get("p_job_id") == 41 for f in S["finished"]), "a tag answer went to qb_ai_finish")
# difficulty (2.9): rating jobs in the short lane, no thinking, the key never asked for, a level 1-5 back
S["rates"] = [{"job_id": 51, "question_id": 551, "model": "m:1", "subject": "huq", "lang": "kaa", "prompt": "Q?", "options": ["a", "b", "c", "d"], "passage": "Some text."}]
time.sleep(4)
expect([d["p_score"] for d in S["rate_done"]] == [4] and S["rate_done"][0]["p_job_id"] == 51, f"rate answer {S['rate_done']}")
rc = [c for c in S["tag_chat"] if "LEVEL: <1-5>" in c["messages"][0]["content"]]
expect(rc and rc[0]["think"] is False and "Subject: Law" in rc[0]["messages"][0]["content"] and "Reading text:\nSome text." in rc[0]["messages"][0]["content"], "rate prompt")
expect(not any(f.get("p_job_id") == 51 for f in S["finished"]) and not any(f.get("p_job_id") == 51 for f in S["tag_done"]), "a rate answer went to the wrong place")
# chat (2.8): streamed answer written back in pieces, history passed on, done at the end
S["chatjob"] = {"id": 77, "model": "m:1", "think": False, "messages": [{"role": "user", "content": "Salem"}]}
time.sleep(5)
cp = [c for c in S["chat_put"] if c["p_id"] == 77]
expect(cp and cp[-1]["p_done"] is True and cp[-1]["p_content"] == "Salem!" and not cp[-1]["p_error"], f"chat answer {cp[-1:] if cp else None}")
expect(any(not c["p_done"] for c in cp), "chat answer not written back while it was being written")
expect(S["chat_body"] and S["chat_body"]["messages"][-1] == {"role": "user", "content": "Salem"} and S["chat_body"]["stream"] is True, "chat history / streaming")
p.terminate(); out = p.communicate(timeout=10)[0]
expect("Traceback" not in out, "error in the bridge:\n" + out[-1500:])
srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)

# 2.7: what the computer does (setting "mix"), checked on claim_work() alone with pretend claims
sys.path.insert(0, HERE_T); import importlib; B = importlib.import_module("qb_bridge")
def run(mix, n, have_tags, have_checks, rounds, have_rates=False):
    seq = []; B.STATE.update(settings={k: v for k, v in (("mix", mix), ("mix_n", n)) if v is not None}, turn=None)
    B.claim_tags = lambda k: (seq.append(("tag", k)) or ([1] * k if have_tags else []))
    B.claim_rates = lambda k: (seq.append(("rate", k)) or ([1] * k if have_rates else []))
    B.claim_checks = lambda k: (seq.append(("check", k)) or ([1] if have_checks else []))
    for _ in range(rounds): B.claim_work()
    return seq
expect(run(None, None, True, True, 3) == [("tag", 20), ("check", 1), ("tag", 20)], "both = 20 topics, 1 check, in turn")
expect(run("both", 5, True, False, 2) == [("tag", 5), ("check", 1), ("tag", 5)], "both, no checks waiting = topics again")
expect(run("both", 5, False, True, 1) == [("tag", 5), ("rate", 5), ("check", 30)], "both, no short jobs waiting = a full batch of checks")
expect(run("both", 5, False, True, 2, True) == [("tag", 5), ("rate", 5), ("check", 1)], "both, no topics = ratings in the short lane")
expect(run("tag", None, False, True, 1, True) == [("tag", 50), ("rate", 50)], "short jobs only: ratings after topics")
expect(B.rate_pick("LEVEL: 3") == 3 and B.rate_pick("<think>LEVEL: 5</think>\nLEVEL: 2") == 2 and B.rate_pick("level 7") is None and B.rate_pick("4") == 4, "rate_pick")
expect(run("tag", None, True, True, 2) == [("tag", 50), ("tag", 50)], "only topics")
expect(run("check", None, True, True, 2) == [("check", 30), ("check", 30)], "only checks")
print("\n".join(problems) if problems else "PASS  bridge: setup, heartbeat, command, jobs, pause, hours, stop at once, taken back, live view, working memory, free memory, update, topic tagging, difficulty, mix, chat"); sys.exit(1 if problems else 0)
