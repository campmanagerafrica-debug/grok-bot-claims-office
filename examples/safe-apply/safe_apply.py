#!/usr/bin/env python3
"""Generic reference sketch of the "safe apply" pattern used by the production case tool.

This is NOT the production tool. It shows the pattern on a toy dataset (cases.json + index.md):

  safe_apply.py set-status CASE_ID STATUS --reason "..." [--apply]
  safe_apply.py rollback [--apply]
  safe_apply.py check

Properties:
  * dry-run by default: the plan is computed and a diff is printed; nothing is written
  * --apply recomputes the plan from scratch, re-checks the SHA-256 of every input, then commits
  * lock file: a second concurrent operation exits with code 5
  * every commit writes a journal (originals are kept), any failure rolls everything back (code 4)
  * rollback restores the last applied operation and refuses if a file was edited by hand since
Exit codes: 0 clean/applied, 3 warnings, 1 STOP (would create inconsistency), 2 refusal, 4 commit failed
and rolled back, 5 busy.
"""
import argparse, difflib, fcntl, hashlib, json, os, shutil, sys, time
from pathlib import Path

ALLOWED = ("open", "waiting", "closed")
OK, STOP, REFUSE, WARN, FAILED, BUSY = 0, 1, 2, 3, 4, 5


class Refuse(Exception):
    pass


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def paths(root: Path):
    return {"cases": root / "cases.json", "index": root / "index.md"}


def plan(root: Path, case_id: str, status: str, reason: str):
    if status not in ALLOWED:
        raise Refuse(f"status must be one of {ALLOWED}")
    if not reason.strip():
        raise Refuse("--reason is required")
    p = paths(root)
    old = {k: v.read_bytes() for k, v in p.items()}
    data = json.loads(old["cases"])
    rows = [c for c in data["cases"] if c["id"] == case_id]
    if not rows:
        raise Refuse(f"case {case_id} not found")
    rows[0]["status"] = status
    new_cases = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()
    lines = old["index"].decode().splitlines()
    out, seen = [], False
    for ln in lines:
        if ln.startswith(f"- {case_id}:"):
            ln, seen = f"- {case_id}: {status} ({reason})", True
        out.append(ln)
    if not seen:
        out.append(f"- {case_id}: {status} ({reason})")
    new = {"cases": new_cases, "index": ("\n".join(out) + "\n").encode()}
    return old, new


def check(root: Path):
    """Cross-check: every case in cases.json has exactly one index line with the same status."""
    p = paths(root)
    data = json.loads(p["cases"].read_text())
    idx = [l for l in p["index"].read_text().splitlines() if l.startswith("- ")]
    problems = []
    for c in data["cases"]:
        hits = [l for l in idx if l.startswith(f"- {c['id']}:")]
        if len(hits) != 1:
            problems.append(f"{c['id']}: {len(hits)} index lines")
        elif f": {c['status']} " not in hits[0] + " ":
            problems.append(f"{c['id']}: index status differs")
    return problems


def show_diff(old, new):
    for k in old:
        for l in difflib.unified_diff(old[k].decode().splitlines(), new[k].decode().splitlines(),
                                      f"{k} (before)", f"{k} (after)", lineterm=""):
            print(l)


def commit(root: Path, old, new, op_dir: Path):
    p = paths(root)
    op_dir.mkdir(parents=True)
    journal = {"files": {}}
    for k, path in p.items():
        shutil.copy2(path, op_dir / f"{k}.orig")
        journal["files"][k] = {"before": sha(old[k]), "after": sha(new[k]), "path": str(path)}
    (op_dir / "journal.json").write_text(json.dumps(journal))
    done = []
    try:
        for k, path in p.items():
            if os.environ.get("SAFE_APPLY_FAIL_AT") == k:      # failure injection for tests
                raise RuntimeError(f"injected failure at {k}")
            tmp = path.with_suffix(path.suffix + ".tmp")
            tmp.write_bytes(new[k])
            os.replace(tmp, path)
            done.append(k)
    except Exception as e:
        for k in done:
            shutil.copy2(op_dir / f"{k}.orig", p[k])
        (op_dir / "status").write_text("failed_rolled_back")
        raise RuntimeError(str(e))
    (op_dir / "status").write_text("applied")


def last_applied(state: Path):
    ops = sorted(d for d in state.glob("*") if (d / "status").exists())
    return ops[-1] if ops and (ops[-1] / "status").read_text() == "applied" else None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("set-status"); s.add_argument("case"); s.add_argument("status")
    s.add_argument("--reason", default=""); s.add_argument("--apply", action="store_true")
    r = sub.add_parser("rollback"); r.add_argument("--apply", action="store_true")
    sub.add_parser("check")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    state = root / "state"; state.mkdir(exist_ok=True)
    lock = open(root / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("BUSY: another operation holds the lock"); return BUSY
    try:
        if a.cmd == "check":
            probs = check(root); print("\n".join(probs) or "consistent"); return STOP if probs else OK
        if a.cmd == "set-status":
            old, new = plan(root, a.case, a.status, a.reason)
            before = check(root)
            show_diff(old, new)
            if not a.apply:
                print("DRY RUN: nothing written"); return OK
            old2, new2 = plan(root, a.case, a.status, a.reason)        # recompute from scratch
            if {k: sha(v) for k, v in old2.items()} != {k: sha(v) for k, v in old.items()}:
                print("REFUSED: inputs changed since the plan"); return REFUSE
            if sha(paths(root)["cases"].read_bytes()) != sha(old["cases"]):
                print("REFUSED: SHA re-check failed"); return REFUSE
            op = state / (time.strftime("%Y%m%dT%H%M%S") + f"_{a.case}")
            commit(root, old, new, op)
            after = check(root)
            if len(after) > len(before):
                print("STOP: operation added inconsistencies; rolling back")
                for k, path in paths(root).items():
                    shutil.copy2(op / f"{k}.orig", path)
                (op / "status").write_text("rolled_back"); return STOP
            print(f"APPLIED: {op.name}"); return OK
        if a.cmd == "rollback":
            op = last_applied(state)
            if not op:
                print("REFUSED: nothing to roll back"); return REFUSE
            j = json.loads((op / "journal.json").read_text())
            for k, meta in j["files"].items():
                if sha(Path(meta["path"]).read_bytes()) != meta["after"]:
                    print(f"REFUSED: {k} was edited by hand after the operation"); return STOP
            if not a.apply:
                print(f"DRY RUN: would restore {op.name}"); return OK
            for k, meta in j["files"].items():
                shutil.copy2(op / f"{k}.orig", meta["path"])
            (op / "status").write_text("rolled_back"); print("ROLLED BACK"); return OK
    except Refuse as e:
        print(f"REFUSED: {e}"); return REFUSE
    except RuntimeError as e:
        print(f"FAILED, everything restored: {e}"); return FAILED
    finally:
        lock.close()


if __name__ == "__main__":
    sys.exit(main())
