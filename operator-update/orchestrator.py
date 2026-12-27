"""Sightline Operator v60. Deterministic core.
Model proposes edits only. PASS = exit code + assertions. One state file.
No silent exceptions: every failure lands in the digest verbatim.
"""
import json, os, pathlib, re, shutil, subprocess, sys, time, urllib.request, datetime, hashlib

VERSION = "v61"
ROOT = pathlib.Path(os.environ.get("SIGHTLINE_ROOT", r"C:\Sightline-Staff\bridge"))
REPO = pathlib.Path(os.environ.get("SIGHTLINE_REPO", r"C:\Users\micha\Documents\GitHub\sightline"))
BRIDGE = pathlib.Path(os.environ.get("SIGHTLINE_BRIDGE", r"C:\Sightline-Staff\bridge-repo"))
OLLAMA = os.environ.get("SIGHTLINE_OLLAMA", "http://localhost:11434/api/chat")
MODEL = os.environ.get("SIGHTLINE_MODEL", "qwen3.8:27b")
STATE = ROOT / "state.json"
LOG = ROOT / "orchestrator.log"
POLL_S = int(os.environ.get("SIGHTLINE_POLL_S", "120"))
MAX_ATTEMPTS = 3
GATES = ["feeder spending", "credentials", "live money", "signing", "merge"]

def now(): return datetime.datetime.now().isoformat(timespec="seconds")
def log(*a):
    line = now() + " " + " ".join(str(x) for x in a)
    print(line, flush=True)
    ROOT.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f: f.write(line + "\n")

def load_state():
    try: return json.loads(STATE.read_text(encoding="utf-8-sig"))
    except Exception as e:
        if STATE.exists(): log("STATE unreadable, starting fresh:", repr(e))
        return {"version": VERSION, "done": {}, "parked": {}, "attempts": {}, "packs_done": [], "cycle": 0}
def save_state(st):
    ROOT.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp"); tmp.write_text(json.dumps(st, indent=2), encoding="utf-8"); os.replace(tmp, STATE)

# ---------- executor: allowlist, always captures everything ----------
ALLOWED = {"cargo": {"check", "test", "build", "clippy", "fmt"},
           "git": {"status", "diff", "log", "branch"}}
def run_cmd(argv, cwd, timeout=900):
    if not argv or argv[0] not in ALLOWED or (len(argv) > 1 and argv[1] not in ALLOWED[argv[0]]):
        return {"argv": argv, "exit": -1, "stdout": "", "stderr": "REJECTED not allowlisted: " + " ".join(map(str, argv))}
    try:
        r = subprocess.run(argv, cwd=str(cwd), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return {"argv": argv, "exit": r.returncode, "stdout": r.stdout[-8000:], "stderr": r.stderr[-8000:]}
    except Exception as e:
        return {"argv": argv, "exit": -2, "stdout": "", "stderr": f"EXEC ERROR {e!r}"}

def git(cwd, *a, timeout=300):
    try:
        r = subprocess.run(["git", *a], cwd=str(cwd), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as e:
        return -2, f"git error {e!r}"

# ---------- edit steps from model: validated, bounded ----------
def apply_edits(steps):
    """Returns (ok, evidence list). Only write_file / replace_exact, inside REPO."""
    ev = []
    for s in steps[:6]:
        t = s.get("type"); rel = str(s.get("file", ""))
        p = (REPO / rel).resolve()
        if not str(p).startswith(str(REPO.resolve())) or rel.startswith((".git/", ".github/")) or "tauri.conf" in rel:
            ev.append({"step": t, "file": rel, "ok": False, "detail": "REJECTED gated/outside path"}); continue
        try:
            if t == "write_file":
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(str(s.get("content", ""))[:200000], encoding="utf-8")
                ev.append({"step": t, "file": rel, "ok": True, "detail": f"wrote {p.stat().st_size} bytes"})
            elif t == "replace_exact":
                txt = p.read_text(encoding="utf-8"); find = str(s.get("find", ""))
                n = txt.count(find) if find else 0
                if n != 1:
                    ev.append({"step": t, "file": rel, "ok": False, "detail": f"find matched {n} times, need exactly 1"}); continue
                p.write_text(txt.replace(find, str(s.get("replace", "")), 1), encoding="utf-8")
                ev.append({"step": t, "file": rel, "ok": True, "detail": "replaced exactly once"})
            else:
                ev.append({"step": t, "file": rel, "ok": False, "detail": "REJECTED step type"})
        except Exception as e:
            ev.append({"step": t, "file": rel, "ok": False, "detail": f"ERROR {e!r}"})
    return bool(ev) and all(e["ok"] for e in ev), ev

def ask_model(goal, context, history):
    body = json.dumps({"model": MODEL, "stream": False, "format": "json", "keep_alive": "30m",
        "options": {"temperature": 0.1, "num_ctx": 32768},
        "messages": [
          {"role": "system", "content": "You propose code edits only. Reply JSON only: {\"steps\":[{\"type\":\"write_file\",\"file\":\"path\",\"content\":\"...\"} or {\"type\":\"replace_exact\",\"file\":\"path\",\"find\":\"exact unique text\",\"replace\":\"...\"}]}. Additive, idempotent. Never a second mod tests. Append test module at EOF via replace_exact on the file's last lines from context. No gates: no spending/credentials/live money/signing/merge."},
          {"role": "user", "content": json.dumps({"goal": goal, "context": context[:24000], "history": history[-3:]})}]
        }).encode()
    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(json.loads(r.read())["message"]["content"])

def context_for(files):
    out = []
    for rel in files:
        p = REPO / rel
        if p.exists():
            t = p.read_text(encoding="utf-8", errors="replace")
            out.append(f"== {rel} ({len(t)} chars) head ==\n{t[:4000]}\n== tail ==\n{t[-8000:]}")
        else:
            out.append(f"== {rel} MISSING ==")
    return "\n".join(out)

# ---------- fixed finish-line queue ----------
FEEDER = """# FEEDER-DECISION.md

> XO shortlist. Exactly three candidates. Research only.
> Prices/terms MUST be re-verified at the human spending gate; none asserted here.

| # | Candidate | Role | Status |
|---|-----------|------|--------|
| 1 | Polygon | Primary market-data candidate | pending human gate |
| 2 | Alpaca | Broker/data candidate, paper-first | pending human gate |
| 3 | Finnhub | Alternate data candidate | pending human gate |

- Single source of truth. No added candidates, no placeholder rows.
- No feeder.rs, no Rust edits, no spending until human gate decision.
"""
def queue():
    cargo_check = ["cargo", "check", "--manifest-path", "src-tauri/Cargo.toml"]
    cargo_test = ["cargo", "test", "--manifest-path", "src-tauri/Cargo.toml"]
    return [
      {"name": "feeder-restore", "kind": "write", "file": "FEEDER-DECISION.md", "content": FEEDER},
      {"name": "cargo-check", "kind": "cmd", "argv": cargo_check},
      {"name": "backend-tests", "kind": "ai", "verify": cargo_test, "zero_test_fail": True,
       "files": ["src-tauri/src/db.rs"],
       "goal": "Write REAL Rust tests for db.rs (records/provenance, backup/restore, import preview/apply). If a tests module exists add fns inside it, never a second mod tests. Fix test compile errors, test code only. cargo test count above zero, all passing."},
      {"name": "cargo-test-proof", "kind": "cmd", "argv": cargo_test, "zero_test_fail": True},
      {"name": "frontend-import-ui", "kind": "ai", "verify": ["git", "status", "--porcelain=v1"],
       "files": ["src/index.html"],
       "goal": "Verify feeder import UI wiring in src/index.html (preview/apply calls present and reachable). Fix only if broken, minimal additive edit. If already wired, make no edit and return steps with one write_file of FRONTEND-IMPORT-CHECK.md stating the exact markers found."},
      {"name": "feature-status", "kind": "ai", "verify": ["git", "status", "--porcelain=v1"],
       "files": ["FEATURE-STATUS.md", "src-tauri/src/db.rs"],
       "goal": "Rewrite FEATURE-STATUS.md from evidence: tested/operational only with explicit test-pass evidence, built-not-tested for code present, not-built if absent. Cite source per row. Invent nothing."},
    ]

def zero_tests(ev):
    txt = ev.get("stdout", "") + ev.get("stderr", "")
    return bool(re.search(r"running 0 tests|test result: ok\. 0 passed", txt))

def run_task(task, st, report):
    name = task["name"]
    if name in st["done"]:
        report.append(f"- {name}: SKIP already PASS {st['done'][name]}"); return True
    history = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        st["attempts"][name] = st["attempts"].get(name, 0) + 1; save_state(st)
        log("RUN", name, "attempt", attempt)
        if task["kind"] == "write":
            ok, ev = apply_edits([{"type": "write_file", "file": task["file"], "content": task["content"]}])
            detail = json.dumps(ev)
        elif task["kind"] == "cmd":
            ev = run_cmd(task["argv"], REPO)
            ok = ev["exit"] == 0 and not (task.get("zero_test_fail") and zero_tests(ev))
            detail = f"exit={ev['exit']}\nstdout:\n{ev['stdout'][-3000:]}\nstderr:\n{ev['stderr'][-3000:]}"
            if task.get("zero_test_fail") and zero_tests(ev): detail += "\nZERO TESTS = FAIL"
        elif task["kind"] == "ai":
            try:
                draft = ask_model(task["goal"], context_for(task["files"]), history)
                ok_e, ev_e = apply_edits(draft.get("steps", []))
            except Exception as e:
                ok_e, ev_e = False, [{"step": "model", "ok": False, "detail": f"MODEL ERROR {e!r}"}]
            ev = run_cmd(task["verify"], REPO)
            ok = ok_e and ev["exit"] == 0 and not (task.get("zero_test_fail") and zero_tests(ev))
            detail = (json.dumps(ev_e)[:3000] + f"\nverify exit={ev['exit']}\nstdout:\n{ev['stdout'][-3000:]}\nstderr:\n{ev['stderr'][-3000:]}")
            if task.get("zero_test_fail") and zero_tests(ev): detail += "\nZERO TESTS = FAIL"
        else:
            ok, detail = False, "unknown task kind"
        history.append(detail[-1500:])
        log("VERDICT", name, "PASS" if ok else "FAIL", "attempt", attempt)
        if ok:
            st["done"][name] = now(); st["parked"].pop(name, None); save_state(st)
            report.append(f"- {name}: PASS attempt {attempt}\n```\n{detail[-2000:]}\n```")
            publish_product(name)
            return True
        report.append(f"- {name}: FAIL attempt {attempt}\n```\n{detail[-3000:]}\n```")
    st["parked"][name] = {"ts": now(), "evidence": history[-1]}; save_state(st)
    report.append(f"- {name}: PARKED after {MAX_ATTEMPTS} attempts, continuing to next task")
    return False

def publish_product(name):
    code, branch = git(REPO, "branch", "--show-current")
    for rel in ("FEEDER-DECISION.md", "FEATURE-STATUS.md", "FRONTEND-IMPORT-CHECK.md", "src-tauri/src", "src"):
        if (REPO / rel).exists():
            code, out = git(REPO, "add", rel)
            if code != 0: log("PRODUCT add failed", rel, code, out[-200:])
    code, out = git(REPO, "commit", "-m", f"bridge v61: {name}")
    log("PRODUCT commit branch", repr(branch), code, out[-200:])
    if code == 0:
        code, out = git(REPO, "push")
        log("PRODUCT push", code, out[-200:])

# ---------- bridge mailbox + evidence ----------
def bridge_pull():
    if not (BRIDGE / ".git").is_dir():
        log("BRIDGE repo missing at", BRIDGE); return False
    code, out = git(BRIDGE, "pull", "--ff-only")
    log("BRIDGE pull", code, out[-200:])
    return code == 0

def publish_evidence(st, report):
    try:
        out_dir = BRIDGE / "operator-evidence"; out_dir.mkdir(parents=True, exist_ok=True)
        status = {"operator": VERSION, "ts": now(), "cycle": st["cycle"],
                  "done": sorted(st["done"]), "parked": sorted(st["parked"]),
                  "attempts": st["attempts"], "packs_done": st["packs_done"]}
        (out_dir / "STATUS.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
        body = ("@michael3043-cpu SIGHTLINE BRIDGE EVIDENCE DIGEST " + now() +
                "\n\n===== STATUS.json =====\n" + json.dumps(status, indent=2) +
                "\n\n===== PHASE-REPORT.md =====\n" + "\n".join(report)[-30000:])
        if st["parked"]:
            body += "\n\n===== DECISION-NEEDED.md =====\nParked tasks (evidence above): " + ", ".join(sorted(st["parked"]))
        if LOG.exists():
            body += "\n\n===== ORCHESTRATOR LOG TAIL =====\n" + "\n".join(LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-120:])
        (out_dir / "DIGEST.md").write_text(body, encoding="utf-8")
        git(BRIDGE, "add", "operator-evidence")
        code, out = git(BRIDGE, "commit", "-m", "bridge v61: evidence")
        if code == 0:
            code, out = git(BRIDGE, "push")
            log("BRIDGE evidence push", code, out[-200:])
        else:
            log("BRIDGE evidence nothing new", out[-200:])
    except Exception as e:
        log("EVIDENCE PUBLISH ERROR", repr(e))

def fetch_packs(st):
    """XO packs in operator-packs/: JSON {name, queue:[tasks]}. Returns list of (file, pack)."""
    d = BRIDGE / "operator-packs"; out = []
    if d.is_dir():
        for p in sorted(d.glob("*.json")):
            h = hashlib.sha256(p.read_bytes()).hexdigest()[:12]
            key = p.name + "@" + h
            if key in st["packs_done"]: continue
            try: out.append((key, json.loads(p.read_text(encoding="utf-8-sig"))))
            except Exception as e: log("PACK unreadable", p.name, repr(e)); st["packs_done"].append(key)
    return out

# ---------- self-update with pre-flight selftest + rollback ----------
def self_update():
    upd = BRIDGE / "operator-update"; manifest = upd / "pending.json"
    if not manifest.exists(): return False
    try:
        spec = json.loads(manifest.read_text(encoding="utf-8-sig")); ver = str(spec.get("version", ""))
    except Exception as e:
        log("UPDATE manifest unreadable", repr(e)); return False
    if not ver or ver == VERSION: return False
    new = upd / "orchestrator.py"
    if not new.exists():
        log("UPDATE", ver, "missing orchestrator.py, not applying"); return False
    r = subprocess.run([sys.executable, str(new), "--selftest"], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        log("UPDATE", ver, "FAILED selftest, NOT applying. Output:", (r.stdout + r.stderr)[-1000:]); return False
    me = pathlib.Path(__file__).resolve()
    shutil.copy2(me, ROOT / "orchestrator.prev.py")
    shutil.copy2(new, me)
    log("UPDATE applied", VERSION, "->", ver, "previous saved as orchestrator.prev.py, restarting")
    os.execv(sys.executable, [sys.executable, str(me)] + sys.argv[1:])
    return True

def cycle(st):
    st["cycle"] += 1; save_state(st)
    report = [f"# Sightline v61 cycle {st['cycle']} {now()}", f"Gates parked for human: {', '.join(GATES)}", ""]
    packs = fetch_packs(st)
    tasks = []
    for key, pack in packs:
        report.append(f"XO pack: {pack.get('name', key)}")
        tasks += pack.get("queue", [])
        st["packs_done"].append(key)
    if not packs:
        tasks = queue()
    for task in tasks:
        try: run_task(task, st, report)
        except Exception as e:
            log("TASK ERROR", task.get("name"), repr(e))
            report.append(f"- {task.get('name')}: ERROR {e!r}")
            st["parked"][str(task.get("name"))] = {"ts": now(), "evidence": repr(e)}; save_state(st)
    if all(t["name"] in st["done"] for t in queue()):
        report.append("\nFINISH-LINE QUEUE COMPLETE. Human gates remain: " + ", ".join(GATES))
    publish_evidence(st, report)
    return report

def selftest():
    assert VERSION.startswith("v")
    assert run_cmd(["rm", "-rf", "/"], REPO)["exit"] == -1
    assert zero_tests({"stdout": "running 0 tests", "stderr": ""})
    assert not zero_tests({"stdout": "running 3 tests\ntest result: ok. 3 passed", "stderr": ""})
    names = [t["name"] for t in queue()]
    assert names == ["feeder-restore", "cargo-check", "backend-tests", "cargo-test-proof", "frontend-import-ui", "feature-status"], names
    print("SELFTEST PASS", VERSION); return 0

def main():
    if "--selftest" in sys.argv: return selftest()
    ROOT.mkdir(parents=True, exist_ok=True)
    log("SIGHTLINE OPERATOR", VERSION, "RUNNING root=", ROOT, "repo=", REPO)
    st = load_state(); st["version"] = VERSION; save_state(st)
    while not (ROOT / "STOP").exists():
        try:
            bridge_pull()
            if self_update(): continue
            cycle(st)
        except Exception as e:
            log("CYCLE ERROR", repr(e))
            try: publish_evidence(st, [f"# v60 cycle error\n```\n{e!r}\n```"])
            except Exception as e2: log("EVIDENCE ERROR", repr(e2))
        log("idle, polling in", POLL_S, "s")
        for _ in range(max(1, POLL_S // 5)):
            if (ROOT / "STOP").exists(): break
            time.sleep(5)
    log("STOP file seen, exiting"); return 0

if __name__ == "__main__":
    sys.exit(main())
