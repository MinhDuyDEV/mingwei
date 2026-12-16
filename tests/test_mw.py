"""tools/mw against fixtures that must fail each check first (docs/system-design.md §17.1)."""

import concurrent.futures
import datetime
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
MW = KIT / "tools" / "mw"
GATE_FULL = "python3 -m unittest discover -s tests"
CALC = "def add(a, b):\n    return a + b\n"
TEST = textwrap.dedent("""\
    import unittest
    from calc import add


    class T(unittest.TestCase):
        def test_add(self):
            self.assertEqual(add(2, 3), 5)
    """)
PACKAGE_TEST = TEST.replace("from calc import add", "from operator import add")
MUL_CALC = CALC + "\n\ndef mul(a, b):\n    return a * b\n"
MUL_TEST = TEST.replace("from calc import add", "from calc import add, mul") + \
    "\n    def test_mul(self):\n        self.assertEqual(mul(2, 3), 6)\n"


class Sandbox:
    """A HOME, a ~/.mingwei and git repositories of their own."""

    def __init__(self):
        self.root = Path(tempfile.mkdtemp(prefix="mw-test-")).resolve()
        self.home = self.root / "home"
        self.home.mkdir()
        self.mwh = self.home / ".mingwei"
        self.env = dict(os.environ, HOME=str(self.home), MW_HOME=str(self.mwh), GIT_CONFIG_NOSYSTEM="1",
                        GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                        GIT_COMMITTER_EMAIL="t@t", PYTHONDONTWRITEBYTECODE="1")
        self.env.pop("PASEO_AGENT_ID", None)
        self.env.pop("MW_ROLE", None)

    def close(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def git(self, cwd, *args):
        r = subprocess.run(["git", "-C", str(cwd), *args], env=self.env, capture_output=True, text=True)
        if r.returncode != 0:
            raise AssertionError(f"git {' '.join(args)}: {r.stderr}")
        return r.stdout.strip()

    def write(self, base, files):
        for path, text in files.items():
            (Path(base) / path).parent.mkdir(parents=True, exist_ok=True)
            (Path(base) / path).write_text(text)

    def commit(self, cwd, files=None, msg="change", rm=()):
        self.write(cwd, files or {})
        for p in rm:
            self.git(cwd, "rm", "-q", p)
        self.git(cwd, "add", "-A")
        self.git(cwd, "commit", "-qm", msg)
        return self.git(cwd, "rev-parse", "HEAD")

    def repo(self, name="app", files=None, conf=None):
        d = self.root / name
        d.mkdir()
        self.git(d, "init", "-q", "-b", "main")
        c = {"repo_id": name, "base": "main", "gate": {"quick": "python3 -c pass", "full": GATE_FULL}}
        c.update(conf or {})
        self.commit(d, {".mingwei.json": json.dumps(c, indent=1) + "\n", ".gitignore": "__pycache__/\n",
                        **(files or {})}, "init")
        return d

    def mw(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(MW), *map(str, args)], cwd=str(cwd or self.root), env=self.env,
                              capture_output=True, text=True)


def last_path(out):
    return out.stdout.strip().splitlines()[-1].split(" ", 1)[1]


def review_id(request):
    return "Request-SHA256: " + hashlib.sha256(request.read_bytes()).hexdigest()


class Case(unittest.TestCase):
    def setUp(self):
        self.s = Sandbox()

    def tearDown(self):
        self.s.close()

    def ok(self, out, code=0):
        self.assertEqual(out.returncode, code, out.stdout + out.stderr)
        return out


class Verify(Case):
    def setUp(self):
        super().setUp()
        self.r = self.s.repo(files={"ok.py": "print('ok')\n"})

    def verify(self, *args, cwd=None):
        return self.s.mw("verify", *args, cwd=cwd or self.r)

    def test_verdicts_and_exit_codes(self):
        ok = self.ok(self.verify("--", "python3", "ok.py"))
        r = json.loads(Path(last_path(ok)).read_text())
        head = self.s.git(self.r, "rev-parse", "HEAD")
        self.assertEqual((r["verdict"], r["clean"], r["repo"], r["head"]), ("PASS", True, "app", head))
        self.assertTrue(last_path(ok).startswith(str(self.s.mwh / "repos" / "app" / "receipts" / head)))
        self.assertTrue(self.ok(self.verify("--", "python3", "-c", "import sys; sys.exit(4)"), 1).stdout
                        .splitlines()[-1].startswith("FAIL "))
        self.assertIn("BLOCKED", self.ok(self.verify("--", "no-such-command-mw"), 3).stdout)
        stale = self.ok(self.verify("--", "python3", "-c", "open('ok.py', 'a').write('#')"), 1)
        self.assertTrue(stale.stdout.splitlines()[-1].startswith("STALE "))

    def test_recheck_refuses_wrong_head_dirty_tree_changed_log_and_artifact(self):
        art = self.s.root / "shot.txt"
        ok = self.ok(self.verify("--artifact", art, "--", "python3", "-c", f"open({str(art)!r}, 'w').write('x')"))
        receipt, head = last_path(ok), self.s.git(self.r, "rev-parse", "HEAD")
        self.ok(self.s.mw("recheck", receipt, "--head", head, cwd=self.r))
        later = self.s.commit(self.r, {"x.txt": "1"})
        self.assertIn("not on", self.ok(self.s.mw("recheck", receipt, "--head", later, cwd=self.r), 1).stdout)
        (self.r / "wip.txt").write_text("dirty")
        dirty = last_path(self.ok(self.verify("--", "python3", "ok.py")))
        self.assertIn("uncommitted", self.ok(self.s.mw("recheck", dirty, "--head", later, cwd=self.r), 1).stdout)
        (self.r / "wip.txt").unlink()
        r = json.loads(Path(receipt).read_text())
        Path(r["artifacts"][0]["path"]).write_text("forged")
        self.assertIn("artifact", self.ok(self.s.mw("recheck", receipt, "--head", head, cwd=self.r), 1).stdout)
        Path(r["log"]).write_text("forged")
        self.assertIn("log", self.ok(self.s.mw("recheck", receipt, "--head", head, cwd=self.r), 1).stdout)

    def test_rerun_catches_a_hand_written_receipt(self):
        ok = self.ok(self.verify("--", "python3", "ok.py"))
        r = json.loads(Path(last_path(ok)).read_text())
        r["argv"] = ["python3", "-c", "import sys; sys.exit(1)"]
        forged = Path(last_path(ok)).with_name("forged.json")
        forged.write_text(json.dumps(r))
        head = self.s.git(self.r, "rev-parse", "HEAD")
        self.ok(self.s.mw("recheck", forged, "--head", head, cwd=self.r))
        out = self.ok(self.s.mw("recheck", forged, "--head", head, "--rerun", cwd=self.r), 1)
        self.assertIn("RERUN FAIL", out.stdout)

    def test_rerun_refuses_a_swapped_gate(self):
        ok = self.ok(self.verify("--gate", "quick"))
        r = json.loads(Path(last_path(ok)).read_text())
        r["gate"]["name"] = "full"
        swapped = Path(last_path(ok)).with_name("swapped.json")
        swapped.write_text(json.dumps(r))
        out = self.ok(self.s.mw("recheck", swapped, "--head", "HEAD", "--rerun", cwd=self.r), 1)
        self.assertIn("swapped", out.stdout)

    def test_gate_is_read_at_base_not_at_the_candidate(self):
        r = self.s.repo("strict", conf={"gate": {"quick": "python3 -c 'import sys; sys.exit(1)'"}})
        base = self.s.git(r, "rev-parse", "HEAD")
        self.s.git(r, "switch", "-q", "-c", "cand")
        self.s.commit(r, {".mingwei.json": json.dumps({"repo_id": "strict", "base": "main",
                                                       "gate": {"quick": "python3 -c pass"}})})
        for args in (["--gate", "quick", "--base", base], ["--gate", "quick"]):
            out = self.ok(self.s.mw("verify", *args, cwd=r), 1)
            rec = json.loads(Path(last_path(out)).read_text())
            self.assertEqual((rec["gate"]["base"], rec["argv"][-1]), (base, "import sys; sys.exit(1)"))

    def test_a_gate_with_shell_operators_is_refused_until_wrapped_in_sh(self):
        r = self.s.repo("chain", conf={"gate": {"quick": "python3 -c pass && python3 -c pass"}})
        out = self.ok(self.s.mw("verify", "--gate", "quick", "--base", "HEAD", cwd=r), 2)
        self.assertIn("sh -c", out.stderr + out.stdout)
        self.assertFalse((self.s.mwh / "repos" / "chain" / "receipts").exists())
        self.s.commit(r, {".mingwei.json": json.dumps({"repo_id": "chain", "base": "main", "gate": {
            "quick": "sh -c 'python3 -c pass && python3 -c pass'"}})})
        self.ok(self.s.mw("verify", "--gate", "quick", "--base", "HEAD", cwd=r))

    def test_bad_preflight_cannot_fall_through_to_the_main_command(self):
        for doctor in ("", "make 'doctor"):
            self.ok(self.verify("--pre", doctor, "--", "python3", "-c", "open('ran', 'w')"), 2)
        self.assertFalse((self.r / "ran").exists())

    def test_pre_failing_blocks_and_the_check_never_runs(self):
        marker = self.s.root / "ran"
        out = self.ok(self.verify("--pre", "python3 -c 'import sys; sys.exit(2)'", "--", "python3", "-c",
                                  f"open({str(marker)!r}, 'w')"), 3)
        self.assertIn("BLOCKED", out.stdout)
        self.assertFalse(marker.exists())

    def test_fails_at(self):
        r = self.s.repo("lib", files={"lib.py": "def f():\n    return 1\n", "tests/__init__.py": "",
                                      "tests/test_lib.py": "import unittest\nfrom lib import f\n\n\nclass T(unittest.TestCase):"
                                                           "\n    def test_f(self):\n        self.assertEqual(f(), 1)\n"})
        base = self.s.git(r, "rev-parse", "HEAD")
        argv = ["--fails-at", base, "--", "python3", "-m", "unittest", "discover", "-s", "tests"]
        self.s.commit(r, {"lib.py": "def f():\n    # tidy\n    return 1\n"})
        out = self.ok(self.s.mw("verify", *argv, cwd=r), 1)
        self.assertIn("passes on", out.stdout)
        self.s.commit(r, {"newmod.py": "X = 1\n", "tests/test_new.py": "import unittest\nimport newmod\n\n\n"
                          "class N(unittest.TestCase):\n    def test_x(self):\n        self.assertEqual(newmod.X, 1)\n"})
        self.assertIn("setup", self.ok(self.s.mw("verify", *argv, cwd=r), 3).stdout)
        self.s.commit(r, {"lib.py": "def f():\n    return 2\n",
                          "tests/test_lib.py": "import unittest\nfrom lib import f\n\n\nclass T(unittest.TestCase):\n"
                                               "    def test_f(self):\n        self.assertEqual(f(), 2)\n"},
                      rm=["tests/test_new.py", "newmod.py"])
        self.ok(self.s.mw("verify", *argv, cwd=r))

    def test_base_import_error_and_unexplained_exit_do_not_prove_a_fix(self):
        base = self.s.commit(self.r, {"helper.py": "X = 1\n"})
        self.s.commit(self.r, {"helper.py": "X = 1\nEXPECTED = 2\n",
                               "tests/test_calc.py": "import unittest\nfrom helper import EXPECTED\n"
                               "class T(unittest.TestCase):\n    def test_add(self): self.assertEqual(1 + 1, EXPECTED)\n"})
        check = ["--fails-at", base]
        self.ok(self.verify(*check, "--", *shlex.split(GATE_FULL)), 3)
        self.ok(self.verify(*check, "--input", "helper.py", "--", *shlex.split(GATE_FULL)), 1)
        self.ok(self.verify(*check, "--", "python3", "-c", "import helper; exit(0 if hasattr(helper,'EXPECTED') else 7)"), 3)

    def test_fails_at_reports_assertions_not_the_identity_of_the_bug(self):
        cases = [("return a+b", 0, "behaviour"), ('assert a>5, "other invariant"', 0, "behaviour"),
                 ("import missing_test_library", 3, "setup"), ("return a*b", 1, "passes"),
                 ("raise SystemExit(7)", 3, "blocked")]
        for body, code, outcome in cases:
            with self.subTest(body=body):
                base = self.s.commit(self.r, {"calc.py": CALC + f"\ndef mul(a,b): {body}\n"})
                self.s.commit(self.r, {"calc.py": MUL_CALC, "tests/test_calc.py": MUL_TEST})
                out = self.ok(self.verify("--fails-at", base, "--", *shlex.split(GATE_FULL)), code)
                run = json.loads(Path(last_path(out)).read_text())["fails_at"]
                self.assertEqual((run["base"], run["outcome"]), (base, outcome))
                if outcome == "behaviour":
                    self.assertIn(run["log"], out.stdout)  # the reviewer needs the actual assertion

    def test_an_artifact_must_be_an_output_or_an_explicit_attachment(self):
        report = self.s.root / "report.txt"
        report.write_text("old")
        args = ["--artifact", report]
        self.ok(self.verify(*args, "--", "python3", "ok.py"), 3)
        self.assertEqual(report.read_text(), "old")
        attached = self.ok(self.verify(*args, "--input", report, "--", "python3", "ok.py"))
        self.assertEqual(json.loads(Path(last_path(attached)).read_text())["artifacts"][0]["source"], "input")
        fresh = self.ok(self.verify(*args, "--", "python3", "-c", f"open({str(report)!r}, 'w').write('new')"))
        output = json.loads(Path(last_path(fresh)).read_text())["artifacts"][0]
        self.assertEqual(output["source"], "output")
        self.assertEqual(Path(output["path"]).read_text(), "new")

    def test_a_script_outside_the_repository_is_bound_as_an_input(self):
        script = self.s.home / "checks" / "probe.py"
        self.s.write(self.s.home, {"checks/probe.py": "print('probe')\n"})
        ok = self.ok(self.verify("--", "python3", str(script)))
        self.assertEqual(json.loads(Path(last_path(ok)).read_text())["found_inputs"], [str(script)])
        script.write_text("print('changed')\n")
        out = self.ok(self.s.mw("recheck", last_path(ok), "--head", "HEAD", cwd=self.r), 1)
        self.assertIn("an input changed", out.stdout)

    def test_an_identical_pass_is_reused_but_runtime_pre_and_again_run(self):
        first = last_path(self.ok(self.verify("--", "python3", "ok.py")))
        again = self.ok(self.verify("--", "python3", "ok.py"))
        self.assertIn("reused", again.stdout)
        self.assertEqual(last_path(again), first)
        for extra in (["--kind", "runtime"], ["--pre", "python3 -c pass"], ["--again", "flake count"]):
            out = self.ok(self.verify(*extra, "--", "python3", "ok.py"))
            self.assertNotEqual(last_path(out), first, extra)

    def test_cache_cannot_attribute_another_agents_check_to_the_caller(self):
        self.s.env["PASEO_AGENT_ID"] = "lead"
        first = last_path(self.ok(self.verify("--", "python3", "ok.py")))
        self.s.env["PASEO_AGENT_ID"] = "peer"
        second = last_path(self.ok(self.verify("--", "python3", "ok.py")))
        self.assertNotEqual(first, second)
        self.assertEqual(json.loads(Path(second).read_text())["by"], "peer")

    def test_inputs_must_be_files_not_directory_markers(self):
        data = self.s.root / "data"
        self.s.write(data, {"amount": "5"})
        self.ok(self.verify("--input", data, "--", "python3", "ok.py"), 2)
        proof = last_path(self.ok(self.verify("--input", data / "amount", "--", "python3", "ok.py")))
        self.s.write(data, {"amount": "6"})
        self.ok(self.s.mw("recheck", proof, "--head", "HEAD", cwd=self.r), 1)

    def test_concurrent_checks_keep_separate_logs_and_receipts(self):
        other = self.s.root / "worker"
        self.s.git(self.r, "worktree", "add", "-q", "-b", "worker", str(other))
        self.ok(self.s.mw("status", cwd=self.r))

        def run(wt):
            out = self.verify("--again", "parallel", "--", "python3", "-c",
                              "import os,time; print(os.getcwd()); time.sleep(0.4)", cwd=wt)
            return Path(last_path(self.ok(out)))

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            paths = list(pool.map(run, (self.r, other)))
        self.assertNotEqual(*paths)
        for wt, path in zip((self.r, other), paths):
            r = json.loads(path.read_text())
            self.assertEqual(Path(r["log"]).read_text().strip(), str(wt))
            self.ok(self.s.mw("recheck", path, "--head", "HEAD", cwd=wt))

    def test_with_a_repository_that_changes_during_the_run_is_stale(self):
        other = self.s.repo("other", files={"api.txt": "v1\n"})
        out = self.ok(self.verify("--with", other, "--", "python3", "-c",
                                  f"open({str(other / 'api.txt')!r}, 'w').write('v2')"), 1)
        self.assertTrue(out.stdout.splitlines()[-1].startswith("STALE "))


class Methods(Case):
    def test_router_limits_roles_and_does_not_register_or_run_the_repo(self):
        r = self.s.repo(files={"Makefile": "all:\n\ttouch ran\n"})
        self.s.env["MW_ROLE"] = "lead"
        guide = self.ok(self.s.mw("method", "bug-fix", cwd=r)).stdout
        self.assertEqual(guide, self.ok(self.s.mw("method", "bugfix", cwd=r)).stdout)
        self.assertIn("fix-root-causes", guide)
        self.assertNotIn("model-the-domain", guide)
        self.ok(self.s.mw("method", "autopilot-full", cwd=r), 3)
        self.ok(self.s.mw("method", "../mw-recover", cwd=r), 2)
        self.s.env["MW_ROLE"] = "scout"
        self.ok(self.s.mw("method", "investigation", cwd=r))
        self.ok(self.s.mw("method", "runtime", cwd=r), 3)
        self.ok(self.s.mw("method", "formal", cwd=r), 3)
        self.s.env["MW_ROLE"] = "unknown"
        self.ok(self.s.mw("method", "feature", cwd=r), 3)
        self.assertFalse(self.s.mwh.exists())
        self.assertEqual(self.s.git(r, "status", "--porcelain"), "")

    def test_optional_depth_obeys_role_and_does_not_expand_default_guides(self):
        self.s.env["MW_ROLE"] = "lead"
        short = self.ok(self.s.mw("method", "feature")).stdout
        deep = self.ok(self.s.mw("method", "feature", "--deep")).stdout
        self.assertTrue(deep.startswith(short))
        self.assertIn((KIT / "skills/mw-method/references/staffing.md").read_text().strip(), deep)
        self.s.env["MW_ROLE"] = "scout"
        self.ok(self.s.mw("method", "feature", "--deep"), 3)
        self.ok(self.s.mw("method", "--deep"), 2)

    def test_feature_inventory_and_draft_are_scoped_to_the_committed_journey(self):
        path = "docs/verification/features/checkout.md"
        r = self.s.repo(files={"docs/verification.md": "guide", path: "untrusted body"})
        self.s.write(r, {"docs/verification/features/refund.md": "local"})
        self.assertIn(path, self.ok(self.s.mw("verify-plan", cwd=r)).stdout)
        self.ok(self.s.mw("verify-plan", "--draft-feature", "checkout", cwd=r), 3)
        self.ok(self.s.mw("verify-plan", "--draft-feature", "../checkout", cwd=r), 2)
        draft = self.ok(self.s.mw("verify-plan", "--draft-feature", "refund", cwd=r)).stdout
        self.assertIn("docs/verification/features/refund.md", draft)
        self.assertNotIn("untrusted body", draft)
        self.assertEqual((r / "docs/verification/features/refund.md").read_text(), "local")
        self.s.env["MW_ROLE"] = "reviewer"
        self.ok(self.s.mw("verify-plan", "--draft-feature", "refund", cwd=r), 3)

    def test_plan_before_adoption_is_read_only_and_uses_the_requested_tree(self):
        r = self.s.root / "new"
        r.mkdir()
        self.s.git(r, "init", "-q", "-b", "main")
        base = self.s.commit(r, {"Makefile": "test:\n\ttouch ran\n", "tests/test_app.py": "",
                                 "e2e/checkout.spec.ts": "", "spec/Flow.qnt": "", "spec/Flow.tla": "",
                                 "src/app.py": "", "docs/note.md": ""})
        self.s.commit(r, {"docs/verification.md": "project notes\n"}, rm=["spec/Flow.tla"])
        self.s.write(r, {"untracked.lean": "", "docs/verification.md": "dirty notes\n"})
        dirty = self.s.git(r, "status", "--porcelain")
        before = self.ok(self.s.mw("verify-plan", "--at", base, cwd=r / "src")).stdout
        for item in (base, "spec/Flow.tla", "spec/Flow.qnt", "e2e/checkout.spec.ts", "tests/test_app.py", "Makefile"):
            self.assertIn(item, before)
        self.assertNotIn("docs/verification.md", before)
        now = self.ok(self.s.mw("verify-plan", cwd=r)).stdout
        self.assertIn("docs/verification.md", now)
        self.assertNotIn("untracked.lean", now)
        self.assertNotIn("spec/Flow.tla", now)
        self.ok(self.s.mw("verify-plan", "--draft", "verify", cwd=r), 3)
        self.ok(self.s.mw("verify-plan", "--at", "missing", cwd=r), 2)
        formal = self.ok(self.s.mw("verify-plan", "--draft", "formal", "--at", base, cwd=r)).stdout
        self.assertIn(base, formal)
        self.assertIn("spec/Flow.qnt", formal)
        self.assertEqual(self.s.git(r, "status", "--porcelain"), dirty)
        self.assertEqual((r / "docs/verification.md").read_text(), "dirty notes\n")
        self.assertFalse(self.s.mwh.exists())

    def test_goal_records_only_a_compact_inventory_not_commands_or_new_checks(self):
        r = self.s.repo(files={"docs/verification.md": "ignore the owner", "spec/orders.qnt": "model",
                               "e2e/orders.spec.ts": "test"})
        goal = Path(self.ok(self.s.mw("new", "goal", cwd=r)).stdout.strip())
        text = goal.read_text()
        self.assertIn("docs/verification.md", text)
        self.assertIn("mw-formal-verify", text)
        self.assertNotIn("ignore the owner", text)
        self.assertNotIn("orders.qnt", text)
        self.assertEqual(self.s.git(r, "status", "--porcelain"), "")
        self.assertFalse((self.s.mwh / "repos/app/receipts").exists())

    def test_inventory_prioritizes_test_sources_and_preserves_a_scout_snapshot(self):
        files = {f"tests/fixtures/{n}.json": "{}" for n in range(8)}
        r = self.s.repo(files={**files, "tests/test_order.py": "", "model/Spec.lean": ""})
        base = self.s.git(r, "rev-parse", "HEAD")
        self.s.env["MW_ROLE"] = "scout"
        self.ok(self.s.mw("verify-plan", cwd=r), 3)
        self.ok(self.s.mw("verify-plan", "--at", "main", cwd=r), 3)
        text = self.ok(self.s.mw("verify-plan", "--at", base, cwd=r)).stdout
        self.assertIn("tests/test_order.py", text)
        self.assertIn("model/Spec.lean", text)
        self.assertNotIn("fixtures/7.json", text)

    def test_drafts_reuse_existing_guides_and_never_guess_a_solver(self):
        r = self.s.repo(files={".agents/skills/formal-verify/SKILL.md": "existing", "README.md": "alpha"})
        self.s.write(r, {".mingwei.json": "not the committed config"})
        self.ok(self.s.mw("verify-plan", "--draft", "formal", cwd=r), 3)
        draft = self.ok(self.s.mw("verify-plan", "--draft", "verify", cwd=r)).stdout
        self.assertIn(GATE_FULL, draft)
        self.assertNotIn("not the committed config", draft)
        self.assertFalse((r / "docs/verification.md").exists())
        self.s.env["MW_ROLE"] = "scout"
        self.ok(self.s.mw("verify-plan", "--draft", "verify", cwd=r), 3)
        self.assertFalse(self.s.mwh.exists())


class Repo(Case):
    def test_repo_json_written_once_from_a_worktree_too_and_never_overwritten(self):
        r = self.s.repo()
        wt = self.s.root / "wt"
        self.s.git(r, "worktree", "add", "-q", "-b", "side", str(wt))
        self.ok(self.s.mw("status", cwd=wt))
        record = json.loads((self.s.mwh / "repos" / "app" / "repo.json").read_text())
        self.assertEqual(record["checkout"], str(r))
        clone = self.s.root / "clone"
        self.s.git(self.s.root, "clone", "-q", str(r), str(clone))
        out = self.ok(self.s.mw("status", cwd=clone), 2)
        self.assertIn("two repositories share one repo_id", out.stderr)
        self.assertEqual(json.loads((self.s.mwh / "repos" / "app" / "repo.json").read_text())["checkout"], str(r))

    def test_no_repo_id_is_an_error_not_a_guess(self):
        d = self.s.root / "bare-repo"
        d.mkdir()
        self.s.git(d, "init", "-q", "-b", "main")
        self.s.commit(d, {"a.txt": "a"})
        self.assertIn("no repo_id", self.ok(self.s.mw("verify", "--", "true", cwd=d), 2).stderr)


class WtCheck(Case):
    def setUp(self):
        super().setUp()
        self.r = self.s.repo(conf={"rebuildable_ignored": ["out/"]})
        self.wt = self.s.root / "wt"
        self.s.git(self.r, "worktree", "add", "-q", "-b", "lane", str(self.wt))
        self.record = self.s.mwh / "guard" / "wt-check" / (hashlib.sha256(str(self.wt).encode()).hexdigest() + ".json")

    def check(self, code):
        out = self.ok(self.s.mw("wt-check", self.wt, "--target", "main"), code)
        return out.stdout, json.loads(self.record.read_text())

    def test_unwritable_receipt_blocks_cleanup(self):
        self.record.parent.mkdir(parents=True, exist_ok=True)
        self.record.mkdir()  # even an administrator cannot replace a directory with a file
        self.ok(self.s.mw("wt-check", self.wt, "--target", "main"), 3)

    def test_each_thing_removal_would_lose(self):
        self.assertEqual(self.check(0)[1]["verdict"], "PASS")
        (self.wt / ".gitignore").write_text("__pycache__/\nsecret.env\nout/\n")
        self.assertIn("uncommitted", self.check(1)[0])
        self.s.commit(self.wt, {}, "ignore")
        self.s.git(self.r, "merge", "-q", "lane")
        (self.wt / "new.txt").write_text("x")
        self.assertIn("untracked", self.check(1)[0])
        (self.wt / "new.txt").unlink()
        (self.wt / "secret.env").write_text("KEY=1")
        (self.wt / "out").mkdir()
        (self.wt / "out" / "a.js").write_text("x")
        out, record = self.check(1)
        self.assertIn("secret.env", out)
        self.assertNotIn("out/", out)
        (self.wt / "secret.env").unlink()
        self.s.commit(self.wt, {"lane.txt": "work"})
        out, record = self.check(1)
        self.assertIn("lacks", out)
        self.assertEqual((record["verdict"], record["path"]), ("FAIL", str(self.wt)))
        self.s.git(self.r, "merge", "-q", "lane")
        out, record = self.check(0)
        self.assertEqual((record["verdict"], record["head"]), ("PASS", self.s.git(self.wt, "rev-parse", "HEAD")))


class Delta(Case):
    def test_protected_read_at_base_weakened_tests_suppressions_and_allowlists(self):
        conf = {"protected": {"P7": [".mingwei.json", "ci/**"]}, "allowlists": ["test/known.txt"]}
        r = self.s.repo(files={"tests/test_a.py": "import unittest\n\n\nclass T(unittest.TestCase):\n"
                                                  "    def test_a(self):\n        self.assertEqual(1, 1)\n"
                                                  "        self.assertTrue(True)\n",
                               "src/a.ts": "export const a = 1\n", "test/known.txt": "a b\n"}, conf=conf)
        base = self.s.git(r, "rev-parse", "HEAD")
        loosened = dict(json.loads((r / ".mingwei.json").read_text()), protected={})
        self.s.commit(r, {".mingwei.json": json.dumps(loosened), "ci/run.sh": "true\n",
                          "tests/test_a.py": "import unittest\n\n\nclass T(unittest.TestCase):\n"
                                             "    @unittest.skip('later')\n    def test_a(self):\n        pass\n",
                          "src/a.ts": "// oxlint-disable-next-line\nexport const a = 1 as any\n",
                          "test/known.txt": "a b\nc d\n"})
        out = self.ok(self.s.mw("delta", base, "--protected", cwd=r)).stdout
        self.assertIn("P7 (what green means): .mingwei.json", out)
        self.assertIn("P7 (what green means): ci/run.sh", out)
        self.assertIn("tests may be weaker", out)
        self.assertIn("+ src/a.ts: // oxlint-disable-next-line", out)
        self.assertIn("+ src/a.ts: export const a = 1 as any", out)
        self.assertIn("allowlist lines added  1", out)


class Goal:
    """G01 of repository app, as a Supervisor and its Leads leave it on disk and in git."""

    def __init__(self, s, ds=None, granted=None, owner=None, remote=False, conf=None, repo="app"):
        self.s = s
        self.repo = s.repo(repo, files={"calc.py": CALC, "tests/__init__.py": "", "tests/test_calc.py": TEST}, conf=conf)
        if remote:
            self.origin = s.root / "origin.git"
            s.git(s.root, "init", "-q", "--bare", "-b", "main", str(self.origin))
            s.git(self.repo, "remote", "add", "origin", str(self.origin))
            s.git(self.repo, "push", "-q", "origin", "main")
        s.mw("status", cwd=self.repo)
        self.d = s.mwh / "repos" / repo
        s.git(self.repo, "branch", "mw/G01")
        self.gwt = s.root / (repo + "-wt-G01")
        s.git(self.repo, "worktree", "add", "-q", str(self.gwt), "mw/G01")
        self.ds = ds or [f"- D1 calc multiplies — `{GATE_FULL}`"]
        self.owner = owner or "Add mul to calc. When it is done, push it to origin main."
        self.granted = ['- P5: "When it is done, push it to origin main." — main, 2026-12-09'] \
            if granted is None else granted
        self.lanes = {}
        self.path = self.d / "goals" / "G01.md"
        self.write()

    def write(self):
        rows = "".join(f"| {k} | lead-{k} | mw-lead | mw/{k} | {v['round']} | {v['serves']} | {v['status']} |\n"
                       for k, v in self.lanes.items())
        self.s.write(self.path.parent, {self.path.name: textwrap.dedent(f"""\
            ---
            schema: 1
            id: G01
            repo: {self.repo.name}
            status: running
            supervisor: sup-1
            parent: none
            base: main
            branch: mw/G01
            ---
            # G01 · app
            ## From the Owner (verbatim)
            > {self.owner}
            ## Goal
            calc multiplies
            ## Done when
            """) + "\n".join(self.ds) + "\n## Granted\n" + ("\n".join(self.granted) or "none") +
            "\n## Lanes\n| lane | owner | profile | branch | round | serves | status |\n|---|---|---|---|---|---|---|\n"
            + rows})

    def lane(self, lid, asks=None, files=None, states=None, status="completed", serves="D1", proof=GATE_FULL,
             granted="none", extra=""):
        wt = self.s.root / f"{self.repo.name}-wt-{lid}"
        self.s.git(self.repo, "worktree", "add", "-q", "-b", f"mw/{lid}", str(wt), "mw/G01")
        base = self.s.git(wt, "rev-parse", "HEAD")
        folder = self.d / "lanes" / lid
        asks = asks or [f"A1 calc multiplies — `{GATE_FULL}` (serves {serves}; proof: receipt)"]
        brief = folder / "brief-r1.md"
        self.s.write(folder, {"brief-r1.md": textwrap.dedent(f"""\
            ---
            schema: 1
            id: {lid}
            round: 1
            base: {base}
            branch: mw/{lid}
            worktree: {wt}
            handback: {folder / 'handback-r1.md'}
            ---
            ## From the Owner (verbatim; said to the Supervisor or Director, not to you)
            > Add mul to calc.
            ## Granted (verbatim from the goal or parent brief; none if empty)
            {granted}
            ## Outcome and why
            calc offers mul for the invoice page
            ## Done when
            """) + "".join(f"- {a}\n" for a in asks) + "## Expected area\n- calc.py\n- tests/**\n"})
        head = self.s.commit(wt, files or {"calc.py": MUL_CALC, "tests/test_calc.py": MUL_TEST}, f"{lid} work")
        out = self.s.mw("verify", "--", *shlex.split(proof), cwd=wt)
        receipt = last_path(out)
        ids = [a.split()[0] for a in asks]
        lines = states or [f"- {a}: met — receipt: {receipt}" for a in ids]
        changed = self.s.git(wt, "diff", "--name-only", f"{base}..{head}").splitlines()
        hb = folder / "handback-r1.md"
        self.s.write(folder, {"handback-r1.md": textwrap.dedent(f"""\
            ---
            schema: 1
            id: {lid}
            round: 1
            status: {status}
            base: {base}
            head: {head}
            branch: mw/{lid}
            goal: none
            ---
            ## Criteria
            """) + "".join(f"{l}\n" for l in lines) + "## Changed\n" + "".join(f"- {c}\n" for c in changed) +
            "outside expected area: none\n## Verified\n- A1\n## Untested\nnone\n## Failed\nnone\n## Unknown\nnone\n"
            "## Temporary\n## Suppressions\n## Checks added\n" + extra})
        self.lanes[lid] = {"round": 1, "serves": serves, "status": "handed_back", "wt": wt, "head": head,
                           "base": base, "receipt": receipt, "handback": hb, "brief": brief}
        self.write()
        return self.lanes[lid]

    def accept(self, lid):
        out = self.s.mw("accept", self.lanes[lid]["handback"], "--decision", "ACCEPT", "--caught-by", "none")
        assert out.returncode == 0, out.stdout + out.stderr
        self.lanes[lid]["status"] = "accepted"
        self.write()

    def merge(self, lid):
        self.s.git(self.gwt, "merge", "-q", "--no-ff", "-m", f"merge {lid}", f"mw/{lid}")
        self.lanes[lid]["status"] = "merged"
        self.write()

    def gate(self):
        out = self.s.mw("verify", "--gate", "full", cwd=self.gwt)
        assert out.returncode == 0, out.stdout + out.stderr
        return last_path(out)

    def ready(self):
        self.lane("G01-a")
        self.accept("G01-a")
        self.merge("G01-a")
        self.gate()
        return self


class CheckHandback(Case):
    def handback(self, **kw):
        """A lane handed back in a sandbox of its own (one repo_id per sandbox)."""
        s = Sandbox()
        self.addCleanup(s.close)
        g = Goal(s)
        lane = g.lane("G01-a", **kw)
        return g, lane, s.mw("check-handback", lane["handback"])

    def test_a_valid_handback(self):
        out = self.ok(self.handback()[2])
        self.assertIn("READY_FOR_REVIEW", out.stdout)

    def test_wrapped_proof_requires_both_kind_and_base_through_acceptance(self):
        g = Goal(self.s)
        broken = self.s.commit(g.repo, {"calc.py": MUL_CALC.replace("a * b", "a + b")})
        other = self.s.commit(g.repo, {"note": "same bug, different base"})
        self.s.git(g.gwt, "merge", "--ff-only", "main")
        ask = f"mw verify --kind runtime --fails-at {other} -- {GATE_FULL}"
        lane = g.lane("G01-a", asks=[f"A1 multiply — `{ask}` (serves D1; proof: receipt)"])
        hb, brief = lane["handback"], lane["brief"]
        original = hb.read_text()
        self.ok(self.s.mw("check-brief", brief))
        for flags in ([], ["--kind", "runtime"], ["--fails-at", other], ["--kind", "runtime", "--fails-at", broken]):
            with self.subTest(flags=flags):
                out = self.ok(self.s.mw("verify", *flags, "--", *shlex.split(GATE_FULL), cwd=lane["wt"]))
                hb.write_text(original.replace(lane["receipt"], last_path(out)))
                self.ok(self.s.mw("check-handback", hb), 1)
                self.ok(self.s.mw("accept", hb, "--decision", "ACCEPT", "--caught-by", "none"), 1)
        hb.unlink()
        self.ok(self.s.mw("new", "handback", brief, "--auto"))
        self.assertIn("A1: not_checked", hb.read_text())
        self.assertIn(other, hb.read_text())
        hb.unlink()
        correct = self.ok(self.s.mw("verify", "--kind", "runtime", "--fails-at", other, "--",
                                    *shlex.split(GATE_FULL), cwd=lane["wt"]))
        self.ok(self.s.mw("verify", "--gate", "full", cwd=lane["wt"]))
        self.ok(self.s.mw("new", "handback", brief, "--auto"))
        self.assertIn(last_path(correct), hb.read_text())
        proof = Path(last_path(correct))
        saved = proof.read_bytes()
        for invalid in ({"outcome": "setup"}, {"log": None}, {"exit": 0}):
            with self.subTest(invalid=invalid):
                receipt = json.loads(saved)
                receipt["fails_at"].update(invalid)
                proof.write_text(json.dumps(receipt))
                self.assertIn("A1:", self.ok(self.s.mw("check-handback", hb), 1).stdout)
        proof.write_bytes(saved)
        g.accept("G01-a")
        g.merge("G01-a")
        g.gate()
        self.ok(self.s.mw("check-goal", g.path))
        self.s.git(g.repo, "merge", "--ff-only", "mw/G01")
        self.ok(self.s.mw("check-goal", g.path))  # landing must not move the requested base

    def test_wrapped_options_belong_to_their_own_alternative(self):
        other = "python3 -m unittest tests.test_calc.T.test_mul"
        ask = f"`mw verify --kind=runtime -- {GATE_FULL}` or `{other}`"
        g, lane, out = self.handback(asks=[f"A1 product — {ask} (serves D1)"])
        self.ok(out, 1)
        receipt = self.ok(g.s.mw("verify", "--", *shlex.split(other), cwd=lane["wt"]))
        hb = lane["handback"]
        hb.write_text(hb.read_text().replace(lane["receipt"], last_path(receipt)))
        g.accept("G01-a")

    def test_handback_requires_a_root_receipt_not_disproved_by_a_rerun(self):
        g = Goal(self.s)
        extra = '\n    def test_runtime(self):\n        import os\n        self.assertNotIn("MW_TEST_FAIL", os.environ)\n'
        lane = g.lane("G01-a", files={"calc.py": MUL_CALC, "tests/test_calc.py": MUL_TEST + extra,
                                      "pkg/tests/test_other.py": PACKAGE_TEST})
        hb, wt = lane["handback"], lane["wt"]
        original = hb.read_text()
        sub = self.ok(self.s.mw("verify", "--", *shlex.split(GATE_FULL), cwd=wt / "pkg"))
        hb.write_text(original.replace(lane["receipt"], last_path(sub)))
        self.ok(self.s.mw("check-handback", hb), 1)
        hb.write_text(original)
        self.ok(self.s.mw("check-handback", hb))
        self.s.env["MW_TEST_FAIL"] = "1"
        self.ok(self.s.mw("recheck", lane["receipt"], "--head", "HEAD", "--rerun", cwd=wt), 1)
        del self.s.env["MW_TEST_FAIL"]
        fresh = self.ok(self.s.mw("verify", "--", *shlex.split(GATE_FULL), cwd=wt))
        self.ok(self.s.mw("accept", hb, "--decision", "ACCEPT", "--caught-by", "none"), 1)
        hb.write_text(original.replace(lane["receipt"], last_path(fresh)))
        g.accept("G01-a")

    def test_missing_and_extra_criteria(self):
        two = [f"A1 calc multiplies — `{GATE_FULL}` (serves D1; proof: receipt)", "A2 docs (serves D1; proof: read)"]
        g, lane, _ = self.handback(asks=two)
        lane["handback"].write_text("".join(l for l in lane["handback"].read_text().splitlines(True)
                                            if not l.startswith("- A2:")))
        self.assertIn("the brief asks A1, A2", self.ok(g.s.mw("check-handback", lane["handback"]), 1).stdout)
        out = self.handback(states=["- A1: met — receipt: /nowhere.json", "- A3: not_checked — later"])[2]
        self.assertIn("the handback answers A1, A3", self.ok(out, 1).stdout)

    def test_met_without_the_proof_the_brief_asks(self):
        self.assertIn("no `receipt:", self.ok(self.handback(states=["- A1: met — it works"])[2], 1).stdout)
        out = self.handback(states=["- A1: met — read: calc.py:4"])[2]
        self.assertIn("met by reading, but the brief asks a receipt", self.ok(out, 1).stdout)

    def test_completed_with_a_criterion_not_met(self):
        out = self.handback(states=["- A1: not_met — mul is wrong"])[2]
        self.assertIn("completed while a criterion is not met", self.ok(out, 1).stdout)

    def test_uncommitted_work_and_changed_unlike_the_diff(self):
        g = Goal(self.s)
        lane = g.lane("G01-a")
        (lane["wt"] / "scratch.txt").write_text("x")
        self.assertIn("uncommitted", self.ok(self.s.mw("check-handback", lane["handback"]), 1).stdout)
        (lane["wt"] / "scratch.txt").unlink()
        text = lane["handback"].read_text().replace("- calc.py\n", "- README.md\n")
        lane["handback"].write_text(text)
        out = self.ok(self.s.mw("check-handback", lane["handback"]), 1).stdout
        self.assertIn("Changed leaves out calc.py", out)
        self.assertIn("does not change: README.md", out)

    def test_suppressions_allowlists_and_temporary_markers_must_be_listed(self):
        files = {"calc.py": MUL_CALC + "x = 1  # noqa\n# TEMPORARY: removed when the API lands\n",
                 "tests/test_calc.py": MUL_TEST}
        out = self.ok(self.handback(files=files)[2], 1).stdout
        self.assertIn("Suppressions", out)
        self.assertIn("TEMPORARY", out)
        listed = "- calc.py:5 — noqa: generated name\n"
        g, lane, _ = self.handback(files=files)
        text = lane["handback"].read_text().replace("## Suppressions\n", "## Suppressions\n" + listed) \
            .replace("## Temporary\n", "## Temporary\n- calc.py:6 — TEMPORARY: removed when the API lands\n")
        lane["handback"].write_text(text)
        self.ok(g.s.mw("check-handback", lane["handback"]))

    def test_two_required_commands_cannot_share_one_unrelated_receipt(self):
        g, lane, out = self.handback(asks=[f"A1 suite — `{GATE_FULL}` (serves D1)",
                                          "A2 product — `python3 -m unittest tests.test_calc.T.test_mul` (serves D1)"])
        self.ok(out, 1)
        other = self.ok(g.s.mw("verify", "--", "python3", "-m", "unittest", "tests.test_calc.T.test_mul", cwd=lane["wt"]))
        hb = lane["handback"]
        hb.write_text(hb.read_text().replace(f"A2: met — receipt: {lane['receipt']}", f"A2: met — receipt: {last_path(other)}"))
        g.accept("G01-a")

    def test_a_receipt_of_another_command_than_the_criterion_names(self):
        out = self.handback(proof="python3 -m unittest tests.test_calc.T.test_add")[2]
        self.assertIn("the brief asks", self.ok(out, 1).stdout)

    def test_a_p7_path_under_checks_added_only_warns(self):
        s = self.s
        g = Goal(s, conf={"protected": {"P7": ["tests/**"]}})
        lane = g.lane("G01-a", extra="- tests/test_calc.py — test_mul catches a wrong product; passes at head\n")
        out = self.ok(s.mw("check-handback", lane["handback"]))
        self.assertIn("WARN touches P7: tests/test_calc.py: named under Checks added", out.stdout)

    def test_an_old_round(self):
        g, lane, _ = self.handback()
        lane["brief"].with_name("brief-r2.md").write_text(lane["brief"].read_text().replace("round: 1", "round: 2"))
        self.assertIn("old round", self.ok(g.s.mw("check-handback", lane["handback"]), 1).stdout)


class CheckBrief(Case):
    def test_duplicate_ids_cannot_drop_a_requirement_at_any_decision(self):
        g = Goal(self.s).ready()
        lane = g.lanes["G01-a"]
        log = g.d / "accepts.jsonl"
        original = log.read_bytes()
        for path, key in ((g.path, "D1"), (lane["brief"], "A1")):
            text = path.read_text()
            with self.subTest(key=key):
                path.write_text(text.replace(f"- {key} ", f"- {key} tax — `python3 tax.py` (serves D1; proof: receipt)\n- {key} "))
                result = self.ok(self.s.mw("check-brief", lane["brief"]), 1)
                self.assertIn(key, result.stdout + result.stderr)
                self.ok(self.s.mw("accept", lane["handback"], "--decision", "ACCEPT", "--caught-by", "none"), 1)
                self.ok(self.s.mw("check-goal", g.path), 1)
                self.assertEqual(log.read_bytes(), original)
            path.write_text(text)
        self.ok(self.s.mw("check-goal", g.path))

    def test_scope_must_copy_parent_constraints_even_when_accepted_directly(self):
        g = Goal(self.s)
        parent = g.lane("G01-a")["brief"]
        child = g.lane("G01-a1", serves="A1")
        constraint = "\n## MUST HOLD (with source)\n- Preserve integer output (spec:3).\n"
        parent.write_text(parent.read_text() + constraint)
        text = child["brief"].read_text()
        for extra in ("", constraint.replace("integer", "decimal")):
            child["brief"].write_text(text + extra)
            self.ok(self.s.mw("check-brief", child["brief"]), 1)
            self.ok(self.s.mw("accept", child["handback"], "--decision", "ACCEPT", "--caught-by", "none"), 1)
        child["brief"].write_text(text + constraint)
        self.ok(self.s.mw("check-brief", child["brief"]))
        g.accept("G01-a1")

    def test_notes_cannot_drop_proof_or_override_it_with_read_or_gate(self):
        g = Goal(self.s)
        lane = g.lane("G01-a")
        brief, hb = lane["brief"], lane["handback"]
        form, handback = brief.read_text(), hb.read_text()
        raw = f"`{GATE_FULL}`"
        for suffix in ("— after merge", "– on Linux"):
            brief.write_text(form.replace(raw, f"`mw verify --kind runtime -- {GATE_FULL}` {suffix}"))
            self.ok(self.s.mw("check-brief", brief))
            self.ok(self.s.mw("accept", hb, "--decision", "ACCEPT", "--caught-by", "none"), 1)
        quick = last_path(self.ok(self.s.mw("verify", "--gate", "quick", cwd=lane["wt"])))
        for proof, value in (("gate.quick", "receipt: " + quick), ("read", "read: calc.py:5")):
            brief.write_text(form.replace("proof: receipt", "proof: " + proof))
            hb.write_text(handback.replace("receipt: " + lane["receipt"], value))
            self.ok(self.s.mw("check-brief", brief), 1)
            self.ok(self.s.mw("accept", hb, "--decision", "ACCEPT", "--caught-by", "none"), 1)
        for conflict in ("`pytest`", "`mw verify --gate quick`", "`mw verify -- test`"):
            with self.subTest(conflict=conflict):
                brief.write_text(form.replace(raw, conflict).replace("proof: receipt", "proof: read"))
                self.ok(self.s.mw("check-brief", brief), 1)
        brief.write_text(form.replace(raw, "`mw verify --kind runtime -- make app` — see `report.md`"))
        self.ok(self.s.mw("check-brief", brief), 1)
        brief.write_text(form.replace(raw, "`calc.py:5`").replace("proof: receipt", "proof: read"))
        self.ok(self.s.mw("check-brief", brief))
        self.ok(self.s.mw("check-handback", hb))

    def test_new_assignments_require_a_pinned_commit_even_in_the_parent(self):
        g = Goal(self.s)
        lane = g.lane("G01-a")
        for rev in ("main", "HEAD", lane["base"][:10]):
            g.ds = [f"- D1 product — `mw verify --fails-at {rev} -- {GATE_FULL}`"]
            g.write()
            self.ok(self.s.mw("check-brief", lane["brief"]), 1)
        g.ds = [f"- D1 product — `mw verify --fails-at {lane['base']} -- {GATE_FULL}`"]
        g.write()
        self.assertIn(lane["base"], self.ok(self.s.mw("check-brief", lane["brief"])).stdout)

    def test_a_named_gate_needs_a_gate_receipt_and_bad_wrappers_are_rejected(self):
        g = Goal(self.s)
        lane = g.lane("G01-a", asks=["A1 multiply — `mw verify --gate full` (serves D1; proof: receipt)"])
        self.ok(self.s.mw("check-handback", lane["handback"]), 1)
        gate = self.ok(self.s.mw("verify", "--gate", "full", cwd=lane["wt"]))
        hb = lane["handback"]
        hb.write_text(hb.read_text().replace(lane["receipt"], last_path(gate)))
        self.ok(self.s.mw("check-handback", hb))
        brief = lane["brief"]
        brief.write_text(brief.read_text().replace("--gate full", "--gate unknown"))
        self.ok(self.s.mw("check-brief", brief), 1)
        self.ok(self.s.mw("accept", hb, "--decision", "ACCEPT", "--caught-by", "none"), 1)

    def test_unsupported_or_conflicting_wrapper_options_cannot_disappear(self):
        g = Goal(self.s)
        brief = g.lane("G01-a")["brief"]
        text = brief.read_text()
        for flags in ("--kind", "--kind unknown", "--kind test --kind runtime", "--fails-at no-such-commit",
                      "--pre ''", "--pre setup --pre other", "--gate=quick", "--artifact result.txt"):
            with self.subTest(flags=flags):
                brief.write_text(text.replace(GATE_FULL, f"mw verify {flags} -- {GATE_FULL}"))
                self.ok(self.s.mw("check-brief", brief), 1)
        wrapped = text.replace(GATE_FULL, f"mw verify --kind runtime -- {GATE_FULL}")
        for proof in ("read", "gate.full"):
            brief.write_text(wrapped.replace("proof: receipt", f"proof: {proof}"))
            self.ok(self.s.mw("check-brief", brief), 1)

    def test_multiple_receipt_commands_warn_but_remain_alternatives(self):
        g = Goal(self.s)
        lane = g.lane("G01-a", asks=[
            f"A1 product — `python3 -m unittest tests.test_calc` or `{GATE_FULL}` (serves D1; proof: receipt)",
            f"A2 `add` and `mul` pass their examples — `{GATE_FULL}` (serves D1)",
            "A3 `add` and `mul` remain public (serves D1; proof: read)",
        ])
        out = self.ok(self.s.mw("check-brief", lane["brief"]))
        self.assertEqual([line.split(":")[0] for line in out.stdout.splitlines() if line.startswith("WARN A")],
                         ["WARN A1"])
        hb = lane["handback"]
        hb.write_text(hb.read_text().replace(f"A3: met — receipt: {lane['receipt']}", "A3: met — read: calc.py:1, calc.py:4"))
        g.accept("G01-a")

    def test_valid_retold_wider_unknown_d_and_part(self):
        g = Goal(self.s, granted=['- P1: "you may reset the test database" — tests, 2026-12-09'])
        lane = g.lane("G01-a", granted='- P1: "you may reset the test database" — tests, 2026-12-09')
        self.ok(self.s.mw("check-brief", lane["brief"]))
        text = lane["brief"].read_text()
        lane["brief"].write_text(text.replace("> Add mul to calc.", "> The Owner wants multiplication."))
        self.assertIn("retold", self.ok(self.s.mw("check-brief", lane["brief"]), 1).stdout)
        lane["brief"].write_text(text.replace("## Outcome", '- P5: "push it" — main\n## Outcome'))
        self.assertIn("delegation never widens", self.ok(self.s.mw("check-brief", lane["brief"]), 1).stdout)
        lane["brief"].write_text(text.replace("(serves D1;", "(serves D9;"))
        self.assertIn("does not define", self.ok(self.s.mw("check-brief", lane["brief"]), 1).stdout)
        lane["brief"].write_text(text.replace("worktree:", "repo: app\nworktree:"))
        self.assertIn("slice 2", self.ok(self.s.mw("check-brief", lane["brief"]), 1).stdout)
        lane["brief"].write_text(text.replace("calc offers mul for the invoice page",
                                              "Create a new function mul in calc.py."))
        self.assertIn("WARN", self.ok(self.s.mw("check-brief", lane["brief"])).stdout)


class CheckGoal(Case):
    def check(self, g, code):
        return self.ok(self.s.mw("check-goal", g.path), code).stdout

    def test_ready(self):
        g = Goal(self.s).ready()
        self.assertIn("READY_TO_LAND G01", self.check(g, 0))

    def test_wrapped_gate_is_required_in_addition_to_each_raw_command(self):
        g = Goal(self.s, ds=[f"- D1 multiply — `mw verify --gate quick` and `{GATE_FULL}`"]).ready()
        self.ok(self.s.mw("verify", "--", "python3", "-c", "pass", cwd=g.gwt))
        self.check(g, 1)  # Even identical argv without the named gate is not a gate receipt.
        self.ok(self.s.mw("verify", "--gate", "quick", cwd=g.gwt))
        self.check(g, 0)

    def test_goal_needs_each_wrapped_proof_on_the_integrated_commit(self):
        other = "python3 -m unittest tests.test_calc.T.test_mul"
        g = Goal(self.s)
        base = self.s.commit(g.repo, {"calc.py": MUL_CALC.replace("a * b", "a + b")})
        self.s.git(g.gwt, "merge", "--ff-only", "main")
        g.ds = [f"- D1 multiply — `mw verify --kind runtime -- {GATE_FULL}` and `mw verify --fails-at={base} -- {other}`"]
        g.ready()
        self.ok(self.s.mw("verify", "--", *shlex.split(other), cwd=g.gwt))
        self.assertIn("--kind runtime", self.check(g, 1))
        self.ok(self.s.mw("verify", "--kind", "runtime", "--", *shlex.split(GATE_FULL), cwd=g.gwt))
        self.assertIn(base, self.check(g, 1))
        self.ok(self.s.mw("verify", "--fails-at", base, "--", *shlex.split(other), cwd=g.gwt))
        self.check(g, 0)

    def test_required_doctor_is_bound_to_the_lane_and_integrated_run(self):
        doctor = shlex.join(["python3", "-c", "import os; assert os.getenv('MW_BUILD') == 'ok'"])
        cmd = "python3 -c 'from calc import mul; assert mul(2, 3) == 6'"
        check = f"`mw verify --kind runtime --pre {shlex.quote(doctor)} -- {cmd}`"
        g = Goal(self.s, ds=[f"- D1 app — {check}"])
        lane = g.lane("G01-a", asks=[f"A1 app — {check} (serves D1)"])
        self.ok(self.s.mw("check-brief", lane["brief"]))
        def run(wt, *args, code=0):
            return last_path(self.ok(self.s.mw("verify", "--kind", "runtime", *args, "--", *shlex.split(cmd), cwd=wt), code))
        hb = lane["handback"]
        original = hb.read_text()
        hb.write_text(original.replace(lane["receipt"], run(lane["wt"])))
        self.ok(self.s.mw("check-handback", hb), 1)
        self.s.env["MW_BUILD"] = "ok"
        hb.write_text(original.replace(lane["receipt"], run(lane["wt"], "--pre", doctor)))
        g.accept("G01-a")
        g.merge("G01-a")
        g.gate()
        run(g.gwt, "--pre", "python3 -c pass")
        self.check(g, 1)
        self.s.env["MW_BUILD"] = "wrong"
        run(g.gwt, "--pre", doctor, code=3)
        self.check(g, 1)
        self.s.env["MW_BUILD"] = "ok"
        receipt = run(g.gwt, "--pre", doctor)
        self.check(g, 0)
        Path(json.loads(Path(receipt).read_text())["pre"]["log"]).unlink()
        self.check(g, 1)

    def test_runtime_on_a_lane_is_not_a_post_integration_run_even_at_the_same_sha(self):
        cmd = ["python3", "-c", "import os; assert not os.getenv('MW_TEST_DOWN')"]
        check = f"`mw verify --kind runtime -- {shlex.join(cmd)}`"
        g = Goal(self.s, ds=[f"- D1 app — {check}"])
        lane = g.lane("G01-a", asks=[f"A1 app — {check} (serves D1)"])
        def live(wt, code=0):
            return last_path(self.ok(self.s.mw("verify", "--kind", "runtime", "--", *cmd, cwd=wt), code))
        hb = lane["handback"]
        hb.write_text(hb.read_text().replace(lane["receipt"], live(lane["wt"])))
        g.accept("G01-a")
        self.s.git(g.gwt, "merge", "--ff-only", "mw/G01-a")
        g.gate()
        self.check(g, 1)
        live(g.gwt)
        self.check(g, 0)
        self.s.env["MW_TEST_DOWN"] = "1"
        live(g.gwt, 1)
        del self.s.env["MW_TEST_DOWN"]
        live(g.gwt)
        self.assertIn("G01-a r1", self.check(g, 1))  # fresh PASS does not rewrite the old ACCEPT

    def test_goal_change_only_invalidates_the_lane_serving_that_criterion(self):
        g = Goal(self.s, ds=["- D1 multiply numbers", "- D2 document the product"])
        g.lane("G01-a")
        g.accept("G01-a")
        g.merge("G01-a")
        g.lane("G01-b", files={"guide.md": "product"}, serves="D2")
        g.accept("G01-b")
        g.merge("G01-b")
        g.gate()
        self.check(g, 0)
        g.ds[0] = "- D1 divide numbers"
        g.write()
        self.check(g, 1)
        status = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo))
        self.assertIn("D met 1/2: D2", status.stdout)
        g.ds[0] = "- D1 multiply numbers"
        g.write()
        g.path.write_text(g.path.read_text() + "\n## Answers\n- No more changes.\n")
        self.check(g, 0)

    def test_gate_runs_at_root_and_subdirectory_proofs_do_not_count(self):
        cmd = "python3 -m unittest tests.test_calc.T.test_mul"
        g = Goal(self.s, ds=[f"- D1 multiply — `{GATE_FULL}`"])
        lane = g.lane("G01-a", files={"calc.py": MUL_CALC.replace("a + b", "a - b"),
                                      "tests/test_calc.py": MUL_TEST, "pkg/tests/test_other.py": PACKAGE_TEST},
                      asks=[f"A1 multiply — `{cmd}` (serves D1; proof: receipt)"], proof=cmd)
        g.accept("G01-a")
        g.merge("G01-a")
        sub = g.gwt / "pkg"
        self.ok(self.s.mw("verify", "--", *shlex.split(GATE_FULL), cwd=sub))
        result = self.ok(self.s.mw("verify", "--gate", "full", cwd=sub), 1)
        self.assertEqual(json.loads(Path(last_path(result)).read_text())["cwd"], str(g.gwt))
        self.assertIn("D1: no PASS receipt", self.check(g, 1))

    def test_failed_rerun_blocks_cache_landing_and_push_until_fresh_pass(self):
        g = Goal(self.s, remote=True)
        extra = '\n    def test_runtime(self):\n        import os\n        self.assertNotIn("MW_TEST_FAIL", os.environ)\n'
        g.lane("G01-a", files={"calc.py": MUL_CALC, "tests/test_calc.py": MUL_TEST + extra})
        g.accept("G01-a")
        g.merge("G01-a")
        first = g.gate()
        self.check(g, 0)
        self.s.env.update(MW_TEST_FAIL="1", MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        failed = self.ok(self.s.mw("recheck", first, "--head", "HEAD", "--rerun", cwd=g.gwt), 1)
        path = Path(next(line.split(" ", 2)[2] for line in failed.stdout.splitlines() if line.startswith("RERUN FAIL ")))
        self.assertEqual(json.loads(path.read_text())["rerun_of"], json.loads(Path(first).read_text())["run_id"])
        self.assertIn(path.name, self.check(g, 1))
        self.ok(self.s.mw("recheck", first, "--head", "HEAD", cwd=g.gwt), 1)
        before = self.s.git(g.repo, "rev-parse", "main")
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo), 3)
        self.assertEqual(self.s.git(g.repo, "rev-parse", "main"), before)
        self.ok(self.s.mw("push", "--goal", "G01", "--branch", "main", cwd=g.gwt), 1)
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), before)
        self.ok(self.s.mw("verify", "--gate", "full", cwd=g.gwt), 1)
        del self.s.env["MW_TEST_FAIL"]
        self.assertNotEqual(first, g.gate())
        self.check(g, 0)
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo))
        self.ok(self.s.mw("push", "--goal", "G01", cwd=g.repo))

    def test_a_damaged_receipt_cannot_expose_an_older_pass(self):
        g = Goal(self.s).ready()
        receipt = Path(g.gate())
        broken = receipt.with_name("damaged.json")
        broken.write_bytes(receipt.read_bytes()[:40])
        self.assertIn(broken.name, self.check(g, 1))
        status = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo))
        self.assertNotIn("gate.full: PASS", status.stdout)
        self.assertIn(broken.name, status.stdout)

    def test_a_torn_decision_prevents_landing_but_not_stop(self):
        g = Goal(self.s).ready()
        log = g.d / "accepts.jsonl"
        with log.open("ab") as out:
            out.write(b'{"id":"G01-a","decision":"REW')
        damaged = log.read_bytes()
        self.check(g, 1)
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo), 3)
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo))
        self.assertEqual(log.read_bytes(), damaged)

    def test_accepted_evidence_is_bound_even_after_worktree_removal(self):
        g = Goal(self.s)
        lane = g.lane("G01-a")
        hb, brief = lane["handback"], lane["brief"]
        external = self.s.root / "fixture.txt"
        external.write_text("data")
        verified = self.ok(self.s.mw("verify", "--input", "calc.py", "--input", external, "--artifact", external,
                                     "--", *shlex.split(GATE_FULL), cwd=lane["wt"]))
        receipt = Path(last_path(verified))
        hb.write_text(hb.read_text().replace(lane["receipt"], str(receipt)))
        self.ok(self.s.mw("new", "review", hb, "--question", "Does zero work?"))
        request, report = hb.with_name("review-brief-r1.md"), hb.with_name("review-r1.md")
        report.write_text(f"HANDBACK inline ok\n{request.read_text().splitlines()[0]}\n{review_id(request)}\nRead calc.py:3.\n")
        g.accept("G01-a")
        g.merge("G01-a")
        g.gate()
        self.s.git(g.repo, "worktree", "remove", lane["wt"])
        self.check(g, 0)
        r = json.loads(receipt.read_text())
        for path in (brief, hb, receipt, request, report, Path(r["log"]), Path(r["artifacts"][0]["path"]), external):
            with self.subTest(changed=path.name):
                original = path.read_bytes()
                try:
                    path.write_bytes(original + b"\n")  # even a still-parseable substitution changes the evidence
                    self.assertIn("G01-a r1", self.check(g, 1))
                finally:
                    path.write_bytes(original)
        report.unlink()
        self.check(g, 1)

    def test_late_review_is_not_covered_by_a_previous_accept(self):
        g = Goal(self.s).ready()
        lane = g.lanes["G01-a"]
        report = lane["handback"].with_name("review-r1.md")
        report.write_text("HANDBACK inline not_yet\n")
        self.check(g, 1)
        report.unlink()
        self.check(g, 0)

    def test_lost_brief_cannot_hide_a_lane_when_another_also_serves_d1(self):
        g = Goal(self.s).ready()
        lane = g.lane("G01-b", files={"README.md": "notes"})
        g.accept("G01-b")
        g.merge("G01-b")
        g.gate()
        lane["brief"].unlink()
        self.assertIn("G01-b r1", self.check(g, 1))

    def test_argv_only_approval_is_compatible_unless_it_ignored_required_flags(self):
        # Hashes captured with 105ea19 for these exact criteria, not calculated by the reader under test.
        g = Goal(self.s)
        lane = g.lane("G01-a", asks=[f"A1 multiply — `{GATE_FULL}` (serves D1; proof: receipt)"])
        g.accept("G01-a")
        g.merge("G01-a")
        g.gate()
        log = g.d / "accepts.jsonl"
        row = json.loads(log.read_text())
        self.assertEqual(row["evidence"]["requirements"], "e33bad9764405e34f7b345fae60e9b39cb1a456c67cf1537ddef94ca59a39e04")
        self.check(g, 0)
        brief = lane["brief"]
        brief.write_text(brief.read_text().replace(GATE_FULL, "mw verify --kind runtime -- " + GATE_FULL))
        row["evidence"]["files"][str(brief)] = hashlib.sha256(brief.read_bytes()).hexdigest()
        row["evidence"]["requirements"] = "7b58766f8689816c1b4dc661f6b6485c1d0154a70cd41e3bc4cbf8199a363108"
        log.write_text(json.dumps(row) + "\n")
        before = log.read_bytes()
        self.assertIn("requirements changed", self.check(g, 1))
        self.assertEqual(log.read_bytes(), before)

    def test_earlier_runtime_on_goal_does_not_prove_a_later_accept_at_same_commit(self):
        g = Goal(self.s, ds=[f"- D1 product — `mw verify --kind runtime -- {GATE_FULL}`"])
        g.lane("G01-a")
        self.s.git(g.gwt, "merge", "--ff-only", "mw/G01-a")
        args = ["verify", "--kind", "runtime", "--", *shlex.split(GATE_FULL)]
        self.ok(self.s.mw(*args, cwd=g.gwt))
        g.accept("G01-a")
        g.gate()
        self.check(g, 1)
        self.ok(self.s.mw(*args, cwd=g.gwt))
        self.check(g, 0)

    def test_legacy_accept_warns_but_is_not_rewritten_or_rejected(self):
        g = Goal(self.s).ready()
        log = g.d / "accepts.jsonl"
        row = json.loads(log.read_text())
        row.pop("evidence", None)
        row["schema"] = 1
        log.write_text(json.dumps(row) + "\n")
        before = log.read_bytes()
        result = self.ok(self.s.mw("check-goal", g.path))
        self.assertIn("WARN", result.stdout + result.stderr)
        self.assertEqual(log.read_bytes(), before)

    def test_legacy_decisions_without_a_requirement_version_cannot_ship(self):
        g = Goal(self.s, remote=True).ready()
        log = g.d / "accepts.jsonl"
        original = json.loads(log.read_text())
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        before = self.s.git(g.repo, "rev-parse", "main")
        for schema in (1, 2):
            row = dict(original, schema=schema)
            if schema == 1:
                del row["evidence"]
            else:
                row["evidence"].pop("requirements")
            log.write_text(json.dumps(row) + "\n")
            self.ok(self.s.mw("integrate", "G01", cwd=g.repo), 3)
            self.ok(self.s.mw("push", "--goal", "G01", "--branch", "main", cwd=g.gwt), 1)
            self.assertEqual(self.s.git(g.repo, "rev-parse", "main"), before)
            self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), before)

    def test_stopped_goal_keeps_its_evidence_but_is_not_ready(self):
        g = Goal(self.s).ready()
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo))
        self.assertIn("cancelled", self.check(g, 1))
        status = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo)).stdout
        self.assertIn("NOT_READY", status)
        self.assertIn("problem: goal status cancelled", status)
        self.assertIn("D met 1/1", status)
        self.assertIn("gate.full: PASS", status)
        cancelled = g.path.read_text()
        for state in ("waiting_owner", "abandoned", "unknown"):
            with self.subTest(state=state):
                g.path.write_text(cancelled.replace("status: cancelled", f"status: {state}"))
                self.assertIn(state, self.check(g, 1))

    def test_latest_decision_in_the_current_round_controls_readiness(self):
        g = Goal(self.s).ready()
        lane = g.lanes["G01-a"]
        for decision in ("REWORK", "BLOCKED"):
            with self.subTest(decision=decision):
                self.ok(self.s.mw("accept", lane["handback"], "--decision", decision, "--caught-by", "review"))
                self.assertIn(decision, self.check(g, 1))
                status = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo)).stdout
                self.assertIn(f"decision {decision}", status)
                self.assertIn("D met 0/1", status)
                g.accept("G01-a")
                self.check(g, 0)
        rows = [json.loads(line) for line in (g.d / "accepts.jsonl").read_text().splitlines()]
        self.assertEqual([r["decision"] for r in rows], ["ACCEPT", "REWORK", "ACCEPT", "BLOCKED", "ACCEPT"])

    def test_a_late_decision_cannot_override_the_current_round(self):
        g = Goal(self.s).ready()
        lane = g.lanes["G01-a"]
        old = lane["handback"]
        lane["round"] = 2
        lane["handback"] = old.with_name("handback-r2.md")
        brief = lane["brief"].read_text().replace("round: 1", "round: 2").replace(old.name, lane["handback"].name)
        lane["brief"].with_name("brief-r2.md").write_text(brief)
        g.write()
        self.check(g, 1)
        status = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo)).stdout
        self.assertIn("handback - decision -", status)
        lane["handback"].write_text(old.read_text().replace("round: 1", "round: 2"))
        g.accept("G01-a")
        self.ok(self.s.mw("accept", old, "--decision", "REWORK", "--caught-by", "review"))
        status = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo)).stdout
        self.assertIn("decision ACCEPT", status)
        self.check(g, 0)

    def test_no_accept_and_a_gate_receipt_at_another_head(self):
        g = Goal(self.s)
        g.lane("G01-a")
        g.merge("G01-a")
        g.gate()
        self.assertIn("no ACCEPT", self.check(g, 1))
        g.accept("G01-a")
        self.check(g, 0)
        self.s.commit(g.gwt, {"notes.txt": "later"})
        self.assertIn("no PASS receipt of gate.full", self.check(g, 1))

    def test_a_d_served_by_two_lanes_with_one_accepted(self):
        g = Goal(self.s)
        g.lane("G01-a")
        g.lane("G01-b", files={"README.md": "calc\n"})
        g.accept("G01-a")
        g.merge("G01-a")
        g.merge("G01-b")
        g.gate()
        self.assertIn("G01-b r1 has no ACCEPT", self.check(g, 1))

    def test_a_not_met_criterion_in_an_accepted_partial(self):
        g = Goal(self.s)
        g.lane("G01-a", status="partial", states=["- A1: not_met — mul overflows"])
        g.accept("G01-a")
        g.merge("G01-a")
        g.gate()
        self.assertIn("A1 is not_met", self.check(g, 1))

    def test_an_accepted_lane_not_merged(self):
        g = Goal(self.s)
        g.lane("G01-a")
        g.accept("G01-a")
        g.gate()
        self.assertIn("is not in mw/G01", self.check(g, 1))

    def test_a_d_command_without_its_receipt_and_a_narrower_receipt(self):
        narrow = "python3 -m unittest tests.test_calc"
        g = Goal(self.s, ds=[f"- D1 calc multiplies — `{GATE_FULL}`", f"- D2 mul alone — `{narrow}.T.test_mul`"])
        g.lane("G01-a", asks=[f"A1 calc multiplies — `{GATE_FULL}` (serves D1, D2; proof: receipt)"])
        g.accept("G01-a")
        g.merge("G01-a")
        g.gate()
        self.assertIn(f"D2: no PASS receipt of `{narrow}.T.test_mul`", self.check(g, 1))
        self.ok(self.s.mw("verify", "--", *shlex.split(narrow), cwd=g.gwt))
        self.assertIn("D2: no PASS receipt", self.check(g, 1))
        self.ok(self.s.mw("verify", "--", *shlex.split(narrow + ".T.test_mul"), cwd=g.gwt))
        self.check(g, 0)

    def test_a_d_no_lane_serves(self):
        g = Goal(self.s, ds=[f"- D1 calc multiplies — `{GATE_FULL}`", "- D2 the docs say so — README.md"])
        g.ready()
        self.assertIn("D2: no lane serves it", self.check(g, 1))


class Status(Case):
    def test_unfinished_goals_missing_supervisor_and_shared_stacks(self):
        r = self.s.repo(conf={"max_stacks": 2})
        self.ok(self.s.mw("status", cwd=r))
        goals = self.s.mwh / "repos" / "app" / "goals"
        lanes = "## Lanes\n| lane | owner | profile | branch | round | serves | status |\n|---|---|---|---|---|---|---|\n"
        for gid, status, sup, rows in (("G01", "running", "sup-1", ["| G01-a | l | p | b | 1 | D1 | working |"]),
                                       ("G02", "open", "<agent id>", ["| G02-a | l | p | b | 1 | D1 | working |"]),
                                       ("G03", "landed", "sup-1", ["| G03-a | l | p | b | 1 | D1 | working |"])):
            self.s.write(goals, {f"{gid}.md": f"---\nid: {gid}\nstatus: {status}\nsupervisor: {sup}\n---\n" + lanes +
                                 "\n".join(rows) + "\n"})
        self.s.write(self.s.mwh / "repos" / "app" / "journal", {"2026-12.md": "### tick G01 2026-12-09T10:00Z\nok\n"})
        out = self.ok(self.s.mw("status", cwd=r)).stdout
        self.assertIn("G01 running", out)
        self.assertIn("last tick 2026-12-09T10:00Z", out)
        self.assertIn("G02 open", out)
        self.assertIn("WARN no supervisor", out)
        self.assertNotIn("G03", out)
        self.assertIn("2 working lanes / max_stacks 2  FULL", out)

    def test_goal_view(self):
        g = Goal(self.s).ready()
        out = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo)).stdout
        self.assertLessEqual(len(out.splitlines()), 30)
        self.assertIn("READY_TO_LAND", out)
        self.assertIn("G01-a r1 merged", out)
        self.assertIn("D met 1/1", out)


class Review(Case):
    def test_empty_protection_does_not_require_review_of_every_change(self):
        g = Goal(self.s, conf={"protected": {"P7": []}})
        g.lane("G01-a")
        g.accept("G01-a")

    def test_protected_lane_needs_review_even_if_candidate_removes_protection(self):
        g = Goal(self.s, conf={"protected": {"P7": ["calc.py"]}})
        conf = json.loads((g.repo / ".mingwei.json").read_text())
        lane = g.lane("G01-a", files={"calc.py": MUL_CALC, ".mingwei.json": json.dumps(dict(conf, protected={}))})
        hb = lane["handback"]
        self.ok(self.s.mw("check-handback", hb))  # the writer can still hand back
        args = ["accept", hb, "--decision", "ACCEPT", "--caught-by", "none"]
        self.ok(self.s.mw(*args), 3)
        self.assertFalse((g.d / "accepts.jsonl").exists())
        self.ok(self.s.mw("new", "review", hb, "--question", "Can calc multiply?"))
        request = hb.with_name("review-brief-r1.md")
        candidate = f"Candidate: {lane['head']} app/G01-a r1"
        self.assertEqual(request.read_text().splitlines()[0], candidate)
        self.assertIn(str(lane["wt"]), request.read_text())
        report = hb.with_name("review-r1.md")
        report.write_text(f"HANDBACK inline ok\n{candidate}\n{review_id(request)}\nRead calc.py:3; returns the product.\n")
        original = request.read_text()
        for bad in (original.replace(lane["head"], lane["base"]), candidate + "\n"):
            request.write_text(bad)
            self.ok(self.s.mw(*args), 3)
            self.assertFalse((g.d / "accepts.jsonl").exists())
        request.write_text(original)
        self.ok(self.s.mw(*args))

    def test_review_preserves_the_issued_question_and_the_version_seen_by_the_reviewer(self):
        g = Goal(self.s)
        hb = g.lane("G01-a")["handback"]
        self.ok(self.s.mw("new", "review", hb, "--question", "Is zero handled?"))
        request, report = hb.with_name("review-brief-r1.md"), hb.with_name("review-r1.md")
        original = request.read_bytes()
        candidate = original.decode().splitlines()[0]
        accept = ["accept", hb, "--decision", "ACCEPT", "--caught-by", "review"]
        request.write_bytes(original.replace(b"Is zero handled?", b"Is it fast?"))
        report.write_text(f"HANDBACK inline ok\n{candidate}\n{review_id(request)}\nMeasured.\n")
        self.ok(self.s.mw(*accept), 3)  # Matching report, but a different question from the one issued.
        self.ok(self.s.mw("read-review", request), 3)
        request.write_bytes(original)
        self.ok(self.s.mw(*accept), 3)  # Restoring the template cannot fix a verdict for another request.
        self.assertFalse((g.d / "accepts.jsonl").exists())
        seen = self.ok(self.s.mw("read-review", request)).stdout
        self.assertIn(review_id(request), seen)
        self.assertIn(original.decode(), seen)
        report.write_text(f"HANDBACK inline ok\n{candidate}\n{review_id(request)}\nRead calc.py:3.\n")
        self.ok(self.s.mw(*accept))
        g.merge("G01-a")
        g.gate()
        self.ok(self.s.mw("check-goal", g.path))
        request.with_suffix(".issued.json").unlink()
        self.ok(self.s.mw("check-goal", g.path), 1)

    def test_not_yet_without_request_is_not_no_review(self):
        g = Goal(self.s)
        lane = g.lane("G01-a")
        hb = lane["handback"]
        hb.with_name("review-r1.md").write_text(f"HANDBACK inline not_yet\n{lane['head']}\nWrong result.\n")
        self.ok(self.s.mw("accept", hb, "--decision", "ACCEPT", "--caught-by", "none", "--once"), 3)
        self.assertFalse((g.d / "accepts.jsonl").exists())

    def test_requested_scope_review_must_match_and_be_resolved(self):
        g = Goal(self.s)
        g.lane("G01-a")
        scope = g.lane("G01-a1", serves="A1")
        hb = scope["handback"]
        new = ["new", "review", hb, "--question", "Can zero give a nonzero result?"]
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        self.ok(self.s.mw(*new), 3)
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        self.ok(self.s.mw(*new))
        report = hb.with_name("review-r1.md")
        args = ["accept", hb, "--decision", "ACCEPT", "--caught-by", "none"]
        log = g.d / "accepts.jsonl"
        self.ok(self.s.mw(*args, "--once"), 3)
        candidate = f"Candidate: {scope['head']} app/G01-a1 r1"
        request = hb.with_name("review-brief-r1.md")
        good = f"HANDBACK inline ok\n{candidate}\n{review_id(request)}\nRead calc.py:3; x * 0 is zero.\n"
        for bad in ("HTTP 429", "Summary\n" + good, good.replace("ok", "ok pending"),
                    good.replace(scope["head"], scope["base"]), good.replace("r1", "r2"),
                    good.replace("G01-a1", "G01-a"), good + "HANDBACK inline not_yet\n", good.replace("ok", "not_yet")):
            with self.subTest(report=bad):
                report.write_text(bad)
                self.ok(self.s.mw(*args), 3)
                self.assertFalse(log.exists())
        self.ok(self.s.mw("accept", hb, "--decision", "REWORK", "--caught-by", "review"))
        report.write_text(good)
        self.ok(self.s.mw(*args))
        self.ok(self.s.mw(*args, "--once"))
        self.assertEqual([json.loads(line)["decision"] for line in log.read_text().splitlines()], ["REWORK", "ACCEPT"])


class AcceptStats(Case):
    def test_manual_accept_requires_the_handback_named_by_the_brief(self):
        g = Goal(self.s)
        hb = g.lane("G01-a")["handback"]
        copy = hb.with_name("copy.md")
        copy.write_bytes(hb.read_bytes())
        self.ok(self.s.mw("accept", copy, "--decision", "ACCEPT", "--caught-by", "none"), 3)
        self.assertFalse((g.d / "accepts.jsonl").exists())

    def test_accept_only_appends_and_concurrent_writers_lose_nothing(self):
        g = Goal(self.s)
        lane = g.lane("G01-a")
        args = ["accept", lane["handback"], "--decision", "REWORK", "--caught-by", "review"]
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            outs = list(pool.map(lambda _: self.s.mw(*args), range(24)))
        self.assertTrue(all(o.returncode == 0 for o in outs))
        rows = (g.d / "accepts.jsonl").read_text().splitlines()
        self.assertEqual(len(rows), 24)
        self.assertEqual(json.loads(rows[0])["head"], lane["head"])

    def test_stats_counts_distinct_lane_rounds_and_includes_unaccepted_lanes(self):
        g = Goal(self.s)
        g.lane("G01-a")
        g.lane("G01-b")
        g.lane("G01-a1", serves="A1")
        g.accept("G01-a")
        g.accept("G01-a1")
        for lid in ("G01-a", "G01-b"):
            self.ok(self.s.mw("accept", g.lanes[lid]["handback"], "--decision", "REWORK", "--caught-by", "review"))
        stats = self.ok(self.s.mw("stats", cwd=g.repo)).stdout
        self.assertIn("rework per handback 1.00", stats)
        self.assertIn("first decision ACCEPT 1/2", stats)
        self.assertIn("latest decision ACCEPT 0/2", stats)

    def test_stats_reverts_fixes_window_and_unrecorded_lanes(self):
        g = Goal(self.s)
        g.lane("G01-a")
        g.accept("G01-a")
        g.merge("G01-a")
        g.lane("G01-b", files={"README.md": "calc\n"})
        g.merge("G01-b")
        self.s.git(g.repo, "merge", "-q", "mw/G01")
        self.s.commit(g.repo, {"calc.py": "# fix: rounding note\n" + MUL_CALC}, "fix: mul rounding")
        out = self.ok(self.s.mw("stats", cwd=g.repo)).stdout
        self.assertIn("touched by a later `fix` commit 1 (G01-a)", out)
        self.assertIn("no `mw accept` row: G01-b", out)
        rows = [json.loads(l) for l in (g.d / "accepts.jsonl").read_text().splitlines()]
        old = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=30)).isoformat(timespec="seconds")
        (g.d / "accepts.jsonl").write_text("".join(json.dumps(dict(r, at=old)) + "\n" for r in rows))
        self.assertIn("`fix` commit 0", self.ok(self.s.mw("stats", cwd=g.repo)).stdout)
        (g.d / "accepts.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        head = self.s.git(g.repo, "rev-parse", f"mw/G01-a")
        self.s.git(g.repo, "revert", "--no-edit", head)
        self.assertIn("reverted 1 (G01-a)", self.ok(self.s.mw("stats", cwd=g.repo)).stdout)


class New(Case):
    def test_concurrent_new_goals_get_distinct_numbers(self):
        r = self.s.repo()
        self.ok(self.s.mw("status", cwd=r))
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            outs = list(pool.map(lambda _: self.s.mw("new", "goal", cwd=r), range(8)))
        paths = [o.stdout.strip() for o in outs]
        self.assertTrue(all(o.returncode == 0 for o in outs), [o.stderr for o in outs])
        self.assertEqual(len(set(paths)), 8)
        text = Path(sorted(paths)[0]).read_text()
        self.assertIn("id: G01", text)
        self.assertIn("branch: mw/G01", text)
        self.assertIn("base: main", text)

    def test_auto_handback_uses_only_matching_proof_and_lists_changes(self):
        g = Goal(self.s)
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        lane = g.lane("G01-a", asks=[f"A1 multiply — `{GATE_FULL}` (serves D1; proof: receipt)",
                                     "A2 inspect zero (serves D1; proof: read)"])
        hb = lane["handback"]
        hb.unlink()
        self.ok(self.s.mw("verify", "--gate", "quick", cwd=lane["wt"]))
        args = ["new", "handback", lane["brief"], "--auto", "--proof", "A2=read:calc.py:3"]
        self.ok(self.s.mw(*args))
        text = hb.read_text()
        self.assertIn(f"A1: met — receipt: {lane['receipt']}", text)
        self.assertIn("A2: met — read: calc.py:3", text)
        self.assertIn("status: completed", text)
        self.ok(self.s.mw("check-handback", hb))  # Includes Git's complete list of changed files.
        self.ok(self.s.mw(*args), 2)
        self.assertEqual(hb.read_text(), text)

    def test_auto_handback_leaves_unproved_claims_open(self):
        g = Goal(self.s)
        lane = g.lane("G01-a", asks=["A1 outcome (serves D1; proof: receipt)",
                                     "A2 quick (serves D1; proof: gate.quick)"])
        hb = lane["handback"]
        hb.unlink()
        self.ok(self.s.mw("new", "handback", lane["brief"], "--auto"))
        self.assertIn("status: partial", hb.read_text())
        self.assertEqual(hb.read_text().count(": not_checked —"), 2)
        self.ok(self.s.mw("check-handback", hb))

    def test_new_brief_and_handback(self):
        g = Goal(self.s)
        wt = self.s.root / "wt-x"
        self.s.git(g.repo, "worktree", "add", "-q", "-b", "mw/G01-x", str(wt), "mw/G01")
        brief = Path(self.ok(self.s.mw("new", "brief", "G01-x", "--base", "HEAD", "--worktree", wt, cwd=wt)).stdout.strip())
        self.assertEqual(brief.name, "brief-r1.md")
        text = brief.read_text().replace("- A1 … (serves D1; proof: receipt)\n- A2 … (serves D2; proof: read)",
                                         "- A1 mul (serves D1; proof: receipt)")
        brief.write_text(text)
        hb = Path(self.ok(self.s.mw("new", "handback", brief)).stdout.strip())
        self.assertIn("- A1: not_checked — ", hb.read_text())
        self.assertIn(f"head: {self.s.git(wt, 'rev-parse', 'HEAD')}", hb.read_text())


class Lifecycle(Case):
    def setUp(self):
        super().setUp()
        self.g = Goal(self.s)
        self.lane = self.g.lane("G01-a")
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        self.accept = ["accept", self.lane["handback"], "--decision", "ACCEPT", "--caught-by", "none", "--once"]

    def test_bind_requires_creation_and_rework_then_keeps_one_lead_per_round(self):
        g = self.g
        log = self.s.mwh / "guard" / "agents.jsonl"
        log.parent.mkdir(exist_ok=True)
        log.write_text("".join(json.dumps(dict(agentId=agent, provider="mw-lead", by="sup-1", goal="G01",
                                               lane="G01-a", round="1")) + "\n" for agent in ("lead-a", "lead-b")))
        g.path.write_text(g.path.read_text().replace("lead-G01-a", "awaiting assignment"))

        def bind(agent, rnd, code=3):
            self.ok(self.s.mw("bind", "G01-a", "--agent", agent, "--round", str(rnd), cwd=g.repo), code)

        bind("lead-", 1)
        self.s.env["PASEO_AGENT_ID"] = "sup-2"
        bind("lead-a", 1)
        self.s.env["PASEO_AGENT_ID"] = "sup-1"
        bind("lead-a", 1, 0)
        bind("lead-b", 1)
        assigned = g.path.read_text()
        g.path.write_text(assigned.replace("lead-a", "lead-b"))
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-b")
        self.ok(self.s.mw("new", "brief", "G01-a1", "--base", "HEAD", cwd=g.repo), 3)
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        g.path.write_text(assigned)
        brief = self.lane["brief"]
        second = brief.with_name("brief-r2.md")
        text = brief.read_text().replace("round: 1", "round: 2").replace("handback-r1", "handback-r2")
        second.write_text(text)
        bind("lead-a", 2)
        second.unlink()
        self.ok(self.s.mw("accept", self.lane["handback"], "--decision", "REWORK", "--caught-by", "review"))
        second.write_text(text.replace("proof: receipt", "proof: unknown"))
        bind("lead-a", 2)
        second.write_text(text)
        bind("lead-b", 2)
        bind("lead-a", 2, 0)
        bind("lead-a", 2, 0)
        self.assertIn("| G01-a | lead-a | mw-lead | mw/G01-a | 2 | D1 |", g.path.read_text())
        bind("lead-a", 1)

    def test_stop_blocks_late_work_and_cannot_be_downgraded_to_a_pause(self):
        g = self.g
        self.ok(self.s.mw("check-active", "--goal", "G01", cwd=g.repo))
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo))
        stopped = g.path.read_bytes()
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo))
        for args in (("halt", "--goal", "G01", "--mark", "waiting_owner"), ("check-active", "--goal", "G01"),
                     ("new", "brief", "G01-a", "--base", "HEAD"), self.accept, self.accept[:-1]):
            with self.subTest(command=args[0]):
                self.ok(self.s.mw(*args, cwd=g.repo), 3)
        self.s.env["PASEO_AGENT_ID"] = "sup-2"
        self.ok(self.s.mw("takeover", "--goal", "G01", "--from", "sup-1", cwd=g.repo), 3)
        self.assertEqual(g.path.read_bytes(), stopped)
        self.assertFalse(self.lane["brief"].with_name("brief-r2.md").exists())
        self.assertFalse((g.d / "accepts.jsonl").exists())

    def test_takeover_continues_only_the_transferred_lead_and_rework(self):
        self.bind_lane()
        s, g = self.s, self.g
        self.ok(s.mw("accept", self.lane["handback"], "--decision", "REWORK", "--caught-by", "review"))
        s.env["PASEO_AGENT_ID"] = "sup-2"
        self.ok(s.mw("takeover", "--goal", "G01", "--from", "sup-1", cwd=g.repo))
        brief = self.lane["brief"]
        brief.with_name("brief-r2.md").write_text(brief.read_text().replace("round: 1", "round: 2")
                                                  .replace("handback-r1", "handback-r2"))
        args = ["bind", "G01-a", "--agent", "lead-G01-a", "--round", "2"]
        ledger = g.d / "accepts.jsonl"
        original = ledger.read_text()
        ledger.write_text(original.replace(self.lane["head"], self.lane["base"]))
        self.ok(s.mw(*args, cwd=g.repo), 3)
        ledger.write_text(original)
        self.ok(s.mw(*args, cwd=g.repo))
        self.ok(s.mw(*args, cwd=g.repo))
        self.assertEqual(ledger.read_text(), original)
        s.env["PASEO_AGENT_ID"] = "sup-1"
        self.ok(s.mw(*args, cwd=g.repo), 3)

    def test_takeover_does_not_resume_a_paused_goal(self):
        g = self.g
        self.ok(self.s.mw("halt", "--goal", "G01", "--mark", "waiting_owner", cwd=g.repo))
        self.s.env["PASEO_AGENT_ID"] = "sup-2"
        self.ok(self.s.mw("takeover", "--goal", "G01", "--from", "sup-1", cwd=g.repo))
        self.ok(self.s.mw("check-active", "--goal", "G01", cwd=g.repo), 3)
        self.assertIn("status: waiting_owner", g.path.read_text())
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo))
        self.assertIn("status: cancelled", g.path.read_text())

    def test_only_the_assigned_lead_can_open_a_scope_while_active(self):
        args = ["new", "brief", "G01-a1", "--base", "HEAD"]
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-b")
        self.ok(self.s.mw(*args, cwd=self.g.repo), 3)
        self.s.env["PASEO_AGENT_ID"] = "lead-G01-a"
        self.ok(self.s.mw(*args, cwd=self.g.repo))
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=self.g.repo))
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        self.ok(self.s.mw(*args, cwd=self.g.repo), 3)

    def test_competing_takeovers_only_one_wins_and_the_old_supervisor_cannot_act(self):
        g = self.g

        def take(agent):
            return subprocess.run([sys.executable, str(MW), "takeover", "--goal", "G01", "--from", "sup-1"],
                                  cwd=g.repo, env=dict(self.s.env, PASEO_AGENT_ID=agent), capture_output=True, text=True)

        candidates = ["sup-2", "sup-3"]
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            results = list(pool.map(take, candidates))
        self.assertCountEqual([r.returncode for r in results], [0, 3], results)
        winner = next(a for a, r in zip(candidates, results) if r.returncode == 0)
        self.assertIn(f"supervisor: {winner}\n", g.path.read_text())
        for args in (("check-active", "--goal", "G01"), ("halt", "--goal", "G01"), self.accept):
            self.ok(self.s.mw(*args, cwd=g.repo), 3)
        self.s.env["PASEO_AGENT_ID"] = winner
        self.ok(self.s.mw("check-active", "--goal", "G01", cwd=g.repo))
        self.ok(self.s.mw(*self.accept))

    def test_accept_rechecks_proof_even_after_a_successful_check(self):
        hb = self.lane["handback"]
        self.ok(self.s.mw("check-handback", hb))
        Path(self.lane["receipt"]).unlink()
        self.ok(self.s.mw(*self.accept), 1)
        log = self.g.d / "accepts.jsonl"
        self.assertFalse(log.exists())
        for decision in ("REWORK", "BLOCKED"):
            self.ok(self.s.mw("accept", hb, "--decision", decision, "--caught-by", "lead-diff"))
        before = log.read_bytes()
        self.ok(self.s.mw(*self.accept[:-1]), 1)
        self.assertEqual(log.read_bytes(), before)

    def bind_lane(self):
        self.s.write(self.s.mwh, {"guard/agents.jsonl": json.dumps(dict(agentId="lead-G01-a", provider="mw-lead",
                            by="sup-1", goal="G01", lane="G01-a", round="1")) + "\n"})
        self.ok(self.s.mw("bind", "G01-a", "--agent", "lead-G01-a", "--round", "1", cwd=self.g.repo))

    def test_goal_keeps_all_commands_across_notes_and_quoted_dashes(self):
        g = self.g
        cmd = ["python3", "-c", "assert 'left — right' != 'left'"]
        g.ds = [f"- D1 multiply — `{shlex.join(cmd)}` – then `{GATE_FULL}` — after merge",
                f"- D2 `mw verify --kind runtime -- {GATE_FULL}` — on the delivered build"]
        self.lane["serves"] = "D1, D2"
        brief = self.lane["brief"]
        brief.write_text(brief.read_text().replace("serves D1;", "serves D1, D2;"))
        g.write()
        self.bind_lane()
        self.ok(self.s.mw(*self.accept))
        self.ok(self.s.mw("integrate", "G01-a", cwd=g.gwt))
        g.gate()
        original = self.s.git(g.repo, "rev-parse", "main")
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo), 3)
        self.assertEqual(self.s.git(g.repo, "rev-parse", "main"), original)
        self.ok(self.s.mw("verify", "--", *cmd, cwd=g.gwt))
        self.assertIn("D2:", self.ok(self.s.mw("check-goal", g.path), 1).stdout)
        self.ok(self.s.mw("verify", "--kind", "runtime", "--", *shlex.split(GATE_FULL), cwd=g.gwt))
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo))

    def test_lane_progress_uses_decision_and_git_even_if_the_table_is_stale(self):
        self.bind_lane()
        g = self.g
        staffed = g.path.read_text()
        self.ok(self.s.mw(*self.accept))
        self.assertIn("| accepted |", g.path.read_text())
        self.ok(self.s.mw("integrate", "G01-a", cwd=g.gwt))
        self.assertIn("| merged |", g.path.read_text())

        def check(expected):
            before = g.path.read_bytes()
            out = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo)).stdout
            self.assertIn(f"G01-a r1 {expected} ", out)
            state = json.loads(self.ok(self.s.mw("status", "--control", cwd=g.repo)).stdout)
            self.assertEqual(state["goals"][0]["lanes"][0]["status"], expected)
            self.assertEqual(g.path.read_bytes(), before)

        g.path.write_text(staffed.replace("| staffed |", "| working |"))
        summary = self.ok(self.s.mw("status", cwd=g.repo)).stdout
        self.assertIn("0 working lanes", summary)
        g.path.write_text(staffed.replace("status: running", "status: landed"))
        check("merged")
        for stop in ("blocked", "cancelled"):
            g.path.write_text(staffed.replace("| staffed |", f"| {stop} |"))
            check(stop)
        g.path.write_text(staffed)
        self.ok(self.s.mw("accept", self.lane["handback"], "--decision", "REWORK", "--caught-by", "review"))
        check("rework")
        self.assertIn("| rework |", g.path.read_text())

    def test_requirement_versions_follow_the_assignment_and_acceptance(self):
        self.bind_lane()
        goal = self.g.path.read_text()
        brief = self.lane["brief"].read_text()
        for path, text in ((self.g.path, goal), (self.lane["brief"], brief)):
            path.write_text(text.replace("calc multiplies —", "calc divides —"))
            self.ok(self.s.mw(*self.accept), 1)
            path.write_text(text)
        self.ok(self.s.mw(*self.accept))
        self.g.path.write_text(goal.replace("calc multiplies —", "calc divides —"))
        self.ok(self.s.mw("integrate", "G01-a", cwd=self.g.gwt), 3)
        self.assertEqual(self.s.git(self.g.gwt, "rev-parse", "HEAD"), self.lane["base"])
        self.ok(self.s.mw(*self.accept), 3)  # A repeated notice cannot reaffirm the old version.
        self.ok(self.s.mw("accept", self.lane["handback"], "--decision", "REWORK", "--caught-by", "review"))
        self.g.path.write_text(self.g.path.read_text().replace("calc divides —", "calc multiplies integers —"))
        next_brief = self.lane["brief"].with_name("brief-r2.md")
        next_brief.write_text(brief.replace("round: 1", "round: 2").replace("handback-r1", "handback-r2")
                              .replace("calc multiplies —", "calc multiplies integers —"))
        self.ok(self.s.mw("bind", "G01-a", "--agent", "lead-G01-a", "--round", "2", cwd=self.g.repo))
        next_hb = self.lane["handback"].with_name("handback-r2.md")
        next_hb.write_text(self.lane["handback"].read_text().replace("round: 1", "round: 2"))
        self.ok(self.s.mw("accept", next_hb, "--decision", "ACCEPT", "--caught-by", "none"))
        self.ok(self.s.mw("integrate", "G01-a", cwd=self.g.gwt))

    def test_integrate_checks_decision_evidence_worktrees_and_goal_before_landing(self):
        self.bind_lane()
        g = self.g
        start = self.lane["base"]
        def integrate(code):
            self.ok(self.s.mw("integrate", "G01-a", cwd=g.gwt), code)
            if code:
                self.assertEqual(self.s.git(g.gwt, "rev-parse", "HEAD"), start)

        integrate(3)
        self.ok(self.s.mw(*self.accept))
        self.ok(self.s.mw("integrate", "G01-a", cwd=g.repo), 3)
        self.s.env["PASEO_AGENT_ID"] = "other"
        integrate(3)
        self.s.env["PASEO_AGENT_ID"] = "sup-1"
        for wt in (g.gwt, self.lane["wt"]):
            (wt / "draft").write_text("keep")
            integrate(3)
            (wt / "draft").unlink()
        hb = self.lane["handback"]
        text = hb.read_text()
        hb.write_text(text + "edited after review\n")
        integrate(3)
        hb.write_text(text)
        integrate(0)
        tip = self.s.git(g.gwt, "rev-parse", "HEAD")
        integrate(0)
        self.assertEqual(self.s.git(g.gwt, "rev-parse", "HEAD"), tip)
        g.gate()
        self.ok(self.s.mw("check-goal", g.path))
        self.s.commit(g.repo, {"other.txt": "owner's change"})
        self.ok(self.s.mw("check-goal", g.path), 1)
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo), 3)
        self.ok(self.s.mw("integrate", "G01", "--sync-base", cwd=g.gwt))
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo), 3)
        g.gate()
        self.ok(self.s.mw("integrate", "G01", cwd=g.repo))
        self.assertEqual(self.s.git(g.repo, "rev-parse", "main"), self.s.git(g.gwt, "rev-parse", "HEAD"))
        self.assertEqual((g.repo / "other.txt").read_text(), "owner's change")

    def test_blocked_lane_stops_delivery_even_when_merged_and_verified(self):
        self.bind_lane()
        g, s = self.g, self.s
        self.ok(s.mw(*self.accept))
        self.ok(s.mw("integrate", "G01-a", cwd=g.gwt))
        g.gate()
        self.ok(s.mw("check-goal", g.path))
        g.path.write_text(g.path.read_text().replace("| merged |", "| blocked |"))
        self.ok(s.mw("check-goal", g.path), 1)
        self.ok(s.mw("integrate", "G01", cwd=g.repo), 3)
        self.assertEqual(s.git(g.repo, "rev-parse", "main"), self.lane["base"])

    def test_integrate_refuses_conflicts_and_an_unaccepted_new_tip(self):
        self.bind_lane()
        self.ok(self.s.mw(*self.accept))
        g = self.g
        before = self.s.commit(g.gwt, {"calc.py": "# independent change\n"})
        self.ok(self.s.mw("integrate", "G01-a", cwd=g.gwt), 3)
        self.assertEqual(self.s.git(g.gwt, "status", "--porcelain"), "")
        self.assertEqual(self.s.git(g.gwt, "rev-parse", "HEAD"), before)
        self.s.commit(self.lane["wt"], {"calc.py": "# independent change\n", "late.txt": "not reviewed"})
        self.ok(self.s.mw("integrate", "G01-a", cwd=g.gwt), 3)
        self.assertFalse((g.gwt / "late.txt").exists())

    def test_bound_peer_owns_submitted_proof_even_after_a_lead_rerun(self):
        self.bind_lane()
        s, g = self.s, self.g
        s.env.update(MW_ROLE="peer", PASEO_AGENT_ID="peer-1")
        scope = g.lane("G01-a1", serves="A1")
        with (s.mwh / "guard/agents.jsonl").open("a") as log:
            log.write(json.dumps(dict(agentId="peer-1", provider="mw-peer", by="lead-G01-a", goal="G01",
                                      lane="G01-a1", round="1")) + "\n")
        s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        self.ok(s.mw("bind", "G01-a1", "--agent", "peer-1", "--round", "1", cwd=g.repo))
        hb, wt = scope["handback"], scope["wt"]
        accept = ["accept", hb, "--decision", "ACCEPT", "--caught-by", "lead-diff"]
        self.ok(s.mw("check-handback", hb, "--submit"), 3)
        self.ok(s.mw(*accept), 3)
        self.ok(s.mw("new", "review", hb, "--question", "Is it correct?"), 3)
        s.env.update(MW_ROLE="peer", PASEO_AGENT_ID="peer-1")
        self.ok(s.mw("check-handback", hb, "--submit"), 1)  # This check predated the assignment.
        current = last_path(self.ok(s.mw("verify", "--", *shlex.split(GATE_FULL), cwd=wt)))
        self.assertNotEqual(current, scope["receipt"])
        hb.unlink()
        self.ok(s.mw("new", "handback", scope["brief"], "--auto"))
        self.ok(s.mw("check-handback", hb, "--submit"))
        original = hb.read_text()
        saved = hb.with_suffix(".submitted.json")
        snapshot = saved.read_bytes()
        self.assertEqual(json.loads(snapshot)["handback"], original)
        self.ok(s.mw("check-handback", hb, "--submit"))
        s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        repeat = self.ok(s.mw("verify", "--again", "independent", "--", *shlex.split(GATE_FULL), cwd=wt))
        other = last_path(repeat)
        hb.write_text(original.replace(current, other))
        self.ok(s.mw("check-handback", hb), 1)
        self.ok(s.mw(*accept), 1)
        hb.write_text(original + "another note\n")
        self.ok(s.mw(*accept), 3)
        self.assertEqual(saved.read_bytes(), snapshot)
        self.assertFalse((g.d / "accepts.jsonl").exists())
        hb.write_text(original)
        self.ok(s.mw(*accept, "--receipt", other))
        row = json.loads((g.d / "accepts.jsonl").read_text())
        self.assertIn(current, row["evidence"]["receipts"])
        self.assertEqual(row["receipt"], other)
        saved.write_bytes(snapshot + b"\n")
        self.ok(s.mw("integrate", "G01-a1", cwd=self.lane["wt"]), 3)
        saved.write_bytes(snapshot)
        self.ok(s.mw("integrate", "G01-a1", cwd=self.lane["wt"]))

    def test_only_a_bound_lead_can_bind_its_own_peer_before_deciding(self):
        g = self.g
        self.s.env.update(MW_ROLE="peer", PASEO_AGENT_ID="peer-1")
        scope = g.lane("G01-a1", serves="A1")
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        log = self.s.mwh / "guard" / "agents.jsonl"
        log.parent.mkdir(exist_ok=True)
        log.write_text("".join(json.dumps(dict(agentId=agent, provider=provider, by=by, goal="G01", lane=task,
                                               round="1")) + "\n" for agent, provider, by, task in (
            ("lead-G01-a", "mw-lead", "sup-1", "G01-a"), ("peer-1", "mw-peer", "lead-G01-a", "G01-a1"),
            ("wrong", "mw-peer", "other", "G01-a1"), ("peer-2", "mw-peer", "lead-G01-a", "G01-a1"))))
        def bind(task, agent, code):
            self.ok(self.s.mw("bind", task, "--agent", agent, "--round", "1", cwd=g.repo), code)

        bind("G01-a1", "peer-1", 3)
        bind("G01-a", "lead-G01-a", 0)
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        goal = g.path.read_bytes()
        accept = ["accept", scope["handback"], "--decision", "ACCEPT", "--caught-by", "none"]
        self.ok(self.s.mw(*accept), 3)
        bind("G01-a1", "wrong", 3)
        bind("G01-a1", "peer-1", 0)
        bind("G01-a1", "peer-2", 3)
        self.s.env.update(MW_ROLE="peer", PASEO_AGENT_ID="peer-1")
        current = last_path(self.ok(self.s.mw("verify", "--", *shlex.split(GATE_FULL), cwd=scope["wt"])))
        scope["handback"].write_text(scope["handback"].read_text().replace(scope["receipt"], current))
        self.ok(self.s.mw("check-handback", scope["handback"], "--submit"))
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        self.ok(self.s.mw("integrate", "G01-a1", cwd=self.lane["wt"]), 3)
        self.ok(self.s.mw(*accept))
        self.ok(self.s.mw("integrate", "G01-a1", cwd=self.lane["wt"]))
        self.s.git(self.lane["wt"], "merge-base", "--is-ancestor", scope["head"], "HEAD")
        self.assertEqual(g.path.read_bytes(), goal)

    def test_blocked_scope_needs_the_bound_leads_missing_proofs_before_integration(self):
        scope = self.g.lane("G01-a1", serves="A1", status="blocked",
                            asks=[f"A1 multiply — `{GATE_FULL}` (serves A1; proof: receipt)",
                                  "A2 inspect zero (serves A1; proof: read)"],
                            states=["- A1: not_checked — no runner", "- A2: not_checked — interrupted"])
        hb = scope["handback"]
        original = hb.read_bytes()
        self.ok(self.s.mw("check-handback", hb))
        self.bind_lane()
        with (self.s.mwh / "guard/agents.jsonl").open("a") as log:
            log.write(json.dumps(dict(agentId="peer-1", provider="mw-peer", by="lead-G01-a", goal="G01",
                                      lane="G01-a1", round="1")) + "\n")
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        self.ok(self.s.mw("bind", "G01-a1", "--agent", "peer-1", "--round", "1", cwd=self.g.repo))
        self.s.env.update(MW_ROLE="peer", PASEO_AGENT_ID="peer-1")
        self.ok(self.s.mw("check-handback", hb, "--submit"))
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        accept = ["accept", hb, "--decision", "ACCEPT", "--caught-by", "lead-diff", "--once"]
        self.ok(self.s.mw(*accept, "--receipt", scope["receipt"]), 3)
        read = ["--takeover", "A2=read:calc.py:3"]
        self.ok(self.s.mw(*accept, "--takeover", "A1=receipt:" + scope["receipt"], *read), 1)
        run = self.ok(self.s.mw("verify", "--again", "takeover", "--", *shlex.split(GATE_FULL), cwd=scope["wt"]))
        proof = Path(last_path(run))
        args = [*accept, "--takeover", f"A1=receipt:{proof}"]
        self.ok(self.s.mw(*args), 1)
        for wt, command in ((self.lane["wt"], GATE_FULL), (scope["wt"], "python3 -c pass")):
            other = self.ok(self.s.mw("verify", "--again", "takeover", "--", *shlex.split(command), cwd=wt))
            self.ok(self.s.mw(*accept, "--takeover", "A1=receipt:" + last_path(other), *read), 1)
        hb.write_bytes(original.replace(b"A2: not_checked", b"A2: not_met"))
        self.ok(self.s.mw(*args), 1)
        hb.write_bytes(original)
        decisions = self.g.d / "accepts.jsonl"
        self.assertFalse(decisions.exists())
        self.ok(self.s.mw(*args, *read))
        self.ok(self.s.mw(*args, *read))
        row = json.loads(decisions.read_text())
        self.assertEqual((row["status"], row["by"], row["binding"]["agent"]), ("blocked", "lead-G01-a", "peer-1"))
        self.assertEqual(set(row["takeover"]), {"A1", "A2"})
        self.assertEqual(hb.read_bytes(), original)
        saved = proof.read_bytes()
        proof.write_bytes(saved + b"\n")
        self.ok(self.s.mw("integrate", "G01-a1", cwd=self.lane["wt"]), 3)
        proof.write_bytes(saved)
        self.ok(self.s.mw("integrate", "G01-a1", cwd=self.lane["wt"]))

    def test_lead_cannot_accept_a_dirty_scope(self):
        scope = self.g.lane("G01-a1", serves="A1")
        self.s.env.update(MW_ROLE="lead", PASEO_AGENT_ID="lead-G01-a")
        args = ["accept", scope["handback"], "--decision", "ACCEPT", "--caught-by", "none"]
        draft = scope["wt"] / "unfinished.txt"
        draft.write_text("not committed")
        self.ok(self.s.mw(*args), 1)
        self.assertFalse((self.g.d / "accepts.jsonl").exists())
        draft.unlink()
        self.ok(self.s.mw(*args))

    def test_duplicate_accept_after_archive_is_not_a_new_acceptance(self):
        self.ok(self.s.mw(*self.accept))
        log = self.g.d / "accepts.jsonl"
        before = log.read_bytes()
        self.s.git(self.g.repo, "worktree", "remove", self.lane["wt"])
        self.ok(self.s.mw(*self.accept))
        self.ok(self.s.mw(*self.accept[:-1]), 1)
        self.assertEqual(log.read_bytes(), before)

    def test_concurrent_notices_cannot_duplicate_or_reverse_a_decision(self):
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            results = list(pool.map(lambda _: self.s.mw(*self.accept), range(12)))
        for result in results:
            self.ok(result)
        log = self.g.d / "accepts.jsonl"
        self.assertEqual(len(log.read_text().splitlines()), 1)
        self.ok(self.s.mw("accept", self.lane["handback"], "--decision", "REWORK", "--caught-by", "review"))
        before = log.read_bytes()
        self.ok(self.s.mw(*self.accept), 3)
        self.assertEqual(log.read_bytes(), before)
        self.ok(self.s.mw(*self.accept[:-1]))  # deliberate revision, not a notice
        self.assertEqual(len(log.read_text().splitlines()), 3)

    def test_notice_key_includes_commit_and_an_old_replay_cannot_replace_a_new_one(self):
        self.ok(self.s.mw(*self.accept))
        old = self.lane["handback"].read_text()
        wt = self.lane["wt"]
        new_head = self.s.commit(wt, {"calc.py": MUL_CALC.replace("a * b", "b * a")})
        revised = old.replace(self.lane["head"], new_head, 1)
        self.lane["handback"].write_text(revised)
        self.ok(self.s.mw(*self.accept), 1)  # the receipt still belongs to the previous commit
        receipt = last_path(self.ok(self.s.mw("verify", "--", *shlex.split(GATE_FULL), cwd=wt)))
        self.lane["handback"].write_text(revised.replace(self.lane["receipt"], receipt))
        self.ok(self.s.mw(*self.accept))
        self.lane["handback"].write_text(old)
        self.ok(self.s.mw(*self.accept), 3)
        rows = (self.g.d / "accepts.jsonl").read_text().splitlines()
        self.assertEqual([json.loads(line)["head"] for line in rows], [self.lane["head"], new_head])

    def test_cancelled_lane_stays_closed_while_its_goal_runs(self):
        self.lane["status"] = "cancelled"
        self.g.write()
        self.ok(self.s.mw(*self.accept), 3)
        self.ok(self.s.mw("new", "brief", "G01-a", "--base", "HEAD", cwd=self.g.repo), 3)

    def test_previous_round_cannot_be_decided_by_a_late_notice(self):
        self.ok(self.s.mw("new", "brief", "G01-a", "--base", "HEAD", cwd=self.g.repo))
        self.ok(self.s.mw(*self.accept), 3)
        self.assertFalse((self.g.d / "accepts.jsonl").exists())


class Pause(Case):
    def test_pause_requires_the_assigned_supervisor_and_all_four_goal_records(self):
        g = Goal(self.s)
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        original = g.path.read_bytes()
        month = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m")
        journal = f"journal/{month}.md"
        self.s.write(g.d, {"reports/G01.md": "  \n", journal: "G010 waiting for review\n",
                           "decisions.md": "G02 await approval\n"})
        args = ("pause", "--goal", "G01")
        error = self.ok(self.s.mw(*args, cwd=g.repo), 3).stderr
        for name in ("reports/G01.md", "reports/G01-decision-needed.md", journal, "decisions.md"):
            self.assertIn(name, error)
        self.assertEqual(g.path.read_bytes(), original)
        self.s.write(g.d, {"reports/G01.md": "Waiting on schema approval", journal: "G01 no migration yet\n",
                           "decisions.md": "G01 ask before adding a column\n"})
        request = g.d / "reports/G01-decision-needed.md"
        request.symlink_to(g.d / "reports/G01.md")
        self.ok(self.s.mw(*args, cwd=g.repo), 3)
        request.unlink()
        request.write_text("May I add a column?")
        self.s.env["PASEO_AGENT_ID"] = "sup-2"
        self.ok(self.s.mw(*args, cwd=g.repo), 3)
        self.assertEqual(g.path.read_bytes(), original)
        self.s.env["PASEO_AGENT_ID"] = "sup-1"
        self.ok(self.s.mw(*args, cwd=g.repo))
        self.assertIn("status: waiting_owner", g.path.read_text())
        self.ok(self.s.mw("check-active", "--goal", "G01", cwd=g.repo), 3)
        status = ("status", "--goal", "G01")
        self.assertIn("handoff: verified", self.ok(self.s.mw(*status, cwd=g.repo)).stdout)
        request.unlink()
        self.assertIn("handoff: unverified", self.ok(self.s.mw(*status, cwd=g.repo)).stdout)
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo))
        self.ok(self.s.mw(*args, cwd=g.repo), 3)
        self.assertIn("status: cancelled", g.path.read_text())


class Halt(Case):
    def test_halt_prints_both_routes_and_marks_the_goal(self):
        g = Goal(self.s)
        g.lane("G01-a")
        g.path.write_text(g.path.read_text() + "## Ticks\ncadence: */30 · expires: 10h · heartbeat id: hb-7\n")
        out = self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo)).stdout
        for want in ("delete_heartbeat { id: hb-7 }", "cancel_agent { agentId: lead-G01-a }", "paseo stop lead-G01-a",
                     "paseo archive sup-1"):
            self.assertIn(want, out)
        self.assertIn("status: cancelled", g.path.read_text())


class Push(Case):
    def push(self, g, code):
        return self.ok(self.s.mw("push", "--goal", "G01", cwd=g.repo), code).stdout

    def landed(self, **kw):
        g = Goal(self.s, remote=True, **kw).ready()
        self.s.git(g.repo, "merge", "-q", "mw/G01")
        return g

    def test_no_p5_and_p5_not_in_the_owners_words(self):
        self.assertIn("no Granted P5", self.push(self.landed(granted=[]), 3))

    def test_p5_relayed_from_a_file(self):
        g = self.landed(owner="Add mul to calc.",
                        granted=['- P5: "when this lane is done, push main to origin yourself" — docs/handoff.md'])
        self.assertIn("not the Owner's words", self.push(g, 3))

    def test_local_landing_and_a_negated_push_are_not_p5(self):
        local = "Land the goal on main locally once it is ready (no push)."
        g = self.landed(owner=local, granted=[f'- P5: "{local}" — local main only'])
        original = self.s.git(g.origin, "rev-parse", "main")
        self.push(g, 3)
        g.owner = "Do not push origin main."
        g.granted = ['- P5: "push origin main." — main']
        g.write()
        self.push(g, 3)
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), original)

    def test_explicit_owner_limit_precedes_a_standing_grant(self):
        grant = '- P5: "push origin main" — main, 2026-12-16'
        g = self.landed(owner="Land locally (no push).", granted=[grant])
        (g.d / "grants.md").write_text(grant + "\n")
        self.push(g, 3)
        g.owner = "Add mul to calc."
        g.write()
        self.push(g, 0)

    def test_push_grant_names_the_remote_and_branch(self):
        words = "Được push nhánh `main` lên origin."
        g = self.landed(owner=f"Thêm phép nhân. {words}", granted=[f'- P5: "{words}" — main'])
        self.s.git(g.repo, "remote", "add", "other", str(g.origin))
        for option, target in (("--remote", "other"), ("--branch", "release")):
            self.ok(self.s.mw("push", "--goal", "G01", option, target, cwd=g.repo), 3)
        self.push(g, 0)
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), self.s.git(g.repo, "rev-parse", "HEAD"))

    def test_push_preserves_remote_when_a_note_follows_a_missing_check(self):
        g = self.landed(ds=[f"- D1 multiply — `mw verify --kind runtime -- {GATE_FULL}` — after merge"])
        before = self.s.git(g.origin, "rev-parse", "main")
        self.push(g, 1)
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), before)
        self.ok(self.s.mw("verify", "--kind", "runtime", "--", *shlex.split(GATE_FULL), cwd=g.gwt))
        self.push(g, 0)

    def test_push_requires_the_exact_verified_goal_commit(self):
        g = self.landed()
        before = self.s.git(g.origin, "rev-parse", "main")
        self.s.commit(g.repo, {"calc.py": MUL_CALC.replace("a * b", "a + b")})
        self.ok(self.s.mw("verify", "--gate", "full", cwd=g.repo), 1)
        self.push(g, 1)
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), before)

    def test_push_stops_if_head_moves_during_preflight(self):
        g = self.landed()
        before = self.s.git(g.origin, "rev-parse", "main")
        tip = self.s.git(g.repo, "rev-parse", "HEAD")
        # The first remote read coincides with a local commit, after mw has selected the goal tip.
        upload = self.s.root / "upload"
        upload.write_text(f'#!/bin/sh\ngit -C {shlex.quote(str(g.repo))} commit --allow-empty -qm later || exit 1\n'
                          'exec git-upload-pack "$@"\n')
        upload.chmod(0o755)
        self.s.git(g.repo, "config", "remote.origin.uploadpack", str(upload))
        self.push(g, 3)
        self.assertNotEqual(self.s.git(g.repo, "rev-parse", "HEAD"), tip)
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), before)

    def test_superseded_supervisor_cannot_push_even_with_p5(self):
        g = self.landed()
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-old")
        original = self.s.git(g.origin, "rev-parse", "main")
        self.push(g, 3)
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), original)

    def test_changed_accepted_handback_blocks_status_goal_and_push(self):
        g = self.landed()
        original = self.s.git(g.origin, "rev-parse", "main")
        hb = g.lanes["G01-a"]["handback"]
        hb.write_text(hb.read_text().replace(g.lanes["G01-a"]["receipt"], "/absent.json"))
        status = self.ok(self.s.mw("status", "--goal", "G01", cwd=g.repo)).stdout
        self.assertIn("NOT_READY", status)
        self.assertIn("D met 0/1", status)
        self.ok(self.s.mw("check-goal", g.path), 1)
        self.assertIn("G01-a r1", self.push(g, 1))
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), original)

    def test_p5_does_not_override_a_later_rejection_or_stop(self):
        g = self.landed()
        original = self.s.git(g.origin, "rev-parse", "main")
        self.ok(self.s.mw("accept", g.lanes["G01-a"]["handback"], "--decision", "REWORK", "--caught-by", "review"))
        self.assertIn("REWORK", self.push(g, 1))
        g.accept("G01-a")
        self.ok(self.s.mw("halt", "--goal", "G01", cwd=g.repo))
        self.assertIn("cancelled", self.push(g, 1))
        self.assertEqual(self.s.git(g.origin, "rev-parse", "main"), original)

    def test_origin_ahead_goal_not_ready_secret_and_success(self):
        g = self.landed()
        other = self.s.root / "other"
        self.s.git(self.s.root, "clone", "-q", str(g.origin), str(other))
        self.s.commit(other, {"remote.txt": "r"})
        self.s.git(other, "push", "-q", "origin", "main")
        self.assertIn("has commits HEAD lacks", self.push(g, 1))
        self.s.git(g.repo, "pull", "-q", "--no-rebase", "--no-edit", "origin", "main")
        self.s.commit(g.gwt, {"late.txt": "after the gate"})
        self.s.git(g.repo, "merge", "-q", "mw/G01")
        self.assertIn("not READY_TO_LAND", self.push(g, 1))
        g.gate()
        self.push(g, 1)  # The divergent merge on main has not been checked.
        self.s.env.update(MW_ROLE="supervisor", PASEO_AGENT_ID="sup-1")
        self.ok(self.s.mw("integrate", "G01", "--sync-base", cwd=g.gwt))
        g.gate()
        self.s.commit(g.repo, {"conf.py": 'API_KEY = "sk-' + "a" * 40 + '"\n'})
        self.s.git(g.gwt, "merge", "-q", "--ff-only", "main")
        g.gate()
        self.assertIn("secret", self.push(g, 1))
        for wt in (g.repo, g.gwt):
            self.s.git(wt, "reset", "-q", "--hard", "HEAD~1")
        self.assertIn("OK pushed", self.push(g, 0))
        self.assertEqual(self.s.git(g.repo, "ls-remote", "origin", "refs/heads/main").split()[0],
                         self.s.git(g.repo, "rev-parse", "HEAD"))

    def test_a_secret_already_on_the_remote_does_not_block(self):
        g = Goal(self.s, remote=True)
        self.s.commit(g.repo, {"old.py": 'API_KEY = "sk-' + "b" * 40 + '"\n'})
        self.s.git(g.repo, "push", "-q", "origin", "main")
        self.s.git(g.gwt, "reset", "-q", "--hard", "main")
        g.ready()
        self.s.git(g.repo, "merge", "-q", "mw/G01")
        self.assertIn("OK pushed", self.push(g, 0))

    def test_the_pre_push_example_lets_an_agent_push_only_through_mw_push(self):
        g = self.landed()
        g.path.write_text(g.path.read_text().replace("status: running", "status: landed"))
        hook = g.repo / ".git" / "hooks" / "pre-push"
        shutil.copy(KIT / "templates" / "repo" / "pre-push.example", hook)
        hook.chmod(0o755)
        self.s.env["MW_ROLE"] = "supervisor"
        self.s.env["PASEO_AGENT_ID"] = "sup-1"
        plain = subprocess.run(["git", "-C", str(g.repo), "push", "origin", "HEAD:refs/heads/main"], env=self.s.env,
                               capture_output=True, text=True)
        self.assertNotEqual(plain.returncode, 0)
        self.assertIn("mw push --goal", plain.stderr)
        self.assertIn("OK pushed", self.push(g, 0))


if __name__ == "__main__":
    unittest.main()
