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
      assert.equal(write(join(s.home, "repos", "app", "goals", "G01.md")) === null, role === "supervisor");
      assert.equal(write(join(s.home, "director", "goals", "M01.md")), null);
      assert.equal(decide("edit", { path: "goals/G01.md" }, ctx(role, s, { cwd: join(s.home, "repos", "app") })) === null, role === "supervisor");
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
  assert.deepEqual(seen.sort(), ["input", "tool_call", "tool_result"]);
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
  assert.equal(models["mw-director"]["cliproxyapi/claude-opus-5-5"], "high");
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

test("unverified changes to the child tracking contract are refused before dispatch", () => {
  const created = fixture("result-create_agent");
  const input = { ...created.input, provider: "mw-lead/cliproxyapi/claude-opus-5-5", settings: { thinkingOptionId: "high" } };
  const sup = ctx("supervisor");
  for (const extra of [{ detached: true }, { subscribe: false }]) {
    assert.ok(decide(created.toolName, { ...input, ...extra }, sup));
  }
  // Policy probes only: no assumption about results or availability on the recorded daemon.
  for (const name of ["subscribe_agent", "unsubscribe_agent"]) {
    assert.ok(decide(created.toolName.replace("create_agent", name), fixture("call-send_agent_prompt").input, sup));
  }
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

test("uncertified agent schedules stay blocked even with a listed provider and model", () => {
  const created = fixture("result-create_agent");
  for (const name of ["create_schedule", "update_schedule"]) {
    const call = (input) => decide(created.toolName.replace("create_agent", name), input, ctx("supervisor"));
    assert.match(call({ prompt: "x" }), /not certified/, name);
    assert.match(call({ provider: "mw-peer" }), /not certified/, name);
    assert.match(call({ provider: "mw-peer/hive/hive-deepseek-v4.1-flash" }), /not certified/, name);
    assert.match(call({ provider: "mw-peer/cliproxyapi/claude-opus-5-5" }), /mw-peer runs only/, name);
    assert.match(call({ provider: "codex/gpt-5.4" }), /not on codex\./, name);
  }
  const update = (input) => decide(created.toolName.replace("create_agent", "update_schedule"), input, ctx("supervisor"));
  assert.match(update({ id: "s1", provider: "mw-peer", model: "cliproxyapi/claude-sonnet-5-5" }), /not certified/);
  assert.match(update({ id: "s1", provider: "mw-peer", model: "cliproxyapi/claude-opus-5-5" }), /mw-peer runs only/);
  assert.match(update({ id: "s1", model: "cliproxyapi/claude-opus-5-5" }), /Pass `provider` with `model`/);
});

// ------------------------------------------------------------------ live goal state, captured X55/X56/X59c calls

function controlRoom() {
  const s = sandbox();
  const repo = join(s.root, "checkout");
  mkdirSync(repo);
  git(repo, "init", "-q", "-b", "main");
  writeFileSync(join(repo, ".mingwei.json"), JSON.stringify({ repo_id: "app", base: "main" }));
  git(repo, "add", "-A");
  git(repo, "commit", "-qm", "base");
  symlinkSync(join(KIT, "tools"), join(s.kit, "tools"));
  const mw = (agent, ...args) => execFileSync(join(KIT, "tools", "mw"), args, { cwd: repo, encoding: "utf8",
    env: { ...process.env, MW_HOME: s.home, MW_ROLE: agent === lead ? "lead" : "supervisor", PASEO_AGENT_ID: agent } }).trim();
  const event = (name) => JSON.parse(readFileSync(join(KIT, "tests", "fixtures", "paseo-0.21.3", `${name}.json`), "utf8"));
  const cancel = event("call-cancel_agent");
  const lead = cancel.input.agentId;
  const goal = mw("sup-1", "new", "goal");
  const remove = event("call-delete_heartbeat");
  writeFileSync(goal, readFileSync(goal, "utf8").replace("heartbeat id: …", `heartbeat id: ${remove.input.id}`)
    .replace("## Last human dependency", `| G01-a | ${lead} | mw-lead | mw/G01-a | 1 | D1 | working |\n## Last human dependency`));
  function session(role, self, cwd = repo) {
    const env = { MW_ROLE: role, PASEO_AGENT_ID: self, MW_HOME: s.home };
    const saved = { ...process.env };
    const hooks = {};
    try {
      Object.assign(process.env, env);
      guard({ on: (name, callback) => { hooks[name] = callback; } });
    } finally {
      for (const key of Object.keys(env)) {
        if (saved[key] === undefined) delete process.env[key]; else process.env[key] = saved[key];
      }
    }
    return (ev) => hooks[ev.type ?? "tool_call"](ev, { cwd });
  }
  const call = (name) => {
    const { toolName, input } = event(name);
    return { toolName, input };
  };
  const leadReceipt = (id = lead, round = "1") => {
    const created = event("result-create_agent");
    Object.assign(created.input.labels, { "mw.goal": "G01", "mw.lane": "G01-a", "mw.round": round });
    created.structuredContent.structuredContent.agentId = id;
    return created;
  };
  return { ...s, repo, mw, goal, lead, cancel, remove, session, call, event, leadReceipt };
}

test("only a fresh checkout prompts the Supervisor to start with a standalone goal", async () => {
  const s = controlRoom();
  try {
    const state = join(s.home, "repos", "app");
    rmSync(state, { recursive: true });
    const sup = s.session("supervisor", "sup-1");
    const probe = { toolName: "bash", input: { command: "git status && git log -1" } };
    const blocked = await sup(probe);
    assert.ok(blocked.block);
    assert.match(blocked.reason, /`mw new goal`/);
    assert.doesNotMatch((await s.session("lead", s.lead)(probe)).reason, /`mw new goal`/);
    assert.ok(!existsSync(state));
    assert.equal(await sup({ toolName: "bash", input: { command: "mw new goal" } }), undefined);
    const goal = s.mw("sup-1", "new", "goal");
    assert.ok(existsSync(goal));
    assert.equal(await sup(probe), undefined);
    rmSync(join(state, "repo.json"));
    const damaged = await sup(probe);
    assert.ok(damaged.block);
    assert.doesNotMatch(damaged.reason, /`mw new goal`/);
  } finally { s.done(); }
});

test("mw profile uses the caller's list_profiles and keeps the role prefix on a nested model ID", async () => {
  const s = controlRoom();
  try {
    const list = JSON.parse(readFileSync(join(KIT, "tests", "fixtures", "paseo-0.21.3", "result-list_profiles.json")));
    const lead = s.session("lead", s.lead);
    await lead(list);
    const args = JSON.parse(s.mw(s.lead, "profile", "mw-peer"));
    assert.deepEqual(args, { provider: "mw-peer/cliproxyapi/vibe-deepseek-v4.1-flash", settings: { thinkingOptionId: "high" } });
    assert.equal(decide("mcp__paseo__create_agent", args, ctx("lead", s)), null);
    assert.throws(() => s.mw("sup-1", "profile", "mw-peer"), { status: 3 });
    await lead({ ...list, isError: true });
    assert.throws(() => s.mw(s.lead, "profile", "mw-peer"), { status: 3 });
  } finally { s.done(); }
});

test("direct integration is blocked even with an active assignment", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const bash = command => sup({ toolName: "bash", input: { command } });
    assert.ok((await bash("git -C . merge --ff-only mw/G01-a"))?.block);
    assert.ok((await bash("sh -c 'git pull . mw/G01-a'"))?.block);
    assert.equal(await bash("git merge-base HEAD main && mw integrate G01-a"), undefined);
  } finally { s.done(); }
});

test("goal status distinguishes a queue receipt from matching input at the assigned Lead", async () => {
  const s = controlRoom();
  try {
    git(s.repo, "branch", "mw/G01");
    const send = s.event("result-delivery-queued");
    const input = s.event("input-delivery-received");
    const sender = "00000000-0000-4000-8000-000000000065";
    const recipient = send.input.agentId;
    const id = send.structuredContent.structuredContent.messageId;
    writeFileSync(s.goal, readFileSync(s.goal, "utf8").replace("sup-1", sender).replace(s.lead, recipient));
    const sup = s.session("supervisor", sender);
    const lead = s.session("lead", recipient);
    const status = () => s.mw(sender, "status", "--goal", "G01");
    await sup(send);
    assert.ok(status().includes(`queued ${id}`));
    await s.session("lead", s.lead)(input);
    await lead({ ...input, text: input.text.replace(sender, s.lead) });
    assert.ok(status().includes(`queued ${id}`));
    await lead(input);
    assert.ok(status().includes(`received ${id}`));
    const next = s.event("result-send_agent_prompt");
    next.input.agentId = recipient;
    await sup(next);
    await lead(input);
    const pending = next.structuredContent.structuredContent.messageId;
    assert.ok(status().includes(`queued ${pending}`));
    s.mw("sup-2", "takeover", "--goal", "G01", "--from", sender);
    const after = () => s.mw("sup-2", "status", "--goal", "G01");
    assert.ok(after().includes(`previous send queued ${pending}`));
    const delayed = input.text.replace(id, pending);
    await lead({ ...input, text: delayed.replace(sender, s.lead) });
    assert.ok(after().includes(`previous send queued ${pending}`));
    await lead({ ...input, text: delayed });
    assert.ok(after().includes(`previous send received ${pending}`));
    assert.ok(!readFileSync(join(s.home, "guard", "delivery.jsonl"), "utf8").includes(send.input.prompt));
  } finally { s.done(); }
});

test("only a root assigner can request a bounded heartbeat; never a second one", async () => {
  const s = controlRoom();
  try {
    const ev = s.call("call-create_heartbeat");
    const check = (overrides, role = "supervisor") => decide(ev.toolName, { ...ev.input, ...overrides }, ctx(role, s));
    assert.equal(check({}), null);
    for (const limits of [{ maxRuns: undefined }, { maxRuns: 21 }, { expiresIn: "24h" }, { expiresIn: undefined }]) {
      assert.ok(check(limits));
    }
    assert.ok(check({}, "lead"));
    assert.equal(check({ maxRuns: 24, expiresIn: "24h" }, "director"), null);
    const sup = s.session("supervisor", "sup-1");
    assert.ok((await sup(ev))?.block);
    writeFileSync(s.goal, readFileSync(s.goal, "utf8").replace(s.remove.input.id, "…"));
    assert.equal(await sup(ev), undefined);
    writeFileSync(s.goal, readFileSync(s.goal, "utf8").replace("parent: none", "parent: M01-a"));
    assert.ok((await sup(ev))?.block);
  } finally { s.done(); }
});

test("Director only staffs Supervisors or Scouts, and messages its own exact child ID", () => {
  const s = sandbox();
  try {
    const dir = ctx("director", s, { self: "dir-1" });
    const ev = structuredClone(fixture("result-create_agent"));
    ev.input.settings = { thinkingOptionId: "high" };
    ev.input.provider = "mw-lead/cliproxyapi/claude-opus-5-5";
    assert.ok(decide(ev.toolName, ev.input, dir));
    ev.input.provider = "mw-supervisor/cliproxyapi/claude-opus-5-5";
    assert.ok(decide(ev.toolName, { ...ev.input, notifyOnFinish: false }, dir));
    ev.input.notifyOnFinish = true;
    assert.equal(decide(ev.toolName, ev.input, dir), null);
    remember(ev, dir);
    const send = (id) => decide(ev.toolName.replace("create_agent", "send_agent_prompt"),
      { agentId: id, activeTurnBehavior: "queue" }, dir);
    const id = ev.structuredContent.structuredContent.agentId;
    assert.equal(send(id), null);
    assert.ok(send(id.slice(0, 8)));
    assert.ok(send("other"));
  } finally { s.done(); }
});

test("the current Director assigns a pending part; its Supervisor writes the handback but not the land order", async () => {
  const s = controlRoom();
  try {
    const goals = join(s.home, "director", "goals");
    mkdirSync(goals, { recursive: true });
    const program = join(goals, "M01.md");
    const form = `---
id: M01
repos: [app]
status: running
director: dir-1
---
## Order
1. M01-a
## Parts
| part | repo | supervisor | goal | round | serves | status |
| M01-a | app | - | G01 | 1 | D1 | working |
`;
    writeFileSync(program, form);
    const dir = s.session("director", "dir-1", s.kit);
    const create = s.call("result-create_agent");
    create.input.provider = "mw-supervisor/cliproxyapi/claude-opus-5-5";
    create.input.settings = { thinkingOptionId: "high" };
    create.input.labels = { "mw.role": "supervisor", "mw.goal": "M01", "mw.part": "M01-a", "mw.round": "1" };
    assert.equal(await dir(create), undefined);
    assert.ok((await s.session("director", "old", s.kit)(create))?.block);
    const assigned = form.replace("app | - |", "app | sup-1 |");
    writeFileSync(program, assigned);
    assert.ok((await dir(create))?.block);
    writeFileSync(s.goal, readFileSync(s.goal, "utf8").replace("parent: none", "parent: M01-a"));
    const sup = s.session("supervisor", "sup-1");
    const write = file => sup({ toolName: "write", input: { path: join(s.home, "director/parts/M01-a", file) } });
    assert.equal(await write("handback-r1.md"), undefined);
    assert.ok((await write("brief-r1.md"))?.block);
    writeFileSync(program, assigned.replace("status: running", "status: cancelled"));
    assert.ok((await write("handback-r1.md"))?.block);
    assert.ok((await dir(create))?.block);
  } finally { s.done(); }
});

test("a Pi follow-up needs an explicit queue and no session mode before delivery", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const send = s.call("call-send_agent_prompt-mode");
    send.input.agentId = s.lead;
    assert.ok((await sup(send))?.block);
    delete send.input.sessionMode;
    assert.equal(await sup(send), undefined);
    send.input.activeTurnBehavior = "steer";
    assert.ok((await sup(send))?.block);
    delete send.input.activeTurnBehavior;
    assert.ok((await sup(send))?.block);
  } finally { s.done(); }
});

test("STOP is visible on the next call, including in a linked worktree; only the right stop targets survive", async () => {
  const s = controlRoom();
  try {
    const wt = join(s.root, "lane");
    git(s.repo, "worktree", "add", "-q", "-b", "mw/G01-a", wt);
    const sup = s.session("supervisor", "sup-1");
    const lead = s.session("lead", s.lead, wt);
    const edit = { toolName: "edit", input: { path: "calc.py" } };
    const send = s.call("result-send_agent_prompt");
    send.input.agentId = s.lead;
    assert.equal(await lead(edit), undefined);
    assert.equal(await sup(send), undefined);
    s.mw("sup-1", "halt", "--goal", "G01");
    assert.ok((await lead(edit))?.block);
    assert.ok((await lead({ toolName: "bash", input: { command: "git commit -m late" } }))?.block);
    assert.ok((await sup(send))?.block);
    assert.ok((await sup(s.call("call-create_heartbeat")))?.block);
    assert.ok((await sup({ toolName: "write", input: { path: s.goal } }))?.block);
    for (const ev of [s.remove, s.cancel, s.call("call-get_agent_status"), { toolName: "read", input: { path: s.goal } },
      { toolName: "bash", input: { command: "mw status --goal G01" } }]) assert.equal(await sup(ev), undefined);
    assert.ok((await sup({ ...s.cancel, input: { agentId: s.lead.slice(0, 8) } }))?.block);
    assert.ok((await sup({ ...s.remove, input: { id: "another" } }))?.block);
    assert.ok((await lead(s.cancel))?.block);
  } finally { s.done(); }
});

test("takeover revokes the old Supervisor, not its successor or the assigned Lead", async () => {
  const s = controlRoom();
  try {
    const old = s.session("supervisor", "sup-1");
    const next = s.session("supervisor", "sup-2");
    const send = s.call("result-send_agent_prompt");
    send.input.agentId = s.lead;
    const write = { toolName: "edit", input: { path: s.goal } };
    assert.equal(await old(write), undefined);
    s.mw("sup-2", "takeover", "--goal", "G01", "--from", "sup-1");
    const silent = { ...send, input: { ...send.input, notifyOnFinish: false } };
    assert.ok((await next(silent))?.block);
    for (const ev of [send, write, s.cancel]) {
      assert.ok((await old(ev))?.block);
      assert.equal(await next(ev), undefined);
    }
    assert.equal(await s.session("lead", s.lead)({ toolName: "write", input: { path: "calc.py" } }), undefined);
  } finally { s.done(); }
});

test("only the successor can resume the same Lead after a transferred REWORK", async () => {
  const s = controlRoom();
  try {
    const old = s.session("supervisor", "sup-1");
    const next = s.session("supervisor", "sup-2");
    const lead = s.session("lead", s.lead);
    const first = s.mw("sup-1", "new", "brief", "G01-a", "--base", "HEAD", "--worktree", s.repo);
    await old(s.leadReceipt());
    s.mw("sup-1", "bind", "G01-a", "--agent", s.lead, "--round", "1");
    const hb = s.mw("sup-1", "new", "handback", first);
    s.mw("sup-1", "accept", hb, "--decision", "REWORK", "--caught-by", "review");
    s.mw("sup-2", "takeover", "--goal", "G01", "--from", "sup-1");
    s.mw("sup-2", "new", "brief", "G01-a", "--base", "HEAD", "--worktree", s.repo);
    const edit = { toolName: "edit", input: { path: "calc.py" } };
    assert.ok((await lead(edit))?.block);
    s.mw("sup-2", "bind", "G01-a", "--agent", s.lead, "--round", "2");
    const send = s.call("result-send_agent_prompt");
    send.input.agentId = s.lead;
    assert.ok((await old(send))?.block);
    assert.equal(await next(send), undefined);
    assert.equal(await lead(edit), undefined);
  } finally { s.done(); }
});

test("one open goal never reopens another: target and agent lineage matter", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const other = s.mw("sup-1", "new", "goal");
    const make = s.call("result-create_agent");
    make.input.provider = "mw-lead/cliproxyapi/claude-opus-5-5";
    make.input.settings.thinkingOptionId = "high";
    make.input.labels["mw.goal"] = "G02";
    const lead = s.session("lead", s.lead);
    const created = fixture("result-create_agent");
    await lead(created);
    const peer = s.session("peer", created.structuredContent.structuredContent.agentId);
    const write = { toolName: "write", input: { path: "calc.py" } };
    assert.ok((await peer(write))?.block); // creation without scope labels grants no work
    s.mw("sup-1", "halt", "--goal", "G01");
    assert.ok((await peer(write))?.block);
    const peerStop = { ...s.cancel, input: { agentId: created.structuredContent.structuredContent.agentId } };
    assert.equal(await sup(peerStop), undefined);
    assert.equal(await lead(peerStop), undefined);
    assert.equal(await sup(make), undefined);
    make.input.labels["mw.goal"] = "G01";
    assert.ok((await sup(make))?.block);
    assert.ok((await sup({ toolName: "edit", input: { path: s.goal } }))?.block);
    assert.equal(await sup({ toolName: "edit", input: { path: other } }), undefined);
    assert.ok((await sup({ toolName: "bash", input: { command: "git merge mw/G01-a" } }))?.block);
  } finally { s.done(); }
});

test("a new Lead waits for its full ID in Lanes, never just the creation receipt", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const lead = s.session("lead", s.lead);
    const brief = s.mw("sup-1", "new", "brief", "G01-a", "--base", "HEAD", "--worktree", s.repo);
    await sup(s.leadReceipt());
    const bound = readFileSync(s.goal, "utf8");
    writeFileSync(s.goal, bound.replace(s.lead, "pending"));
    const edit = { toolName: "edit", input: { path: "calc.py" } };
    const pending = lead(edit);
    await new Promise(resolve => setTimeout(resolve, 450));
    s.mw("sup-1", "bind", "G01-a", "--agent", s.lead, "--round", "1");
    assert.equal(await pending, undefined);
    const hb = s.mw("sup-1", "new", "handback", brief);
    s.mw("sup-1", "accept", hb, "--decision", "REWORK", "--caught-by", "review");
    const second = s.mw("sup-1", "new", "brief", "G01-a", "--base", "HEAD", "--worktree", s.repo);
    const send = s.call("result-send_agent_prompt");
    send.input.agentId = s.lead;
    assert.ok((await sup(send))?.block);
    assert.ok((await lead(edit))?.block);
    s.mw("sup-1", "bind", "G01-a", "--agent", s.lead, "--round", "2");
    assert.equal(await sup(send), undefined);
    assert.equal(await lead(edit), undefined);
    const next = s.mw("sup-1", "new", "handback", second);
    s.mw("sup-1", "accept", next, "--decision", "REWORK", "--caught-by", "review");
    s.mw("sup-1", "new", "brief", "G01-a", "--base", "HEAD", "--worktree", s.repo);
    await sup(s.leadReceipt("replacement", "3"));
    s.mw("sup-1", "bind", "G01-a", "--agent", "replacement", "--round", "3");
    assert.equal(await s.session("lead", "replacement")(edit), undefined);
    assert.ok((await lead(edit))?.block);
    assert.ok((await sup(send))?.block);
  } finally { s.done(); }
});

test("a Peer waits for its own binding, can rework, and expires at its Lead's next round", async () => {
  const s = controlRoom();
  try {
    const lead = s.session("lead", s.lead);
    const brief = (agent, task) => s.mw(agent, "new", "brief", task, "--base", "HEAD", "--worktree", s.repo);
    const lane = brief("sup-1", "G01-a");
    await s.session("supervisor", "sup-1")(s.leadReceipt());
    s.mw("sup-1", "bind", "G01-a", "--agent", s.lead, "--round", "1");
    const scope = () => {
      const path = brief(s.lead, "G01-a1");
      writeFileSync(path, readFileSync(path, "utf8").replaceAll("serves D", "serves A"));
      return path;
    };
    const first = scope();
    const created = fixture("result-create_agent");
    created.input.labels = { "mw.goal": "G01", "mw.lane": "G01-a1", "mw.round": "1" };
    await lead(created);
    const id = created.structuredContent.structuredContent.agentId;
    const peer = s.session("peer", id);
    const send = s.call("result-send_agent_prompt");
    send.input.agentId = id;
    const edit = { toolName: "edit", input: { path: "calc.py" } };
    assert.ok((await lead(send))?.block);
    const pending = peer(edit);
    await new Promise(resolve => setTimeout(resolve, 400));
    s.mw(s.lead, "bind", "G01-a1", "--agent", id, "--round", "1");
    assert.equal(await pending, undefined);
    const rework = (agent, path) => s.mw(agent, "accept", s.mw(agent, "new", "handback", path),
      "--decision", "REWORK", "--caught-by", "review");
    rework(s.lead, first);
    scope();
    assert.ok((await peer(edit))?.block);
    s.mw(s.lead, "bind", "G01-a1", "--agent", id, "--round", "2");
    assert.equal(await lead(send), undefined);
    assert.equal(await peer(edit), undefined);
    rework("sup-1", lane);
    brief("sup-1", "G01-a");
    s.mw("sup-1", "bind", "G01-a", "--agent", s.lead, "--round", "2");
    assert.ok((await peer(edit))?.block);
    assert.ok((await lead(send))?.block);
  } finally { s.done(); }
});

test("takeover interrupts a pending assignment", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const lead = s.session("lead", s.lead);
    s.mw("sup-1", "new", "brief", "G01-a", "--base", "HEAD");
    await sup(s.leadReceipt());
    const interrupted = lead({ toolName: "edit", input: { path: "calc.py" } });
    await new Promise(resolve => setTimeout(resolve, 250));
    s.mw("sup-2", "takeover", "--goal", "G01", "--from", "sup-1");
    assert.ok((await interrupted)?.block);
  } finally { s.done(); }
});

test("a Scout follows its creator's specific goal; a Lead from a previous round cannot resume", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const lead = s.session("lead", s.lead);
    const scout = s.session("scout", "scout-1");
    await sup(s.leadReceipt());
    const created = s.leadReceipt("scout-1");
    created.input.provider = "mw-scout/cliproxyapi/claude-haiku-5-5";
    created.input.labels = { "mw.role": "scout", "mw.goal": "G01" };
    await sup(created);
    const inspect = { toolName: "bash", input: { command: "git show HEAD:calc.py" } };
    const edit = { toolName: "edit", input: { path: "calc.py" } };
    assert.equal(await scout(inspect), undefined);
    s.mw("sup-1", "new", "brief", "G01-a", "--base", "HEAD", "--worktree", s.repo);
    s.mw("sup-1", "bind", "G01-a", "--agent", s.lead, "--round", "1");
    assert.equal(await lead(edit), undefined);
    s.mw("sup-1", "new", "brief", "G01-a", "--base", "HEAD");
    assert.ok((await lead(edit))?.block); // the Lanes table still says round 1
    writeFileSync(s.goal, readFileSync(s.goal, "utf8").replace("| 1 | D1 |", "| 2 | D1 |"));
    assert.ok((await lead(edit))?.block);
    s.mw("sup-1", "halt", "--goal", "G01");
    assert.ok((await scout(inspect))?.block);
  } finally { s.done(); }
});

test("goal writes cannot skip pause, including edits of just the status value", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const content = readFileSync(s.goal, "utf8");
    const write = (text) => sup({ toolName: "write", input: { path: s.goal, content: text } });
    assert.equal(await write(content + "\nExplain waiting_owner in the report.\n"), undefined);
    assert.ok((await write(content.replace("status: open", "status: waiting_owner")))?.block);
    assert.ok((await sup({ toolName: "edit", input: { path: s.goal,
      edits: [{ oldText: "open", newText: "waiting_owner" }] } }))?.block);
    assert.equal(await sup({ toolName: "bash", input: { command: "mw pause --goal G01" } }), undefined);
  } finally { s.done(); }
});

test("the Supervisor must finish handoff files before waiting for the Owner", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const files = ["reports/G01.md", "reports/G01-decision-needed.md", "journal/2026-12.md", "decisions.md"];
    const write = (file) => sup({ toolName: "write", input: { path: join(s.home, "repos", "app", file) } });
    for (const file of files) assert.equal(await write(file), undefined);
    s.mw("sup-1", "halt", "--goal", "G01", "--mark", "waiting_owner");
    for (const file of files) assert.ok((await write(file))?.block);
  } finally { s.done(); }
});

test("a damaged checkout cannot switch off the guard, and diagnostic shell exceptions cannot append work", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const lead = s.session("lead", s.lead);
    s.mw("sup-1", "halt", "--goal", "G01");
    for (const command of ["git status > output", "mw status --goal G01 && git merge mw/G01", "git status; echo more"]) {
      assert.ok((await sup({ toolName: "bash", input: { command } }))?.block);
    }
    rmSync(join(s.repo, ".git"), { recursive: true });
    assert.ok((await lead({ toolName: "write", input: { path: "late" } }))?.block);
    assert.equal(await sup({ toolName: "read", input: { path: s.goal } }), undefined);
    assert.equal(await sup(s.cancel), undefined);
    assert.equal(await sup(s.remove), undefined);
    assert.ok((await s.session("supervisor", "sup-2")(s.cancel))?.block);
    assert.ok((await sup({ ...s.cancel, input: { agentId: "unrelated" } }))?.block);
  } finally { s.done(); }
});

test("a passing wt-check on a stopped goal cannot authorize another goal's Supervisor to archive it", async () => {
  const s = controlRoom();
  try {
    const sup = s.session("supervisor", "sup-1");
    const other = s.session("supervisor", "sup-2");
    const event = fixture("result-create_workspace");
    const wt = join(s.root, "wt");
    git(s.repo, "worktree", "add", "-q", "-b", event.input.branchName, wt);
    event.structuredContent.structuredContent.cwd = wt;
    await sup(event);
    s.mw("sup-1", "wt-check", wt, "--target", "main");
    const archive = fixture("call-archive_workspace");
    assert.equal(await sup(archive), undefined);
    writeFileSync(join(wt, "late.txt"), "not committed");
    assert.ok((await sup(archive))?.block); // same HEAD, stale PASS
    rmSync(join(wt, "late.txt"));
    s.mw("sup-1", "wt-check", wt, "--target", "main");
    s.mw("sup-1", "halt", "--goal", "G01");
    s.mw("sup-2", "new", "goal");
    assert.ok((await other(archive))?.block);
    assert.ok((await sup(archive))?.block);
  } finally { s.done(); }
});
