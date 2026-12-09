import json, os, subprocess, sys, tempfile, unittest, fcntl
from pathlib import Path
SCRIPT = str(Path(__file__).resolve().parents[1] / "safe_apply.py")


def run(root, *args, env=None):
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, SCRIPT, "--root", str(root), *args], capture_output=True, text=True, env=e)
    return r.returncode, r.stdout


class T(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        (self.d / "cases.json").write_text(json.dumps({"cases": [
            {"id": "EX-1", "status": "open"}, {"id": "EX-2", "status": "open"}]}, indent=2) + "\n")
        (self.d / "index.md").write_text("- EX-1: open (new)\n- EX-2: open (new)\n")
        self.snap = {f: (self.d / f).read_bytes() for f in ("cases.json", "index.md")}

    def same(self):
        return all((self.d / f).read_bytes() == b for f, b in self.snap.items())

    def test_dry_run_changes_nothing(self):
        rc, _ = run(self.d, "set-status", "EX-1", "closed", "--reason", "done")
        self.assertEqual(rc, 0); self.assertTrue(self.same())

    def test_apply_then_rollback_is_byte_exact(self):
        rc, _ = run(self.d, "set-status", "EX-1", "closed", "--reason", "done", "--apply")
        self.assertEqual(rc, 0); self.assertFalse(self.same())
        self.assertEqual(run(self.d, "check")[0], 0)
        rc, _ = run(self.d, "rollback", "--apply")
        self.assertEqual(rc, 0); self.assertTrue(self.same())

    def test_refusals(self):
        self.assertEqual(run(self.d, "set-status", "EX-1", "bogus", "--reason", "x")[0], 2)
        self.assertEqual(run(self.d, "set-status", "EX-1", "closed")[0], 2)
        self.assertEqual(run(self.d, "set-status", "NOPE", "closed", "--reason", "x")[0], 2)
        self.assertTrue(self.same())

    def test_failure_rolls_back(self):
        rc, _ = run(self.d, "set-status", "EX-1", "closed", "--reason", "d", "--apply",
                    env={"SAFE_APPLY_FAIL_AT": "index"})
        self.assertEqual(rc, 4); self.assertTrue(self.same())

    def test_lock_busy(self):
        fh = open(self.d / ".lock", "w"); fcntl.flock(fh, fcntl.LOCK_EX)
        self.assertEqual(run(self.d, "set-status", "EX-1", "closed", "--reason", "d", "--apply")[0], 5)
        fh.close()

    def test_rollback_refuses_after_manual_edit(self):
        run(self.d, "set-status", "EX-1", "closed", "--reason", "d", "--apply")
        (self.d / "index.md").write_text((self.d / "index.md").read_text() + "- manual\n")
        self.assertEqual(run(self.d, "rollback", "--apply")[0], 1)

    def test_nothing_to_roll_back(self):
        self.assertEqual(run(self.d, "rollback", "--apply")[0], 2)


if __name__ == "__main__":
    unittest.main()
