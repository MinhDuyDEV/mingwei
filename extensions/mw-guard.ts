// mw-guard: mingwei's tool-level fence for agents a provider mw-<role> starts (docs/system-design.md §6.6).
// Without MW_ROLE it does nothing, so the Owner's own pi sessions are untouched. It stops role drift, not an agent
// that sets out to get around it: bash can still write files, and `eval` or a script of its own is not parsed.
import { appendFileSync, existsSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";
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

const WORKERS = ["lead", "peer", "reviewer", "scout"];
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

function archiveReason(input: any, ctx: Ctx, rules: Rules): string | null {
  if (input?.force === true) return say(rules, "archive_force");
  const id = String(input?.workspaceId ?? "");
  const known = lines(join(ctx.home, "guard", "workspaces.jsonl"))
    .map((l) => { try { return JSON.parse(l); } catch { return {}; } })
    .filter((w) => w.workspaceId === id);
  if (!id || !known.length) return say(rules, "archive_unknown");
  const cwd = String(known[known.length - 1].cwd ?? "");
  if (!cwd || !existsSync(cwd)) return null; // nothing is left on disk to lose
  const real = realpathSync(cwd);
  const record = join(ctx.home, "guard", "wt-check", createHash("sha256").update(real).digest("hex") + ".json");
  let head = "";
  try {
    head = execFileSync("git", ["-C", real, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();
  } catch { /* not a worktree any more */ }
  try {
    const r = JSON.parse(readFileSync(record, "utf8"));
    if (r.verdict === "PASS" && r.head === head) return null;
  } catch { /* no record yet */ }
  return say(rules, "archive_unchecked", { path: real });
}

const MODEL_TOOLS = ["create_agent", "create_schedule", "update_schedule", "update_agent"];
type AgentRecord = { agentId: string; provider: string; model?: string | null; thinking?: string | null };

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
  return null; // a schedule takes no thinking level: its agent starts at the provider's default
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
      if (role === "scout" && basename(argv[0]) === "git") {
        const sub = gitArgs(argv, rules)[0];
        if (sub && !rules.scout_git_readonly.includes(sub)) return say(rules, "scout_git");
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
    if (!inside(target, home)) return say(rules, "write_outside", { home: ctx.home });
    return null;
  }
  if (paseo === "archive_workspace") return archiveReason(input, ctx, rules);
  if (paseo && MODEL_TOOLS.includes(paseo)) {
    const reason = modelReason(paseo, input, ctx, rules);
    if (reason) return reason;
  }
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

/** What a create_agent, update_agent or create_workspace result teaches the guard: the caller's children, each
 * agent's provider, model and thinking, and the workspaces mingwei created. */
export function remember(ev: any, ctx: Ctx): void {
  const tool = paseoTool(ev?.toolName);
  if (ev?.isError) return;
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
      append(agents, JSON.stringify({ agentId: String(r.agentId), ...splitProvider(ev?.input?.provider),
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
  pi.on("tool_call", async (ev: any, ctx: any) => {
    capture("call", ev);
    const reason = decide(ev.toolName, ev.input ?? {}, { ...base, cwd: ctx?.cwd ?? process.cwd() });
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
