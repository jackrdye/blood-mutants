#!/usr/bin/env python3
"""POSIX black-box tests for the release binary. All child fixtures are finite."""
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

BINARY = Path(__file__).resolve().parents[1] / "target" / "blood-mutants"
SOURCE = "namespace demo\npub fn add_one(x: u64) -> u64 { x + 1 }\n"


def source(workers):
    return SOURCE + "".join(f"pub fn extra{i}(x: u64) -> u64 {{ x + 1 }}\n"
                            for i in range(3 if workers > 1 else 0))


def fake_blood():
    root = Path(os.environ["FIXTURE_ROOT"])
    mode = os.environ["FIXTURE_MODE"]
    baseline = Path("lib.blood").read_text() == source(int(os.environ["BLOOD_THREADS"]))
    assert os.environ["BLOOD_JOBS"] == os.environ["BLOOD_NO_VERDICT_CACHE"] == "1"
    assert sys.argv[1:] == ["test", "--fail-fast", "--timeout", "60" if baseline else "1"]
    if baseline and mode != "baseline":
        print("listed=0 picked=1 executed=1 passed=1 failed=0 skipped=0 refused=0")
        return 0
    if mode == "inner":
        print("timeout cases=1: case timed out after 1000 ms", file=sys.stderr)
        print("listed=0 picked=1 executed=1 passed=0 failed=1 skipped=0 refused=0")
        return 1
    if mode == "sibling" and Path.cwd().name == "w1":
        wait_for(lambda: list(root.glob("ready-*")))
        os.kill(os.getpid(), signal.SIGKILL)
    # Model K2's independent group, except when exercising the forced group fallback.
    stubborn = mode == "stubborn"
    leaf = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(15)"],
                            start_new_session=not stubborn and mode != "interrupt")
    pid = os.getpid()

    def shutdown(*_):
        (root / f"term-{pid}").touch()
        if not stubborn:
            leaf.terminate()
            leaf.wait(timeout=2)
            sys.exit(0)

    signal.signal(signal.SIGTERM, shutdown)
    (root / f"ready-{pid}").write_text(json.dumps([pid, leaf.pid, os.getcwd()]))
    if mode == "interrupt":
        os.kill(pid, signal.SIGKILL)
    leaf.wait()
    return 1


def wait_for(predicate, timeout=5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return
        time.sleep(.02)
    raise AssertionError("condition did not become true before deadline")


def gone(pid):
    try:
        os.kill(pid, 0)
        return False
    except ProcessLookupError:
        return True


@unittest.skipUnless(os.name == "posix", "POSIX signals required")
class Lifecycle(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / "repo"
        self.repo.mkdir()
        self.source = self.repo / "lib.blood"
        self.report = self.root / "result.json"

    def run_fixture(self, mode, sig=None, workers=1):
        self.source.write_text(source(workers))
        env = dict(os.environ, FIXTURE_ROOT=str(self.root), FIXTURE_MODE=mode,
                   BLOOD_JOBS="8", BLOOD_NO_VERDICT_CACHE="0", BLOOD_THREADS=str(workers))
        args = [BINARY, "--repo", self.repo, "--blood-bin", Path(__file__).resolve(),
                "--workers", "8", "--timeout", "1", "--fail-under", "100", "--json", self.report]
        with subprocess.Popen(args, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, start_new_session=True) as proc:
            try:
                if sig:
                    wait_for(lambda: len(list(self.root.glob("ready-*"))) >= workers or proc.poll() is not None)
                    proc.send_signal(sig)
                output, _ = proc.communicate(timeout=10)
            finally:
                if proc.poll() is None:
                    proc.kill()
        self.assertEqual(self.source.read_text(), source(workers))
        if mode == "inner":
            self.assertEqual(proc.returncode, 0, output)
            report = json.loads(self.report.read_text())
            self.assertEqual((report["killed"], report["timeouts"]), (1, 1))
            return
        self.assertEqual(proc.returncode, 2, output)
        self.assertFalse(self.report.exists(), output)
        expected = "cancelled" if sig else "outer timeout"
        if mode in ("interrupt", "sibling"):
            expected = "interrupted"
        self.assertIn(expected, output)
        ready = list(self.root.glob("ready-*"))
        self.assertEqual(len(ready), workers - (mode == "sibling"), output)
        for marker in ready:
            pid, leaf, sandbox = json.loads(marker.read_text())
            if mode != "interrupt":
                self.assertTrue((self.root / f"term-{pid}").exists(), output)
            self.assertFalse(Path(sandbox).exists())
            wait_for(lambda: gone(pid) and gone(leaf), timeout=1)

    @unittest.skipUnless(sys.platform == "darwin", "Darwin ps exposes the K2 executable path")
    def test_native_k2_cancellation(self):
        # A finite delay only in the mutant keeps the real worker observable.
        self.source.write_text(SOURCE)
        (self.repo / "package.blood").write_text(
            'Package { name: "demo", version: "0.1.0", caps: [] }\n')
        (self.repo / "lib_tests.blood").write_text("""namespace demo
test "finite mutant" {
    if add_one(1) == 3 {
        let start = std.perf.now_ns()
        while std.perf.now_ns() - start < 4_000_000_000 {}
    }
    assert true
}
""")
        args = [BINARY, "--repo", self.repo, "--engine", "native", "--workers", "1",
                "--blood-bin", shutil.which("blood") or "blood", "--json", self.report]
        with subprocess.Popen(args, env=dict(os.environ, BLOOD_TEST_COHORT="1"),
                              start_new_session=True, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True) as proc:
            try:
                launcher, worker = self.find_worker(proc)
                proc.terminate()
                output, _ = proc.communicate(timeout=3)
                self.assertEqual(proc.returncode, 2, output)
                self.assertIn("cancelled", output)
                self.assertFalse(self.report.exists())
                self.assertTrue(gone(launcher) and gone(worker), output)
            finally:
                if proc.poll() is None:
                    proc.kill()

    def find_worker(self, proc):
        deadline = time.monotonic() + 20
        while proc.poll() is None and time.monotonic() < deadline:
            lines = subprocess.check_output(
                ["ps", "-A", "-o", "pid=,ppid=,comm="], text=True).splitlines()
            rows = {int(pid): (int(parent), name)
                    for pid, parent, name in (line.split(None, 2) for line in lines)}
            for pid, (parent, name) in rows.items():
                if "/k2-tests/" in name and parent in rows and rows[parent][0] == proc.pid:
                    time.sleep(.25)  # Ignore the short-lived passing baseline.
                    if not gone(pid):
                        return parent, pid
            time.sleep(.05)
        self.fail("No live K2 worker observed under the test launcher")

    def test_outer_timeout(self):
        self.run_fixture("outer")

    def test_inner_timeout_counts(self):
        self.run_fixture("inner")

    def test_sigint_during_baseline(self):
        self.run_fixture("baseline", signal.SIGINT)

    def test_sigterm_during_mutation(self):
        self.run_fixture("cancel", signal.SIGTERM)

    def test_worker_limit_and_shared_cancellation(self):
        self.run_fixture("cancel", signal.SIGTERM, workers=2)

    def test_launcher_failure_cancels_sibling(self):
        self.run_fixture("sibling", workers=2)

    def test_unresponsive_process_group(self):
        self.run_fixture("stubborn", signal.SIGHUP)

    def test_launcher_killed(self):
        self.run_fixture("interrupt")


if __name__ == "__main__":
    if sys.argv[1:2] == ["test"] and "FIXTURE_ROOT" in os.environ:
        sys.exit(fake_blood())
    unittest.main(verbosity=2)
