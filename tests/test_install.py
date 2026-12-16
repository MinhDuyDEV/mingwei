"""./install in a temporary HOME with a stand-in Paseo CLI (docs/system-design.md §17.1: Provider, Phòng pi,
Installer)."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
STUB = """#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
with open(os.environ["STUB_LOG"], "a") as f:
    f.write(" ".join(args) + "\\n")
if args[:1] == ["status"]:
    home = args[args.index("--home") + 1]
    cfg = json.load(open(os.path.join(home, "config.json")))
    names = ["pi"] + list(cfg.get("agents", {}).get("providers", {}))
    print(json.dumps({"daemonVersion": "0.20.2", "providers": [{"provider": n, "available": True, "error": None}
                                                                for n in names]}))
"""
USER_PROFILE = {"id": "my-claude", "name": "Mine", "provider": "claude", "model": "opus"}
EDITED_PEER = {"id": "mw-peer", "name": "mw Peer", "provider": "pi", "model": "hive/hive-deepseek-v4.1-flash",
               "thinkingOptionId": "high", "notes": "my notes"}  # the Owner's pick, on mw-peer's list: kept
EDITED_SCOUT = {"id": "mw-scout", "name": "mw Scout", "provider": "pi", "model": "my/own-model",
                "thinkingOptionId": "low", "notes": "scout notes"}  # off mw-scout's list: model, thinking, notes reset


class Install(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="mw-install-")).resolve()
        self.home = self.root / "home"
        pi = self.home / ".pi" / "agent"
        for d in ("bin", "extensions", "skills/ui-ux", "sessions"):
            (pi / d).mkdir(parents=True)
        (pi / "bin" / "pi").write_text("#!/bin/sh\necho 1.8.0\n")
        (pi / "bin" / "pi").chmod(0o755)
        (pi / "SYSTEM.md").write_text("core rules\n")
        (pi / "auth.json").write_text("{}")
        (pi / "extensions" / "other.ts").write_text("export default () => {}\n")
        (pi / "skills" / "ui-ux" / "SKILL.md").write_text("---\nname: ui-ux\ndescription: x\n---\n")
        self.utils = json.dumps({"disabledTools": ["edit"], "shellBg": {"autoBackgroundMs": 30000}}, indent=2)
        (pi / "pi-utils.json").write_text(self.utils)
        self.paseo = self.home / ".paseo"
        self.paseo.mkdir()
        self.config = {"version": 1, "daemon": {"listen": "127.0.0.1:6767", "agentProfiles": [USER_PROFILE, EDITED_PEER, EDITED_SCOUT]},
                       "agents": {"providers": {"pi": {"enabled": True}}, "resumeOnStartup": True}}
        self.config_text = json.dumps(self.config, indent=1)
        (self.paseo / "config.json").write_text(self.config_text)
        stub = self.root / "paseo-stub"
        stub.write_text(STUB)
        stub.chmod(0o755)
        self.log = self.root / "stub.log"
        # Apple's Python 3.9 otherwise populates HOME/Library with interpreter caches before install runs.
        self.env = dict(os.environ, HOME=str(self.home), PASEO_CLI=str(stub), STUB_LOG=str(self.log),
                        PYTHONDONTWRITEBYTECODE="1")
        for k in ("MW_HOME", "PASEO_HOME", "MW_ROLE"):
            self.env.pop(k, None)
        self.mw = self.home / ".mingwei"
        self.pi = pi

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_install(self, *args, code=0):
        out = subprocess.run([sys.executable, str(KIT / "install"), *args], env=self.env, capture_output=True,
                             text=True, cwd=str(self.root))
        self.assertEqual(out.returncode, code, out.stdout + out.stderr)
        return out.stdout

    def cfg(self):
        return json.loads((self.paseo / "config.json").read_text())

    def test_plan_writes_nothing(self):
        out = self.run_install("plan")
        self.assertIn("config", out)
        self.assertFalse(self.mw.exists())
        self.assertEqual((self.paseo / "config.json").read_text(), self.config_text)

    def test_apply_providers_profiles_room_links_backup_and_a_second_run(self):
        out = self.run_install("apply")
        providers = self.cfg()["agents"]["providers"]
        roles = json.loads((KIT / "paseo" / "providers.json").read_text())["roles"]
        self.assertEqual(providers["pi"], {"enabled": True})
        disabled = json.loads((KIT / "paseo" / "providers.json").read_text())["disabled_paseo_tools"]
        for role in ("supervisor", "lead", "peer", "reviewer", "scout"):
            p = providers[f"mw-{role}"]
            self.assertEqual(p["command"][0], str(self.pi / "bin" / "pi"))
            self.assertEqual((p["env"]["MW_ROLE"], p["env"]["PI_CODING_AGENT_DIR"]), (role, str(self.mw / "pi-room")))
            self.assertNotIn("HOME", p["env"])  # only a lab moves HOME
            build = Path(p["command"][p["command"].index("--append-system-prompt") + 1])
            text = build.read_text()
            self.assertTrue(text.startswith((KIT / "contract" / "COMMON.md").read_text().rstrip("\n")))
            self.assertTrue(text.rstrip().endswith((KIT / "contract" / "turn-end.md").read_text().rstrip()))
            self.assertIn((KIT / "roles" / f"{role}.md").read_text().strip(), text)
            off = p.get("paseoTools", {}).get("disabledTools", [])
            if role in ("peer", "reviewer", "scout"):
                self.assertTrue(set(disabled) <= set(off), role)
                self.assertTrue({"subscribe_change_request", "unsubscribe_change_request"} <= set(off), role)
            else:
                self.assertEqual(off, [])
            self.assertEqual("start_workspace_script" in off, role == "scout")
            self.assertEqual("--exclude-tools" in p["command"], role in ("reviewer", "scout"))
            if role in ("reviewer", "scout"):
                self.assertEqual(p["command"][p["command"].index("--exclude-tools") + 1], "edit,write")
            self.assertEqual([(m["id"], m["isDefault"], [t["id"] for t in m["thinkingOptions"]]) for m in p["models"]],
                             [(m["id"], i == 0, [m["thinking"]]) for i, m in enumerate(roles[role]["models"])], role)
        self.assertNotIn("mw-director", providers)
        profiles = self.cfg()["daemon"]["agentProfiles"]
        self.assertEqual(profiles[0]["id"], "mw-supervisor")
        self.assertIn(USER_PROFILE, profiles)
        peer = next(x for x in profiles if x["id"] == "mw-peer")
        self.assertEqual((peer["model"], peer["thinkingOptionId"], peer["notes"], peer["provider"]),
                         ("hive/hive-deepseek-v4.1-flash", "high", "my notes", "mw-peer"))
        scout = next(x for x in profiles if x["id"] == "mw-scout")
        kit_scout = next(x for x in json.loads((KIT / "paseo" / "profiles.json").read_text())["profiles"]
                         if x["id"] == "mw-scout")
        self.assertEqual((scout["model"], scout["thinkingOptionId"], scout["notes"]),
                         (kit_scout["model"], kit_scout["thinkingOptionId"], kit_scout["notes"]))
        self.assertIn("profile mw-scout: reset 'my/own-model'", out)
        self.assertEqual({x["id"] for x in profiles if x["id"].startswith("mw-")},
                         {"mw-supervisor", "mw-lead", "mw-peer", "mw-peer-strong", "mw-reviewer", "mw-scout"})
        room = self.mw / "pi-room"
        for entry in self.pi.iterdir():
            if entry.name == "pi-utils.json":
                continue
            self.assertEqual(os.readlink(room / entry.name), str(entry))
        utils = json.loads((room / "pi-utils.json").read_text())
        self.assertFalse((room / "pi-utils.json").is_symlink())
        self.assertEqual(utils["disabledTools"], ["edit", "bash", "shell_status", "shell_kill"])
        self.assertEqual((self.pi / "pi-utils.json").read_text(), self.utils)
        self.assertEqual(os.readlink(self.mw / "kit"), str(KIT))
        self.assertEqual(os.readlink(self.home / ".local" / "bin" / "mw"), str(KIT / "tools" / "mw"))
        self.assertEqual(os.readlink(self.pi / "extensions" / "mw-guard.ts"), str(KIT / "extensions" / "mw-guard.ts"))
        for skill in ("mw-goal", "mw-recover", "mw-adopt-repo", "mw-method", "mw-verify", "mw-formal-verify"):
            self.assertEqual(os.readlink(self.home / ".agents" / "skills" / skill), str(KIT / "skills" / skill))
        backups = list((self.mw / "backups").iterdir())
        self.assertEqual(len(backups), 1)
        self.assertEqual((backups[0] / "config.json").read_text(), self.config_text)
        self.assertIn("reload --home", self.log.read_text())
        self.assertIn("nothing to change", self.run_install("apply"))
        self.assertEqual(len(list((self.mw / "backups").iterdir())), 1)
        self.assertIn("verify: ok", self.run_install("verify"))

    def test_slice_two_profiles_and_director_state_are_local_and_reversible(self):
        self.run_install("apply", "--slice", "2")
        self.assertTrue((self.mw / "director/parts").is_dir())
        self.run_install("verify", "--slice", "2")
        cfg = self.cfg()
        profiles = cfg["daemon"]["agentProfiles"]
        director = next(p for p in profiles if p["id"] == "mw-director")
        models = cfg["agents"]["providers"]["mw-director"]["models"]
        self.assertEqual(models[0]["id"], director["model"])
        profiles.remove(director)
        (self.paseo / "config.json").write_text(json.dumps(cfg))
        self.assertIn("profile mw-director missing", self.run_install("verify", "--slice", "2", code=1))
        self.run_install("apply", "--slice", "2")
        self.run_install("rollback")
        self.assertEqual(self.cfg(), cfg)

    def test_verify_flags_competing_orchestration_without_changing_skills(self):
        self.run_install("apply")
        skill = self.home / ".agents/skills/paseo-committee/SKILL.md"
        skill.parent.mkdir()
        skill.write_text("local instructions")
        self.assertIn("paseo-committee", self.run_install("verify", code=1))
        self.assertEqual(skill.read_text(), "local instructions")

    def test_verify_reports_disabled_paseo_groups(self):
        self.run_install("apply")
        config = self.cfg()
        for group in ("orchestration", "schedules"):
            with self.subTest(group=group):
                config["daemon"]["tools"] = {"enabled": True, "groups": {group: False}}
                (self.paseo / "config.json").write_text(json.dumps(config))
                out = self.run_install("verify", code=1)
                self.assertIn(f"daemon.tools.groups.{group}", out)
                self.assertEqual(self.cfg(), config)

    def test_rollback_restores_the_config_and_removes_the_links(self):
        self.run_install("apply")
        self.run_install("rollback")
        self.assertEqual((self.paseo / "config.json").read_text(), self.config_text)
        self.assertFalse(os.path.lexists(self.home / ".local" / "bin" / "mw"))
        self.assertFalse(os.path.lexists(self.pi / "extensions" / "mw-guard.ts"))
        self.assertFalse((self.mw / "pi-room").exists())
        self.assertTrue((self.pi / "extensions" / "other.ts").exists())
        self.assertIn("nothing to roll back", self.run_install("rollback"))

    def test_a_file_of_the_owner_in_the_way_is_left_alone(self):
        (self.home / ".local" / "bin").mkdir(parents=True)
        (self.home / ".local" / "bin" / "mw").write_text("mine")
        out = self.run_install("apply", code=1)
        self.assertIn("! conflict", out)
        self.assertEqual((self.home / ".local" / "bin" / "mw").read_text(), "mine")
        self.assertEqual((self.paseo / "config.json").read_text(), self.config_text)
        self.assertFalse(self.mw.exists())
        (self.home / ".local/bin/mw").unlink()
        self.run_install("apply")
        (self.home / ".local/bin/mw").unlink()
        (self.home / ".local/bin/mw").write_text("mine")
        self.run_install("verify", code=1)

    def test_invalid_json_stops_before_writing(self):
        for path in (self.paseo / "config.json", self.pi / "pi-utils.json"):
            with self.subTest(path=path):
                original = path.read_bytes()
                path.write_bytes(original + b" trailing")
                self.run_install("apply", code=1)
                self.assertEqual(path.read_bytes(), original + b" trailing")
                self.assertFalse(self.mw.exists())
                self.assertFalse(self.log.exists())
                path.write_bytes(original)

    def test_each_changed_apply_has_an_independent_undo(self):
        self.run_install("apply")
        config = self.cfg()
        (self.pi / "extra.md").write_text("added later")
        self.run_install("apply")
        self.assertEqual(len(list((self.mw / "backups").glob("*/manifest.json"))), 2)
        preview = self.run_install("rollback", "--dry-run")
        self.assertIn(str(self.mw / "pi-room/extra.md"), preview)
        self.assertTrue((self.mw / "pi-room/extra.md").is_symlink())
        self.run_install("rollback")
        self.assertFalse((self.mw / "pi-room/extra.md").exists())
        self.assertEqual(self.cfg(), config)
        self.run_install("rollback")
        self.assertEqual((self.paseo / "config.json").read_text(), self.config_text)

    def test_rollback_does_not_overwrite_later_edits_or_partially_undo(self):
        self.run_install("apply")
        config = self.paseo / "config.json"
        installed = config.read_bytes()
        edited = dict(self.cfg(), extra="Owner edit")
        config.write_text(json.dumps(edited))
        self.run_install("rollback", code=1)
        self.assertEqual(self.cfg(), edited)
        self.assertTrue((self.home / ".local/bin/mw").is_symlink())
        config.write_bytes(installed)
        self.run_install("rollback")
        self.assertEqual(config.read_text(), self.config_text)

    def test_lab_rollback_preserves_sessions_and_restores_existing_room_settings(self):
        lab = self.root / "lab"
        room = lab / "mingwei/pi-room"
        self.run_install("apply", "--lab", str(lab))
        session = room / "sessions/after.jsonl"
        session.write_text("session data")
        utils = room / "pi-utils.json"
        original = utils.read_bytes()
        (self.pi / "pi-utils.json").write_text('{"disabledTools":["other"]}')
        self.run_install("apply", "--lab", str(lab))
        self.assertNotEqual(utils.read_bytes(), original)
        self.run_install("rollback", "--lab", str(lab))
        self.assertEqual(utils.read_bytes(), original)
        self.run_install("rollback", "--lab", str(lab))
        self.assertEqual(session.read_text(), "session data")
        self.assertFalse(utils.exists())

    def test_rollback_after_interrupted_config_write(self):
        # Stop the real installer at its final rename, after it installed the links.
        script = '''import os, runpy, sys
config = os.path.join(os.environ["HOME"], ".paseo", "config.json")
def stop(event, args):
    if event == "os.rename" and args[1] == config:
        os._exit(77)
sys.addaudithook(stop)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")'''
        ran = subprocess.run([sys.executable, "-c", script, str(KIT / "install"), "apply"],
                             env=self.env, cwd=self.root, capture_output=True)
        self.assertEqual(ran.returncode, 77, ran.stderr)
        cli = self.home / ".local/bin/mw"
        self.assertTrue(cli.is_symlink())
        self.run_install("apply", code=1)
        self.run_install("verify", code=1)
        self.run_install("rollback")
        self.assertFalse(os.path.lexists(cli))
        self.assertEqual((self.paseo / "config.json").read_text(), self.config_text)

    @unittest.skipUnless(sys.platform == "darwin", "macOS lab sandbox")
    def test_lab_provider_and_its_shell_cannot_read_outside_the_lab(self):
        lab = self.root / "lab"
        outside = self.home / "private.txt"
        outside.write_text("outside\n")
        self.run_install("apply", "--lab", str(lab))
        (lab / "home/alias").symlink_to(outside)
        subprocess.run(["git", "init", "-q", str(lab)], env=self.env, check=True)
        provider = json.loads((lab / "paseo/config.json").read_text())["agents"]["providers"]["mw-supervisor"]
        pi = self.pi / "bin/pi"
        pi.write_text('''#!/bin/sh
set -eu
cat "$HOME/.mingwei/kit/templates/report.md" >/dev/null
cat "$2" >"$HOME/prompt"
git rev-parse --git-dir >/dev/null
if read -r line <"$OUTSIDE"; then exit 10; fi
if /bin/sh -c 'cat "$HOME/alias"'; then exit 11; fi
exit 0
''')
        run = subprocess.run(provider["command"], cwd=lab, text=True, capture_output=True,
                             env=dict(self.env, **provider["env"], OUTSIDE=str(outside)))
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual((lab / "home/prompt").read_bytes(), (lab / "build/supervisor.md").read_bytes())

    def test_lab_runtime_keeps_its_own_generated_pi_files_after_restart(self):
        lab = self.root / "lab"
        room = lab / "mingwei/pi-room"
        self.run_install("apply", "--lab", lab)
        for name in ("auth.json", "models-store.json"):
            (self.pi / name).write_text("{}")
            self.assertFalse((room / name).is_symlink())
            (room / name).write_text("local")
        self.run_install("apply", "--lab", lab)
        self.run_install("verify", "--lab", lab)
        self.assertEqual((room / "models-store.json").read_text(), "local")

    def test_lab_leaves_home_alone(self):
        lab = self.root / "lab"
        before = sorted(str(p) for p in self.home.rglob("*"))
        self.run_install("apply", "--lab", str(lab))
        self.assertEqual(sorted(str(p) for p in self.home.rglob("*")), before)
        room = lab / "mingwei" / "pi-room"
        self.assertTrue((room / "extensions").is_dir() and not (room / "extensions").is_symlink())
        self.assertTrue((room / "sessions").is_dir() and not (room / "sessions").is_symlink())
        self.assertEqual(os.readlink(room / "extensions" / "mw-guard.ts"), str(KIT / "extensions" / "mw-guard.ts"))
        self.assertEqual(os.readlink(room / "extensions" / "other.ts"), str(self.pi / "extensions" / "other.ts"))
        self.assertEqual(os.readlink(room / "skills" / "mw-goal"), str(KIT / "skills" / "mw-goal"))
        self.assertTrue((room / "skills" / "mw-method" / "references" / "bugfix.md").is_file())
        for skill in ("mw-verify", "mw-formal-verify"):
            self.assertTrue((room / "skills" / skill / "SKILL.md").is_file())
        self.assertEqual(os.readlink(lab / "bin" / "mw"), str(KIT / "tools" / "mw"))
        lab_cfg = json.loads((lab / "paseo" / "config.json").read_text())
        peer = lab_cfg["agents"]["providers"]["mw-peer"]
        prompt = Path(peer["command"][peer["command"].index("--append-system-prompt") + 1])
        self.assertTrue(prompt.is_relative_to(lab) and prompt.is_file())
        env = peer["env"]
        self.assertEqual((env["MW_HOME"], env["HOME"]), (str(lab / "mingwei"), str(lab / "home")))
        self.assertEqual(os.readlink(lab / "home" / ".mingwei"), str(lab / "mingwei"))


if __name__ == "__main__":
    unittest.main()
