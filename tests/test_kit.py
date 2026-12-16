"""The kit's own invariants (docs/system-design.md §12.2, §12.6, §17.1): budgets, rule → enforcement, ghost tools,
the status line, templates against their parsers, skills, and that slice-1 prompts name only what slice 1 built."""

import importlib.machinery
import importlib.util
import json
import subprocess
import sys
import re
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
SLICE1 = ["supervisor", "lead", "peer", "reviewer", "scout"]


def load_mw():
    loader = importlib.machinery.SourceFileLoader("mw_tool", str(KIT / "tools" / "mw"))
    spec = importlib.util.spec_from_loader("mw_tool", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


MW = load_mw()
DESIGN = (KIT / "docs" / "system-design.md").read_text()


def section(text, start, end):
    s = re.search(start, text, re.M)
    e = re.search(end, text[s.end():], re.M)
    return text[s.start(): s.end() + (e.start() if e else len(text))]


def build(role):
    return "\n".join((KIT / p).read_text().rstrip("\n") + "\n"
                     for p in ("contract/COMMON.md", f"roles/{role}.md", "contract/turn-end.md"))


class Budgets(unittest.TestCase):
    def test_every_prompt_under_its_ceiling(self):
        rows = re.findall(r"^\| `([^`]+\.md)` \| (\d+) \|", section(DESIGN, r"^### 12\.2", r"^### 12\.3"), re.M)
        self.assertGreaterEqual(len(rows), 8)
        for path, ceiling in rows:
            words = len((KIT / path).read_text().split())
            self.assertLessEqual(words, int(ceiling), path)

    def test_skills_and_the_agents_snippet(self):
        for skill in (KIT / "skills").glob("*/SKILL.md"):
            self.assertLessEqual(len(skill.read_text().split()), 600, skill)
        self.assertLessEqual(len((KIT / "templates" / "repo" / "AGENTS.md.snippet").read_text().split()), 300)


class Enforcement(unittest.TestCase):
    def setUp(self):
        text = (KIT / "contract" / "enforcement.md").read_text()
        self.ceiling = int(re.search(r"gap_ceiling:\s*(\d+)", text).group(1))
        self.rows = [[c.strip() for c in re.split(r"(?<!\\)\|", l)[1:-1]]
                     for l in text.splitlines() if re.match(r"^\| [A-Z]", l) and not l.startswith("| id ")]

    def test_each_common_rule_has_a_row_and_each_row_a_way_to_hold(self):
        common = {int(n) for r in self.rows for n in re.findall(r"COMMON (\d+)", r[2])}
        self.assertTrue(set(range(1, 16)) <= common, sorted(set(range(1, 16)) - common))
        evals = {int(n) for n in re.findall(r"^\| E(\d+) \|", section(DESIGN, r"^### 17\.2", r"^### 17\.3"), re.M)}
        for r in self.rows:
            self.assertEqual(len(r), 5, r[0])
            used = {int(n) for n in re.findall(r"\bE(\d+)\b", r[4])}
            self.assertTrue(used <= evals, (r[0], used - evals))
            self.assertTrue(r[4] == "GAP" or used or not r[3].startswith("-"), r[0])

    def test_gaps_stay_under_the_ceiling(self):
        gaps = [r[0] for r in self.rows if r[4] == "GAP"]
        self.assertLessEqual(len(gaps), self.ceiling, gaps)


class Prompts(unittest.TestCase):
    def test_no_ghost_tools_for_roles_without_them(self):
        data = json.loads((KIT / "paseo" / "providers.json").read_text())
        for role, spec in data["roles"].items():
            if not spec.get("disable_paseo"):
                continue
            off = data["disabled_paseo_tools"] + spec.get("disable_extra", [])
            text = build(role)
            self.assertEqual([t for t in off if re.search(rf"\b{t}\b", text)], [], role)
            for tool in spec.get("exclude_tools", []):
                self.assertNotRegex(roles_text(role), rf"`{tool}`|\b{tool} tool\b", role)

    def test_turn_end_is_last_and_no_prompt_names_a_background_job(self):
        turn_end = (KIT / "contract" / "turn-end.md").read_text().rstrip()
        for role in SLICE1 + ["director"]:
            self.assertTrue(build(role).rstrip().endswith(turn_end), role)
        for f in list((KIT / "roles").glob("*.md")) + [KIT / "contract" / "COMMON.md"]:
            self.assertNotRegex(f.read_text(), r"WAITING <job>|WAITING job", f.name)

    def test_slice_one_prompts_name_only_built_commands_and_skills(self):
        text = "\n".join(build(r) for r in SLICE1)
        named = set(re.findall(r"`mw ([a-z][a-z-]+)", text))
        built = set(re.findall(r"^\s+mw (?:\[-C DIR\] )?([a-z][a-z-]+)", MW.__doc__, re.M))
        self.assertTrue(named, "prompts name mw commands")
        self.assertEqual(sorted(named - built), [])
        skills = set(re.findall(r"skill `(mw-[a-z-]+)`", text))
        self.assertEqual(sorted(s for s in skills if not (KIT / "skills" / s / "SKILL.md").exists()), [])


def roles_text(role):
    return (KIT / "roles" / f"{role}.md").read_text()


class MethodLibrary(unittest.TestCase):
    def test_catalog_covers_the_pinned_inventory_with_bounded_routes(self):
        root = KIT / "skills/mw-method"
        catalog = json.loads((root / "catalog.json").read_text())
        research = (KIT / "docs/research/pstack-slp.md").read_text()
        def names(n):
            part = section(research, rf"^## {n}\.", rf"^## {n + 1}\.")
            return set(re.findall(r"^\| \[?`([a-z-]+)`", part, re.M))
        plays, principles = names(3), names(5)
        self.assertEqual((len(plays), len(principles)), (22, 24))
        self.assertEqual(set(catalog["playbooks"]), plays)
        self.assertEqual({p.stem for p in (root / "principles").glob("*.md")}, principles)
        routes = catalog["routes"]
        for source, target in catalog["playbooks"].items():
            if source in ("autopilot-full", "babysit", "shipping", "opening-a-pr"):
                self.assertIsNone(target)
            else:
                self.assertIn(target, routes)
        used, triggers = set(), set()
        for topic, route in routes.items():
            self.assertTrue(route["when"].strip() and route["when"] not in triggers, topic)
            triggers.add(route["when"])
            self.assertTrue(set(route["roles"]) <= set(SLICE1 + ["director"]))
            selected = route["principles"]
            self.assertTrue(1 <= len(selected) <= 3 and len(set(selected)) == len(selected), topic)
            used.update(selected)
            guide = (root / route["guide"]).resolve()
            self.assertTrue(guide.is_relative_to(KIT / "skills"), topic)
            words = len(guide.read_text().split())
            words += sum(len((root / "principles" / f"{name}.md").read_text().split()) for name in selected)
            self.assertLessEqual(words, 500, topic)
        self.assertEqual(used, principles)

    def test_deep_references_stay_local_and_source_vocabulary_has_a_translation(self):
        root = KIT / "skills/mw-method"
        routes = json.loads((root / "catalog.json").read_text())["routes"]
        for route in routes.values():
            if "deep" in route:
                ref = (root / route["deep"]).resolve(strict=True)
                self.assertTrue(ref.is_relative_to(root / "references") and ref.is_file(), ref)
        adapter = (root / "adapter.md").read_text()
        upstream = r"\b(?:Task|subagent_type|AskQuestion|readonly|cloud_base_branch|agent-transcripts)\b|/loop\b|\.cursor/"
        for path in root.rglob("*.md"):
            if path.name != "adapter.md":
                for term in re.findall(upstream, path.read_text()):
                    self.assertIn(f"`{term}`", adapter, path)

    def test_formal_example_rejects_a_lost_completion_and_checks_all_cut_points(self):
        script = KIT / "skills/mw-formal-verify/examples/handoff.py"
        for mode, code in (("read-first", 1), ("watch-first", 0)):
            out = subprocess.run([sys.executable, str(script), mode], text=True, capture_output=True)
            self.assertEqual(out.returncode, code, out.stderr)
            report = json.loads(out.stdout)
            self.assertEqual(report["orders"], 3)
            self.assertEqual(report["lost"], [["read", "finish", "watch"]] if code else [])


class StatusLine(unittest.TestCase):
    def test_every_form_of_section_8_11(self):
        cases = {
            "HANDBACK /home/x/.mingwei/repos/app/lanes/G07-a/handback-r1.md completed": ("HANDBACK", "status", "completed"),
            "HANDBACK /tmp/h.md reopen": ("HANDBACK", "status", "reopen"),
            "HANDBACK inline ok": ("HANDBACK", "verdict", "ok"),
            "HANDBACK inline not_yet": ("HANDBACK", "verdict", "not_yet"),
            "HANDBACK inline partial": ("HANDBACK", "verdict", "partial"),
            "HANDBACK inline blocked": ("HANDBACK", "verdict", "blocked"),
            "QUESTION Which port does the API use in tests?": ("QUESTION", "question", "Which port does the API use in tests?"),
            "WAITING agents 21baec99,3f2a": ("WAITING", "agents", ["21baec99", "3f2a"]),
            "WAITING agents 21baec99, 3f2a": ("WAITING", "agents", ["21baec99", "3f2a"]),
        }
        for line, (kind, key, value) in cases.items():
            got = MW.parse_status_line(line + "\nmore detail")
            self.assertEqual((got["kind"], got[key], got["first"]), (kind, value, True), line)

    def test_a_status_line_that_is_not_first_is_found_and_marked(self):
        got = MW.parse_status_line("Done, here is the summary.\n\nHANDBACK /tmp/h.md partial\nmore")
        self.assertEqual((got["kind"], got["status"], got["first"]), ("HANDBACK", "partial", False))
        self.assertIsNone(MW.parse_status_line("All done!"))
        self.assertIsNone(MW.parse_status_line("HANDBACK /tmp/h.md finished"))


class Templates(unittest.TestCase):
    def test_fields_the_checks_read_are_in_the_templates(self):
        goal = MW.read_form(KIT / "templates" / "goal.md")
        self.assertEqual(list(goal[0]), ["schema", "id", "repo", "status", "supervisor", "parent", "base", "branch"])
        for s in ("from the owner", "done when", "granted", "lanes", "ticks"):
            self.assertIn(s, goal[1])
        self.assertIn("D1", MW.criteria(goal[1]["done when"], "D"))
        self.assertEqual(MW.table(goal[1]["lanes"]), [])
        self.assertIn("status", MW.table(goal[1]["lanes"] + ["| G07-a | x | p | b | 1 | D1 | working |"])[0])
        brief = MW.read_form(KIT / "templates" / "brief.md")
        self.assertTrue({"schema", "id", "round", "base", "branch", "worktree", "handback"} <= set(brief[0]))
        for s in ("from the owner", "granted", "done when", "expected area", "answers"):
            self.assertIn(s, brief[1])
        asks = MW.criteria(brief[1]["done when"], "A")
        self.assertEqual((asks["A1"]["serves"], asks["A1"]["proof"], asks["A2"]["proof"]), (["D1"], "receipt", "read"))
        hb = MW.read_form(KIT / "templates" / "handback.md")
        self.assertTrue({"schema", "id", "round", "status", "base", "head", "branch"} <= set(hb[0]))
        for s in ("criteria", "changed", "verified", "untested", "failed", "unknown", "temporary", "suppressions",
                  "checks added"):
            self.assertIn(s, hb[1])
        got, bad = MW.handback_criteria(hb[1]["criteria"])
        self.assertEqual((sorted(got), bad), (["A1", "A2", "A3"], []))
        self.assertIn(hb[0]["status"].split()[0], MW.STATUSES)
        multi = MW.read_form(KIT / "templates" / "multi-goal.md")
        self.assertEqual(list(multi[0]), ["schema", "id", "repos", "status", "director"])

    def test_skill_front_matter(self):
        for skill in (KIT / "skills").iterdir():
            text = (skill / "SKILL.md").read_text()
            m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertTrue(m, skill)
            self.assertEqual(m.group(1).strip(), skill.name)
            self.assertLessEqual(len(m.group(2)), 1024)

    def test_rules_file_of_the_guard_has_a_block_and_an_allow_per_rule(self):
        rules = json.loads((KIT / "extensions" / "mw-guard.rules.json").read_text())
        for rule in rules["deny"]:
            self.assertTrue(rule["blocks"] and rule["allows"], rule["id"])


if __name__ == "__main__":
    unittest.main()
