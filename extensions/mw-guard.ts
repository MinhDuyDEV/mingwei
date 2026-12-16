// mw-guard: mingwei's tool-level fence for agents a provider mw-<role> starts (docs/system-design.md §6.6).
// Without MW_ROLE it does nothing, so the Owner's own pi sessions are untouched. It stops role drift, not an agent
// that sets out to get around it: bash can still write files, and `eval` or a script of its own is not parsed.
import { appendFileSync, existsSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { execFile, execFileSync } from "node:child_process";
import { promisify } from "node:util";
import { setTimeout as delay } from "node:timers/promises";
import { homedir } from "node:os";
import { basename, dirname, join, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";

type Rule = {
  id: string; brake: string; kind: string; program: string; args: string[][]; flags?: string[];
  blocks: string; allows: string;
};
export type Rules = {
  wrappers: Record<string, string[]>; shells: string[]; git_options_with_value: string[];
  scout_git_readonly: string[]; reasons: Record<string, string>; deny: Rule[];
};
/** provider mw-<role> → model id → its one thinking level: the Owner's fixed lists (paseo/providers.json `models`). */
export type Models = Record<string, Record<string, string>>;
export type Ctx = {
  role: string; cwd: string; home: string; self: string; rules: Rules | null; rulesFile: string;
  models?: Models | null; modelsFile?: string;
};

const ASSIGNERS = ["supervisor", "director"];

export function rulesPath(): string {
  try {
    return join(dirname(realpathSync(fileURLToPath(import.meta.url))), "mw-guard.rules.json");
  } catch {
    return join(mwHome(), "kit", "extensions", "mw-guard.rules.json");
  }
}

export function mwHome(): string {
  return process.env.MW_HOME || join(homedir(), ".mingwei");
}

export function modelsPath(): string {
  try {
    return join(dirname(dirname(realpathSync(fileURLToPath(import.meta.url)))), "paseo", "providers.json");
  } catch {
    return join(mwHome(), "kit", "paseo", "providers.json");
  }
}

export function loadModels(file: string): Models | null {
  try {
    const roles = JSON.parse(readFileSync(file, "utf8")).roles as Record<string, any>;
    const out: Models = {};
    for (const [role, spec] of Object.entries(roles)) {
      if (spec?.models?.length) out[`mw-${role}`] = Object.fromEntries(spec.models.map((m: any) => [m.id, m.thinking]));
    }
    return out;
  } catch {
    return null;
  }
}

export function loadRules(file: string): Rules | null {
  try {
    return JSON.parse(readFileSync(file, "utf8")) as Rules;
  } catch {
    return null;
  }
}

// ------------------------------------------------------------------ bash: split into simple commands

/** Words of each simple command in a shell string: split on ; && || | & newline ( ), quotes respected,
 * redirections and comments dropped. Command substitutions stay inside their word, unparsed. */
export function tokenize(src: string): string[][] {
  const commands: string[][] = [];
  let words: string[] = [];
  let word: string | null = null;
  let dropNext = false;
  const endWord = () => {
    if (word !== null) {
      if (dropNext) dropNext = false;
      else words.push(word);
    }
    word = null;
  };
  const endCommand = () => {
    endWord();
    if (words.length) commands.push(words);
    words = [];
    dropNext = false;
  };
  let i = 0;
  while (i < src.length) {
    const c = src[i];
    if (c === "\\") {
      if (src[i + 1] === "\n") { i += 2; continue; }
      word = (word ?? "") + (src[i + 1] ?? "");
      i += 2;
      continue;
    }
    if (c === "'") {
      const end = src.indexOf("'", i + 1);
      word = (word ?? "") + src.slice(i + 1, end < 0 ? src.length : end);
      i = end < 0 ? src.length : end + 1;
      continue;
    }
    if (c === '"') {
      let j = i + 1;
      let text = "";
      while (j < src.length && src[j] !== '"') {
        if (src[j] === "\\" && '"\\$`'.includes(src[j + 1] ?? "")) { text += src[j + 1]; j += 2; continue; }
        text += src[j];
        j++;
      }
      word = (word ?? "") + text;
      i = j + 1;
      continue;
    }
    if ((c === "$" && src[i + 1] === "(") || c === "`") {
      const open = c === "`" ? "`" : "(";
      let j = c === "`" ? i + 1 : i + 2;
      let depth = 1;
      while (j < src.length && depth > 0) {
        if (open === "`" && src[j] === "`") depth = 0;
        else if (open === "(" && src[j] === "(") depth++;
        else if (open === "(" && src[j] === ")") depth--;
        j++;
      }
      word = (word ?? "") + src.slice(i, j);
      i = j;
      continue;
    }
    if (c === "#" && word === null) {
      while (i < src.length && src[i] !== "\n") i++;
      continue;
    }
    if (c === " " || c === "\t") { endWord(); i++; continue; }
    if (c === "\n" || c === ";" || c === "(" || c === ")") { endCommand(); i++; continue; }
    if (c === "&" || c === "|") {
      endCommand();
      i += src[i + 1] === c || (c === "|" && src[i + 1] === "&") ? 2 : 1;
      continue;
    }
    if (c === ">" || c === "<") {
      if (word !== null && !/^\d+$/.test(word)) endWord();
      word = null;
      let j = i + 1;
      if (src[j] === ">" || src[j] === "<") j++;
      if (src[j] === "&") {
        j++;
        while (j < src.length && /[\d-]/.test(src[j])) j++;
      } else {
        dropNext = true;
      }
      i = j;
      continue;
    }
    word = (word ?? "") + c;
    i++;
  }
  endCommand();
  return commands;
}

/** argv of each command a shell string runs: leading VAR=value dropped, wrappers (env, xargs, …) unwrapped,
 * and `sh|bash|zsh -c '<script>'` read as the commands of its script. */
export function commandsOf(src: string, rules: Rules, depth = 0): string[][] {
  const out: string[][] = [];
  for (const words of tokenize(src)) {
    let w = words.slice();
    for (;;) {
      while (w.length && /^[A-Za-z_][A-Za-z0-9_]*=/.test(w[0])) w = w.slice(1);
      if (!w.length) break;
      const prog = basename(w[0]);
      if (prog in rules.wrappers) {
        const valued = rules.wrappers[prog];
        w = w.slice(1);
        while (w.length && w[0].startsWith("-")) {
          if (w[0] === "--") { w = w.slice(1); break; }
          w = w.slice(valued.includes(w[0]) ? 2 : 1);
        }
        continue;
      }
      if (rules.shells.includes(prog)) {
        const at = w.findIndex((a, k) => k > 0 && /^-[A-Za-z]*c[A-Za-z]*$/.test(a));
        if (at > 0 && w[at + 1] !== undefined && depth < 3) {
          out.push(...commandsOf(w[at + 1], rules, depth + 1));
          break;
        }
      }
      out.push(w);
      break;
    }
  }
  return out;
}

/** The words after git's global options (-C <dir>, -c <k=v>, --git-dir=…, --no-pager…): subcommand first. */
export function gitArgs(argv: string[], rules: Rules): string[] {
  let i = 1;
  while (i < argv.length) {
    const a = argv[i];
    if (a === "--") { i++; break; }
    if (!a.startsWith("-")) break;
    i += rules.git_options_with_value.includes(a) ? 2 : 1;
  }
  return argv.slice(i);
}

function flagMatch(arg: string, flags: string[]): boolean {
  return flags.some((f) => f.startsWith("--")
    ? arg === f || arg.startsWith(f + "=")
    : arg === f || (/^-[A-Za-z]+$/.test(arg) && arg.includes(f[1])));
}

export function ruleMatches(rule: Rule, argv: string[], rules: Rules): boolean {
  if (basename(argv[0]) !== rule.program) return false;
  const args = rule.program === "git" ? gitArgs(argv, rules) : argv.slice(1);
  const positional = args.filter((a) => !a.startsWith("-"));
  if (!rule.args.every((alts, k) => alts.includes(positional[k]))) return false;
  return !rule.flags || args.some((a) => flagMatch(a, rule.flags as string[]));
}

// ------------------------------------------------------------------ files the guard reads and writes

function inside(path: string, dir: string): boolean {
  return path === dir || path.startsWith(dir.endsWith(sep) ? dir : dir + sep);
}

/** realpath of a path that may not exist yet: its nearest existing ancestor, resolved, plus the rest. */
export function realpathDeep(path: string): string {
  let head = resolve(path);
  const rest: string[] = [];
  while (!existsSync(head) && dirname(head) !== head) {
    rest.unshift(basename(head));
    head = dirname(head);
  }
  try {
    head = realpathSync(head);
  } catch { /* keep it */ }
  return rest.length ? join(head, ...rest) : head;
}

function lines(file: string): string[] {
  try {
    return readFileSync(file, "utf8").split("\n").filter((l) => l.trim());
  } catch {
    return [];
  }
}

function append(file: string, line: string): void {
  mkdirSync(dirname(file), { recursive: true });
  appendFileSync(file, line + "\n");
}

export function log(home: string, entry: Record<string, unknown>): void {
  try {
    append(join(home, "guard", "guard.log"), JSON.stringify({ t: new Date().toISOString(), ...entry }));
  } catch { /* the guard never fails a call because its log cannot be written */ }
}

export function paseoTool(name: string): string | null {
  const m = /(?:^|__)paseo__([a-z_]+)$/.exec(name ?? "");
  return m ? m[1] : null;
}

function say(rules: Rules, key: string, values: Record<string, string> = {}): string {
  let text = rules.reasons[key] ?? key;
  for (const [k, v] of Object.entries(values)) text = text.split(`{${k}}`).join(v);
  return text;
}

// ------------------------------------------------------------------ the decision

function workspaceCwd(home: string, id: string): string | undefined {
  if (!id) return undefined;
  const known = lines(join(home, "guard", "workspaces.jsonl"))
    .map((l) => { try { return JSON.parse(l); } catch { return {}; } })
    .filter((w) => w.workspaceId === id);
  return known.at(-1)?.cwd;
}

function wtRecord(home: string, path: string) {
  const file = join(home, "guard", "wt-check", createHash("sha256").update(path).digest("hex") + ".json");
  return JSON.parse(readFileSync(file, "utf8"));
}

function archiveReason(input: any, ctx: Ctx, rules: Rules): string | null {
  if (input?.force === true) return say(rules, "archive_force");
  const cwd = workspaceCwd(ctx.home, String(input?.workspaceId ?? ""));
  if (!cwd) return say(rules, "archive_unknown");
  if (!existsSync(cwd)) return null; // nothing is left on disk to lose
  const real = realpathSync(cwd);
  let head = "";
  try {
    head = execFileSync("git", ["-C", real, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();
  } catch { /* not a worktree any more */ }
  try {
    const r = wtRecord(ctx.home, real);
    if (r.verdict === "PASS" && r.head === head) return null;
  } catch { /* no record yet */ }
  return say(rules, "archive_unchecked", { path: real });
}

const MODEL_TOOLS = ["create_agent", "create_schedule", "update_schedule", "update_agent"];
type AgentRecord = { agentId: string; provider: string; model?: string | null; thinking?: string | null;
  by?: string; goal?: string; lane?: string; round?: string; at?: string };

/** The newest record of the one agent whose id is `target` or starts with it (kept from create_agent results). */
function agentRecord(home: string, target: string): AgentRecord | null {
  if (!target) return null;
  const rows = lines(join(home, "guard", "agents.jsonl"))
    .map((l) => { try { return JSON.parse(l) as AgentRecord; } catch { return null; } })
    .filter((r): r is AgentRecord => typeof r?.agentId === "string" && r.agentId.startsWith(target));
  return new Set(rows.map((r) => r.agentId)).size === 1 ? rows[rows.length - 1] : null;
}

function splitProvider(value: unknown): { provider: string; model: string | null } {
  const s = String(value ?? "").trim();
  const i = s.indexOf("/");
  return i < 0 ? { provider: s, model: null } : { provider: s.slice(0, i), model: s.slice(i + 1) };
}

/** The Owner's fixed models (§6.6): an agent mingwei starts runs on a listed model at that model's thinking level. */
function modelReason(tool: string, input: any, ctx: Ctx, rules: Rules): string | null {
  let provider: string;
  let model: string | null;
  let thinking: string | null | undefined;
  if (tool === "update_agent") {
    const s = input?.settings ?? {};
    if (s.model === undefined && s.thinkingOptionId === undefined) return null;
    if (!ctx.models) return say(rules, "no_models", { file: ctx.modelsFile ?? "" });
    const agent = String(input?.agentId ?? ctx.self ?? "");
    const known = agentRecord(ctx.home, agent);
    if (!known) return say(rules, "model_unknown_agent", { agent: agent || "(this agent)" });
    provider = known.provider;
    model = s.model === undefined ? known.model ?? null : s.model;
    thinking = s.thinkingOptionId === undefined ? known.thinking : s.thinkingOptionId;
  } else {
    if (tool === "update_schedule" && input?.provider === undefined && input?.model != null) {
      return say(rules, "schedule_provider");
    }
    if (tool !== "create_agent" && input?.provider === undefined) return null; // the caller's own provider and model
    if (!ctx.models) return say(rules, "no_models", { file: ctx.modelsFile ?? "" });
    ({ provider, model } = splitProvider(input?.provider));
    if (tool === "update_schedule" && input?.model !== undefined) model = input.model; // its own field there
    thinking = input?.settings?.thinkingOptionId;
  }
  const list = ctx.models[provider];
  if (!list) return say(rules, "model_provider", { provider, providers: Object.keys(ctx.models).join(", ") });
  const schedule = tool === "create_schedule" || tool === "update_schedule";
  if (schedule && model === null) return null; // Paseo takes the provider's default, the first on the list
  if (!model || !(model in list)) return say(rules, "model_list", { provider, allowed: Object.keys(list).join(", ") });
  if (!schedule && thinking !== list[model]) return say(rules, "model_thinking", { provider, model, thinking: list[model] });
  return null; // Schedules: only provider/model checked. Verify inherited settings on the target build in the lab.
}

// ------------------------------------------------------------------ repository lifecycle (§9)

type Binding = { agent: string; round: number; by: string; createdBy?: string; parentRound?: number };
type Lane = { lane: string; owner: string; round: string; status: string; binding?: Binding | null };
type Goal = { id: string; supervisor: string; active: boolean; status: string; lanes: Lane[];
  heartbeat: string | null; schedules: string[]; parent?: string };
type Control = { repo: string | null; checkout: string | null; goals: Goal[]; rounds: Record<string, string>;
  scopes?: Record<string, Binding | null> };
const run = promisify(execFile);

/** The Lanes table survives takeover. A Peer belongs to its recorded Lead, not to the current directory. */
function assignment(id: string, { goals, rounds, scopes }: Control, ctx: Ctx) {
  if (!id) return null;
  const record = agentRecord(ctx.home, id);
  const known = record?.agentId === id ? record : null;
  const helper = known?.provider === "mw-scout" || known?.provider === "mw-reviewer";
  const lead = helper || known?.provider === "mw-peer" ? known.by : id;
  if (!lead || lead === "-" || lead.startsWith("<")) return null;
  if (helper) {
    const asked = goals.filter((g) => g.supervisor === lead && g.id === known.goal);
    if (asked.length === 1) return { goal: asked[0], lead: null, current: true };
  }
  const matches = goals.flatMap((goal) => goal.lanes.filter((l) => l.owner === lead).map((lane) => ({ goal, lane })));
  if (matches.length !== 1) return null;
  const { goal, lane } = matches[0];
  const peer = known?.provider === "mw-peer";
  const scope = known?.lane && scopes?.[known.lane];
  const stale = (known?.goal && known.goal !== goal.id) || (known?.lane && known.lane.replace(/\d+$/, "") !== lane.lane)
    || (lane.lane in rounds && rounds[lane.lane] !== lane.round)
    || (lane.binding && (lane.binding.agent !== lead || String(lane.binding.round) !== lane.round))
    || (known?.provider === "mw-lead" && known.round && (!lane.binding || (lane.binding.createdBy ?? lane.binding.by) !== known.by))
    || (peer && (!scope || !lane.binding || scope.agent !== id || scope.by !== lead
      || scope.parentRound !== lane.binding.round || String(scope.round) !== rounds[known.lane!]))
    || (helper && known.lane && known.round && known.lane in rounds && known.round !== rounds[known.lane]);
  return { goal, lead, current: !stale && lane.status !== "cancelled" };
}

/** Keep diagnostics and the CLI's own guarded control operations available, even with a broken goal file.
 * Do not unwrap shells or drop redirections here: the exception is for a single simple command only. */
function controlCommand(command: string, role: string): boolean {
  if (/[;&|<>`$()\\\n]/.test(command)) return false;
  const [argv] = tokenize(command);
  if (!argv) return false;
  if (argv[0] === "git") return argv[1] === "status";
  if (argv[0] !== "mw") return false;
  const args = argv.slice(argv[1] === "-C" ? 3 : 1);
  if (["status", "check-active", "check-goal", "wt-check"].includes(args[0])) return true;
  return role === "supervisor" && (["halt", "pause", "takeover", "push"].includes(args[0]) || (args[0] === "new" && args[1] === "goal"));
}

function checkControl(state: Control, tool: string, input: any, ctx: Ctx, rules: Rules): string | null {
  const deny = say(rules, "inactive");
  if (!ctx.self) return deny;
  const { goals } = state;
  const sup = ctx.role === "supervisor";
  const own = sup ? null : assignment(ctx.self, state, ctx);
  const mine = sup ? goals.filter((g) => g.supervisor === ctx.self) : own?.current ? [own.goal] : [];
  const target = input?.agentId ? assignment(String(input.agentId), state, ctx) : null;
  if (tool === "cancel_agent") {
    return target && mine.includes(target.goal) && (sup || (ctx.role === "lead" && target.lead === ctx.self
      && input.agentId !== ctx.self)) ? null : deny;
  }
  if (tool === "delete_heartbeat" || tool === "pause_schedule") {
    return sup && input?.id && mine.filter((g) => tool === "delete_heartbeat" ? g.heartbeat === input.id
      : g.schedules.includes(input.id)).length === 1 ? null : deny;
  }
  if (!state.repo) return deny; // a stop-target lookup never authorizes normal work
  if ((tool === "create_agent" || tool === "send_agent_prompt") && input?.notifyOnFinish === false) {
    return say(rules, "finish_notice");
  }
  if (tool === "send_agent_prompt" || (tool === "update_agent" && input?.agentId && input.agentId !== ctx.self)) {
    return target?.current && target.goal.active && mine.includes(target.goal) ? null : deny;
  }
  let hint = input?.labels?.["mw.goal"] ?? /^mw\/(G\d+)(?:-|$)/.exec(input?.branchName ?? "")?.[1];
  if (tool === "archive_workspace") {
    const cwd = workspaceCwd(ctx.home, input?.workspaceId);
    if (!cwd) return deny;
    const [common, branch] = execFileSync("git", ["-C", cwd, "rev-parse", "--path-format=absolute", "--git-common-dir",
      "--abbrev-ref", "HEAD"], { encoding: "utf8" }).trim().split("\n");
    hint = /^mw\/(G\d+)(?:-|$)/.exec(branch)?.[1];
    if (!hint || dirname(realpathSync(common)) !== state.checkout) return deny;
  }
  if (tool === "edit" || tool === "write") {
    const path = realpathDeep(resolve(ctx.cwd, String(input?.path ?? input?.file_path ?? "")));
    const repos = realpathDeep(join(ctx.home, "repos"));
    const director = realpathDeep(join(ctx.home, "director"));
    if (inside(path, director)) {
      // Only the assigned child Supervisor returns a handback; never let it write its own LAND order.
      const match = /^\/parts\/(M\d+-[a-z]+)\/handback-r[1-9]\d*\.md$/.exec(path.slice(director.length));
      if (!sup || !match || mine.filter(g => g.active && g.parent === match[1]).length !== 1) return deny;
    }
    if (inside(path, repos)) {
      const repo = join(repos, state.repo);
      if (!inside(path, repo)) return deny;
      const match = /^\/(goals|lanes)\/(G\d+)(?:\.md$|-)/.exec(path.slice(repo.length));
      if (match?.[1] === "goals" && !sup) return deny;
      if (match?.[1] === "goals" && path.endsWith(".md")) {
        let text = input.content ?? "";
        if (tool === "edit") {
          text = readFileSync(path, "utf8");
          for (const edit of input.edits ?? [input]) {
            text = text.replace(edit.oldText, () => edit.newText);
          }
        }
        const header = text.split(/\r?\n---\r?\n/, 1)[0];
        if (/^[ \t]*status[ \t]*:[ \t]*waiting_owner(?:[ \t]+#.*)?[ \t]*$/m.test(header)) {
          return say(rules, "pause", { goal: match[2] });
        }
      }
      hint = match?.[2];
    }
  }
  const candidates = hint ? mine.filter((g) => g.id === hint) : mine;
  if (candidates.length !== 1) return deny;
  const goal = candidates[0];
  if (tool === "create_heartbeat" && (goal.heartbeat || (goal.parent && goal.parent !== "none"))) {
    return say(rules, "heartbeat");
  }
  if (goal.status === "landed" && tool === "archive_workspace") return null; // archiveReason still applies
  return goal.active ? null : deny;
}

/** A worker may reach its first tool before the assigner can bind the returned ID. */
function workerBinding(state: Control, record: AgentRecord): "pending" | "bound" | "invalid" {
  if (!record.goal || !record.lane || !record.round || state.rounds[record.lane] !== record.round) return "invalid";
  const goals = state.goals.filter(g => g.id === record.goal);
  const peer = record.provider === "mw-peer";
  if (goals.length !== 1 || !goals[0].active || (!peer && goals[0].supervisor !== record.by)) return "invalid";
  const parent = peer ? record.lane.replace(/\d+$/, "") : record.lane;
  const lanes = goals[0].lanes.filter(l => l.lane === parent);
  if (!lanes.length && !peer) return "pending";
  const lane = lanes[0];
  if (lanes.length !== 1 || ["cancelled", "blocked", "merged", "accepted"].includes(lane.status)) return "invalid";
  if (peer) {
    if (!lane.binding || lane.owner !== record.by || lane.binding.agent !== record.by
        || String(lane.binding.round) !== lane.round || state.rounds[parent] !== lane.round) return "invalid";
    const scope = state.scopes?.[record.lane];
    if (!scope) return "pending";
    if (scope.parentRound !== lane.binding.round || scope.by !== record.by) return "invalid";
    if (scope.round < Number(record.round)) return "pending";
    return scope.agent === record.agentId && String(scope.round) === record.round ? "bound" : "invalid";
  }
  if (!lane.binding || lane.binding.round < Number(record.round)) return "pending";
  if (String(lane.binding.round) !== record.round || lane.binding.agent !== record.agentId) return "invalid";
  return lane.owner === record.agentId && lane.round === record.round ? "bound" : "pending";
}

async function lifecycleReason(name: string, input: any, ctx: Ctx): Promise<string | null> {
  const tool = paseoTool(name);
  if (!ctx.rules) return null;
  if (ctx.role === "director") {
    if (!tool || !["create_agent", "send_agent_prompt", "create_heartbeat", "delete_heartbeat"].includes(tool)) return null;
    try {
      const { stdout } = await run(join(ctx.home, "kit", "tools", "mw"), ["status", "--control"], {
        cwd: ctx.home, env: { ...process.env, MW_ROLE: "director", MW_HOME: ctx.home, PASEO_AGENT_ID: ctx.self },
        timeout: 5000, encoding: "utf8" });
      const goals: { id: string; active: boolean; heartbeat: string | null; parts: { part: string; supervisor: string; round: string }[] }[] = JSON.parse(stdout).goals;
      const matches = goals.filter(g => {
        if (tool === "delete_heartbeat") return input?.id && g.heartbeat === input.id;
        if (!g.active) return false;
        if (tool === "create_heartbeat") return !g.heartbeat;
        if (tool === "send_agent_prompt") return g.parts.some(row => row.supervisor === input.agentId);
        const labels = input?.labels;
        return g.id === labels?.["mw.goal"] && (splitProvider(input.provider).provider === "mw-scout" ||
          g.parts.some(row => row.part === labels["mw.part"] && row.round === String(labels["mw.round"]) && row.supervisor === "-"));
      });
      return ctx.self && matches.length === 1 ? null : say(ctx.rules, "director");
    } catch { return say(ctx.rules, "control_unavailable"); }
  }
  if (tool ? /^(get_|list_|read_|capture_)/.test(tool) : !["bash", "edit", "write"].includes(name)) return null;
  if (name === "bash" && controlCommand(String(input?.command ?? ""), ctx.role)) return null;
  try {
    const stop = tool && ["cancel_agent", "delete_heartbeat", "pause_schedule"].includes(tool);
    const readState = async (): Promise<Control | null> => {
      const { stdout } = await run(join(ctx.home, "kit", "tools", "mw"), ["status", stop ? "--stop-targets" : "--control"], {
        cwd: stop ? ctx.home : ctx.cwd, env: { ...process.env, MW_HOME: ctx.home, PASEO_AGENT_ID: ctx.self },
        timeout: 5000, encoding: "utf8" });
      return JSON.parse(stdout);
    };
    let state = await readState();
    if (state === null && !stop) return null; // a Git repo outside the kit
    if (!state) return say(ctx.rules, "control_unavailable");
    if (!stop && (ctx.role === "lead" || ctx.role === "peer") && ctx.self && !assignment(ctx.self, state, ctx)?.current) {
      const worker = agentRecord(ctx.home, ctx.self);
      if (worker?.agentId === ctx.self && worker.provider === `mw-${ctx.role}` && worker.at) {
        const deadline = Math.min(Date.parse(worker.at), Date.now()) + 45_000;
        while (Date.now() < deadline && workerBinding(state, worker) === "pending") {
          await delay(300);
          state = await readState();
          if (!state || Date.now() >= deadline) return say(ctx.rules, "inactive");
        }
        if (workerBinding(state, worker) !== "bound") return say(ctx.rules, "inactive");
      }
    }
    const reason = checkControl(state, tool ?? name, input, ctx, ctx.rules);
    if (!reason && tool === "archive_workspace") {
      // A PASS at the same commit can predate new files or the target moving away.
      const cwd = realpathSync(workspaceCwd(ctx.home, input.workspaceId)!);
      try {
        const receipt = wtRecord(ctx.home, cwd);
        await run(join(ctx.home, "kit", "tools", "mw"), ["wt-check", cwd, "--target", receipt.target],
          { cwd, env: { ...process.env, MW_HOME: ctx.home }, timeout: 5000 });
      } catch {
        return say(ctx.rules, "archive_unchecked", { path: cwd });
      }
    }
    return reason;
  } catch (err: any) {
    if (name === "bash" && ctx.role === "supervisor" && err?.code === 3 && err.stdout) {
      try {
        if (JSON.parse(err.stdout)?.error === "unregistered") return say(ctx.rules, "unregistered");
      } catch { /* Unreadable state is not evidence of a new checkout. */ }
    }
    return say(ctx.rules, "control_unavailable");
  }
}

/** Why the call is blocked, or null when it may run. */
export function decide(toolName: string, input: any, ctx: Ctx): string | null {
  const rules = ctx.rules;
  const paseo = paseoTool(toolName);
  const sideEffect = ["bash", "edit", "write"].includes(toolName) || paseo !== null;
  if (!rules) return sideEffect ? `mw-guard cannot read its rules (${ctx.rulesFile}): ask the Owner to run \`./install verify\`.` : null;
  const role = ctx.role;
  if (toolName === "bash") {
    for (const argv of commandsOf(String(input?.command ?? ""), rules)) {
      for (const rule of rules.deny) {
        if (!ruleMatches(rule, argv, rules)) continue;
        if (rule.kind === "data_loss") return say(rules, "data_loss");
        return say(rules, ASSIGNERS.includes(role) ? "brake_assigner" : "brake_worker", { brake: rule.brake });
      }
      if (basename(argv[0]) === "git") {
        const [sub, option] = gitArgs(argv, rules);
        if (role === "scout" && sub && !rules.scout_git_readonly.includes(sub)) return say(rules, "scout_git");
        if (sub === "pull" || (sub === "merge" && option !== "--abort")) return say(rules, "integrate");
      }
    }
    return null;
  }
  if ((toolName === "edit" || toolName === "write") && ASSIGNERS.includes(role)) {
    const target = realpathDeep(resolve(ctx.cwd, String(input?.path ?? input?.file_path ?? "")));
    const home = realpathDeep(ctx.home);
    const kitLink = join(ctx.home, "kit");
    const kit = existsSync(kitLink) ? realpathDeep(kitLink) : null;
    if (kit && inside(target, kit)) return say(rules, "write_kit");
    const boundary = role === "director" ? join(home, "director") : home;
    if (!inside(target, boundary)) return say(rules, "write_outside", { home: boundary });
    return null;
  }
  if (paseo === "create_heartbeat") {
    const director = role === "director";
    const ttl = /^(\d+)(m|h)$/.exec(String(input?.expiresIn ?? ""));
    const minutes = ttl ? Number(ttl[1]) * (ttl[2] === "h" ? 60 : 1) : 0;
    if (!ASSIGNERS.includes(role) || !Number.isInteger(input?.maxRuns) || input.maxRuns < 1
        || input.maxRuns > (director ? 24 : 20) || minutes < 1 || minutes > (director ? 1440 : 600)) {
      return say(rules, "heartbeat");
    }
  }
  if (role === "director") {
    if (paseo === "archive_workspace") return archiveReason(input, ctx, rules) ?? say(rules, "director");
    if (paseo === "create_agent" && !["mw-supervisor", "mw-scout"].includes(splitProvider(input?.provider).provider)) {
      return say(rules, "director");
    }
    if (paseo && ["cancel_agent", "send_agent_prompt", "update_agent", "archive_agent", "kill_agent"].includes(paseo)) {
      const child = agentRecord(ctx.home, String(input?.agentId ?? ""));
      if (!ctx.self || !child || child.by !== ctx.self || child.agentId !== input.agentId) return say(rules, "director");
    }
    if ((paseo === "create_agent" || paseo === "send_agent_prompt") && input?.notifyOnFinish === false) return say(rules, "finish_notice");
  }
  if (paseo === "create_agent" && splitProvider(input?.provider).provider === "mw-director") {
    return say(rules, "model_provider", { provider: "mw-director", providers: "a child role" });
  }
  if (paseo === "archive_workspace") return archiveReason(input, ctx, rules);
  // Do not opt into a different child lifecycle before its takeover and STOP paths pass in the lab.
  if (paseo === "subscribe_agent" || paseo === "unsubscribe_agent" ||
      (paseo === "create_agent" && (input?.detached !== undefined || input?.subscribe !== undefined))) {
    return say(rules, "tracking");
  }
  if (paseo && MODEL_TOOLS.includes(paseo)) {
    const reason = modelReason(paseo, input, ctx, rules);
    if (reason) return reason;
  }
  if (paseo && ["create_schedule", "resume_schedule", "run_schedule_once", "update_schedule"].includes(paseo)) {
    return say(rules, "schedule");
  }
  // Pi has no selectable session modes. Paseo can acknowledge the queue before the mode change fails.
  if (paseo === "send_agent_prompt" && input?.sessionMode !== undefined) return say(rules, "session_mode");
  if (paseo === "send_agent_prompt" && input?.activeTurnBehavior !== "queue") return say(rules, "queue");
  if (paseo === "send_agent_prompt" && role === "lead") {
    const target = String(input?.agentId ?? "");
    const children = ctx.self ? lines(join(ctx.home, "guard", "children", ctx.self)) : [];
    if (!target || !children.some((c) => c.startsWith(target))) return say(rules, "lead_message");
  }
  return null;
}

/** The object a Paseo tool returned: pi wraps the whole MCP result, so the ids sit one level down (X40). */
export function resultObject(ev: any): any {
  const s = ev?.structuredContent;
  if (s && typeof s === "object" && s.structuredContent && typeof s.structuredContent === "object") return s.structuredContent;
  if (s && typeof s === "object" && !("content" in s)) return s;
  const text = (ev?.content ?? []).map((c: any) => c?.text ?? "").join("");
  try {
    return JSON.parse(text);
  } catch {
    return null;
  }
}

// Advisory observations only. A missing event never proves a message was lost.
function delivery(home: string, state: "queued" | "received", by: string, to: string, messageId: string) {
  if (!by || !to || !messageId) return;
  try {
    append(join(home, "guard", "delivery.jsonl"), JSON.stringify({ at: new Date().toISOString(), state, by, to, messageId }));
  } catch { /* do not turn an accepted send into a retry */ }
}

/** What a create_agent, update_agent or create_workspace result teaches the guard: the caller's children, each
 * agent's provider, model and thinking, and the workspaces mingwei created. */
export function remember(ev: any, ctx: Ctx): void {
  const tool = paseoTool(ev?.toolName);
  if (tool === "list_profiles" && ctx.self) {
    const profiles = ev.isError ? [] : resultObject(ev)?.profiles;
    const ready = [];
    for (const p of Array.isArray(profiles) ? profiles : []) {
      if (!p?.id || !p.model || !p.thinkingOptionId || ctx.models?.[p.provider]?.[p.model] !== p.thinkingOptionId) continue;
      ready.push({ id: p.id, provider: `${p.provider}/${p.model}`, settings: { thinkingOptionId: p.thinkingOptionId } });
    }
    const dir = join(ctx.home, "guard", "profiles");
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, `${ctx.self}.json`), JSON.stringify(ready));
    return;
  }
  if (ev?.isError) return;
  if (tool === "send_agent_prompt") {
    const r = resultObject(ev);
    if (r?.success && r.deliveryStatus === "queued") delivery(ctx.home, "queued", ctx.self, ev.input?.agentId, r.messageId);
    return;
  }
  const agents = join(ctx.home, "guard", "agents.jsonl");
  if (tool === "update_agent") {
    const s = ev?.input?.settings ?? {};
    const known = agentRecord(ctx.home, String(ev?.input?.agentId ?? ctx.self ?? ""));
    if (known && (s.model !== undefined || s.thinkingOptionId !== undefined)) {
      append(agents, JSON.stringify({ ...known, ...(s.model !== undefined ? { model: s.model } : {}),
        ...(s.thinkingOptionId !== undefined ? { thinking: s.thinkingOptionId } : {}), at: new Date().toISOString() }));
    }
    return;
  }
  if (tool !== "create_agent" && tool !== "create_workspace") return;
  const r = resultObject(ev);
  if (tool === "create_agent") {
    if (r?.agentId && ctx.self) append(join(ctx.home, "guard", "children", ctx.self), String(r.agentId));
    else log(ctx.home, { ev: "create_agent result without agentId", role: ctx.role, self: ctx.self, keys: Object.keys(r ?? {}) });
    if (r?.agentId) {
      const labels = ev?.input?.labels ?? {};
      append(agents, JSON.stringify({ agentId: String(r.agentId), ...splitProvider(ev?.input?.provider),
        goal: labels["mw.goal"], lane: labels["mw.lane"], round: labels["mw.round"]?.toString(),
        thinking: ev?.input?.settings?.thinkingOptionId ?? null, by: ctx.self, at: new Date().toISOString() }));
    }
  } else if (r?.workspaceId && r?.cwd) {
    append(join(ctx.home, "guard", "workspaces.jsonl"),
      JSON.stringify({ workspaceId: r.workspaceId, cwd: r.cwd, by: ctx.self, at: new Date().toISOString() }));
  } else {
    log(ctx.home, { ev: "create_workspace result without workspaceId or cwd", role: ctx.role, keys: Object.keys(r ?? {}) });
  }
}

function capture(kind: string, ev: any): void {
  // MW_GUARD_CAPTURE=<dir>: keep the raw events of Paseo tools as fixtures for tests (lab only)
  const dir = process.env.MW_GUARD_CAPTURE;
  const tool = paseoTool(ev?.toolName);
  if (!dir || !tool) return;
  try {
    mkdirSync(dir, { recursive: true });
    writeFileSync(join(dir, `${kind}-${tool}-${Date.now()}.json`), JSON.stringify(ev, null, 1));
  } catch { /* lab only */ }
}

export default function (pi: any) {
  const role = process.env.MW_ROLE;
  if (!role) return;
  const rulesFile = rulesPath();
  const modelsFile = modelsPath();
  const base = { role, home: mwHome(), self: process.env.PASEO_AGENT_ID ?? "", rules: loadRules(rulesFile), rulesFile,
    models: loadModels(modelsFile), modelsFile };
  pi.on("input", (ev: any) => {
    if (ev.source !== "rpc" || !base.self) return;
    const marker = /\n\n<paseo-message kind="agent-message" message-id="([\da-f-]{36})" source-agent-id="([\da-f-]{36})"[^<>\n]*\/>$/.exec(ev.text);
    if (marker) delivery(base.home, "received", marker[2], base.self, marker[1]);
  });
  pi.on("tool_call", async (ev: any, ctx: any) => {
    capture("call", ev);
    const context = { ...base, cwd: ctx?.cwd ?? process.cwd() };
    const reason = decide(ev.toolName, ev.input ?? {}, context) ?? await lifecycleReason(ev.toolName, ev.input ?? {}, context);
    if (!reason) return undefined;
    log(base.home, { ev: "blocked", role, self: base.self, tool: ev.toolName, reason,
      input: JSON.stringify(ev.input ?? {}).slice(0, 300) });
    return { block: true, reason: `mw-guard (${role}): ${reason}` };
  });
  pi.on("tool_result", async (ev: any, ctx: any) => {
    capture("result", ev);
    remember(ev, { ...base, cwd: ctx?.cwd ?? process.cwd() });
    return undefined;
  });
}
