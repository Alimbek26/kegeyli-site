#!/usr/bin/env python3
"""
qb_bridge.py - local-AI worker for the Kegeyli question-bank check (portal: bank.html#ai, database: portal/sql/128-129).

Takes jobs from the Supabase queue, solves them with Ollama on THIS computer and sends the answers back. The answer keys
never come to this computer: the database compares. Everything is controlled from the portal (pause, settings, working
hours, install / remove a model, restart). There is no way to make it run anything else.

First time (the portal shows a one-time code under "Add a computer"):
    python3 qb_bridge.py --setup CODE
Then (or let install-mac.sh / install-windows.bat start it by itself):
    python3 qb_bridge.py
Stop with Ctrl+C. Standard library only, Python 3.8+, macOS / Windows / Linux.

Works with internet only some of the time: taken jobs wait in inbox/, answers wait in outbox/ until Supabase answers.
Pause or "empty the queue" in the portal stop it at once (2.1): the answer being worked out is stopped and the jobs the
portal took back are thrown away.
Updates (2.4): the portal's Update button sends the sha256 of the file the admin approved; the bridge downloads UPDATE_URL and
installs it only if the fingerprint is exactly that one (else nothing changes), keeps the old file as qb_bridge.py.bak and restarts.
"Free memory" (unload) asks Ollama to drop a model from memory. Both are fixed commands: nothing else can be run from the portal.
Working memory (2.3): every question is asked with the same, large context (num_ctx, default 20480) so the question is never
pushed out while the model thinks (Ollama's default of 4096 did that to every answer longer than ~4000 tokens).
Live view (2.2): while solving it tells the portal what it is doing (tokens so far, speed, the last lines written, memory):
every second while an admin has the AI tab open, every 5 s otherwise, nothing while idle.
Topic tagging (2.5): while the portal's tag queue is on (sql/160), jobs from qb_tag_claim are done (2.7: setting "mix" = both | tag | check decides the share): the model gets the question and the
numbered topics of its place and answers one number, without thinking (fast); qb_tag_finish turns the number into the topic.
Difficulty (2.9): jobs from qb_rate_claim (sql/170) go in the same short-jobs lane as topic tagging (topics first, then ratings):
the model reads the question and options (never the key) and answers LEVEL 1-5 against a fixed DTM checklist, without thinking;
qb_rate_finish turns it into easy / medium / hard.
Chat (2.8): an admin writes on the AI tab; chat_loop asks qb_ai_chat_claim every ~1.5 s while the chat is open (else ~15 s),
streams the answer from Ollama and writes it back with qb_ai_chat_put; Stop in the portal ends it at once. Works also while paused.
bridge_config.json (next to this file) holds this computer's password: keep it private, never put it on GitHub.
"""
import hashlib, json, os, platform, re, secrets, shutil, sys, threading, time, urllib.error, urllib.request

VERSION = "2.10"
WHATS_NEW = "Repair: after Pause and Resume this computer solves the jobs it gets back (before, it could stop on them until a restart)."   # shown in the portal's Update dialog
UPDATE_URL = os.environ.get("BRIDGE_UPDATE_URL_FOR_TESTS") or "https://raw.githubusercontent.com/Alimbek26/kegeyli-site/main/_src/tools/ai-bridge/qb_bridge.py"   # the ONLY place updates come from
TICK = float(os.environ.get("BRIDGE_TICK", "20"))   # seconds between talks with the portal (tests use less)
HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(HERE, "bridge_config.json")
DEFAULTS = {  # public values (the portal's own address and public key), safe to keep in the repository
    "supabase_url": "https://giktgjvhfsijthmogjna.supabase.co",
    "publishable_key": "sb_publishable_55v3uGbSlNkHDqIPPPzdPw_qrMfp_tp",
    "ollama_url": "http://localhost:11434",
    "workers": 1, "claim_batch": 30, "lease_hours": 6, "hours": "",
    # working memory (context) of the model, in tokens: the question AND all its thinking must fit, or Ollama drops the start
    # of the text (the question!) and the model thinks on without it. Ollama's default is only 4096. Always the same number,
    # because a different one per question makes Ollama load the model again. Change in bridge_config.json if memory is short.
    "num_ctx": 20480,
}
INBOX, OUTBOX = os.path.join(HERE, "inbox"), os.path.join(HERE, "outbox")
LETTERS = "ABCDEFGH"
lock = threading.Lock()
busy = set()
drop = set()          # inbox files the portal took back (paused / queue emptied): stop them, never send them
STATE = {"paused": False, "settings": {}, "name": "?", "cmd_running": None}
LIVE = {}            # worker number -> what it is solving right now (sent by live_loop)


LOG = os.path.join(HERE, "bridge.log")


def log(*a):
    line = time.strftime("%Y-%m-%d %H:%M:%S") + " " + " ".join(str(x) for x in a)
    if sys.stdout:                                       # pythonw (Windows background start) has no window to print to
        try:
            print(line, flush=True)
        except Exception:
            pass
    try:
        if os.path.exists(LOG) and os.path.getsize(LOG) > 2_000_000:
            os.replace(LOG, LOG + ".old")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


def load_cfg():
    cfg = dict(DEFAULTS)
    if os.path.exists(CFG_PATH):
        cfg.update(json.load(open(CFG_PATH, encoding="utf-8")))
    return cfg


def save_cfg(cfg):
    tmp = CFG_PATH + ".tmp"
    json.dump(cfg, open(tmp, "w", encoding="utf-8"), indent=2)
    os.replace(tmp, CFG_PATH)
    try:
        os.chmod(CFG_PATH, 0o600)
    except OSError:
        pass


CFG = load_cfg()


def setting(k):
    v = STATE["settings"].get(k)
    return CFG.get(k) if v is None else v


def rpc(name, body, timeout=60):
    req = urllib.request.Request(CFG["supabase_url"].rstrip("/") + "/rest/v1/rpc/" + name, data=json.dumps(body).encode(),
                                 headers={"apikey": CFG["publishable_key"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        t = r.read()
        return json.loads(t) if t else None


def ollama(path, body=None, method=None, timeout=10):
    url = CFG["ollama_url"].rstrip("/") + path
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        t = r.read()
        return json.loads(t) if t else None


def ollama_up():
    try:
        ollama("/api/tags", timeout=5)
        return True
    except Exception:
        return False


def in_hours():
    """'18-07' = work from 18:00 to 06:59 (local time of this computer). Empty = always."""
    h = setting("hours") or ""
    m = re.match(r"^(\d\d)-(\d\d)$", h)
    if not m:
        return True
    a, b, now = int(m.group(1)), int(m.group(2)), time.localtime().tm_hour
    return a <= now < b if a < b else (now >= a or now < b)


def memory_gb():
    try:
        s = platform.system()
        if s == "Darwin":
            import subprocess
            return round(int(subprocess.check_output(["sysctl", "-n", "hw.memsize"])) / 2**30, 1)
        if s == "Linux":
            for line in open("/proc/meminfo"):
                if line.startswith("MemTotal"):
                    return round(int(line.split()[1]) / 2**20, 1)
        if s == "Windows":
            import ctypes

            class M(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong), ("t", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong),
                            ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong), ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            x = M(); x.l = ctypes.sizeof(M)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(x))
            return round(x.t / 2**30, 1)
    except Exception:
        return None


def info():
    models = []
    try:
        models = [{"name": m["name"], "gb": round(m.get("size", 0) / 2**30, 1)} for m in (ollama("/api/tags") or {}).get("models", [])]
        up = True
    except Exception:
        up = False
    waiting = len([n for n in os.listdir(INBOX) if n.endswith(".json") and not os.path.exists(os.path.join(OUTBOX, n))])
    return {"version": VERSION, "os": platform.system() + " " + platform.release(), "ram_gb": memory_gb(),
            "disk_free_gb": round(shutil.disk_usage(HERE).free / 2**30, 1), "ollama": up, "models": models,
            "workers": setting("workers"), "hours": setting("hours") or "", "in_hours": in_hours(), "inbox": waiting,
            "cmd": STATE["cmd_running"], "loaded": loaded_models()}


def sys_now():
    """Memory right now, in GB: used / total RAM, swap used (macOS, Linux; Windows: RAM only), load, models Ollama holds."""
    out = {"ram": memory_gb()}
    try:
        s = platform.system()
        if s == "Darwin":
            import subprocess
            vm = subprocess.check_output(["vm_stat"], text=True)
            page = int(re.search(r"page size of (\d+)", vm).group(1))
            pg = {k.strip().lower(): int(v.strip().rstrip(".")) for k, v in re.findall(r"^([^:\n]+):\s+(\d+)\.?$", vm, re.M)}
            app = pg.get("anonymous pages", pg.get("pages active", 0)) - pg.get("pages purgeable", 0)
            used = app + pg.get("pages wired down", 0) + pg.get("pages occupied by compressor", 0)   # = Activity Monitor "Memory Used"
            out["used"] = round(used * page / 2**30, 1)
            sw = re.search(r"used = ([\d.]+)M", subprocess.check_output(["sysctl", "-n", "vm.swapusage"], text=True))
            out["swap"] = round(float(sw.group(1)) / 1024, 1) if sw else None
        elif s == "Linux":
            m = {l.split(":")[0]: int(l.split()[1]) for l in open("/proc/meminfo") if len(l.split()) >= 2}
            out["used"] = round((m["MemTotal"] - m.get("MemAvailable", m.get("MemFree", 0))) / 2**20, 1)
            out["swap"] = round((m.get("SwapTotal", 0) - m.get("SwapFree", 0)) / 2**20, 1)
        elif s == "Windows":
            import ctypes

            class M(ctypes.Structure):
                _fields_ = [("l", ctypes.c_ulong), ("m", ctypes.c_ulong), ("t", ctypes.c_ulonglong), ("a", ctypes.c_ulonglong),
                            ("tp", ctypes.c_ulonglong), ("ap", ctypes.c_ulonglong), ("tv", ctypes.c_ulonglong), ("av", ctypes.c_ulonglong), ("e", ctypes.c_ulonglong)]
            x = M(); x.l = ctypes.sizeof(M)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(x))
            out["used"] = round((x.t - x.a) / 2**30, 1)
        if hasattr(os, "getloadavg"):
            out["load"] = round(os.getloadavg()[0], 1)
            out["cpus"] = os.cpu_count()
    except Exception:
        pass
    try:   # the models Ollama holds right now and how much of each is in graphics memory
        out["models"] = [{"name": m.get("name"), "gb": round(m.get("size", 0) / 2**30, 1), "vram": round(m.get("size_vram", 0) / 2**30, 1),
                          "ctx": m.get("context_length")}
                         for m in (ollama("/api/ps", timeout=3) or {}).get("models", [])]
    except Exception:
        pass
    return out


def loaded_models():
    """Models Ollama holds in memory right now (for the portal's "Free memory" button)."""
    try:
        return [{"name": m.get("name"), "gb": round(m.get("size", 0) / 2**30, 1), "vram": round(m.get("size_vram", 0) / 2**30, 1),
                 "ctx": m.get("context_length")} for m in (ollama("/api/ps", timeout=3) or {}).get("models", [])]
    except Exception:
        return None


def self_update(sha):
    """Download UPDATE_URL; install only if its sha256 is the one the admin approved. Returns the new version."""
    last = ""
    for attempt in range(3):                            # GitHub's copy can lag a few minutes behind a change
        with urllib.request.urlopen(urllib.request.Request(UPDATE_URL, headers={"Cache-Control": "no-cache"}), timeout=60) as r:
            data = r.read()
        last = hashlib.sha256(data).hexdigest()
        if last == sha:
            break
        time.sleep(60)
    else:
        raise RuntimeError(f"fingerprint does not match (got {last[:12]}…): nothing was changed")
    src = data.decode("utf-8")
    compile(src, "qb_bridge.py", "exec")               # a broken file is never installed
    m = re.search(r'^VERSION = "([^"]+)"', src, re.M)
    if not m:
        raise RuntimeError("not a bridge file: nothing was changed")
    me = os.path.abspath(__file__)
    shutil.copyfile(me, me + ".bak")
    with open(me + ".new", "w", encoding="utf-8", newline="\n") as f:
        f.write(src)
    os.replace(me + ".new", me)
    return m.group(1)


def live_loop():
    """While solving, tells the portal what is happening; the answer says if an admin is watching (then every second) or if it was paused."""
    watched, sent_empty = False, True
    while True:
        jobs = [dict(v) for v in list(LIVE.values())]
        if not jobs:
            if not sent_empty:                          # finished: clear the panel once
                try:
                    rpc("qb_ai_live", {"p_token": CFG["token"], "p_live": None}, timeout=10); sent_empty = True
                except Exception:
                    pass
            time.sleep(1); continue
        for j in jobs:
            j["secs"] = round(time.time() - j.pop("t0"), 1)
        try:
            r = rpc("qb_ai_live", {"p_token": CFG["token"], "p_live": {"jobs": jobs, "sys": sys_now(), "v": VERSION}}, timeout=10) or {}
            sent_empty, watched = False, bool(r.get("watched"))
            if r.get("paused") and not STATE["paused"]:
                STATE["paused"] = True                  # stops the answer at once, without waiting for the next hello
                log("paused from the portal")
        except urllib.error.HTTPError as e:
            if e.code == 404:                           # portal without sql/142: live view not there, try again later
                time.sleep(60)
        except Exception:
            pass
        time.sleep(1 if watched else 5)


# ---------- solving ----------
class Stopped(Exception):
    pass


def solve(job, name, k=0):
    opts = "\n".join(f"{LETTERS[i]}) {o}" for i, o in enumerate(job["options"]))
    prompt = (f"{job['prompt']}\n\n{opts}\n\nSolve carefully. Exactly one option is correct. "
              "End your reply with a final line in the form: ANSWER: <letter>")
    t0 = time.time()
    ctx = int(setting("num_ctx") or 20480)                 # the portal's setting wins over bridge_config.json
    room = ctx - (len(prompt) // 2 + 256)                 # rough size of the question in tokens (2 signs a token is on the safe side)
    want = min(job.get("max_tokens") or 12000, max(room, 1024))
    if want < (job.get("max_tokens") or 12000):
        log(f"[w{k}]    thinking limit cut to {want} tokens so the question stays in the model's working memory ({ctx})")
    body = {"model": job["model"], "stream": True, "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0.2, "num_ctx": ctx, "num_predict": want}}
    req = urllib.request.Request(CFG["ollama_url"].rstrip("/") + "/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    parts, res, n, tail = [], {}, 0, ""
    live = {"q": job["question_id"], "j": job["job_id"], "m": job["model"], "max": want, "ctx": ctx,
            "tok": 0, "t0": t0, "phase": "think", "tail": ""}
    LIVE[k] = live
    try:
        with urllib.request.urlopen(req, timeout=3600) as r:   # streamed, so a pause can stop it between two words
            for line in r:
                if STATE["paused"] or name in drop:
                    raise Stopped()                             # closing the connection makes Ollama stop working on it
                if not line.strip():
                    continue
                res = json.loads(line)
                msg = res.get("message") or {}
                c, th = msg.get("content") or "", msg.get("thinking") or ""
                parts.append(c)
                if c or th:
                    n += 1
                    tail = (tail + th + c)[-700:]
                    if c.strip() and not th:                   # thinking comes first; then the written answer
                        live["phase"] = "think" if "<think>" in "".join(parts) and "</think>" not in "".join(parts[-60:]) else "write"
                    live.update(tok=n, tail=tail)
                if res.get("done"):
                    break
    finally:
        LIVE.pop(k, None)
    text = "".join(parts)
    m = re.findall(r"ANSWER:\s*\**\s*\(?([A-H])(?![A-Z])", text.upper())   # "ANSWER: CANNOT ..." is no answer (same rule as pickAnswer in ai-worker.js)
    pick = LETTERS.index(m[-1]) if m and LETTERS.index(m[-1]) < len(job["options"]) else None
    return {"p_job_id": job["job_id"], "p_answer": pick, "p_reply": text,
            "p_seconds": round(time.time() - t0, 1), "p_tokens": res.get("eval_count", 0)}


def tag(job, name, k=0):
    """Topic of a question: one number from the list, no thinking. Same num_ctx as solve(), so Ollama keeps the model loaded."""
    opts = "\n".join(f"{LETTERS[i]}) {o}" for i, o in enumerate(job["options"]))
    topics = "\n".join(f"{i + 1}. {(t.get('sec') + ' / ') if t.get('sec') else ''}{t['name']}" for i, t in enumerate(job["topics"]))
    prompt = (f"Question:\n{job['prompt']}\n\n{opts}\n\nWhich ONE of these school topics does this question test?\n{topics}\n\n"
              "Do not solve the question. Reply with one line only: TOPIC: <number> /no_think")
    t0 = time.time()
    body = {"model": job["model"], "stream": False, "think": False, "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0, "num_ctx": int(setting("num_ctx") or 20480), "num_predict": 400}}
    LIVE[k] = {"q": job["question_id"], "j": job["job_id"], "m": job["model"], "max": 400, "ctx": 0, "tok": 0, "t0": t0, "phase": "tag", "tail": ""}
    try:
        if STATE["paused"] or name in drop:
            raise Stopped()
        try:
            res = chat(body)
        except urllib.error.HTTPError as e:              # 2.6: a model (or an older Ollama) that cannot switch thinking off
            if e.code != 400 or "think" not in body:
                raise
            body.pop("think")
            res = chat(body)
    finally:
        LIVE.pop(k, None)
    text = ((res.get("message") or {}).get("content") or "")
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    m = (re.findall(r"TOPIC\W{0,6}(?:NUMBER\W{0,3}|NO\W{0,3})?(\d+)", text.upper())    # TOPIC: 5, **TOPIC** 5, TOPIC 5, topic number 5
         or re.findall(r"^\W*(\d+)\W*$", text, re.M))                                     # a line with only the number
    pick = int(m[-1]) if m and 1 <= int(m[-1]) <= len(job["topics"]) else None
    return {"p_job_id": job["job_id"], "p_pick": pick, "p_reply": text[-2000:],
            "p_seconds": round(time.time() - t0, 1), "p_tokens": res.get("eval_count", 0)}


RATE_SUBJ = {"ma": "Mathematics", "fiz": "Physics", "kim": "Chemistry", "bio": "Biology", "en": "English", "tar": "History",
             "geo": "Geography", "ona": "Native language and literature", "uzb": "Uzbek language and literature",
             "rus": "Russian language and literature", "huq": "Law"}
RATE_ASK = ("Rate how hard this question is for a school leaver (grade 11) taking Uzbekistan's DTM university entrance test.\n"
            "Do NOT solve it. Judge it with this checklist:\n"
            "- steps: one fact to recall or one step (easier) / several steps, calculations or rules combined (harder)\n"
            "- knowledge: taught early, grades 5-8 (easier) / taught late, grades 10-11, or a fine detail (harder)\n"
            "- format: a single plain fact (easier) / a list of statements to judge, matching, 'which is NOT', a situation (harder)\n"
            "- options: one clearly right answer (easier) / wrong options that look very close to the right one (harder)\n"
            "Scale: 1 = very easy, 2 = easy, 3 = medium, 4 = hard, 5 = very hard. Most DTM questions are 3.\n"
            "Reply with one line only: LEVEL: <1-5> /no_think")


def rate_prompt(job):
    opts = "\n".join(f"{LETTERS[i]}) {o}" for i, o in enumerate(job["options"]))
    text = f"Reading text:\n{job['passage']}\n\n" if job.get("passage") else ""
    return f"Subject: {RATE_SUBJ.get(job.get('subject'), job.get('subject') or '?')}\n\n{text}Question:\n{job['prompt']}\n\n{opts}\n\n{RATE_ASK}"


def rate_pick(text):
    """The 1-5 level in the model's reply, or None."""
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    m = (re.findall(r"LEVEL\W{0,6}([1-5])\b", text.upper())
         or re.findall(r"^\W*([1-5])\W*$", text, re.M))
    return int(m[-1]) if m else None


def rate(job, name, k=0):
    """How hard a question is: one level 1-5, no thinking. Same num_ctx as solve(), so Ollama keeps the model loaded."""
    t0 = time.time()
    body = {"model": job["model"], "stream": False, "think": False, "messages": [{"role": "user", "content": rate_prompt(job)}],
            "options": {"temperature": 0, "num_ctx": int(setting("num_ctx") or 20480), "num_predict": 200}}
    LIVE[k] = {"q": job["question_id"], "j": job["job_id"], "m": job["model"], "max": 200, "ctx": 0, "tok": 0, "t0": t0, "phase": "rate", "tail": ""}
    try:
        if STATE["paused"] or name in drop:
            raise Stopped()
        try:
            res = chat(body)
        except urllib.error.HTTPError as e:              # a model that cannot switch thinking off
            if e.code != 400 or "think" not in body:
                raise
            body.pop("think")
            res = chat(body)
    finally:
        LIVE.pop(k, None)
    text = ((res.get("message") or {}).get("content") or "")
    return {"p_job_id": job["job_id"], "p_score": rate_pick(text), "p_reply": text[-2000:],
            "p_seconds": round(time.time() - t0, 1), "p_tokens": res.get("eval_count", 0)}


def chat(body):
    """One answer from Ollama (no streaming), for the short topic jobs."""
    req = urllib.request.Request(CFG["ollama_url"].rstrip("/") + "/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())


def put_job(name, j):
    """Save a taken job in inbox/: whole or not at all, so a worker never reads half a file. The portal may hand out a job again
    that it took back before (pause, then resume): it counts as new, or it would be stopped at once for ever."""
    tmp = os.path.join(INBOX, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(j, f, ensure_ascii=False)
    with lock:
        drop.discard(name)
        os.replace(tmp, os.path.join(INBOX, name))


def next_job():
    with lock:
        for n in sorted(os.listdir(INBOX)):
            if n.endswith(".json") and n not in busy and not os.path.exists(os.path.join(OUTBOX, n)):
                busy.add(n)
                return n
    return None


def worker(k):
    while True:
        if k > int(setting("workers") or 1) or STATE["paused"]:   # fewer workers asked for, or paused: this one rests
            time.sleep(3 if STATE["paused"] else 10); continue
        n = next_job()
        if not n:
            time.sleep(3); continue
        try:
            with open(os.path.join(INBOX, n), encoding="utf-8") as f:
                job = json.load(f)
        except (OSError, ValueError):                   # taken back a moment ago, or a broken file: this worker must go on
            with lock:
                busy.discard(n)
            time.sleep(3); continue
        while not ollama_up():                          # never fail jobs because Ollama is closed
            log(f"[w{k}] Ollama is not running, waiting...")
            time.sleep(15)
        try:
            if n.startswith("tag_"):
                out = tag(job, n, k)
                log(f"[w{k}] topic of question {job['question_id']}: {out['p_pick'] or '?'} ({out['p_seconds']} s)")
                k_done = True
            elif n.startswith("rate_"):
                out = rate(job, n, k)
                log(f"[w{k}] level of question {job['question_id']}: {out['p_score'] or '?'} ({out['p_seconds']} s)")
                k_done = True
            else:
                log(f"[w{k}] -> question {job['question_id']} on {job['model']}")
                out = solve(job, n, k)
                k_done = False
            if not k_done:
                log(f"[w{k}]    done in {out['p_seconds']} s, {out['p_tokens']} tokens")
        except Stopped:
            log(f"[w{k}]    stopped: " + ("paused from the portal" if STATE["paused"] else "the portal took this job back"))
            with lock:
                busy.discard(n)
            continue
        except Exception as e:
            if not ollama_up():
                with lock:
                    busy.discard(n)
                continue
            out = {"p_job_id": job["job_id"], ("p_pick" if n.startswith("tag_") else "p_score" if n.startswith("rate_") else "p_answer"): None, "p_reply": "", "p_seconds": 0,
                   "p_tokens": 0, "p_error": str(e)[:500]}
            log(f"[w{k}]    error: {e}")
        if n in drop:                                   # taken back while it was finishing: do not send it
            with lock:
                busy.discard(n)
            continue
        tmp = os.path.join(OUTBOX, n + ".tmp")
        json.dump(out, open(tmp, "w", encoding="utf-8"), ensure_ascii=False)
        os.replace(tmp, os.path.join(OUTBOX, n))
        with lock:
            busy.discard(n)


# ---------- commands from the portal (fixed list) ----------
def run_command(c):
    cid, cmd, arg = c["id"], c["cmd"], c.get("arg") or ""
    STATE["cmd_running"] = f"{cmd} {arg}".strip()
    ok, result = True, ""
    try:
        if cmd == "pull":
            log(f"installing model {arg} (this can take a long time)...")
            r = ollama("/api/pull", {"model": arg, "stream": False}, timeout=4 * 3600)
            result = (r or {}).get("status", "ok")
        elif cmd == "remove":
            ollama("/api/delete", {"model": arg}, method="DELETE", timeout=120)
            result = "removed"
        elif cmd == "unload":
            if not STATE["paused"] and any(v.get("m") == arg for v in list(LIVE.values())):
                ok, result = False, "busy: pause first"
            else:
                ollama("/api/generate", {"model": arg, "keep_alive": 0}, timeout=60)
                result = "freed"
        elif cmd == "update":
            if not re.match(r"^[0-9a-f]{64}$", arg):
                raise RuntimeError("bad fingerprint")
            log("update asked from the portal: downloading the approved version...")
            v = self_update(arg)
            rpc("qb_ai_cmd_done", {"p_token": CFG["token"], "p_id": cid, "p_ok": True, "p_result": f"updated to {v}"})
            log(f"updated to {v}; restarting")
            os.execv(sys.executable, [sys.executable] + sys.argv)
        elif cmd == "restart":
            rpc("qb_ai_cmd_done", {"p_token": CFG["token"], "p_id": cid, "p_ok": True, "p_result": "restarting"})
            log("restart asked from the portal")
            os.execv(sys.executable, [sys.executable] + sys.argv)
        else:
            ok, result = False, "unknown command"
    except urllib.error.HTTPError as e:
        ok, result = False, f"{e.code} {e.read()[:300].decode(errors='replace')}"
    except Exception as e:
        ok, result = False, str(e)[:300]
    STATE["cmd_running"] = None
    log(f"command {cmd} {arg}: {'ok' if ok else 'failed'} {result}")
    for _ in range(30):                                 # report back, also after the internet comes back
        try:
            rpc("qb_ai_cmd_done", {"p_token": CFG["token"], "p_id": cid, "p_ok": ok, "p_result": result})
            return
        except Exception:
            time.sleep(60)


# ---------- talking to the portal ----------
def sync():
    while True:
        try:
            h = rpc("qb_ai_hello", {"p_token": CFG["token"], "p_info": info()})
            if h.get("paused") != STATE["paused"]:
                log("paused from the portal" if h.get("paused") else "resumed from the portal")
            STATE.update(paused=bool(h.get("paused")), settings=h.get("settings") or {}, name=h.get("name", "?"))
            if isinstance(h.get("held"), list):         # portal 141+: which taken jobs are still this computer's
                held = set(int(x) for x in h["held"])
                for n in sorted(os.listdir(INBOX)):
                    if not n.endswith(".json") or os.path.exists(os.path.join(OUTBOX, n)):
                        continue
                    m = re.match(r"job_(\d+)\.json$", n)
                    if m and int(m.group(1)) not in held:
                        with lock:
                            drop.add(n)
                        os.replace(os.path.join(INBOX, n), os.path.join(INBOX, n + ".sent"))
                        log(f"job {int(m.group(1))} was taken back by the portal; dropped")
            for c in h.get("commands") or []:
                threading.Thread(target=run_command, args=(c,), daemon=True).start()
            for n in sorted(os.listdir(OUTBOX)):
                if not n.endswith(".json"):
                    continue
                out = json.load(open(os.path.join(OUTBOX, n), encoding="utf-8"))
                try:
                    rpc(FINISH.get(n.split("_")[0], "qb_ai_finish"), dict(out, p_token=CFG["token"]))
                except urllib.error.HTTPError as e:
                    if b"not taken by this worker" not in e.read():
                        raise
                    log(f"job {out['p_job_id']} was given to another computer; answer dropped")
                os.replace(os.path.join(OUTBOX, n), os.path.join(OUTBOX, n + ".sent"))
                if os.path.exists(os.path.join(INBOX, n)):
                    os.replace(os.path.join(INBOX, n), os.path.join(INBOX, n + ".sent"))
            waiting = [n for n in os.listdir(INBOX) if n.endswith(".json") and not os.path.exists(os.path.join(OUTBOX, n))]
            workers = int(setting("workers") or 1)
            if not STATE["paused"] and in_hours() and len(waiting) < workers * 2:
                claim_work()
            open(os.path.join(HERE, "bridge_alive.txt"), "w").write(time.strftime("%Y-%m-%d %H:%M:%S") +
                f" online {STATE['name']} paused={STATE['paused']} workers={workers} waiting={len(waiting)}")
        except urllib.error.HTTPError as e:
            body = e.read()[:200]
            if b"bad token" in body:
                log("this computer's password was not accepted: it was switched off in the portal. Add it again and run --setup.")
                time.sleep(300)
            else:
                log("Supabase answered", e.code, body)
        except Exception as e:
            log("portal not reachable, will retry:", str(e)[:120])
        time.sleep(TICK)


def claim_tags(n):
    """Topic-tagging jobs (portal sql/160+). An older portal or a passing error gives none."""
    try:
        tags = rpc("qb_tag_claim", {"p_token": CFG["token"], "p_n": n, "p_lease_hours": int(setting("lease_hours") or 6)}) or []
    except urllib.error.HTTPError:
        return []
    for j in tags:
        put_job(f"tag_{j['job_id']:09d}.json", j)
    if tags:
        log(f"took {len(tags)} topic-tagging jobs")
    return tags


def claim_rates(n):
    """Difficulty-rating jobs (portal sql/170+). An older portal or a passing error gives none."""
    try:
        rates = rpc("qb_rate_claim", {"p_token": CFG["token"], "p_n": n, "p_lease_hours": int(setting("lease_hours") or 6)}) or []
    except urllib.error.HTTPError:
        return []
    for j in rates:
        put_job(f"rate_{j['job_id']:09d}.json", j)
    if rates:
        log(f"took {len(rates)} difficulty-rating jobs")
    return rates


def claim_short(n):
    """2.9: the short-jobs lane: topic tagging first, then difficulty ratings."""
    return claim_tags(n) or claim_rates(n)


FINISH = {"tag": "qb_tag_finish", "rate": "qb_rate_finish"}   # inbox file prefix -> where its answer goes (job_ = answer check)


def claim_checks(n):
    jobs = rpc("qb_ai_claim", {"p_token": CFG["token"], "p_n": n, "p_lease_hours": int(setting("lease_hours") or 6)}) or []
    for j in jobs:
        put_job(f"job_{j['job_id']:09d}.json", j)
    if jobs:
        log(f"took {len(jobs)} new jobs")
    return jobs


def claim_work():
    """2.7: the portal's setting "mix" says what this computer does.
    tag = only short jobs (topic tagging, then difficulty ratings, 2.9); check = only answer checks; both (default) = in turn: mix_n short jobs, then ONE answer check, and so on.
    When one kind has nothing waiting, the other kind is taken in full."""
    mix = setting("mix") or "both"
    n = int(setting("mix_n") or 20)
    batch = int(setting("claim_batch") or 30)
    if mix == "tag":
        return claim_short(50)
    if mix == "check":
        return claim_checks(batch)
    if STATE.get("turn") == "check":                    # both: one answer check, then topics again
        if claim_checks(1):
            STATE["turn"] = "tag"
            return True
        return claim_short(n) or False
    if claim_short(n):
        STATE["turn"] = "check"
        return True
    return claim_checks(batch)


CHAT_SYSTEM = ("You are a helpful assistant for the staff of a specialised school in Kegeyli, Karakalpakstan (Uzbekistan). "
               "Answer in the language the user writes in (Karakalpak, Uzbek, Russian or English). Be clear and short. "
               "If you are not sure about a fact, say so.")


def chat_answer(job):
    """One chat answer: streamed from Ollama, written back every ~0.7 s; stops when the portal says so."""
    t0, text, n, last = time.time(), "", 0, 0.0
    msgs = [{"role": "system", "content": CHAT_SYSTEM}] + [m for m in (job.get("messages") or []) if m.get("role") in ("user", "assistant")]
    body = {"model": job["model"], "stream": True, "messages": msgs, "think": bool(job.get("think")),
            "options": {"num_ctx": int(setting("num_ctx") or 20480), "num_predict": 6000 if job.get("think") else 2000}}
    put = lambda done, err=None: rpc("qb_ai_chat_put", {"p_token": CFG["token"], "p_id": job["id"], "p_content": text, "p_done": done,
                                                       "p_tokens": n, "p_seconds": round(time.time() - t0, 1), "p_error": err}, timeout=20)
    def ask(b):
        req = urllib.request.Request(CFG["ollama_url"].rstrip("/") + "/api/chat", data=json.dumps(b).encode(), headers={"Content-Type": "application/json"})
        return urllib.request.urlopen(req, timeout=900)
    try:
        try:
            r = ask(body)
        except urllib.error.HTTPError as e:              # a model that cannot switch thinking on/off
            if e.code != 400:
                raise
            body.pop("think"); r = ask(body)
        with r:
            for line in r:
                if not line.strip():
                    continue
                d = json.loads(line)
                text += (d.get("message") or {}).get("content") or ""
                n += 1
                if time.time() - last > 0.7:
                    last = time.time()
                    if put(False) is False:                 # Stop pressed in the portal
                        log("chat: stopped from the portal"); return
                if d.get("done"):
                    n = d.get("eval_count", n)
                    break
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
        put(True)
        log(f"chat: answered in {round(time.time() - t0, 1)} s")
    except Exception as e:
        log("chat: error", str(e)[:200])
        try:
            put(True, str(e)[:300] or "error")
        except Exception:
            pass


def chat_loop():
    """Asks for chat messages often while an admin has the chat open, rarely otherwise. Portal before sql/164: asks once an hour."""
    while True:
        wait = min(15, TICK)
        try:
            r = rpc("qb_ai_chat_claim", {"p_token": CFG["token"]}, timeout=20) or {}
            if r.get("job"):
                log(f"chat: question for {r['job']['model']}")
                chat_answer(r["job"])
                wait = 0.5
            elif r.get("watch"):
                wait = 1.5
        except urllib.error.HTTPError as e:
            wait = 3600 if e.code == 404 else 30
        except Exception:
            wait = 30
        time.sleep(wait)


def setup(code):
    token = secrets.token_urlsafe(32)
    name = rpc("qb_ai_enrol", {"p_code": code, "p_hash": hashlib.sha256(token.encode()).hexdigest()})
    saved = json.load(open(CFG_PATH, encoding="utf-8")) if os.path.exists(CFG_PATH) else {}
    saved.update(token=token, worker_name=name)
    save_cfg(saved)
    print(f"This computer is now '{name}' in the portal. Start the bridge with:  python3 {os.path.basename(__file__)}")


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--setup":
        try:
            setup(sys.argv[2])
        except urllib.error.HTTPError as e:
            sys.exit("The code was not accepted (wrong or older than 30 minutes): " + e.read()[:200].decode(errors="replace"))
        return
    if not CFG.get("token"):
        sys.exit("Not set up yet. In the portal: Question bank → AI check → Add a computer, then run:  python3 qb_bridge.py --setup CODE")
    os.makedirs(INBOX, exist_ok=True)
    os.makedirs(OUTBOX, exist_ok=True)
    for n in os.listdir(INBOX):                       # forget files of jobs already sent
        if n.endswith(".sent"):
            for d in (INBOX, OUTBOX):
                try:
                    os.remove(os.path.join(d, n))
                except OSError:
                    pass
    log(f"qb_bridge {VERSION} started. Ctrl+C to stop.")
    threading.Thread(target=sync, daemon=True).start()
    threading.Thread(target=live_loop, daemon=True).start()
    threading.Thread(target=chat_loop, daemon=True).start()
    for k in range(1, 9):
        threading.Thread(target=worker, args=(k,), daemon=True).start()
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
