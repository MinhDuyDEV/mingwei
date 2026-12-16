// Isolated eval lab only. Do not retry ambiguous creates or sends.
import { readFileSync } from "node:fs";

const [port, expected, limit] = process.argv.slice(2);
const request = JSON.parse(readFileSync(0, "utf8"));
if (!/^[1-9]\d{0,4}$/.test(port) || Number(port) > 65535 || port === "6767" || !expected?.trim()) {
  throw new Error("Expected an isolated loopback lab and server ID");
}

let createPaseoClient;
try {
  const metadata = new URL("./node_modules/@getpaseo/client/package.json", import.meta.url);
  const manifest = JSON.parse(readFileSync(new URL("./package.json", import.meta.url)));
  if (JSON.parse(readFileSync(metadata)).version !== manifest.dependencies["@getpaseo/client"]) process.exit(2);
  ({ createPaseoClient } = await import("@getpaseo/client"));
} catch {
  process.exit(2);
}

const client = createPaseoClient({ url: `ws://127.0.0.1:${port}/ws`, connectTimeoutMs: 5000, reconnect: { enabled: false } });
async function execute(serverId) {
  if (request.op === "create") {
    const agent = await client.agents.create({
      cwd: request.cwd, title: request.title, idempotencyKey: request.key,
      config: { provider: `mw-supervisor/${request.model}`, thinkingOptionId: "high" },
      labels: { "mw.eval": request.key },
    });
    return { agentId: agent.id, workspaceId: agent.workspaceId, cwd: agent.cwd };
  }
  if (request.op === "send") {
    const agent = client.agents.ref(request.agentId);
    await agent.refresh();
    const a = agent.current();
    if (!a || a.id !== request.agentId || a.workspaceId !== request.workspaceId || a.cwd !== request.cwd ||
        a.labels?.["mw.eval"] !== request.key || a.provider !== "mw-supervisor" || a.model !== request.model ||
        a.status !== "idle" || a.archivedAt || a.activeTurn || a.waitingOn !== 0 || a.lastError ||
        a.pendingPermissions?.length || a.labels["paseo.parent-agent-id"]) {
      throw new Error("Not the new idle Supervisor");
    }
    await agent.send(request.prompt);
    return { sent: true };
  }
  if (request.op === "timeline") {
    const agent = client.agents.ref(request.agentId);
    const page = await agent.timeline.refetch({ direction: "tail", limit: 100 });
    const { agentId, direction, gap, staleCursor, reset, hasOlder, hasNewer, error } = page;
    const a = page.agent;
    return {
      agentId, direction, gap, staleCursor, reset, hasOlder, hasNewer, error,
      agent: state(a),
      entries: page.entries.map(({ turnId, item }) => ({
        turnId, item: { type: item.type, name: item.name, text: item.type === "assistant_message" ? item.text : undefined },
      })),
    };
  }
  if (request.op !== "check" && request.op !== "list") throw new Error("Unknown eval operation");
  const providers = request.op === "check" ? (await client.providers.snapshot()).entries.map(p => ({
    id: p.provider ?? p.id, status: p.status,
  })) : undefined;
  const { entries, pageInfo } = await client.agents.list({
    filter: { includeArchived: true, includeBackground: true }, page: { limit: Number(limit) },
  });
  const agents = entries.map(({ agent: a }) => ({
    ...state(a), provider: a.provider, model: a.model, labels: a.labels, cwd: a.cwd, background: a.background,
  }));
  return { serverId, providers, agents, totalCount: pageInfo.totalCount, hasMore: pageInfo.hasMore };
}

function state(a) {
  return {
    id: a.id, workspaceId: a.workspaceId, updatedAt: a.updatedAt, archivedAt: a.archivedAt, status: a.status, waitingOn: a.waitingOn,
    activeTurn: Boolean(a.activeTurn), pendingPermissions: Boolean(a.pendingPermissions?.length), lastError: Boolean(a.lastError),
  };
}

try {
  await client.connect();
  const { serverId } = (await client.hosts.list()).self;
  if (serverId !== expected) process.exitCode = 3;
  else console.log(JSON.stringify(await execute(serverId)));
} finally {
  await client.close();
}
