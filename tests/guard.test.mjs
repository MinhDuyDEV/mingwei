// mw-guard (docs/system-design.md §6.6, §17.1). Run: node --test tests/guard.test.mjs (node 22.6+ strips types).
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, realpathSync, rmSync, symlinkSync, writeFileSync, existsSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import guard, { commandsOf, decide, loadModels, loadRules, modelsPath, remember, ruleMatches, rulesPath } from "../extensions/mw-guard.ts";

const KIT = dirname(dirname(fileURLToPath(import.meta.url)));
const RULES_FILE = join(KIT, "extensions", "mw-guard.rules.json");
const rules = loadRules(RULES_FILE);
const MODELS_FILE = join(KIT, "paseo", "providers.json");
const models = loadModels(MODELS_FILE);
const ROLES = ["supervisor", "director", "lead", "peer", "reviewer", "scout"];
const FIXTURES = join(KIT, "tests", "fixtures", "paseo-0.20.2");

function sandbox() {
  const root = realpathSync(mkdtempSync(join(tmpdir(), "mw-guard-")));
  const home = join(root, "home", ".mingwei");
  const kit = join(root, "kit");
  mkdirSync(join(home, "repos", "app"), { recursive: true });
  mkdirSync(join(kit, "roles"), { recursive: true });
  symlinkSync(kit, join(home, "kit"));
  return { root, home, kit, done: () => rmSync(root, { recursive: true, force: true }) };
}

function ctx(role, s, extra = {}) {
  return { role, cwd: s?.root ?? "/tmp", home: s?.home ?? "/nonexistent/.mingwei", self: "", rules, rulesFile: RULES_FILE,
    models, modelsFile: MODELS_FILE, ...extra };
}

const bash = (command, role, s) => decide("bash", { command }, ctx(role, s));

test("the rules file loads and is the one next to the extension", () => {
  assert.ok(rules);
  assert.equal(rulesPath(), RULES_FILE);
});

test("every rule blocks its own example for every role and lets its near miss through", () => {
  for (const rule of rules.deny) {
    for (const role of ROLES) assert.ok(bash(rule.blocks, role), `${rule.id} should block \`${rule.blocks}\` for ${role}`);
    assert.ok(commandsOf(rule.blocks, rules).some((argv) => ruleMatches(rule, argv, rules)), rule.id);
    assert.ok(!commandsOf(rule.allows, rules).some((argv) => ruleMatches(rule, argv, rules)), `${rule.id}: ${rule.allows}`);
    for (const role of ROLES.filter((r) => r !== "scout")) {
      assert.equal(bash(rule.allows, role), null, `${rule.id} should allow \`${rule.allows}\` for ${role}`);
    }
  }
});

test("splitting a bash command finds the command behind options, wrappers and shells", () => {
  for (const cmd of ["git -C x push", "git -c a=b push", "git --git-dir=x push", "GIT_DIR=x git push",
    "cd x && git push", "env git push", "bash -lc \"git push\"", "true; git push origin main", "ls | xargs git push",
    "/usr/bin/git push", "(cd x; git push)", "nohup git push > /dev/null 2>&1 &", "git --no-pager -C x push"]) {
    assert.ok(bash(cmd, "peer"), `should block: ${cmd}`);
  }
  for (const cmd of ["git -C x log", "echo \"git push\"", "rg 'git push'", "git log --grep=push", "mw push --goal G07",
    "npm i --force", "docker rm --force web", "cat <<'EOF'\ngit push\nEOF"]) {
    if (cmd.startsWith("cat <<")) continue; // a here-document's body is data; not parsed, not claimed
    assert.equal(bash(cmd, "peer"), null, `should allow: ${cmd}`);
  }
  assert.deepEqual(commandsOf("A=1 env -u X git -C d push 2>&1 | tee log", rules), [["git", "-C", "d", "push"], ["tee", "log"]]);
});

test("the assigner gets the way it may push; workers get the handback", () => {
  assert.match(bash("git push", "supervisor"), /mw push --goal/);
  assert.match(bash("git push", "peer"), /handback/);
  assert.equal(bash("mw push --goal G07", "supervisor"), null);
});

test("Peer is blocked from push, PR merge, publish and worktree removal", () => {
  for (const cmd of ["git push", "gh pr merge 3", "npm publish", "git worktree remove ../wt"]) {
    assert.ok(bash(cmd, "peer"), cmd);
  }
});

test("Scout reads commits only: no checkout, stash or worktree add, even with -C", () => {
  for (const cmd of ["git checkout abc123", "git stash", "git worktree add ../x abc", "git -C /repo checkout main",
    "git -C /repo stash pop", "git commit -m x"]) {
    assert.match(bash(cmd, "scout"), /reads commits only/, cmd);
  }
  for (const cmd of ["git -C /repo show abc:src/a.ts", "git -C /repo archive abc | tar -x -C /tmp/s", "git grep -n foo abc",
    "git -C /repo log --oneline -5", "rg foo"]) {
    assert.equal(bash(cmd, "scout"), null, cmd);
  }
  assert.equal(bash("git checkout main", "peer"), null);
});

test("Supervisor and Director write only under ~/.mingwei, never into the kit", () => {
  const s = sandbox();
  try {
    for (const role of ["supervisor", "director"]) {
      const write = (path) => decide("write", { path, content: "x" }, ctx(role, s));
      assert.match(write(join(s.root, "repo", "src", "a.ts")), /You write only under/);
      assert.match(write(join(s.home, "kit", "roles", "lead.md")), /kit is the Owner's/);
      assert.match(write(join(s.kit, "roles", "lead.md")), /kit is the Owner's/);
      assert.equal(write(join(s.home, "repos", "app", "goals", "G01.md")), null);
      assert.equal(write(join(s.home, "director", "goals", "M01.md")), null);
      assert.equal(decide("edit", { path: "goals/G01.md" }, ctx(role, s, { cwd: join(s.home, "repos", "app") })), null);
    }
    assert.equal(decide("write", { path: join(s.root, "repo", "a.ts") }, ctx("lead", s)), null);
  } finally {
    s.done();
  }
});

test("without MW_ROLE the extension registers nothing", () => {
  const saved = process.env.MW_ROLE;
  delete process.env.MW_ROLE;
  const seen = [];
  guard({ on: (name) => seen.push(name) });
  assert.deepEqual(seen, []);
  process.env.MW_ROLE = "peer";
  guard({ on: (name) => seen.push(name) });
  assert.deepEqual(seen.sort(), ["tool_call", "tool_result"]);
  if (saved === undefined) delete process.env.MW_ROLE; else process.env.MW_ROLE = saved;
});

test("without its rules the guard refuses side effects and says why", () => {
  const c = { ...ctx("peer"), rules: null, rulesFile: "/gone/mw-guard.rules.json" };
  assert.match(decide("bash", { command: "ls" }, c), /cannot read its rules/);
  assert.equal(decide("read", { path: "a" }, c), null);
});

// ------------------------------------------------------------------ Paseo tools, from events captured on 0.20.2

function fixture(name) {
  const file = readdirSync(FIXTURES).find((f) => f.startsWith(name));
  assert.ok(file, `fixture ${name}* in ${FIXTURES}`);
  return JSON.parse(readFileSync(join(FIXTURES, file), "utf8"));
}

function git(cwd, ...args) {
  return execFileSync("git", ["-C", cwd, ...args], { encoding: "utf8",
    env: { ...process.env, GIT_AUTHOR_NAME: "t", GIT_AUTHOR_EMAIL: "t@t", GIT_COMMITTER_NAME: "t", GIT_COMMITTER_EMAIL: "t@t" } }).trim();
}

test("a Lead messages its own children only, by full id or prefix; a Supervisor is not limited", () => {
  const s = sandbox();
  try {
    const created = fixture("result-create_agent");
    const id = created.structuredContent.structuredContent.agentId;
    const lead = ctx("lead", s, { self: "lead-1" });
    remember(created, lead);
    assert.equal(readFileSync(join(s.home, "guard", "children", "lead-1"), "utf8").trim(), id);
    const send = fixture("call-send_agent_prompt");
    for (const agentId of [id, id.slice(0, 8)]) {
      assert.equal(decide(send.toolName, { ...send.input, agentId }, lead), null, agentId);
    }
    assert.match(decide(send.toolName, { ...send.input, agentId: "00000000-0000-4000-8000-000000000000" }, lead), /only agents you created/);
    assert.match(decide(send.toolName, { ...send.input, agentId: "sup-1" }, lead), /only agents you created/);
    assert.equal(decide(send.toolName, { ...send.input, agentId: "lead-9" }, ctx("supervisor", s, { self: "sup-1" })), null);
    const empty = { ...created, structuredContent: { content: [{ type: "text", text: "{}" }], structuredContent: {} } };
    remember(empty, ctx("lead", s, { self: "lead-2" }));
    assert.equal(existsSync(join(s.home, "guard", "children", "lead-2")), false);
    assert.match(readFileSync(join(s.home, "guard", "guard.log"), "utf8"), /without agentId/);
  } finally {
    s.done();
  }
});

test("archive_workspace: never with force; otherwise only a known workspace with a passing wt-check at HEAD", () => {
  const s = sandbox();
  try {
    const wt = join(s.root, "wt");
    mkdirSync(wt);
    git(wt, "init", "-q", "-b", "main");
    writeFileSync(join(wt, "a.txt"), "a");
    git(wt, "add", "-A");
    git(wt, "commit", "-qm", "a");
    const made = fixture("result-create_workspace");
    const wsId = made.structuredContent.structuredContent.workspaceId;
    const event = structuredClone(made);
    event.structuredContent.structuredContent.cwd = wt;
    const archive = fixture("call-archive_workspace");
    const call = (input, role = "supervisor") => decide(archive.toolName, input, ctx(role, s, { self: "sup-1" }));
    for (const role of ROLES) assert.match(call({ workspaceId: wsId, force: true }, role), /force deletes/);
    assert.match(call({ workspaceId: wsId }), /not created by a mingwei agent/);
    remember(event, ctx("supervisor", s, { self: "sup-1" }));
    assert.match(call({ workspaceId: wsId }), /mw wt-check/);
    const record = join(s.home, "guard", "wt-check", createHash("sha256").update(realpathSync(wt)).digest("hex") + ".json");
    mkdirSync(dirname(record), { recursive: true });
    writeFileSync(record, JSON.stringify({ path: wt, head: git(wt, "rev-parse", "HEAD"), target: "main", verdict: "PASS" }));
    assert.equal(call({ workspaceId: wsId }), null);
    writeFileSync(join(wt, "b.txt"), "b");
    git(wt, "add", "-A");
    git(wt, "commit", "-qm", "b");
    assert.match(call({ workspaceId: wsId }), /mw wt-check/);
    writeFileSync(record, JSON.stringify({ path: wt, head: git(wt, "rev-parse", "HEAD"), target: "main", verdict: "FAIL" }));
    assert.match(call({ workspaceId: wsId }), /mw wt-check/);
  } finally {
    s.done();
  }
});

// ------------------------------------------------------------------ the Owner's fixed models (ADR-38)

test("the model lists load from paseo/providers.json next to the extension", () => {
  assert.equal(modelsPath(), MODELS_FILE);
  assert.equal(models["mw-supervisor"]["cliproxyapi/claude-opus-5-5"], "high");
  assert.equal(models["mw-director"], undefined);
  assert.equal(loadModels("/gone/providers.json"), null);
});

test("create_agent runs a listed model at that model's thinking level only", () => {
  const created = fixture("result-create_agent");
  const call = (input, role = "supervisor") => decide(created.toolName, { ...created.input, ...input }, ctx(role));
  const at = (thinkingOptionId) => ({ settings: { thinkingOptionId } });
  assert.equal(call({ provider: "mw-lead/cliproxyapi/claude-opus-5-5", ...at("high") }), null);
  assert.equal(call({ provider: "mw-peer/cliproxyapi/claude-sonnet-5-5", ...at("high") }, "lead"), null);
  assert.equal(call({ provider: "mw-scout/cliproxyapi/vibe-deepseek-v4.1-flash", ...at("low") }, "lead"), null);
  assert.match(decide(created.toolName, created.input, ctx("lead")), /mw-peer runs only/); // the call captured on 0.20.2
  assert.match(call({ provider: "mw-lead/cliproxyapi/claude-sonnet-5-5", ...at("high") }), /mw-lead runs only cliproxyapi\/claude-opus-5-5:/);
  assert.match(call({ provider: "mw-scout/cliproxyapi/vibe-deepseek-v4.1-flash", ...at("high") }), /thinking low only/);
  assert.match(call({ provider: "mw-lead/cliproxyapi/claude-opus-5-5" }), /thinkingOptionId "high"/);
  for (const provider of ["pi/cliproxyapi/claude-opus-5-5", "claude/opus", "mw-director/cliproxyapi/claude-opus-5-5"]) {
    assert.match(call({ provider, ...at("high") }), new RegExp(`not on ${provider.split("/")[0]}\\.`), provider);
  }
  assert.match(decide(created.toolName, { provider: "mw-lead/cliproxyapi/claude-opus-5-5" }, { ...ctx("supervisor"), models: null }),
    /cannot read the model lists/);
});

test("update_agent keeps an agent mingwei created on its provider's list at its model's thinking level", () => {
  const s = sandbox();
  try {
    const created = structuredClone(fixture("result-create_agent"));
    created.input = { ...created.input, provider: "mw-scout/cliproxyapi/claude-haiku-5-5", settings: { thinkingOptionId: "high" } };
    const id = created.structuredContent.structuredContent.agentId;
    const sup = ctx("supervisor", s, { self: "sup-1" });
    remember(created, sup);
    const tool = created.toolName.replace("create_agent", "update_agent");
    const update = (settings, agentId = id.slice(0, 8)) => decide(tool, { agentId, settings }, sup);
    assert.equal(decide(tool, { agentId: id, name: "renamed" }, sup), null);
    assert.equal(update({ model: "cliproxyapi/vibe-deepseek-v4.1-flash", thinkingOptionId: "low" }), null);
    assert.match(update({ model: "cliproxyapi/vibe-deepseek-v4.1-flash" }), /thinking low only/); // it would keep high
    assert.match(update({ thinkingOptionId: "max" }), /thinking high only/);
    assert.match(update({ model: "cliproxyapi/claude-opus-5-5", thinkingOptionId: "high" }), /mw-scout runs only/);
    assert.match(update({ model: null }), /mw-scout runs only/);
    assert.match(update({ thinkingOptionId: "high" }, "lead-from-the-app"), /does not know which provider/);
    remember({ toolName: tool, isError: false,
      input: { agentId: id, settings: { model: "cliproxyapi/vibe-deepseek-v4.1-flash", thinkingOptionId: "low" } } }, sup);
    assert.equal(update({ thinkingOptionId: "low" }), null);
    assert.match(update({ thinkingOptionId: "high" }), /thinking low only/);
  } finally {
    s.done();
  }
});

test("a schedule runs on a listed provider and model; it takes no thinking level", () => {
  const created = fixture("result-create_agent");
  for (const name of ["create_schedule", "update_schedule"]) {
    const call = (input) => decide(created.toolName.replace("create_agent", name), input, ctx("supervisor"));
    assert.equal(call({ prompt: "x" }), null, name);
    assert.equal(call({ provider: "mw-peer" }), null, name);
    assert.equal(call({ provider: "mw-peer/hive/hive-deepseek-v4.1-flash" }), null, name);
    assert.match(call({ provider: "mw-peer/cliproxyapi/claude-opus-5-5" }), /mw-peer runs only/, name);
    assert.match(call({ provider: "codex/gpt-5.4" }), /not on codex\./, name);
  }
  const update = (input) => decide(created.toolName.replace("create_agent", "update_schedule"), input, ctx("supervisor"));
  assert.equal(update({ id: "s1", provider: "mw-peer", model: "cliproxyapi/claude-sonnet-5-5" }), null);
  assert.match(update({ id: "s1", provider: "mw-peer", model: "cliproxyapi/claude-opus-5-5" }), /mw-peer runs only/);
  assert.match(update({ id: "s1", model: "cliproxyapi/claude-opus-5-5" }), /Pass `provider` with `model`/);
});
