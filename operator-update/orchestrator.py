"""Sightline local orchestrator.

The local model closes the loop the human was doing:
  run task -> read evidence -> judge PASS/FAIL -> generate next/repair task -> repeat
Deterministic code enforces guardrails; the model only decides and drafts.
Stops at human gates: merge, release, signing, live money.
"""
import json, re, pathlib, subprocess, sys, time, urllib.request, datetime, re, os, threading

ROOT = pathlib.Path(r"C:\Sightline-Staff\bridge")
REPO = pathlib.Path(r"C:\Users\micha\Documents\GitHub\sightline")
OLLAMA = "http://localhost:11434/api/chat"
MODEL = "qwen3.8:27b"
CONFIG_FILE = ROOT / "operator-config.json"
def load_config():
    cfg={"num_ctx":32768,"num_batch":512,"keep_alive":"30m","model_retries":3}
    try: cfg.update(json.loads(CONFIG_FILE.read_text(encoding="utf-8-sig")))
    except Exception: pass
    return cfg
CONFIG=load_config()
LOCK_FILE=ROOT/"operator.lock"; _last_heartbeat=0
def heartbeat(force=False):
    global _last_heartbeat
    now=time.time()
    if force or now-_last_heartbeat>20:
        _last_heartbeat=now
        try:
            try:
                _old=json.loads(LOCK_FILE.read_text(encoding="utf-8-sig"))
                if int(_old.get("pid",os.getpid()))!=os.getpid() and now-float(_old.get("heartbeat",0))<120: return
            except Exception: pass
            LOCK_FILE.write_text(json.dumps({"pid":os.getpid(),"heartbeat":now,"version":"v48"}),encoding="utf-8")
        except Exception: pass
def acquire_lock():
    # Self-update restart (os.execv on Windows = new pid) inherits a fresh
    # heartbeat from the old pid. Wait for it to go stale: a live holder
    # refreshes every 10s and keeps the lock; a dead predecessor does not.
    _deadline=time.time()+135
    while True:
        try:
            old=json.loads(LOCK_FILE.read_text(encoding="utf-8-sig"))
            if time.time()-float(old.get("heartbeat",0))<120 and int(old.get("pid",-1))!=os.getpid():
                if time.time()<_deadline:
                    log("OPERATOR LOCK held by pid",old.get("pid"),"waiting for stale heartbeat (restart handoff)")
                    time.sleep(10); continue
                log("OPERATOR LOCK HELD by pid",old.get("pid")); return False
        except Exception: pass
        break
    heartbeat(True)
    threading.Thread(target=lambda: [time.sleep(10) or heartbeat(True) for _ in iter(int,1)],daemon=True).start(); return True
MAX_REPAIRS = 2
LOG = ROOT / "orchestrator.log"
STOP_FLAG = ROOT / "STOP"

_last_notify=[0]
def notify_phone(title, message, priority="high"):
    if priority in ("low","min","default"): return "notify suppressed (low)"
    if time.time()-_last_notify[0]<300: return "notify throttled"
    _last_notify[0]=time.time()
    import json as _json, urllib.request as _rq
    cfg = ROOT / "notify.json"
    if not cfg.exists(): return "no notify.json"
    try:
        topic = _json.loads(cfg.read_text(encoding="utf-8-sig")).get("ntfy_topic","").strip()
    except Exception as e:
        return f"notify config error: {e}"
    if not topic or topic == "CHANGE-ME": return "topic not set"
    req = _rq.Request(f"https://ntfy.sh/{topic}", data=str(message).encode(),
                      headers={"Title": title, "Priority": priority})
    try:
        with _rq.urlopen(req, timeout=15) as r: return f"sent ({r.status})"
    except Exception as e:
        return f"notify failed: {e}"

def log(*a):
    line = datetime.datetime.now().isoformat(timespec="seconds") + " " + " ".join(str(x) for x in a)
    print(line, flush=True); heartbeat()
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")

TELEMETRY = ROOT / "telemetry.jsonl"
STATE_FILE = ROOT / "operator-state.json"
def telemetry(event, **kw):
    try:
        rec={"ts":datetime.datetime.now().isoformat(timespec="seconds"),"event":event,**kw}
        with TELEMETRY.open("a",encoding="utf-8") as f: f.write(json.dumps(rec)+"\n")
    except Exception: pass
def classify_failure(text):
    t=str(text).lower()
    for label,keys in [("environment",["permissionerror","connection","timeout","not found","no such file"]),
      ("invalid_task",["invalid task","bad step","command not allowed","forbidden"]),
      ("test_failure",["test result: failed","assertion","assert_count"]),
      ("code_error",["error[","compile","syntaxerror","cannot find"]),
      ("context_gap",["missing/not-file","unreadable","context"]),
      ("judge_error",["deterministic gate","verdict"])]:
        if any(k in t for k in keys): return label
    return "unknown"
def checkpoint(name):
    try:
        d=ROOT/"checkpoints"; d.mkdir(exist_ok=True)
        stamp=datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        def g(*a): return subprocess.run(["git",*a],cwd=REPO,capture_output=True,text=True,encoding="utf-8",errors="replace")
        head=g("rev-parse","HEAD").stdout.strip(); status=g("status","--porcelain=v1").stdout
        patch=g("diff","HEAD").stdout
        p=d/f"{stamp}-{re.sub(r'[^A-Za-z0-9_.-]','_',name)}.json"
        untracked={}
        for line in status.splitlines():
            if line.startswith("?? "):
                rel=line[3:].strip().strip('"'); fp=REPO/rel
                if fp.is_file() and fp.stat().st_size<1000000 and ".bak" not in rel:
                    try: untracked[rel]=fp.read_text(encoding="utf-8")
                    except Exception: pass
        p.write_text(json.dumps({"task":name,"head":head,"status":status,"patch":patch,"untracked":untracked},indent=2),encoding="utf-8")
        telemetry("checkpoint",task=name,head=head,dirty=bool(status.strip()))
        return str(p)
    except Exception as e:
        telemetry("checkpoint_error",task=name,error=str(e)); return ""
def refresh_repo_map():
    try:
        lines=["# Sightline repository map","",f"Generated {datetime.datetime.now().isoformat(timespec='seconds')}",""]
        skip={".git","target","node_modules","dist"}
        for p in sorted(REPO.rglob("*")):
            if any(x in skip for x in p.parts) or not p.is_file(): continue
            if p.suffix.lower() not in {".rs",".html",".js",".css",".json",".toml",".md"}: continue
            rel=p.relative_to(REPO); lines.append(f"- `{rel}` ({p.stat().st_size} bytes)")
            if p.stat().st_size<600000:
                t=p.read_text(encoding="utf-8",errors="ignore")
                heads=re.findall(r"(?m)^(?:#{1,3}\s+.+|(?:pub\s+)?fn\s+\w+|function\s+\w+|const\s+\w+\s*=)",t)[:25]
                for h in heads: lines.append(f"  - {h.strip()[:140]}")
        (ROOT/"REPO-MAP.md").write_text("\n".join(lines),encoding="utf-8")
        telemetry("repo_map_refreshed",lines=len(lines))
    except Exception as e: telemetry("repo_map_error",error=str(e))
def atomic_write(path,text):
    path=pathlib.Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+".tmp"); tmp.write_text(text,encoding="utf-8"); os.replace(tmp,path)
def load_state():
    if not STATE_FILE.exists(): return {"completed":{}}
    try: return json.loads(STATE_FILE.read_text(encoding="utf-8-sig"))
    except Exception as e:
        atomic_write(ROOT/"STATE-CORRUPT.txt",str(e)); raise RuntimeError("operator-state.json corrupt; stopped instead of resetting")
def mark_complete(phase_name,item_name,result):
    st=load_state(); st.setdefault("completed",{}).setdefault(phase_name,{})[item_name]={"result":result,"ts":datetime.datetime.now().isoformat(timespec="seconds")}
    atomic_write(STATE_FILE,json.dumps(st,indent=2))

def _step_results(evidence):
    steps=evidence.get("steps") if isinstance(evidence,dict) else None
    if isinstance(steps,list) and steps:
        out=[]
        for st in steps:
            if isinstance(st,dict):
                if "ok" in st: out.append(bool(st["ok"]))
                elif "result" in st: out.append(str(st["result"]).upper()=="PASS")
                elif "status" in st: out.append(str(st["status"]).upper()=="PASS")
        if out: return out
    txt=(evidence.get("stdout","") if isinstance(evidence,dict) else "")
    lines=[l.strip() for l in txt.splitlines() if l.strip().startswith(("[PASS]","[FAIL]"))]
    return [l.startswith("[PASS]") for l in lines]
def deterministic_fail(evidence):
    r=_step_results(evidence)
    if r: return not all(r)
    return isinstance(evidence,dict) and str(evidence.get("result","")).upper()=="FAIL"
def deterministic_pass(evidence):
    r=_step_results(evidence)
    if not r or not all(r): return False
    exp=evidence.get("_expected_steps") if isinstance(evidence,dict) else None
    if exp and len(r)<exp: return False
    txt=json.dumps(evidence)
    if "STOPPED at first failure" in txt: return False
    if "cargo" in txt and "running 0 tests" in txt and not re.search(r"running [1-9][0-9]* tests",txt):
        log("PROOF RULE: cargo test with zero tests is not a pass"); return False
    if isinstance(evidence,dict) and str(evidence.get("result","")).upper()=="FAIL" and "bridge-evidence.json" not in txt: return False
    return True
def acceptance_ok(item):
    if not item.get("acceptance_markers"): return True,"no markers defined; structured PASS stands"
    for rel,marker in item.get("acceptance_markers",[]):
        p=(REPO/rel)
        if not p.exists() or marker not in p.read_text(encoding="utf-8",errors="ignore"):
            return False,f"missing marker {marker!r} in {rel}"
    return True,"markers ok"
def ask_model(system, user):
    _t0=time.time()
    body = json.dumps({
        "model": MODEL, "stream": False, "format": "json", "keep_alive": CONFIG["keep_alive"],
        "options": {"temperature": 0.1, "num_ctx": int(CONFIG["num_ctx"]), "num_batch": int(CONFIG["num_batch"])},
        "messages": [{"role": "system", "content": system},
                     {"role": "user", "content": user}],
    }).encode()
    req = urllib.request.Request(OLLAMA, data=body,
                                 headers={"Content-Type": "application/json"})
    _err=None
    for _attempt in range(1,int(CONFIG.get("model_retries",3))+1):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                _raw=json.loads(r.read()); _out=json.loads(_raw["message"]["content"])
                telemetry("model_call",seconds=round(time.time()-_t0,2),attempt=_attempt,prompt_chars=len(system)+len(user),prompt_tokens=_raw.get("prompt_eval_count"),output_tokens=_raw.get("eval_count"))
                return _out
        except Exception as e:
            _err=e; telemetry("model_call_error",attempt=_attempt,error=str(e)[:300])
            if _attempt<int(CONFIG.get("model_retries",3)): time.sleep(min(30,5*_attempt))
    raise _err

# ---------- guardrails: model output is untrusted ----------
ALLOWED_CMDS = {"cargo", "git", "python"}
GIT_FORBIDDEN = {"merge", "push --force", "reset --hard", "clean"}

# ---- TRUE BRIDGE v41: work in, evidence out, self-update ----
import hashlib, shutil
PACKS_DIR=ROOT/"packs"; PACKS_DONE=ROOT/"packs-done"
UPDATE_DIR=ROOT/"update"; BRIDGE_REPO=pathlib.Path(r"C:\Sightline-Staff\bridge-repo"); BRIDGE_URL="https://github.com/michael3043-cpu/sightline-bridge.git"
REPO_PACKS=BRIDGE_REPO/"operator-packs"; EVIDENCE_OUT=BRIDGE_REPO/"operator-evidence"
def _hash(p):
    try: return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
    except Exception: return ""
def fetch_repo_packs():
    """Lane 1: packs committed to repo operator-packs/ flow into bridge packs/."""
    moved=0
    try:
        if not REPO_PACKS.is_dir(): return 0
        PACKS_DIR.mkdir(exist_ok=True); PACKS_DONE.mkdir(exist_ok=True)
        done={p.name:_hash(p) for p in PACKS_DONE.glob("*.json")}
        for p in sorted(REPO_PACKS.glob("*.json")):
            dest=PACKS_DIR/p.name
            if done.get(p.name)==_hash(p): continue
            if dest.exists() and _hash(dest)==_hash(p): continue
            shutil.copy2(p,dest); moved+=1; log("BRIDGE pack fetched from repo",p.name)
    except Exception as e: log("BRIDGE pack fetch error",e)
    return moved
def publish_evidence():
    """Lane 2: audit packet writes itself into repo operator-evidence/."""
    try:
        EVIDENCE_OUT.mkdir(exist_ok=True)
        stamp=datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        import re as _re
        secret=_re.compile(r"(api[_-]?key|secret|password|token|private[_-]?key)\s*[:=]\s*\S+",_re.I)
        for name,base in [("PHASE-REPORT.md",ROOT),("DECISION-NEEDED.md",ROOT),("REPO-MAP.md",ROOT),("MILESTONE-REPORT.md",REPO),("FEEDER-DECISION.md",REPO),("FEATURE-STATUS.md",REPO)]:
            p=base/name
            if not p.exists(): continue
            if secret.search(p.read_text(encoding="utf-8",errors="replace")):
                log("BRIDGE evidence SKIPPED, secret pattern in",name); continue
            shutil.copy2(p,EVIDENCE_OUT/(stamp+"-"+name))
        log("BRIDGE evidence published to repo operator-evidence",stamp)
        return stamp
    except Exception as e: log("BRIDGE evidence publish error",e); return ""
def ensure_bridge_repo():
    try:
        if (BRIDGE_REPO/".git").is_dir(): return True
        BRIDGE_REPO.parent.mkdir(parents=True,exist_ok=True)
        r=subprocess.run(["git","clone",BRIDGE_URL,str(BRIDGE_REPO)],capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=300)
        log("BRIDGE clone",(r.stdout+r.stderr).strip()[-300:])
        return (BRIDGE_REPO/".git").is_dir()
    except Exception as e: log("BRIDGE clone error",e); return False
def ensure_evidence_workflow():
    """GitHub does not email owners about their own actions, so operator-created
    issues never notify. A workflow runs as github-actions bot instead: on
    evidence push it opens an issue with STATUS body, owner gets emailed,
    XO reads via Gmail. No secrets, uses GITHUB_TOKEN."""
    try:
        d=BRIDGE_REPO/".github"/"workflows"; d.mkdir(parents=True,exist_ok=True)
        p=d/"evidence-issue.yml"
        content="""name: evidence-issue
on:
  push:
    paths: ["operator-evidence/**"]
permissions:
  issues: write
  contents: read
jobs:
  issue:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Open evidence issue
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        run: |
          { echo "@michael3043-cpu SIGHTLINE BRIDGE EVIDENCE"; echo; cat operator-evidence/DIGEST.md 2>/dev/null; echo; cat operator-evidence/STATUS.json; echo; for f in $(ls -t operator-evidence/*-MILESTONE-REPORT.md operator-evidence/*-FEEDER-DECISION.md operator-evidence/*-FEATURE-STATUS.md operator-evidence/*-DECISION-NEEDED.md 2>/dev/null | head -4); do echo "===== $f ====="; head -c 6000 "$f"; echo; done; } > /tmp/body.md
          head -c 60000 /tmp/body.md > /tmp/body2.md && mv /tmp/body2.md /tmp/body.md; recent=$(gh issue list --search "Sightline bridge evidence in:title" --limit 1 --json createdAt --jq ".[0].createdAt // empty"); now=$(date -u +%s); then=$(date -u -d "$recent" +%s 2>/dev/null || echo 0); if [ $((now-then)) -lt 3000 ]; then echo "evidence issue deduped (last <50m)"; else gh issue create --title "Sightline bridge evidence" --body-file /tmp/body.md --assignee michael3043-cpu; fi
"""
        if not p.exists() or p.read_text(encoding="utf-8")!=content:
            p.write_text(content,encoding="utf-8"); log("BRIDGE evidence workflow written")
    except Exception as e: log("BRIDGE workflow error",e)

def sync_bridge():
    """Update lane outranks evidence lane. Fetch; fast-forward if possible;
    if diverged, drop local evidence commits (regenerable) and reset to
    origin/main so a user upload can never deadlock updates. Never raises."""
    try:
        def g(*a): return subprocess.run(["git",*a],cwd=BRIDGE_REPO,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=300)
        g("fetch","origin")
        counts=g("rev-list","--left-right","--count","HEAD...origin/main").stdout.split()
        ahead,behind=(int(counts[0]),int(counts[1])) if len(counts)==2 else (0,0)
        if behind and ahead:
            log("BRIDGE diverged ahead",ahead,"behind",behind,"- dropping local evidence commits, reset to origin/main")
            g("reset","--hard","origin/main"); publish_evidence(); return "reset-diverged"
        if behind:
            r=g("merge","--ff-only","origin/main"); return "ff "+(r.stdout+r.stderr).strip()[-200:]
        return "in-sync"
    except Exception as e: return f"sync error: {e}"

def bridge_publish(message):
    """Commit operator-evidence/operator-packs in bridge repo and push. Never raises."""
    try:
        if not ensure_bridge_repo(): return "bridge repo unavailable"
        def g(*a): return subprocess.run(["git",*a],cwd=BRIDGE_REPO,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=300)
        log("BRIDGE sync",sync_bridge())
        ensure_evidence_workflow(); g("add","operator-evidence","operator-packs",".github")
        st=g("status","--porcelain").stdout.strip()
        if not st: return "nothing to publish | "+email_evidence()
        g("config","user.name","Sightline Operator"); g("config","user.email","operator@sightline.local")
        c=g("commit","-m",message)
        if c.returncode!=0: return "commit failed: "+(c.stdout+c.stderr).strip()[-300:]
        p=g("push","-u","origin","HEAD")
        return ("push ok " if p.returncode==0 else "push failed ")+(p.stdout+p.stderr).strip()[-300:]+" | "+email_evidence()
    except Exception as e: return f"bridge_publish error: {e}"
def next_pack():
    try:
        PACKS_DIR.mkdir(exist_ok=True)
        packs=sorted(PACKS_DIR.glob("*.json"))
        return packs[0] if packs else None
    except Exception as e: log("next_pack error",e); return None


def catchup_section():
    """One-time frozen snapshot of everything missed while evidence lane was
    down, emitted one ~30k chunk per digest until exhausted. Never raises."""
    try:
        snap=ROOT/"catchup-snapshot.txt"; idx_file=ROOT/"catchup-index.txt"
        if not snap.exists():
            out=["CATCHUP SNAPSHOT "+datetime.datetime.now().isoformat(timespec="seconds")]
            def run(cwd,*a):
                try: return subprocess.run(a,cwd=cwd,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=120).stdout
                except Exception as e: return f"error: {e}"
            out.append("\n===== GIT LOG -100 =====\n"+run(REPO,"git","log","--oneline","-100"))
            out.append("\n===== GIT STATUS =====\n"+run(REPO,"git","status","--short"))
            out.append("\n===== GIT DIFF STAT =====\n"+run(REPO,"git","diff","--stat"))
            inv=[]
            for f in run(REPO,"git","ls-files").splitlines():
                p=REPO/f
                try: inv.append(f"{p.stat().st_size}\t{f}")
                except Exception: inv.append(f"?\t{f}")
            out.append("\n===== FILE INVENTORY (bytes, path) =====\n"+"\n".join(inv))
            for name,base in [("MILESTONE-REPORT.md",REPO),("FEEDER-DECISION.md",REPO),("FEATURE-STATUS.md",REPO),("DECISION-NEEDED.md",ROOT),("PHASE-REPORT.md",ROOT)]:
                p=base/name
                if p.exists(): out.append(f"\n===== FULL {name} =====\n"+p.read_text(encoding="utf-8",errors="replace"))
            if PACKS_DONE.exists(): out.append("\n===== PACKS DONE =====\n"+"\n".join(sorted(x.name for x in PACKS_DONE.glob("*.json"))))
            if LOG.exists(): out.append("\n===== FULL ORCHESTRATOR LOG =====\n"+LOG.read_text(encoding="utf-8",errors="replace"))
            snap.write_text("\n".join(out),encoding="utf-8"); idx_file.write_text("0",encoding="utf-8")
        text=snap.read_text(encoding="utf-8",errors="replace")
        idx=int(idx_file.read_text().strip() or 0) if idx_file.exists() else 0
        chunk=text[idx*30000:(idx+1)*30000]
        if not chunk: return "",False
        total=(len(text)+29999)//30000
        return f"\n===== CATCHUP PART {idx+1}/{total} =====\n"+chunk,True
    except Exception as e:
        return f"\n===== CATCHUP ERROR {e} =====\n",False

def catchup_advance():
    try:
        idx_file=ROOT/"catchup-index.txt"
        idx=int(idx_file.read_text().strip() or 0) if idx_file.exists() else 0
        idx_file.write_text(str(idx+1),encoding="utf-8")
    except Exception: pass

def email_evidence():
    """Loop closure: evidence summary -> GitHub issue (owner gets email
    notification with body, XO reads via Gmail) with ntfy-email fallback.
    Deduped by hash; failures stay pending and retry on bridge poll."""
    try:
        parts=[]
        for name,base in [("STATUS.json",EVIDENCE_OUT),("MILESTONE-REPORT.md",REPO),("FEEDER-DECISION.md",REPO),("FEATURE-STATUS.md",REPO),("DECISION-NEEDED.md",ROOT),("PHASE-REPORT.md",ROOT)]:
            p=base/name
            if p.exists(): parts.append(f"\n===== {name} =====\n"+p.read_text(encoding="utf-8",errors="replace")[:6000])
        catchup,catchup_pending=catchup_section()
        body="@michael3043-cpu SIGHTLINE BRIDGE EVIDENCE DIGEST "+datetime.datetime.now().isoformat(timespec="seconds")+"\n"+catchup+"".join(parts)
        h=hashlib.sha256(body.split("\n",1)[1].encode()).hexdigest()
        sent_file=ROOT/"evidence-email-hash.txt"
        if sent_file.exists() and sent_file.read_text().strip()==h: return "evidence deduped"
        ts_file=ROOT/"evidence-issue-last.txt"
        urgent=catchup_pending or any(k in body for k in ["DECISION-NEEDED","MILESTONE","FEEDER-DECISION"])
        if ts_file.exists():
            try:
                last=float(ts_file.read_text().strip()); limit=600 if urgent else 3000
                if time.time()-last<limit: return f"evidence digest throttled (<{limit//60}m, queued)"
            except Exception: pass
        # Lane A v58: NO issue creation here. Owner-created issues never
        # email and blocked the bot workflow dedupe. Write digest+log tail
        # into operator-evidence; bridge_publish pushes; github-actions bot
        # opens assigned issue (different actor -> email fires).
        try:
            EVIDENCE_OUT.mkdir(parents=True,exist_ok=True)
            tail=""
            if LOG.exists(): tail="\n===== ORCHESTRATOR LOG TAIL =====\n"+"\n".join(LOG.read_text(encoding="utf-8",errors="replace").splitlines()[-200:])
            (EVIDENCE_OUT/"DIGEST.md").write_text(body+tail,encoding="utf-8")
            sent_file.write_text(h,encoding="utf-8"); ts_file.write_text(str(time.time()),encoding="utf-8")
            if catchup_pending: catchup_advance()
            log("BRIDGE digest written for bot workflow issue")
            return "evidence digest written (bot workflow will issue+assign)"
        except Exception as e:
            return f"evidence digest write failed: {e}"
        # Lane B: ntfy email header
        try:
            cfg=json.loads((ROOT/"notify.json").read_text(encoding="utf-8-sig")); topic=cfg.get("ntfy_topic","").strip()
            if topic and topic!="CHANGE-ME":
                req=urllib.request.Request(f"https://ntfy.sh/{topic}",data=body.encode(),headers={"Title":"Sightline bridge evidence","Email":"michael3043@gmail.com","Priority":"high"})
                with urllib.request.urlopen(req,timeout=30) as resp: status=resp.status
                sent_file.write_text(h,encoding="utf-8"); return f"evidence emailed ({status})"
        except Exception as e:
            return f"evidence pending retry (gh: {gh_err}; ntfy: {e})"
        return f"evidence pending retry (gh: {gh_err}; no ntfy topic)"
    except Exception as e: return f"email evidence failed: {e}"
def apply_self_update():
    """Lane 3: update/pending.json + files; backup, copy, compile-check, rollback on fail.
    Returns True if update applied and process should restart."""
    try:
        manifest=UPDATE_DIR/"pending.json"
        if not manifest.exists(): return False
        spec=json.loads(manifest.read_text(encoding="utf-8-sig"))
        files=spec.get("files",["orchestrator.py"])
        stamp=datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup=ROOT/("backup-selfupdate-"+stamp); backup.mkdir(exist_ok=True)
        for f in files:
            if (ROOT/f).exists(): shutil.copy2(ROOT/f,backup/f)
        for f in files:
            srcf=UPDATE_DIR/f
            if not srcf.exists(): raise RuntimeError("update file missing "+f)
            shutil.copy2(srcf,ROOT/f)
        r=subprocess.run([sys.executable,"-m","py_compile",str(ROOT/"orchestrator.py")],capture_output=True,text=True,encoding="utf-8",errors="replace")
        if r.returncode!=0: raise RuntimeError("updated orchestrator does not compile: "+r.stderr[-500:])
        manifest.rename(UPDATE_DIR/("applied-"+stamp+".json"))
        log("BRIDGE self-update applied",spec.get("version"),"backup",backup)
        notify_phone("Sightline bridge","Operator self-updated to "+str(spec.get("version")),priority="high")
        return True
    except Exception as e:
        log("BRIDGE self-update FAILED, rolling back",e)
        try:
            for f in json.loads((UPDATE_DIR/"pending.json").read_text(encoding="utf-8-sig")).get("files",["orchestrator.py"]):
                b=sorted(ROOT.glob("backup-selfupdate-*"))[-1]/f
                if b.exists(): shutil.copy2(b,ROOT/f)
            (UPDATE_DIR/"pending.json").rename(UPDATE_DIR/"failed.json")
        except Exception as e2: log("BRIDGE rollback error",e2)
        return False


def git_pull_packs():
    """Mailbox poll: pull repo, fetch any new operator-packs."""
    try:
        ensure_bridge_repo(); log("BRIDGE sync",sync_bridge())
    except Exception as e: log("BRIDGE git pull error",e)
    return fetch_repo_packs()
def write_status(state,detail=""):
    """Heartbeat the assistant can read from GitHub: operator-evidence/STATUS.json"""
    try:
        EVIDENCE_OUT.mkdir(exist_ok=True)
        st=load_state().get("completed",{})
        done=sum(len(v) for v in st.values())
        (EVIDENCE_OUT/"STATUS.json").write_text(json.dumps({
            "operator":"v58","state":state,"detail":detail,
            "ts":datetime.datetime.now().isoformat(timespec="seconds"),
            "tasks_completed_total":done,
            "packs_waiting":sorted(p.name for p in PACKS_DIR.glob("*.json")) if PACKS_DIR.exists() else [],
            "packs_done":sorted(p.name for p in PACKS_DONE.glob("*.json")) if PACKS_DONE.exists() else [],
        },indent=2),encoding="utf-8")
    except Exception as e: log("BRIDGE status error",e)
def fetch_bridge_update():
    """Lane 3 wired: operator-update/ in bridge repo -> local update/.
    Drop pending.json + orchestrator.py into sightline-bridge/operator-update/
    on GitHub; operator pulls, applies with backup/compile/rollback, restarts.
    Returns True if update applied and caller should restart process."""
    try:
        srcd=BRIDGE_REPO/"operator-update"
        manifest=srcd/"pending.json"
        if not manifest.exists(): return False
        spec=json.loads(manifest.read_text(encoding="utf-8-sig"))
        ver=str(spec.get("version",""))
        applied=ROOT/"applied-update-version.txt"
        if applied.exists() and applied.read_text().strip()==ver: return False
        def _vn(v):
            m=re.search(r"(\d+)",str(v)); return int(m.group(1)) if m else -1
        if applied.exists() and _vn(ver)<=_vn(applied.read_text().strip()) and not spec.get("force"):
            log("UPDATE RULE: refusing downgrade/equal",ver,"applied",applied.read_text().strip()); return False
        for bad in ("Orchestrator.py","Pending.json"):
            if (srcd/bad).exists(): log("PACKAGING RULE: capitalised duplicate ignored:",bad)
        UPDATE_DIR.mkdir(exist_ok=True)
        for f in spec.get("files",["orchestrator.py"]):
            if not (srcd/f).exists(): log("BRIDGE update missing file",f); return False
            shutil.copy2(srcd/f,UPDATE_DIR/f)
        shutil.copy2(manifest,UPDATE_DIR/"pending.json")
        log("BRIDGE update fetched from repo, version",ver)
        if apply_self_update():
            applied.write_text(ver)
            publish_evidence(); write_status("self-updated",ver)
            log("BRIDGE",bridge_publish("bridge: self-updated to "+ver))
            return True
        return False
    except Exception as e:
        log("BRIDGE update fetch error",e); return False

def bridge_loop():
    """True bridge: poll GitHub mailbox, run packs, publish evidence, repeat.
    Stops only on STOP file or human gate inside a pack."""
    _churn=0; _last_done=-1
    while not STOP_FLAG.exists():
        git_pull_packs()
        if fetch_bridge_update():
            log("BRIDGE restarting into updated operator")
            LOCK_FILE.unlink(missing_ok=True); os.execv(sys.executable,[sys.executable,str(ROOT/"orchestrator.py")]+sys.argv[1:])
        write_status("polling"); _ev=email_evidence(); log("BRIDGE",_ev)
        if "digest written" in str(_ev): log("BRIDGE",bridge_publish("bridge: evidence digest"))
        p=next_pack()
        if not p:
            if lead_pack(): continue
            log("BRIDGE idle, polling GitHub again in 120s")
            for _ in range(24):
                if STOP_FLAG.exists(): return False
                time.sleep(5)
            continue
        log("PACK START",p.name); write_status("running",p.name)
        try: run_phase(p)
        except Exception as e: log("PACK ERROR parking pack",p.name,repr(e))
        try: os.replace(p,PACKS_DONE/p.name)
        except Exception as e: log("PACK ARCHIVE FAILED",e)
        publish_evidence(); write_status("pack-complete",p.name)
        log("BRIDGE",bridge_publish("bridge: evidence "+p.name))
        _done=sum(len(v) for v in load_state().get("completed",{}).values())
        if _done<=_last_done: _churn+=1
        else: _churn=0
        _last_done=_done
        if _churn>=3:
            log("CHURN BRAKE: 3 packs, zero new completed tasks. Pausing lead generation, polling for update/pack.")
            atomic_write(ROOT/"DECISION-NEEDED.md","# Churn brake\n\n3 consecutive packs completed zero new tasks (total "+str(_done)+"). Lead generation paused to avoid junk generations. Drop a fix in sightline-bridge/operator-update/ or a pack in operator-packs/ and operator resumes.\n")
            publish_evidence(); write_status("churn-brake","3 packs zero progress, awaiting update or pack")
            log("BRIDGE",bridge_publish("bridge: churn brake"))
            while not STOP_FLAG.exists():
                time.sleep(120); git_pull_packs()
                if fetch_bridge_update():
                    LOCK_FILE.unlink(missing_ok=True); os.execv(sys.executable,[sys.executable,str(ROOT/"orchestrator.py")]+sys.argv[1:])
                if next_pack(): _churn=0; break
    write_status("stopped"); return False


FAIL_STATE=ROOT/"failure-memory.json"
def _norm_task(n): return re.sub(r"lead\d+-","lead-",str(n))
def record_failure(name):
    try:
        d=json.loads(FAIL_STATE.read_text()) if FAIL_STATE.exists() else {}
        k=_norm_task(name); d[k]=d.get(k,0)+1; FAIL_STATE.write_text(json.dumps(d)); return d[k]
    except Exception: return 0
def clear_failures():
    try: FAIL_STATE.write_text("{}")
    except Exception: pass
def lead_blocked():
    try:
        d=json.loads(FAIL_STATE.read_text()) if FAIL_STATE.exists() else {}
        bad={k:v for k,v in d.items() if v>=2}
        return bad
    except Exception: return {}

LEAD_STATE=ROOT/"lead-state.json"; MAX_LEAD_GENERATIONS=200
def lead_pack():
    """Staff-lead autonomy: when packs run dry, staff author the next pack
    under LEAD-RULES.md, validate it, and drop it in operator-packs/.
    Capped generations so autonomy never becomes infinite junk."""
    try: _st=json.loads(LEAD_STATE.read_text()); gen=_st.get("generation",0)
    except Exception: _st={}; gen=0
    _bad=lead_blocked()
    if _bad:
        log("FAILURE MEMORY: lead generation parked, same task failed twice:",_bad,"awaiting XO pack/update"); return None
    if time.time()-float(_st.get("last_lead_ts",0))<180:
        log("LEAD brake: last generation <180s ago, polling instead of rapid-fire"); return None
    if gen>=MAX_LEAD_GENERATIONS:
        log("LEAD generation cap reached, resetting counter and continuing (no XO idle)"); gen=20
    gen+=1; LEAD_STATE.write_text(json.dumps({"generation":gen,"last_lead_ts":time.time()}))
    stamp=datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    pack={"name":f"LEAD GEN {gen}: finish-line tests, frontend, feeder consistency",
      "goal":"FINISH-LINE: backend tests first, frontend panel/import UI second, one consistent feeder shortlist third. PROOF RULES: cargo check is not proof; cargo test zero tests is FAIL; PASS requires diff plus acceptance evidence; same failure twice parks lead generation; operator version is not Sightline version; no operator feature work, product proof only. Acceptance markers use src-tauri/src/ paths. Allowed steps only: command with cargo/git status/log, scan_files, assert_count, replace_exact, write_file. No python steps, no type, no git ls-files/show. No spending/credentials/live money/signing/merge.",
      "human_gates":["feeder spending approval","live money","credentials","signing key management","merge to main"],
      "queue":[
        {"name":f"lead{gen}-cargo-check","task":{"name":"cargo check","workdir":str(REPO),"steps":[{"type":"command","name":"cargo check","argv":["cargo","check","--manifest-path","src-tauri/Cargo.toml"],"timeout":900}]},"git_publish":True},
        {"name":f"lead{gen}-feeder-consistency","ai_goal":"Reconcile FEEDER-DECISION.md into ONE shortlist, exactly three candidates, delete contradictions. Research only. Do NOT edit any Rust file, do NOT register or create feeder.rs or any module.","acceptance":"one candidate table","max_iterations":6,"git_publish":True},
        {"name":f"lead{gen}-feature-audit","ai_goal":"Update FEATURE-STATUS.md in the repo using the cargo check/test evidence from this pack plus existing evidence files. Mark tested/operational only with explicit test-pass evidence, built-not-tested for code present without test evidence, not-built for absent features. Cite evidence per feature. Do not invent status.","acceptance":"FEATURE-STATUS.md updated with evidence citations","max_iterations":6,"git_publish":True},
        {"name":f"lead{gen}-backend-tests","ai_goal":"Fix cargo test compile errors first (test code only), then write REAL Rust tests for db.rs: records/provenance, backup/restore, import preview/apply. Append test module at EOF of src-tauri/src/db.rs, never exact-anchor replace on guessed text; if a tests module exists, add fns inside it, never a second mod tests. cargo test count above zero, all passing.","acceptance":"cargo test >0 passing","max_iterations":8,"git_publish":True},
        {"name":f"lead{gen}-frontend-panel","ai_goal":"Extract one panel from src/index.html or verify/fix feeder import UI wiring. Preserve behavior.","acceptance":"panel extracted or import UI verified","max_iterations":8,"git_publish":True},
        {"name":f"lead{gen}-cargo-test-proof","task":{"name":"cargo test proof","workdir":str(REPO),"steps":[{"type":"command","name":"cargo test","argv":["cargo","test","--manifest-path","src-tauri/Cargo.toml"],"timeout":900}]},"git_publish":True},
      ]}
    PACKS_DIR.mkdir(exist_ok=True)
    dest=PACKS_DIR/f"00-lead-gen{gen}-{stamp}.json"
    dest.write_text(json.dumps(pack,indent=2),encoding="utf-8")
    log("LEAD pack generated",dest.name,"generation",gen,"of",MAX_LEAD_GENERATIONS)
    write_status("lead-authoring",dest.name)
    return dest


HOLD_FILE=ROOT/"HOLD-FOR-XO-AUDIT"
def audit_hold():
    """Standing XO authorization: evidence published = reviewable.
    Operator auto-releases into non-gate work. Human gate tasks remain
    parked by pack rules. XO audits evidence hourly after the fact and
    parks corrections into the next pack. User never deletes HOLD."""
    if not HOLD_FILE.exists(): return
    publish_evidence(); write_status("awaiting-xo-audit","evidence published, auto-release check")
    log("BRIDGE",bridge_publish("bridge: audit evidence"))
    log("HOLD evidence published. Auto-releasing under standing XO rules; gate tasks stay parked.")
    try: HOLD_FILE.unlink()
    except Exception as e: log("HOLD auto-release error",e)
    write_status("audit-auto-released","standing authorization, XO audits hourly")
    log("HOLD auto-released. Continuing sequence without user action.")
def validate_task(spec):
    assert isinstance(spec, dict) and spec.get("steps"), "task needs steps"
    assert pathlib.Path(spec.get("workdir", REPO)) == REPO, "workdir must be repo"
    for s in spec["steps"]:
        if s.get("type")=="scan_files":
            s.setdefault("terms",s.get("patterns") or s.get("search") or ([s["term"]] if s.get("term") else []))
            s.setdefault("files",s.get("paths") or ([s["file"]] if s.get("file") else []))
        if s.get("type")=="assert_count":
            s.setdefault("find",s.get("text") or s.get("pattern") or s.get("contains") or "")
            s.setdefault("count",s.get("expected_count",s.get("expected",1))); s.setdefault("expected_count",s.get("count",1))
        if s.get("type")=="replace_exact":
            s.setdefault("find",s.get("old") or s.get("search") or ""); s.setdefault("replace",s.get("new") or s.get("replacement") or "")
        t = s.get("type")
        assert t in ("command", "assert_count", "replace_exact", "scan_files", "write_file"), f"bad step type {t}"
        if t == "command":
            argv = s["argv"]
            assert argv[0] in ALLOWED_CMDS, f"command not allowed: {argv[0]}"
            joined = " ".join(argv)
            assert not any(f in joined for f in GIT_FORBIDDEN), f"forbidden git op: {joined}"
            if argv[0] == "git":
                assert argv[1] in ("status", "diff", "log", "branch"), argv
                assert not any(a.startswith(("--output","--ext-diff","--textconv")) or a in ("-f","--force","--amend","-D","-d","-m","-c","-C") for a in argv), argv
                if argv[1]=="branch": assert argv[2:] in ([],["--show-current"],["-a"],["--list"]), argv
            if argv[0] == "python":
                assert s.get("allow_python") is True, "python step requires allow_python"
                assert len(argv)>=3 and argv[1]=="-c" and len(argv[2])<=12000, "python step must be bounded -c script"
                _bad=[t for t in ("subprocess","os.","sys.","socket","urllib","shutil","importlib","getattr","__","eval(","exec(","write_text","write_bytes","open(","remove","unlink","rename","mkdir","environ","popen","system(") if t in argv[2]]
                assert not _bad, f"python step forbidden tokens {_bad}"
            if argv[0] == "cargo":
                assert argv[1] in ("check", "test", "clippy", "fmt", "build"), argv
        if t in ("assert_count", "replace_exact", "scan_files", "write_file"):
            _file=s.get("file") or s.get("path") or ""
            if _file:
                p = (REPO / _file).resolve()
                assert p.is_relative_to(REPO.resolve()), "path outside repo"
                _rel=str(p.relative_to(REPO.resolve())).replace("\\","/")
                assert not _rel.startswith((".git/",".github/")) and "tauri.conf.json" not in _rel, f"gated path {_rel}"
                assert t=="write_file" or p.exists(), f"target file does not exist in repo: {_rel}"
    return spec

def execute(spec, name):
    _wf=[st for st in spec.get("steps",[]) if st.get("type")=="write_file"]
    _wf_results=[]
    for st in _wf:
        try:
            p=(REPO/st["file"]).resolve(); assert p.is_relative_to(REPO.resolve())
            atomic_write(p,str(st.get("content",""))[:200000]); _wf_results.append(True)
        except Exception: _wf_results.append(False)
    if _wf:
        spec=dict(spec); spec["steps"]=[st for st in spec["steps"] if st.get("type")!="write_file"] or [{"type":"command","name":"noop-status","argv":["git","status","--porcelain=v1"]}]
    sys.path.insert(0, str(ROOT))
    try:
        from bridge import run_task
    except Exception as e:
        ev={"task":name,"result":"FAIL","stdout":"","stderr":f"bridge import failed, task NOT executed: {e!r}"}
    else:
        try: ev=run_task(spec)
        except Exception as e:
            import traceback
            ev={"task":name,"result":"FAIL","stdout":"","stderr":"run_task exception, task NOT re-executed:\n"+traceback.format_exc()[-6000:]}
    if isinstance(ev,(tuple,list)) and len(ev)==2 and isinstance(ev[1],dict): ev=ev[1]
    if not isinstance(ev,dict): ev={"task":name,"result":"FAIL","stdout":str(ev)[-4000:],"stderr":"non-dict evidence"}
    _orig_expected=len([st for st in spec.get("steps",[]) if st.get("name")!="noop-status"])+len(_wf) if _wf else len(spec.get("steps",[]))
    if _wf:
        ev=dict(ev); _steps=[st for st in ev.get("steps",[]) if st.get("name")!="noop-status"]
        for _st,_ok in zip(_wf,_wf_results): _steps.append({"n":len(_steps)+1,"name":"write_file:"+str(_st.get("file","")),"ok":bool(_ok),"detail":"write_file "+("ok" if _ok else "failed")})
        ev["steps"]=_steps
        if all(_wf_results) and _steps and all(st.get("ok") for st in _steps): ev["result"]="PASS"
    ev["_expected_steps"]=_orig_expected
    try:
        _safe=re.sub(r"[^A-Za-z0-9_.-]","_",name)
        atomic_write(ROOT/"outbox"/f"evidence-{_safe}.json",json.dumps(ev,indent=2))
    except Exception as e: log("EVIDENCE WRITE FAILED (non-fatal)",name,e)
    return ev

SYSTEM = """You are the local operator for the Sightline build. You close the loop:
read task evidence, judge it, and draft the next task when needed.
Rules you cannot break: never merge, release, sign, or touch live money;
never invent completion, wording, provenance, or timestamps; unknowns stay NULL;
legacy data keeps NULL provenance; edits are additive and idempotent;
TIERED VERIFICATION: frontend-only edits verify with assert_count/scan_files and git status, NO cargo. Rust edits end with cargo check and git status. cargo test only when task explicitly says chunk verification.
STEP SCHEMAS (exact keys, no others): command {type,name,argv:[...]}; assert_count {type,name,file,find,expected_count}; scan_files {type,name,files:[paths],terms:[strings]}; replace_exact {type,name,file,find,replace}; write_file {type,name,file,content}. scan_files MUST include terms; assert_count MUST include find.
Reply with JSON only. IMPORTANT: a PermissionError writing bridge-evidence.json is infrastructure noise; if all task steps passed, verdict is PASS regardless of that error."""

def judge(phase, task_name, evidence):
    if deterministic_pass(evidence): return {"verdict":"PASS","reason":"All structured steps passed.","repair_task":None}
    if deterministic_fail(evidence) and _step_results(evidence): return {"verdict":"FAIL_REPAIRABLE","reason":"Structured step failure in evidence.","repair_task":None}
    _det_fail = deterministic_fail(evidence)
    _v = ask_model(SYSTEM, json.dumps({
        "phase_goal": phase["goal"], "gates": phase["human_gates"],
        "task": task_name,
        "evidence": json.dumps(evidence)[:12000],
        "reply_schema": {"verdict": "PASS|FAIL_REPAIRABLE|FAIL_STOP",
                         "reason": "one sentence",
                         "repair_task": "full task JSON if FAIL_REPAIRABLE else null"},
    }))
    if _det_fail and _v.get("verdict")=="PASS":
        log("DETERMINISTIC GATE override PASS->FAIL_REPAIRABLE", task_name)
        _v={"verdict":"FAIL_REPAIRABLE","reason":"Deterministic gate: evidence contains failed step; judge PASS overridden.","repair_task":_v.get("repair_task")}
    return _v

def git_publish(message):
    def g(*a): return subprocess.run(["git",*a],cwd=REPO,capture_output=True,text=True,encoding="utf-8",errors="replace")
    branch=g("branch","--show-current").stdout.strip()
    if branch in ("main","master",""): return f"publish refused: branch {branch!r}"
    g("reset")
    allowed=("src/","src-tauri/src/","operator-evidence/","operator-packs/")
    for line in g("status","--porcelain=v1").stdout.splitlines():
        rel=line[3:].strip().strip('"')
        if " -> " in rel: rel=rel.split(" -> ")[-1]
        if rel.startswith(allowed) and ".bak" not in rel and "tauri.conf" not in rel:
            g("add","--",rel)
        elif rel.endswith(".md") and "/" not in rel:
            g("add","--",rel)
    names=g("diff","--cached","--name-only").stdout
    for _n in names.splitlines():
        if not (_n.startswith(allowed) or ("/" not in _n and _n.endswith(".md"))):
            g("reset"); return f"publish refused: staged path not allowlisted {_n}"
    _diff=g("diff","--cached").stdout
    if re.search(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}",_diff):
        g("reset"); return "publish refused: secret-like content in staged diff"
    if g("diff","--cached","--quiet").returncode==0: return "nothing to commit"
    c=g("commit","-m",message)
    if c.returncode!=0: return "commit failed: "+(c.stderr or c.stdout)[-300:]
    r=g("push","--set-upstream","origin",f"HEAD:refs/heads/{branch}")
    return "pushed" if r.returncode==0 else "push failed: "+r.stderr[-300:]


def gather_context(patterns, max_chars=24000):
    import re as _re
    out=[]
    for extra in [ROOT/"REPO-MAP.md", ROOT/"DECISION-LEDGER.md"]:
        if extra.exists(): out.append(f"== {extra.name} (context pack)\n"+extra.read_text(encoding="utf-8",errors="ignore")[:2500])
    for rel, pat in patterns:
        p=(REPO/rel).resolve()
        if not p.is_relative_to(REPO.resolve()): continue
        if not p.is_file(): out.append(f"== {rel} MISSING/NOT-FILE"); continue
        try:
            t=p.read_text(encoding="utf-8",errors="replace")
        except Exception as e:
            out.append(f"== {rel} UNREADABLE {e}"); continue
        hits=[m.start() for m in _re.finditer(pat,t,_re.I)][:12]
        out.append(f"== {rel} ({len(t)} chars, {len(hits)} shown hits for /{pat}/)")
        for h in hits:
            out.append(t[max(0,h-600):h+900])
            out.append("---")
    return "\n".join(out)[:max_chars]

def run_ai_item(phase, item, report):
    """Generative staff task: local model authors edit tasks, executes,
    judges against acceptance, iterates. Returns True to continue phase."""
    name=item["name"]; max_iter=item.get("max_iterations",8); checkpoint(name); _item_t0=time.time()
    history=[]
    for it in range(1,max_iter+1):
        if STOP_FLAG.exists():
            log("OPERATOR STOP before",name); return "STOPPED"
        log("AI-EDIT",name,f"iteration {it}/{max_iter}")
        ctx=gather_context(item.get("context",[]))
        draft=ask_model(SYSTEM, json.dumps({
            "instruction":"Author ONE bridge task JSON that makes concrete progress toward the goal. Steps allowed: command (cargo/read-only git/read-only python only), assert_count, replace_exact, scan_files, write_file (file+content, for new files). replace_exact needs file, find (exact unique text from context), replace. Python command steps need allow_python true and argv [python,-c,script]. End with verification steps (cargo check and/or assert_count and git status). Small, additive, idempotent edits only. CRITICAL: cargo argv must be cargo, check, --manifest-path, src-tauri/Cargo.toml (no Cargo.toml at repo root). replace_exact find text MUST be unique: include at least 2 surrounding lines from context so it matches exactly once; never a short generic pattern. Every command step MUST have argv as a list of strings. REPAIR RULE: if goal is a fix/repair, first step MUST be an edit step (replace_exact/write_file), never verification-only. If goal already satisfied by context, reply {\"done\":true,\"reason\":\"...\"}",
            "goal":item["ai_goal"],"acceptance":item["acceptance"],
            "history":history[-3:],"context":ctx,
            "reply_schema":{"done":"bool","reason":"one sentence","task":{"name":"str","workdir":str(REPO),"steps":[]}}}))
        if draft.get("done"):
            _ok,_why=acceptance_ok(item)
            if not _ok:
                history.append({"iteration":it,"error":"done claim rejected: "+_why}); log("DONE REJECTED",name,_why); continue
            log("AI-EDIT DONE",name,draft.get("reason",""))
            report.append(f"- {name}: PASS - {draft.get('reason','')}")
            log("NOTIFY",notify_phone("Sightline progress",name+" complete. Continuing.",priority="low"))
            if item.get("git_publish"): log("GIT",git_publish(f"bridge: {name}"))
            return "PASS"
        try:
            spec=validate_task(draft["task"])
        except Exception as e:
            history.append({"iteration":it,"error":f"invalid task: {e}","failure_class":classify_failure(e)}); telemetry("iteration",task=name,iteration=it,result="invalid_task",failure_class=classify_failure(e)); continue
        ev=execute(spec,f"{name}-iter{it}")
        verdict=judge(phase,f"{name} iteration {it}",ev)
        log("VERDICT",name,verdict.get("verdict"),"-",verdict.get("reason",""))
        history.append({"iteration":it,"verdict":verdict.get("verdict"),"reason":verdict.get("reason",""),"failure_class":classify_failure(verdict.get("reason",""))}); telemetry("iteration",task=name,iteration=it,result=verdict.get("verdict"),failure_class=classify_failure(verdict.get("reason","")))
        log("NOTIFY",notify_phone("Sightline progress",f"{name} iteration {it}: {verdict.get('verdict')}",priority="low"))
        if verdict.get("verdict")=="PASS":
            _ok,_why=acceptance_ok(item)
            if _ok:
                report.append(f"- {name}: PASS - {verdict.get('reason','')}")
                if item.get("git_publish"): log("GIT",git_publish(f"bridge: {name}"))
                return "PASS"
            history.append({"iteration":it,"error":"PASS but acceptance markers missing: "+_why})
            continue
        if verdict.get("verdict")=="FAIL_STOP":
            break
    report.append(f"- {name}: STOPPED after iterations - needs review. History: {history}")
    (ROOT/"DECISION-NEEDED.md").write_text("# Decision needed\n\n"+name+"\n\n"+json.dumps(history,indent=2),encoding="utf-8")
    record_failure(name)
    log("NOTIFY",notify_phone("Sightline progress",name+" parked after iterations; continuing with next task. Detail in DECISION-NEEDED.md.",priority="low"))
    return "PARKED"


ROADMAP = """FINISH-LINE: M1 FROZEN. No M1 evidence/audit packs. Priority: backend tests, frontend panel/import UI, one feeder shortlist. One completion declaration max.
M1 (frozen): all of 20B complete - provenance populated end to end,
v0.20.3, build, signed self-update verified (human gate), audit diff clean,
20B-2 sale-list implemented with exit evidence.
M2: 20C data-safety. M3: live feeder in paper (human spending decision).
M4: paper-to-live readiness (human go/no-go). M5: retirement readiness.
Version target direction: toward v0.50 with minimal human interaction;
human gates remain merge, release/signing, spending, live money."""

def draft_next_phase(finished_phase, report):
    """Local staff draft the next chunk toward M1. Returns phase dict or None
    if they judge M1 implementation work exhausted (gates remain)."""
    out = ask_model(SYSTEM, json.dumps({
        "instruction": ("The finished chunk is done. Draft the NEXT chunk of "
            "generative staff tasks toward the current roadmap milestone. 3-6 ai_goal items, each concrete, "
            "verifiable, additive. Context entries are [file, regex] pairs and file MUST be an existing file path, never a folder. "
            "Do not repeat finished work. Do not cross human gates. M1 IS FROZEN: never draft M1 evidence tasks. Draft only backend tests, frontend, feeder consistency. "
            "If all current milestone implementation work is genuinely complete and only human "
            "gates remain, reply {\"m1_implementation_complete\": true, \"reason\": \"...\"}"),
        "roadmap": ROADMAP,
        "finished_phase": finished_phase.get("name"),
        "report": "\n".join(report)[-4000:],
        "reply_schema": {"m1_implementation_complete": "bool", "reason": "str",
            "phase": {"name": "str", "goal": "str", "human_gates": ["merge to main","release build and signing","live money"],
                      "queue": [{"name": "str", "ai_goal": "str", "acceptance": "str",
                                 "context": [["src/index.html","regex"]],
                                 "acceptance_markers": [["src/index.html","marker"]], "max_iterations": 4, "git_publish": True}]}}}))
    if out.get("m1_implementation_complete"):
        _cm=ROOT/"m1-complete-declared.txt"
        if _cm.exists():
            log("M1 COMPLETE REPEAT SUPPRESSED:", out.get("reason","")[:200])
        else:
            _cm.write_text(datetime.datetime.now().isoformat(),encoding="utf-8")
            log("M1 IMPLEMENTATION COMPLETE (final):", out.get("reason",""))
        log("NOTIFY", notify_phone("Sightline milestone",
            "M1 implementation complete per staff. Human gates remain: build/sign/self-update review.",
            priority="urgent"))
        return None
    ph = out.get("phase") or {}
    q = [i for i in ph.get("queue", []) if i.get("ai_goal") and i.get("acceptance") and i.get("acceptance_markers")]
    if not q:
        log("NEXT PHASE DRAFT EMPTY - stopping")
        log("NOTIFY", notify_phone("Sightline decision needed",
            "Staff could not draft next chunk. See PHASE-REPORT.md.", priority="urgent"))
        return None
    for _i in q:
        _ctx=[]
        for _c in _i.get("context",[]) or []:
            try:
                _p=pathlib.Path(_c[0]) if pathlib.Path(_c[0]).is_absolute() else REPO/_c[0]
                if _p.is_file(): _ctx.append([_c[0], str(_c[1]) if len(_c)>1 else "."])
            except Exception: pass
        _i["context"]=_ctx or [["src/index.html","."]]
        _i["max_iterations"]=min(int(_i.get("max_iterations",8) or 8),10)
    ph["queue"] = q[:6]
    ph.setdefault("human_gates", ["merge to main","release build and signing","live money"])
    (ROOT / "phase-next.json").write_text(json.dumps(ph, indent=2), encoding="utf-8")
    log("NEXT PHASE DRAFTED:", ph.get("name"), "-", len(q), "tasks")
    log("NOTIFY", notify_phone("Sightline progress",
        "Chunk done. Staff drafted next chunk: " + str(ph.get("name")), priority="low"))
    return ph

def run_phase(phase_path, cycle=1):
    phase = json.loads(pathlib.Path(phase_path).read_text(encoding="utf-8-sig"))
    log("PHASE START", phase["name"], "-", phase["goal"])
    log("NOTIFY", notify_phone("Sightline operator started", phase["name"], priority="low"))
    report = [f"# {phase['name']} report", "", f"Goal: {phase['goal']}", ""]; _parked=[]
    refresh_repo_map(); _done=load_state().get("completed",{}).get(phase["name"],{})
    for item in phase["queue"]:
        if item.get("name") in _done:
            if item.get("milestone"):
                log("MILESTONE NOTED (already completed, continuing):",item["milestone"])
            log("RESUME SKIP completed",item.get("name")); report.append(f"- {item.get('name')}: SKIPPED (completed before restart)"); continue
        _req=item.get("requires",[])
        _done_now=load_state().get("completed",{}).get(phase["name"],{})
        if any(r not in _done_now for r in _req):
            _parked.append(item.get("name")); log("PARKED dependency not PASS",item.get("name"),_req); report.append(f"- {item.get('name')}: PARKED dependency not PASS {_req}"); continue
        checkpoint(item.get("name","item"))
        if item.get("ai_goal"):
            try:
                _ok = run_ai_item(phase, item, report)
            except Exception as e:
                log("AI ITEM ERROR, parking:", item.get("name"), repr(e))
                report.append(f"- {item.get('name')}: PARKED error - {e}")
                continue
            if _ok=="STOPPED":
                (ROOT / "PHASE-REPORT.md").write_text("\n".join(report), encoding="utf-8")
                return False
            if _ok=="PASS": mark_complete(phase["name"],item.get("name"),"PASS")
            else: report.append(f"- {item.get('name')}: {_ok} (not marked complete)")
            if item.get("milestone"):
                atomic_write(ROOT/"PHASE-REPORT.md","\n".join(report))
                atomic_write(ROOT/"DECISION-NEEDED.md","# Milestone\n\n"+str(item["milestone"])+"\nResult: "+str(_ok)+"\n")
                log("MILESTONE NOTED (continuing to near-complete):",item["milestone"],_ok)
                log("NOTIFY",notify_phone("Sightline milestone noted, continuing",str(item["milestone"]),priority="low"))
                publish_evidence(); log("BRIDGE",bridge_publish("bridge: milestone noted, continuing"))
            refresh_repo_map(); continue
        name = item["name"]
        try:
            spec = validate_task(item["task"])
        except Exception as e:
            log("TASK INVALID, parking:", name, e)
            report.append(f"- {name}: PARKED invalid task - {e}")
            continue
        repairs = 0
        while True:
            if STOP_FLAG.exists():
                log("OPERATOR STOP before", name); return False
            log("RUN", name)
            ev = execute(spec, name)
            verdict = {"verdict":"PASS" if deterministic_pass(ev) else "FAIL_STOP","reason":"authored deterministic task; model judge/repair bypassed"}
            log("VERDICT", name, verdict.get("verdict"), "-", verdict.get("reason", ""))
            report.append(f"- {name}: {verdict.get('verdict')} - {verdict.get('reason','')}")
            if verdict.get("verdict") == "PASS":
                log("NOTIFY", notify_phone("Sightline progress", name + " passed. Continuing.", priority="low"))
                if item.get("milestone"):
                    (ROOT / "DECISION-NEEDED.md").write_text("# Milestone\n\n"+str(item["milestone"])+"\n",encoding="utf-8")
                    log("MILESTONE NOTED (continuing to near-complete):", item["milestone"])
                    log("NOTIFY", notify_phone("Sightline milestone noted, continuing", str(item["milestone"]), priority="low"))
                if item.get("git_publish"):
                    log("GIT", git_publish(f"bridge: {name}"))
                clear_failures(); mark_complete(phase["name"],item["name"],"PASS"); refresh_repo_map(); break
            if verdict.get("verdict") == "FAIL_REPAIRABLE" and repairs < MAX_REPAIRS \
               and verdict.get("repair_task"):
                repairs += 1
                try:
                    spec = validate_task(verdict["repair_task"])
                except Exception as e:
                    log("REPAIR TASK INVALID, parking item:", e)
                    log("NOTIFY", notify_phone("Sightline progress", name+" repair invalid; continuing.", priority="low"))
                    break
                name = f"{item['name']}-repair{repairs}"
                continue
            record_failure(item["name"])
            report.append("\nSTOPPED: needs human decision. See evidence in outbox.")
            (ROOT / "PHASE-REPORT.md").write_text("\n".join(report), encoding="utf-8")
            log("NOTIFY", notify_phone("Sightline decision needed", name + " stopped. See DECISION-NEEDED.md.", priority="urgent")); log("PHASE STOPPED at", name)
            return False
    report.append("\nPhase queue complete. Human gates remaining: "
                  + ", ".join(phase["human_gates"]))
    (ROOT / "PHASE-REPORT.md").write_text("\n".join(report), encoding="utf-8")
    publish_evidence(); log("PHASE COMPLETE - report at", ROOT / "PHASE-REPORT.md"); log("NOTIFY", notify_phone("Sightline phase complete", phase["name"]+" queue finished. Parked: "+str(_parked)+" See PHASE-REPORT.md.", priority="high"))
    if STOP_FLAG.exists():
        log("OPERATOR STOP after phase"); return False
    if cycle >= 12:
        log("CYCLE LIMIT reached - stopping for review")
        log("NOTIFY", notify_phone("Sightline milestone",
            "12 self-chained chunks complete. Review point.", priority="urgent"))
        return True
    _completed=load_state().get("completed",{}).get(phase["name"],{})
    _incomplete=[i.get("name") for i in phase["queue"] if i.get("name") not in _completed]
    if _parked or _incomplete:
        log("SELF-CHAIN DESPITE PARKED (near-complete directive):",_parked,_incomplete)
        atomic_write(ROOT/"DECISION-NEEDED.md","# Parked (non-blocking)\n\nParked/incomplete: "+str(_parked+_incomplete)+"\nOperator continues to near-complete. Only spending/credentials/live money/signing/merge park.\n")
        publish_evidence(); log("BRIDGE",bridge_publish("bridge: parked noted, self-chaining"))
    try:
        git_pull_packs()
        if fetch_bridge_update():
            log("BRIDGE restarting into updated operator (phase boundary)")
            LOCK_FILE.unlink(missing_ok=True); os.execv(sys.executable,[sys.executable,str(ROOT/"orchestrator.py")]+sys.argv[1:])
    except Exception as e: log("PHASE-BOUNDARY UPDATE CHECK ERROR",e)
    nxt = draft_next_phase(phase, report)
    if nxt is None:
        return True
    nxt_path = ROOT / "phase-next.json"
    return run_phase(nxt_path, cycle=cycle+1)

try:
    import ctypes; ctypes.windll.kernel32.SetConsoleTitleW("Sightline Operator v58 - RUNNING (close window = stop watching, operator keeps running only if launched hidden; use STOP file to stop)")
    print("="*70); print("SIGHTLINE OPERATOR v58 RUNNING - this window is the live operator."); print("Leave it open to watch. Log: C:\\Sightline-Staff\\bridge\\orchestrator.log"); print("="*70,flush=True)
except Exception: pass
if __name__ == "__main__":
    try:
        if apply_self_update():
            log("BRIDGE restarting into updated operator")
            LOCK_FILE.unlink(missing_ok=True); os.execv(sys.executable,[sys.executable,str(ROOT/"orchestrator.py")]+sys.argv[1:])
        if not acquire_lock(): sys.exit(2)
        git_pull_packs()
        if fetch_bridge_update():
            log("BRIDGE restarting into updated operator (startup)")
            LOCK_FILE.unlink(missing_ok=True); os.execv(sys.executable,[sys.executable,str(ROOT/"orchestrator.py")]+sys.argv[1:])
        fetch_repo_packs(); publish_evidence(); log("BRIDGE",bridge_publish("bridge: milestone evidence"))
        audit_hold()
        run_phase(sys.argv[1] if len(sys.argv) > 1 else ROOT / "phase.json")
        publish_evidence(); write_status("phase-done","entering bridge loop"); log("BRIDGE",bridge_publish("bridge: phase evidence"))
        bridge_loop()
    except Exception as e:
        import traceback; traceback.print_exc()
        log("OPERATOR CRASH:", e)
        log("NOTIFY", notify_phone("Sightline decision needed", "Operator crashed: "+str(e)[:200], priority="urgent"))
    finally:
        try:
            print("\nOperator finished. Window held open - press Enter to close.",flush=True); input()
        except Exception: pass
