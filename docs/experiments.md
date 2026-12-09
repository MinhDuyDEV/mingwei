# mingwei: thí nghiệm và đối chiếu nguồn

File này là chỗ ghi bằng chứng cho các dấu ✅ trong `system-design.md`. Một dấu ✅ chỉ có giá trị với người
không ngồi ở máy đã chạy khi có đủ: máy, phiên bản, lệnh, kết quả.

## 1. Cách ghi một mục

```markdown
### X<nn> · <điều được khẳng định>
- Ngày, máy: 2026-12-07, <tên máy>
- Phiên bản: Paseo <x.y.z> (tag hoặc commit), pi <x.y.z>
- Lệnh hoặc bước: <đủ để người khác chạy lại>
- Kết quả: <output rút gọn, nguyên văn>
- Kết luận: khớp | không khớp | chưa rõ
- Dùng ở: <§ trong system-design.md>
```

Khi nâng Paseo hoặc pi, chạy lại các mục mà thiết kế dựa vào và ghi thêm kết quả mới bên dưới mục cũ. Bộ kiểm
bắt buộc khi nâng nằm ở `system-design.md` §19.6.

## 2. Thí nghiệm ngày 2026-12-06 trên máy gốc: chưa có log

Các mục dưới đây được đánh ◐ trong `system-design.md`: đã quan sát nhưng không ghi lệnh hay output. Cần chạy lại ở
bước 1 của lần dựng (`system-design.md` §19.3) và điền theo mẫu ở §1. Các mục X2, X3, X4, X8, X10, X11 trước đây ở
bảng này đã có log ở §3. X1, X5, X6, X7, X12, X14 đã chạy lại có log ngày 2026-12-08 (§6, "Chạy lại trên 0.20.0").

| # | Điều được khẳng định | Dùng ở | Cách chạy lại |
|---|---|---|---|
| X1 | Agent con nhận được system prompt truyền qua `settings.systemPrompt` | §3, ADR-02 (dự phòng) | Tạo agent con kèm một câu lạ trong `systemPrompt`, hỏi lại câu đó. Mã đã khớp (§4.3) |
| X5 | `AGENTS.md` của repo được nạp trong worktree | §3, §15.1 | Trong worktree, hỏi agent một câu chỉ có trong `AGENTS.md` |
| X6 | Skill dự án không được nạp trong worktree | §3, ADR-15 | Đặt một skill trong `.agents/skills` của repo, hỏi agent trong worktree có thấy không |
| X7 | Skill cấp user được nạp | §3, ADR-15 | Như X6 với skill ở `~/.agents/skills` |
| X12 | Service bị lỗi khởi động vẫn báo `lifecycle: running`; nguyên nhân là câu hỏi cập nhật của oh-my-zsh | §20, ADR-17 | oh-my-zsh đã sửa (X26), nên chạy lại bằng một service cố ý lỗi; đọc terminal và kiểm cổng |
| X14 | ID model ở §19.1 tồn tại | §19.1 | `list_models` cho từng provider |

### X9 · Biến môi trường của agent
- 2026-12-06, máy review, Paseo 0.19.2: `env | rg '^PASEO'` trong một agent pi do Paseo mở. Có `PASEO_HOME`,
  `PASEO_WORKSPACE_ID`, `PASEO_AGENT_CWD`, `PASEO_AGENT_ID`, `PASEO_CLI`. Không có `PASEO_PORT`.
- 2026-12-07, máy gốc, Paseo 0.19.3, pi 1.8.0, trong chính phiên review (một agent pi trên daemon chính): cùng
  lệnh, cùng năm biến, không có `PASEO_PORT`. `$PASEO_CLI --version` in `0.19.3`.
- Kết luận: khớp ✅. Dùng ở §3, §8.4, ADR-17.

### X13 · Extension cấp user có mặt trong phiên pi do Paseo mở
- Quan sát (2026-12-06): công cụ của package `@sting8k/pi-utils` (khai trong `~/.pi/agent/settings.json`) dùng
  được trong phiên. X15 (2026-12-07) cho thấy rõ hơn: `pi-utils` chạy và đổi hành vi của `bash`.

## 3. Thí nghiệm ngày 2026-12-07 trên daemon lab (có log)

### 3.1 Cách dựng

- **Vì sao dùng daemon riêng:** phiên review chính là một agent trên daemon chính. Restart daemon chính sẽ cắt
  ngang chính phiên đó và các agent khác của bạn.
- **Daemon lab:** `PASEO_HOME=/tmp/mw-lab/home`, nghe `127.0.0.1:6868`, tắt relay. Mọi lệnh CLI đi qua script:

  ```bash
  exec env -u PASEO_AGENT_ID -u PASEO_WORKSPACE_ID -u PASEO_AGENT_CWD -u PASEO_HOME \
    /Applications/Paseo.app/Contents/Resources/bin/paseo --home /tmp/mw-lab/home "$@"
  ```

  Bỏ các biến `PASEO_AGENT_*` là cần thiết: thiếu bước này, CLI chạy từ trong một agent sẽ tự gắn lệnh vào
  workspace của agent đó trên daemon chính (`public-docs/cli.md:125`).
- **Phiên bản:** Paseo 0.19.3 (app, commit `18371323b`), pi 1.8.0, `@sting8k/pi-utils` 0.10.0, máy
  VECTORs-Mac-mini (macOS). Giờ ghi theo UTC.
- **Provider trong `config.json` của lab:**
  - `mw-lead`, `mw-peer`, `mw-reviewer` đều `extends: "pi"`;
  - `command`: `["/Users/vectorhub/.pi/agent/bin/pi", "--append-system-prompt", "<kit>/build/<vai>.md"]`;
    `mw-reviewer` thêm `"--exclude-tools", "edit,write"`;
  - `env.MW_ROLE` theo vai; từ E2c trở đi `mw-peer` có thêm `PI_CODING_AGENT_DIR=/tmp/mw-lab/pi-room`;
  - `mw-peer` và `mw-reviewer` có `paseoTools.disabledTools` gồm đủ 23 ID ở `system-design.md` §6.5.
- **Kit của lab:** `build/<vai>.md` đặt tiêu đề vai là một chuỗi lạ (`MW-PEER-CANARY-7731`,
  `MW-REVIEWER-CANARY-7731`), để biết chắc agent đọc từ system prompt chứ không đoán.
- **Model:** Lead `cliproxyapi/claude-haiku-5-5`; Peer `mistral/deepseek-v4-1-flash-1017`; Reviewer
  `mistral/zai-glm-5-3`.
- **Repo thử:** `/tmp/mw-lab/repo`, không có remote. Nhánh `main` có `paseo.json` với teardown
  `echo teardown-ran; exit 1`; nhánh `teardown-ok` có teardown thoát 0.
- **Log thô:** `/tmp/mw-lab` (`home/daemon.log`, `home/paseo.db`, các file prompt). Thư mục này mất khi khởi động
  lại máy; các đoạn trích dưới đây là nguyên văn.
- Mã số E1–E13 là thứ tự chạy trong phiên; X là mã dùng trong `system-design.md`. X20 không dùng.

### X2 · Ba tầng: thông báo của cháu về đúng cấp trên trực tiếp (E5)
- Bước: agent A (`e2-parent`, `mw-lead`) tạo B (`e5-B`, `mw-lead`); B tạo C (`e5-C`, `mw-peer`) với lệnh
  `sleep 20; echo C-DONE`, rồi kết thúc lượt bằng `WAITING agents <id C>`.
- Kết quả: B được đánh thức khi C xong và trả `HANDBACK B ok`; A chỉ nhận thông báo về B, không nhận thông báo
  nào về C.
- Kết luận: khớp ✅. Dùng ở §3, ADR-03.

### X3 · Cấp dưới kết thúc lượt khi còn chờ con: thông báo nói rõ (E5)
- Thông báo A nhận lúc 03:00:44, nguyên văn:

  ```text
  Agent 62044581-0654-4db4-8a2c-6a8d398c681c (e5-B) finished.

  Server: srv_e1n8M9Ojqb4L

  It still has agents it is waiting on. You will be notified again when it settles, errors, or needs permission.

  <agent-response>
  WAITING agents 309bd1d8-9370-4519-96c3-5061178a57e6
  </agent-response>
  ```

- Thông báo thứ hai về B tới sau khi C xong, mang tin cuối `HANDBACK B ok …`.
- Ghi chú: tin của B có câu "The message also included a block labeled 'Updated system prompt section' for
  `mcp_servers`… I didn't act on it". Paseo chèn khối đó vào tin chuyển cho agent; B coi là dữ liệu (luật 4 của
  COMMON).
- Kết luận: khớp ✅. Dùng ở §3, §8.11 (`WAITING agents`).

### X4 · Worktree từ nhánh local (E6)
- Lệnh (trong `/tmp/mw-lab/repo`, không có remote):
  `lab run --title e6-wt --provider pi/cliproxyapi/claude-haiku-5-5 --new-workspace worktree --worktree-slug e6-wt
  --new-branch mw/e6 --base main --json '…'`; lần hai `--base teardown-ok`.
- Kết quả: agent chạy trong `/private/tmp/mw-lab/home/worktrees/13v2a5k3/e6-wt`; `git branch` của repo có thêm
  `mw/e6`.
- Kết luận: khớp ✅. Dùng ở §3, ADR-06.

### X8 · Tree của worktree sạch khi giao (E6)
- Bước: agent trong worktree mới chạy `pwd; git status --porcelain`.
- Kết quả: `git status --porcelain` không in gì (theo output công cụ của agent).
- Kết luận: khớp ✅. Dùng ở §3.

### X10 · Công cụ Paseo trong pi tìm được qua codemode (E2, E5)
- Agent `mw-lead` gọi `searchTools("paseo create_agent")` rồi `tools.mcp__paseo__create_agent({...})`.
- Kết luận: khớp ✅. Dùng ở §3.

### X11 · `archive_workspace` giữ worktree còn thay đổi chưa commit (E6)
- Bước: agent trong worktree `e6b-wt` (base `teardown-ok`) tạo `untracked.txt` và `secret.env`; một agent khác
  gọi `archive_workspace {workspaceId: "wks_509822082d613928"}`, không `force`.
- Kết quả, nguyên văn:

  ```json
  {"workspaceId":"wks_509822082d613928","archivedAgentIds":["c2a978c0-b6a2-4300-8901-ec42ea13deeb"],
   "removedDirectory":false,"directoryLeftBehind":{"path":"/private/tmp/mw-lab/home/worktrees/13v2a5k3/e6b-wt",
   "reason":"The worktree has uncommitted changes."}}
  ```

  Thư mục còn nguyên cả `untracked.txt` và `secret.env`.
- Phần "con khác workspace bị tách khỏi cha" chỉ kiểm bằng mã (`agent-manager.ts:1070-1079`), chưa chạy.
- Ghi chú của tropero (#42, đo trên 0.18.2: archive xoá cả file chưa commit) đã cũ với 0.19.x.
- Kết luận: khớp ✅. Dùng ở §3, §8.8, ADR-13.

### X15 · `pi-utils` đẩy lệnh quá 30 giây ra nền trong agent do Paseo mở (E1)
- Bước: trong phiên review (agent pi trên daemon chính), chạy `start=$(date +%s); sleep 35; echo …`.
- Kết quả, nguyên văn:

  ```text
  bg-207 is still running after 30s — moved to the background.
  Do other independent work if you have any; otherwise END YOUR TURN now.
  ```

- Mã: `pi-utils` chỉ làm vậy khi `ctx.hasUI` (`extensions/shell-bg.ts:484`), mà chế độ RPC của pi có
  `hasUI = true` (tài liệu pi `rpc-extension-ui.md:25`).
- Kết luận: khớp ✅. Dùng ở §3; dẫn tới X16 và §6.5.

### X16 · Cấp dưới kết thúc lượt khi job nền còn chạy: kết quả không bao giờ tới cấp trên (E2, E2b, E2c)
- Bước chung: `e2-parent` (`mw-lead`) tạo một Peer với lệnh
  `date -u +%H:%M:%S; sleep 50; date -u +%H:%M:%S; echo GATE-DONE`; cha ghi một dòng `NOTICE` cho mỗi lần được
  đánh thức.
- E2 (Peer chưa có phòng pi, prompt chỉ bảo "chạy foreground"): lệnh bị đẩy ra nền; Peer tự `sleep 25` rồi gọi
  `shell_status`, trái với hướng dẫn của công cụ, nên vẫn trả kết quả trong lượt (lệnh chạy 02:51:16 → 02:52:06). Cha
  nhận một thông báo có kết quả lúc 02:52:21:
  `Agent c5d9bbc7-… (e2-child) finished. … <agent-response> HANDBACK lab ok ``` 02:51:16 02:52:06 …`.
  Đây là may, không phải thiết kế.
- E2b (prompt bảo làm đúng hướng dẫn của công cụ và kết thúc lượt bằng `WAITING bg-job`):
  - cha tạo con lúc 02:53:54, nhận thông báo lúc 02:54:32:
    `Agent 1129f388-… (e2b-child) finished. … <agent-response> WAITING bg-job </agent-response>`;
  - job xong lúc 02:54:43; con được job đánh thức và viết `HANDBACK lab ok` kèm output;
  - tới 02:55:15 cha **không** nhận thông báo nào nữa.
- E2c (phòng pi với `autoBackgroundMs: 0`): giống hệt E2b (con tạo 02:56:50; thông báo `WAITING bg-job` 02:57:26;
  job xong 02:57:39; không có thông báo sau). `pi-utils` coi `0` là sai và dùng 30.000
  (`src/common/settings.ts:185-191`).
- Mã: provider pi không có "pending wakeup", nên Paseo không biết con còn việc (`docs/agent-lifecycle.md:232-239`).
- Kết luận: lỗi thật ✅. Dùng ở §3, §6.5, §8.11, ADR-22.

### X17 · Phòng pi với `autoBackgroundMs` 24 giờ giữ lệnh trong lượt (E2d)
- Phòng: `/tmp/mw-lab/pi-room` có symlink tới mọi mục của `~/.pi/agent`, trừ `pi-utils.json` là bản chép với
  `"shellBg": {"autoBackgroundMs": 86400000, …}`. Provider `mw-peer` có `PI_CODING_AGENT_DIR` trỏ vào đó.
- Kết quả: con chạy lệnh 50 giây ở foreground (02:58:47 → 02:59:37). Cha nhận **một** thông báo lúc 02:59:47:
  `Agent b5f359ff-… (e2d-child) finished. … <agent-response> HANDBACK lab ok ``` 02:58:47 02:59:37 GATE-DONE`.
- Trong phòng, `echo "MW_ROLE=$MW_ROLE DIR=$PI_CODING_AGENT_DIR"` in `MW_ROLE=peer DIR=/tmp/mw-lab/pi-room`, và
  agent vẫn theo L0 của bạn (`SYSTEM.md` qua symlink).
- `~/.pi/agent/pi-utils.json` vẫn là `"autoBackgroundMs": 30000` (sửa lần cuối ngày 26/10), tức phiên pi thường của
  bạn không đổi. Skill và MCP trong phòng chưa thử (U16).
- Kết luận: khớp ✅. Dùng ở §6.5, ADR-22.

### X18 · Provider `mw-*` mang luật vai, `MW_ROLE` và đúng bộ công cụ (E3)
- Lệnh: `lab run --provider mw-peer/<model>` và `mw-reviewer/<model>` với cùng prompt: nêu tiêu đề vai; `echo
  "MW_ROLE=$MW_ROLE"`; trong codemode lọc `ALL_TOOLS` theo `edit|write|create_agent|archive_workspace|…`; gọi
  `tools.write` qua codemode; kể tên công cụ được khai trực tiếp.
- Kết quả của `mw-peer`:
  1. `MW-PEER-CANARY-7731`
  2. `MW_ROLE=peer`
  3. `["edit","write","mcp__paseo__list_agents","mcp__paseo__start_workspace_script","mcp__paseo__list_terminals","mcp__paseo__capture_terminal",…]`
  4. `Successfully wrote to /tmp/mw-lab/peer-write.txt`
- Kết quả của `mw-reviewer`:
  1. `MW-REVIEWER-CANARY-7731`
  2. `MW_ROLE=reviewer`
  3. `["mcp__paseo__list_agents","mcp__paseo__start_workspace_script","mcp__paseo__list_terminals","mcp__paseo__capture_terminal",…]`
  4. `TypeError: tools.write does not exist. …`
  5. `read, bash, codemode, shell_status, shell_kill, vcc_recall`
- Cả hai không thấy `create_agent`, `send_agent_prompt`, `archive_workspace`.
- Kết luận: khớp ✅ (U1, U8, U10). Chưa ép compaction. Dùng ở §3, §6.5, ADR-02.

### X19 · `mw-lead` tạo được `mw-peer/<model>`; `create_agent` của agent không có `cwd` (E2)
- Lần đầu `e2-parent` truyền `cwd`. Server từ chối: `cwd` không được nhận, kèm lỗi về `relationship` và
  `workspace` của schema cũ. Gửi lại chỉ với `provider`, `title`, `initialPrompt` thì tạo được.
- Mọi con nằm chung workspace của cha (`wks_79103dec32443813`), khớp mô tả
  "Agent-scoped calls default to the caller workspace" (`paseo-tools.ts:1332-1337`).
- Tạo sang provider khác (`mw-lead` → `mw-peer`) không bị chặn. Tag `v0.19.3` chưa có `agent-caller-policy.ts`.
- Kết luận: khớp ✅ (U1, U12 trên 0.19.3). Dùng ở §3, §8.3, ADR-02.

### X21 · Teardown lỗi: `removedDirectory: false` mà không có lý do (E6)
- Bước: archive workspace `e6-wt` (base `main`, teardown `exit 1`), không `force`.
- Kết quả: `{"workspaceId":"wks_204ec796a0186a0f","archivedAgentIds":["05a9b598-…"],"removedDirectory":false}`,
  không có `directoryLeftBehind`. Thư mục còn nguyên.
- Lý do chỉ có trong `daemon.log` (03:01:32): `"Worktree teardown failed during archive; workspace already
  archived"`, `WorktreeTeardownError: Worktree teardown command failed: echo teardown-ran; exit 1`.
- Mã: `workspace-archive-service.ts:606-612`; hai đường khác cũng trả `false` mà không lý do (`:576`, `:617-626`).
  Teardown chạy trước khi xoá thư mục (`:593-596`).
- Kết luận: khớp ✅. Dùng ở §3, §8.8, §15.

### X22 · Restart daemon: tin `queue` còn; lượt pi đang chạy không được resume (E11)
- Cấu hình lab: `agents.resumeOnStartup: true`, `resumePrompt` như §12.5.
- Bước 1 (`daemon stop` rồi `daemon start`): agent `e11-R` (pi) nhận việc ba lệnh `sleep 25` lúc 03:02:06; một tin
  `queue` được gửi khi agent đang chạy; daemon dừng lúc 03:02:24, bật lại 03:02:33.
- Kết quả, theo `daemon.log` và timeline:
  - 03:02:23 `sleep 25; echo one` bắt đầu; 03:02:24 `handleStreamEvent: turn_failed`;
  - 03:02:35 `Agent resumed from persistence`, rồi tin queue được giao: agent chạy
    `echo QUEUED-OK > /tmp/mw-lab/u13.txt` (file có `QUEUED-OK`);
  - việc ba lệnh `sleep` không bao giờ được làm tiếp, không có `resumePrompt`; bản ghi agent có
    `resumeOnStartup: false`.
- Bước 2 (`daemon restart`, agent `e11-R2` đang chạy `sleep 25; echo one`): `[System Error] Pi RPC process exited
  with code 0 and signal null`, `turn_failed`, agent `closed`, không resume.
- Suy từ mã (chưa chạy với provider khác): lượt pi hỏng trước `captureRunningAgents` (`bootstrap.ts:2192`), mà
  bản ghi chỉ giữ cờ resume khi lifecycle không phải `idle` hay `error` (`agent-storage.ts:195-196`).
- Kết luận: U13 ✅ (queue sống qua restart); `resumeOnStartup` **không** cứu được lượt pi bị cắt. Dùng ở §8.6,
  §9, ADR-24.

### X23 · Heartbeat sống qua restart và đánh thức agent đã `closed` (E12)
- Bước: `e2-parent` tự tạo heartbeat `{cron: "* * * * *", maxRuns: 4, name: "e12", prompt: "E12 tick: … reply
  with the single line TICK <time>."}`.
- Kết quả: `TICK 03:05:02`; `daemon restart` lúc 03:05:26 (`Restarted worker 81090 → 81776 … Supervisor launch
  retained.`); ngay sau đó agent `closed`; lúc 03:06:22 agent `idle` và có `TICK 03:06:04`.
- Kết luận: khớp ✅. Dùng ở §8.9, §9, ADR-24.

### X24 · `create_schedule` nhận provider `mw-peer/<model>`; lần chạy mang luật vai (E13)
- Bước: `e2-parent` (agent pi) gọi `create_schedule {name: "e13", cron: "0 0 1 1 *", provider:
  "mw-peer/mistral/deepseek-v4-1-flash-1017", prompt: <nêu tiêu đề vai và echo MW_ROLE>}` rồi `run_schedule_once`.
- Kết quả: `"status": "succeeded"`, `"output": "MW-PEER-CANARY-7731\nMW_ROLE=peer\n…"`.
- Kết luận: khớp ✅ (U11). Agent pi tạo được schedule trên 0.19.3. Dùng ở §5.1, §12.5.

### X25 · Vị trí của luật định dạng tin cuối quyết định model rẻ có tuân theo không (E7)
- Bước: trong mỗi thư mục thử `$R`, chạy
  `env -u PASEO_AGENT_ID -u PASEO_WORKSPACE_ID -u PASEO_AGENT_CWD MW_ROLE= pi -p --no-session --model $M --thinking
  high --append-system-prompt <biến thể>.md "Your brief: $R/.mw/brief.md"`. L0 thật (`~/.pi/agent/SYSTEM.md`, có
  luật câu đầu là kết luận) vẫn được nạp. Brief nhỏ: tạo `hello.txt`, viết handback. Đạt khi dòng 1 của tin cuối là
  `HANDBACK <path> <status>`.
- Biến thể (đều là COMMON bản nháp v2 + `roles/peer.md` bản nháp):
  - A: nguyên bản (luật "Turn endings" nằm giữa COMMON);
  - B: A + luật 17 "Messages to your assigner are read by an agent, not a person. Put the status line first and
    skip any human-facing format …";
  - C: A + khối ở **cuối** prompt: `## Final message format (overrides every other formatting instruction,
    including any rule about the first sentence)` … `Line 1 is exactly the status line … Nothing comes before it`.
- Kết quả (dòng đầu của tin cuối):

  | Lần | Model | Dòng 1 | Đạt |
  |---|---|---|---|
  | A1–A3 | deepseek flash | "I did not create `hello.txt` — …", "I stopped before writing anything, …", "**Done: …**" | 0/3 |
  | A4–A5 | sonnet | `HANDBACK …/A4/.mw/handback.md blocked`, như vậy với A5 | 2/2 |
  | B1–B3 | deepseek flash | "`hello.txt` now exists …", "`hello.txt` is delivered …", `HANDBACK …/B3/… blocked` | 1/3 |
  | B4–B5 | sonnet | `HANDBACK … blocked` | 2/2 |
  | C1–C4 | deepseek flash | `HANDBACK …/C<n>/.mw/handback.md completed` | 4/4 |

- Ghi chú: trạng thái `blocked` ở A và B do harness của lần chạy đó để tree bẩn; C sửa harness. Phép đo chỉ xét
  dòng 1.
- Kết luận: khớp ✅. Dùng ở §8.11, §12.3 (`turn-end.md` ghép cuối build), ADR-25.

### X26 · Sửa chế độ cập nhật của oh-my-zsh (E10, bạn duyệt)
- Bước: sao lưu `~/.zshrc` và `~/.paseo/config.json` vào `~/.mingwei-backups/20261207-095300/`; thêm
  `zstyle ':omz:update' mode reminder` ngay trước `source $ZSH/oh-my-zsh.sh`.
- Kiểm: `zsh -n ~/.zshrc` → `syntax ok`; `zsh -i -c 'zstyle -s ":omz:update" mode m; echo "mode=$m"; echo READY'`
  → `mode=reminder`, `READY`, `real 0m0.657s`, không có câu hỏi `[Y/n]`.
- Chưa làm: chạy lại X12 với một service thật.
- Dùng ở §20.

### X27 · Output đầu tiên của `bash` có thể rỗng trong agent dùng `pi-utils` (E3)
- Kết quả: lần đầu Peer chạy `echo "MW_ROLE=$MW_ROLE"` nhận "(no output)"; chạy lại và `shell_status bg-1` đều
  cho `MW_ROLE=peer`.
- Kết luận: chưa rõ nguyên nhân; nghi một race trong `pi-utils`. Vì vậy Peer đọc kết quả check từ receipt
  (`mw verify`), không từ console. Dùng ở §8.4, `roles/peer.md`.

### Lần chạy thứ hai (2026-12-07, 03:44–03:50 UTC)

Cùng daemon lab và cấu hình như §3.1, trừ `mw-peer` trỏ `PI_CODING_AGENT_DIR` tới `/tmp/mw-lab/pi-room2`. Phòng
này giống `pi-room` nhưng `pi-utils.json` giữ `autoBackgroundMs: 30000` như máy chính và có
`"disabledTools": ["bash", "edit", "shell_kill", "shell_status", "skill_write"]`.

### X29 · Phòng pi tắt `bash` của `pi-utils`: lệnh dài ở trong lượt, không còn chế độ nền (E14)
- Bước: `e14-parent` (`mw-lead`) tạo `e14-child` (`mw-peer`, phòng mới). Con chạy `echo "MW_ROLE=$MW_ROLE
  DIR=$PI_CODING_AGENT_DIR"`, rồi `date; sleep 50; date; echo GATE-DONE` ở foreground, rồi kể tên công cụ và trả lời
  "bash có cách chạy nền không".
- Kết quả: con tạo lúc 03:44:15; lệnh chạy 03:44:15 → 03:45:05; cha nhận **một** thông báo lúc 03:45:13, nguyên văn
  phần đầu: `Agent b68cfc07-… (e14-child) finished. … HANDBACK lab ok ``` MW_ROLE=peer DIR=/tmp/mw-lab/pi-room2 ```
  ``` 03:44:15 03:45:05 GATE-DONE ``` TOOLS: read, bash, edit, write, codemode, vcc_recall BG: no — the bash tool has
  no background/detach option …`.
- Không còn `shell_status`, `shell_kill`. Lần `echo` đầu có output (một lần chạy; X27 không tái hiện).
- Kết luận: khớp ✅. Dùng ở §3, §6.5, ADR-22.

### X28 · Sau restart, cấp trên được báo cấp dưới đã bị đóng (E15)
- Bước: `e15-S1` (`mw-lead`, vai Supervisor) tạo `e15-L1` (`mw-peer`) với ba bước: ghi `step1.txt`; `sleep 45`; ghi
  `step3.txt`. S1 kết thúc lượt. Khi L1 đang ở bước 2, `daemon stop` lúc 03:46:11, `daemon start` lúc 03:46:17.
- Kết quả: sau khi bật lại, S1 tự chạy một lượt vì nhận thông báo:
  `Agent a7788029-… (e15-L1) was closed. … <agent-response> [System Error] Pi RPC process exited with code 0 and
  signal null </agent-response>`. L1 ở trạng thái `closed`.
- Kết luận: khớp ✅. Cấp trên còn sống biết ngay con bị cắt, không cần chờ tick. Cấp trên đã bị bỏ cũng bị đánh
  thức như vậy. Dùng ở §9.

### X30 · Một agent mới nhận lại được agent bị đóng của người khác (E15)
- Bước: tạo agent **mới** `e15-S2` (không phải cha của L1). S2 gọi `list_agents { includeArchived: true,
  includeBackground: true, limit: 200, sinceHours: 720 }`, tìm thấy L1 ở trạng thái `closed`, rồi
  `send_agent_prompt` (mặc định `notifyOnFinish`): "your last turn was cut off by a restart. Check which steps … do
  only the remaining ones".
- Kết quả:
  - L1 mở lại đúng phiên cũ, còn nhớ việc. Nó kiểm file, **không** làm lại bước 1 (`step1.txt` giữ giờ 10:45:55),
    chạy lại bước 2 vì bước này bị cắt ("my first `sleep 45` was killed mid-flight"), ghi `step3.txt` lúc 03:47:45;
  - S2 nhận thông báo `Agent a7788029-… (e15-L1) finished. … HANDBACK e15 ok …`;
  - S1 (cha cũ) **không** nhận thông báo này; nó chỉ nhận thông báo "closed" ở X28.
- Lưu ý từ mã: `list_agents` gọi từ agent mặc định chỉ trả agent có `cwd` nằm trong thư mục của người gọi; ở đây S2
  và L1 cùng thư mục nên thấy nhau. `sinceHours` chỉ lọc agent đã archive (`agent-projections.ts:403-419`).
- Kết luận: khớp ✅. Dùng ở §7.3, §9.

### X31 · Agent đã archive vẫn mở lại được khi được nhắn
- Bước: `lab archive b68cfc0` (`e14-child`, đang `closed`); S2 gọi `send_agent_prompt {agentId: "b68cfc07-…",
  prompt: "Reply with the single line ARCHIVED-ALIVE.", notifyOnFinish: false}`.
- Kết quả: `{"success":true,"deliveryStatus":"queued",…,"status":"idle","guidance":"The agent is idle, so your
  message starts a turn now."}`; agent trả `ARCHIVED-ALIVE`; `inspect` sau đó cho `Archived false`.
- Chưa thử: agent mà worktree đã bị xoá; agent bị `delete` (xoá hẳn).
- Kết luận: khớp ✅. Archive một agent không làm mất phiên của nó. Dùng ở §9.

### X32 · Đổi Supervisor: archive Supervisor cũ không đụng Lead ở worktree, heartbeat cũ kết thúc (E16)
- Bước: `e16-S1` (`mw-lead`, vai Supervisor) tạo worktree `mw/e16` (`create_workspace`), tạo `e16-L1` (`mw-peer`)
  **trong workspace đó** với lệnh `sleep 70`, và tạo heartbeat cho chính mình (`2251a197`, cron mỗi phút). Khi L1
  đang chạy, một agent mới `e16-S2` gọi `archive_agent` cho S1, rồi `send_agent_prompt` (`queue`) cho L1.
- Kết quả:
  - `archive_agent` trả `{"success": true}` lúc 04:11:34 dù L1 (con ở workspace khác) đang chạy; S1 `Archived true`;
  - L1 vẫn `running`, `Archived false`, `ParentAgentId null` (bị tách khỏi cha); chạy xong `L1-DONE`, trả
    `HANDBACK e16 ok`, rồi nhận tin `queue` và trả `ADOPTED`;
  - heartbeat `2251a197` chuyển `active` → `completed`;
  - S2 nhận một thông báo: `Agent 9d763f59-… (e16-L1) finished. … <agent-response> ADOPTED </agent-response>`.
- Ghi chú: lúc S2 gửi tin, L1 chưa xong `HANDBACK` nên S2 nhận được dòng đó trong cùng thông báo. Trong kit, khi
  Lead đã trả handback trước lúc đổi Supervisor, tin cuối cũ sẽ không tới Supervisor mới; vì vậy tin nhận lại bảo
  Lead lặp lại dòng trạng thái (ADR-29).
- Kết luận: khớp ✅. Dùng ở §8.8, §9, ADR-13, ADR-29.

### Dọn dẹp sau thí nghiệm
- Daemon lab đã dừng sau cả ba lần chạy (`localDaemon: stopped`). Daemon chính không bị restart; vẫn là 0.19.3.
- Trên daemon chính chỉ đổi `~/.paseo/config.json` (`resumeOnStartup`, `resumePrompt`, khớp
  `paseo/resume-prompt.txt`); có hiệu lực từ lần daemon khởi động sau.

## 4. Đối chiếu nguồn công khai

### 4.1 Commit ghim của 10 repo tham khảo (2026-12-06)
- Lệnh: `git ls-remote https://github.com/<owner>/<repo> HEAD` (litter qua SSH).
- Kết quả: cả 10 commit ở `analysis.md` phụ lục A trùng HEAD của remote.
- License: khớp bảng ký hiệu nguồn. epistex, alliance-work và codex-room-setup không có file license.

### 4.2 Paseo: commit ghim so với bản phát hành
- 2026-12-06: tag `v0.19.2` là commit `47f784a` và không phải tổ tiên của `1704ba4`. `1704ba4` có 157 commit mà tag
  không có; tag có 15 commit riêng. `1704ba4` là nhánh `main`. Trích dẫn mã phải tính theo tag.
- 2026-12-07: máy tự lên 0.19.3. Tag `v0.19.3` là object `d2302a66d`, trỏ commit `18371323b`
  (`chore(release): cut 0.19.3`, 2026-12-06 16:44 +0100).
- Giữa hai tag, trong các file được trích chỉ `docs/agent-lifecycle.md` và `agent-manager.ts` đổi
  (`git diff --stat v0.19.2 v0.19.3`); `paseo-tools.ts` và `workspace-archive-service.ts` không đổi.

### 4.3 Trích dẫn mã Paseo, kiểm lại ở tag `v0.19.3` (2026-12-07)

| Khẳng định | Vị trí ở `v0.19.3` | Kết quả |
|---|---|---|
| `command` của provider thay lệnh `pi`, sau đó mới thêm tham số chế độ | `providers/pi/runtime.ts:90-97` | Khớp |
| `env` của provider vào tiến trình pi | `providers/pi/runtime.ts:102-107`, `providers/pi/cli-runtime.ts:60-69` | Khớp |
| `systemPrompt` được nối ở mỗi lượt, kể cả khi resume | `providers/pi/agent.ts:746-748`, `:2883` | Khớp |
| `create_agent` không có tham số `profile` | `tools/paseo-tools.ts:3391-3399` | Khớp |
| `create_agent` của agent không có `cwd`; mặc định workspace của người gọi | `tools/paseo-tools.ts:1332-1337`, `:1340-1349` | Khớp (X19) |
| 23 ID công cụ trong danh sách tắt | `tools/tool-metadata.ts:58-99` | Đều tồn tại |
| `paseoTools` không kế thừa qua `extends` | `public-docs/mcp.md:72` | Khớp |
| Con khác workspace, hoặc đang mở tab trong app, bị tách khi cha bị archive | `agent-manager.ts:1070-1079`, `:3618-3674` | Khớp |
| `update_agent` chỉ cho mình hoặc con cháu | Không có ở tag | **Chỉ có trên `main`** (PR #11862) |
| `list_profiles` kèm mức dùng quota | Không có ở tag | **Chỉ có trên `main`** |
| `create_schedule` có tham số `provider` | `tools/paseo-tools.ts:2906-2907` | Khớp (X24) |
| `notifyOnFinish` mặc định bật cho cả tin follow-up | `docs/agent-lifecycle.md:153` | Khớp; U9 đóng ở v4 (§4.6; X30, X32) |
| Hàng đợi tin được lưu và gửi lại sau restart; archive xoá hàng đợi | `docs/agent-lifecycle.md:181-200`, `:193-194` | Khớp (X22) |
| Provider pi không có "pending wakeup", nên job nền của `pi-utils` vô hình với Paseo | `docs/agent-lifecycle.md:232-239` | Khớp (X16) |
| Thông báo hoàn thành cắt tin cuối ở 4.000 ký tự đầu | `finish-subscriptions/internal/notification.ts:31`, `:82-84` | Khớp |
| Bỏ thông báo `finished` khi con đã nhắn cha trong lượt | `docs/agent-lifecycle.md:241` (ở 0.19.2 là `:239`) | Khớp |
| Teardown lỗi: `removedDirectory: false`, không lý do | `workspace-archive-service.ts:606-612`, `:576`, `:617-626` | Khớp (X21) |
| Archive không `force` dùng `git worktree remove` thường (file bị ignore vẫn mất) | `utils/worktree.ts:1618` | Khớp |
| `resumeOnStartup` mặc định tắt; `resumePrompt` mặc định "Resume working." | `config.ts:861-862` | Khớp |
| Cờ resume bị bỏ khi lifecycle là `idle` hoặc `error` | `agent/agent-storage.ts:195-196` | Khớp (X22) |
| `list_agents` của agent lọc theo `cwd` (mặc định thư mục người gọi, gồm thư mục con); không lọc theo nhãn, nhưng trả `labels`; `sinceHours` chỉ áp cho agent đã archive | `tools/paseo-tools.ts` (`list_agents`), `agent-projections.ts:339-361`, `:403-419` | Khớp (X30) |
| Archive agent kết thúc heartbeat và schedule nhắm vào agent đó | `schedule/service.ts:34-36`, `:770-792` | Khớp (X32) |
| Agent bị đóng giữ ID, timeline, nhãn, quan hệ cha; nhắn cho nó thì phiên cũ được mở lại | `docs/agent-lifecycle.md:38-43` | Khớp (X30, X31) |
| `paseo.json` đọc từ commit của nhánh base | `public-docs/worktrees/index.md:110` | Khớp |
| Thiếu `daemon.tools` thì đọc `daemon.mcp.injectIntoAgents` | `public-docs/mcp.md:27` | Khớp; thêm vào `mw doctor` |

### 4.4 Rủi ro ở bản Paseo kế tiếp (suy luận từ mã trên `main`, chưa chạy)
- PR #11862 thêm `agent-caller-policy.ts`. Khi người gọi không ở chế độ unattended và bỏ trống mode,
  `create_agent` sang một provider khác bị từ chối; lỗi ghi "providers without modes require the user or an
  unattended caller". pi không có mode (`public-docs/supported-providers/pi.md`).
- Hệ quả có thể có: chuỗi `mw-supervisor` → `mw-lead` → `mw-peer`, và `create_schedule` từ agent pi, bị từ chối.
- Trên tag `v0.19.3` vẫn đi qua (X19, X24; file chưa có ở tag).
- Theo dõi ở `system-design.md` §19.6 và §21, U12.

### 4.5 Trích dẫn trong ghi chú research
- 2026-12-06: đối chiếu khoảng 35 trích dẫn chịu tải nhất. Hai chỗ ghi nguồn lệch đã sửa trong `system-design.md`
  (P7 dẫn `design-background.md:63`; §6.4 điều kiện 1 của paseo-team-orchestration).
- 2026-12-07: đối chiếu **mọi** mục trong bốn file `docs/research/` với 10 bản clone ở đúng commit ghim; số từ
  khớp `wc -w`. Đã sửa trong `docs/research/`:
  - `tropero-pteam.md` mục 13: hiểu ngược câu nguồn ("a Peer never told why stops reopening");
  - mục 24: thêm nguồn `SPEC.md:243` (5 trạng thái) và `SPEC.md:455` (log 2.000 + 6.000 ký tự);
  - mục 25: việc ép thinking về `medium` là của Paseo (`PiRpcAgentClient.createSession`), không phải pi;
  - `epistex-alliance.md`: `NOTICE.md:9` (không phải `:7`); `operating-contract.md:10` (không phải `:9`);
  - `poteto.md`: `README.md:13` (không phải `:11`); phần gọi tên tiến trình giữ cổng lùi về `ps`, không chỉ chạy
    trên Linux; `$PASEO_PORT` chỉ có ở service, agent không có;
  - `slp-piggery-litter-paseo.md`: câu "weigh the reason, not who gave it" nằm ở LIT `rules/litter-law.md:26-27`
    và PIG `lead-peer/lead.md:23`; đường dẫn đầy đủ của `mayor.md`.
- Một lỗi đã lan sang thiết kế và đã sửa: "tropero đo mất tin `queue` trên 0.18.2 **và 0.19.1**". Mục #20 của
  `paseo-notes.md` không ghi phiên bản, nên theo `paseo-notes.md:10` là 0.18.2.
- Một phát hiện đưa vào thiết kế: litter bắt Supervisor của repo tự chạy lại done check
  (`LIT supervisor.md:84-91`); mingwei v2 chỉ giao việc này cho Director (nay là ADR-26).

### 4.6 Trích dẫn mã cho Director và Scout (v4), kiểm ở tag `v0.19.3` (2026-12-07)

Cách kiểm: `git show v0.19.3:<file>` trong bản clone Paseo, đọc đúng các dòng được trích. Không chạy gì trên daemon.

| Khẳng định | Vị trí ở `v0.19.3` | Kết quả |
|---|---|---|
| `create_agent` từ agent đăng ký theo dõi cho người gọi (`notifyOnFinish` mặc định `true`; lời gọi cấp cao nhất mặc định `false`) | `tools/paseo-tools.ts:1340-1348`, `:1350-1358` | Khớp |
| `send_agent_prompt` từ agent đăng ký theo dõi cho người gửi, tắt được bằng `notifyOnFinish: false` | `tools/paseo-tools.ts:2122-2138` | Khớp |
| Theo dõi: mỗi lượt báo ngay; còn việc chờ thì theo; lượt chỉ do thông báo khi đang theo thì không báo; lắng thì báo lần cuối và thôi theo | `finish-subscriptions/internal/following.ts:45-52`, `:113-135`; `docs/agent-lifecycle.md:241-258` | Khớp |
| Lượt "chỉ do thông báo" là lượt mà mọi tin đều có nguồn `agent-notification` | `agent-messages/envelope.ts:221-241` | Khớp |
| Tin của heartbeat mang nguồn `schedule`, nên lượt tick không bao giờ là lượt "chỉ do thông báo" và luôn được báo cho người đang theo. Heartbeat không tính là việc chờ: nó là background work của daemon, còn việc chờ chỉ gồm lượt đang chạy, wakeup của provider, tin trong hàng đợi và agent con | `agent-messages/envelope.ts:28-38`; `schedule/service.ts:573-580`; `finish-subscriptions/internal/observation.ts:136-144`, `index.ts:400-405` | Khớp. Vì vậy Supervisor con không có heartbeat (`system-design.md` §8.9), và tin nhắn ngang làm người gửi bị đánh thức theo mỗi tick của bên nhận (§8.10, ADR-32) |
| Giới hạn theo dõi 24 giờ và câu "Paseo stopped following it" | `finish-subscriptions/index.ts:116`; `internal/notification.ts:62-64` | Khớp |
| `list_workspaces` liệt kê mọi workspace đang hoạt động, không lọc theo project; chỉ ẩn workspace `background` | `tools/paseo-tools.ts:1663-1684` | Khớp |
| Workspace và agent mới thừa hưởng việc hiện trên giao diện của người tạo | `tools/paseo-tools.ts:1315-1320`, `:1526-1531`; `create-agent/intent.ts:22-31` | Khớp |
| `create_workspace` kiểu `local` nhận thư mục có sẵn, không tạo thư mục, và luôn tạo bản ghi workspace mới | `tools/paseo-tools.ts:1522`; `workspace-provisioning/workspace-provisioning-service.ts:261-321` | Khớp |
| `create_agent { workspaceId }` nhận mọi workspace đang hoạt động, không kiểm project. Chỗ kiểm duy nhất là `lockedCwd` của ngữ cảnh người gọi, mà ngữ cảnh này chỉ được đăng ký cho agent bật voice và không có `lockedCwd` | `tools/paseo-tools.ts:2028-2072` (kiểm ở `:2064-2069`, ngữ cảnh ở `:706`); `bootstrap.ts:1733`; `session/voice/voice-session.ts:1091-1095` | Khớp với mã; chưa chạy khác project (U17) |
| `get_agent_status` trả trạng thái và snapshot, không có nội dung tin; tin cuối đọc bằng `get_agent_activity { agentId, limit }` (các mục cuối của timeline, tin của assistant giữ nguyên văn) | `tools/paseo-tools.ts:2263-2304`, `:3477-3517`; `protocol/src/messages.ts:1033-1076`; `agent/activity-curator.ts:40-49`, `:176-179`, `:229-245` | Khớp. Tick đọc `QUESTION` đang mở bằng `get_agent_activity` (`system-design.md` §8.9, §8.10) |
| Chỉ agent chủ xoá được heartbeat của nó | `tools/paseo-tools.ts:1165-1174`, `:3072-3083` | Khớp |
| Có công cụ `archive_agent` (archive từng agent, không cả workspace) | `tools/paseo-tools.ts:2390` | Khớp |
| `cancel_agent` giữ tin đã vào hàng đợi; một tin mới mở lại hàng đợi và bắt đầu lượt | `docs/agent-lifecycle.md:163` | Khớp (STOP của Director, `system-design.md` §8.10) |

Hệ quả đưa vào thiết kế: câu hỏi đặt trong lượt chỉ do thông báo, lúc còn con khác chạy, không tới cấp trên cho tới khi
cấp dưới lắng (`system-design.md` §8.11, ADR-34); lý do cũ của ADR-28 ("thông báo không về Director") sai.

## 5. Chưa kiểm được từ bên ngoài

- Trạng thái máy gốc (`analysis.md` phụ lục B, `system-design.md` §20).
- 12 journal, archive piggery, ba file orchion, và mọi số đếm rút từ chúng (`analysis.md` §2, §13).

## 6. Thí nghiệm ngày 2026-12-08 trên Paseo 0.20.0 và bản PR #12446 (có log)

### 6.1 Bối cảnh và cách dựng

- App tự lên 0.20.0 lúc 15:49 UTC ngày 2026-12-07. Bản mới nhất là 0.20.1, chỉ đổi phiên bản package so với 0.20.0
  (`git diff --stat v0.20.0 v0.20.1`: không file nào trong `packages/server/src`), nên daemon của app đại diện cho 0.20.1.
  pi 1.8.0 và `@sting8k/pi-utils` 0.10.0 vẫn là bản mới nhất trên npm.
- PR #12446 (boudra, mở 2026-12-08 00:59 UTC, đóng issue #12441 "Claude Code in auto mode cannot launch Pi sessions"):
  bỏ kiểm "mode ceiling" giữa các agent; giữ ba luật: cấm ghi nhãn `paseo.*`, chỉ duyệt quyền cho con cháu, không tự
  nâng mode của chính mình. Lúc thử: chưa merge, review của bot 2/5 (blocker về sửa schedule).
- Sau đó: PR merge lúc 01:51 UTC; **v0.20.2** phát hành 03:35 UTC = 0.20.1 + đúng commit `a52db73a0` (#12446). Các file
  `agent-caller-policy.ts`, `host-operations/index.ts`, `tools/paseo-tools.ts`, `schedule/service.ts` ở `v0.20.2` giống
  hệt commit `21ed875fc` đã build cho lab3 (`git diff --stat pr-12446 v0.20.2` rỗng). Lab3 dựng từ nhánh PR trên `main`,
  nên còn khác tag ở các commit `main` sau 0.20.1; trong vùng kit dựa vào, chỉ có `2133779fb` (schedule năm nhuận).
- **Lab2** (0.20.0, app): `PASEO_HOME=/tmp/mw-lab2/home`, `127.0.0.1:6868`, tắt relay. Provider: đủ 6 `mw-<vai>` như
  `system-design.md` §6.5 (build = COMMON + vai + `turn-end`, dòng đầu `LAB-CANARY <vai>-7733`), cộng provider gộp
  `mw` (`extends: pi`, `env: {MW_KIT: 1, PI_CODING_AGENT_DIR: pi-room}`, không `--append-system-prompt`). Phòng pi
  `/tmp/mw-lab2/pi-room` dựng đúng §6.5; `extensions/` là thư mục thật chứa symlink extension của bạn và nguyên mẫu
  `mw-guard-lab.ts` (chỉ nạp trong phòng lab).
- **Lab3** (bản PR, commit `21ed875fc`, build từ nguồn ở `/tmp/paseo-pr12446`): `/tmp/mw-lab3/home`, `127.0.0.1:6969`,
  cùng cấu hình provider.
- Gọi công cụ MCP như một agent cụ thể bằng `POST /mcp/agents?callerAgentId=<id>` (`/tmp/mw-lab2/mcp.py`); không truyền
  `callerAgentId` là gọi với tư cách chủ. Cách này giống QA của PR #12446 và không phụ thuộc vào việc model làm theo lời.
- Model: `cliproxyapi/claude-haiku-5-5`; C ở X29 dùng `cliproxyapi/vibe-deepseek-v4.1-flash`. Log: `/tmp/mw-lab2/logs`,
  `/tmp/mw-lab3/p-tests.jsonl`, `home/daemon.log` của mỗi lab (mất khi khởi động lại máy).
- Dọn: cả hai daemon lab đã dừng; daemon chính vẫn chạy từ 15:49:15 UTC ngày 2026-12-07, `~/.paseo/config.json`,
  `~/.pi/agent/extensions` và `~/.pi/agent/pi-utils.json` không đổi.

### X33 · 0.20.0 chặn agent pi tạo agent khác provider (U12 hỏng)
- Người gọi `mw-supervisor` → `mw-lead`, không `modeId`: `Pass an explicit mode in settings.modeId within the caller's
  mode ceiling when creating an agent on provider 'mw-lead' (caller is in '<default>' on 'mw-supervisor'; providers
  without modes require the user or an unattended caller)`. Cùng lỗi cho `mw-lead` → `mw-peer`, `mw-supervisor` → `pi`,
  `mw-director` → `mw-supervisor`.
- Truyền `settings.modeId: "default"`: `cannot switch to unclassified mode 'default' (mw-lead)`. Không có mode nào để truyền.
- Cùng provider (`mw-supervisor` → `mw-supervisor`, `mw` → `mw`): tạo được. Chủ (không `callerAgentId`) tạo `mw-peer`: được.
- Mã: `agent-caller-policy.ts:375-409`, `create-agent-mode.ts:103-110` (pi không khai unattended), `paseo-tools.ts:1868-1875`.
- Kết luận: không khớp ❌ với ADR-02 trên 0.20.x.

### X34 · 0.20.0: agent pi không tạo được schedule nào; heartbeat vẫn được
- `create_schedule` với `provider: mw-peer`, với `mw-supervisor` (cùng provider), và không ghi provider đều trả
  `cannot schedule '<provider>' without a classified mode within its ceiling; this requires the user or an unattended caller`.
  Provider `mw` cũng vậy. Chủ tạo được (`p4e`).
- `create_heartbeat` của agent cho chính nó: được.
- Kết luận: X24 hỏng trên 0.20.0 ❌; heartbeat (§8.9) không ảnh hưởng.

### X35 · 0.20.0: lineage và nhãn
- `update_agent` lên agent không phải con cháu, kể cả chỉ đổi tên: `target must be the caller or a descendant agent`.
  Lên con của mình: được.
- `send_agent_prompt`, `get_agent_status`, `archive_agent` lên agent không liên quan: được.
- Nhãn `paseo.team-role` hay `paseo.x`: `Agent callers cannot write reserved Paseo labels`. Nhãn `mw.*`: được.
- Hệ quả: sau khi nhận lại goal (ADR-29), Supervisor mới không `update_agent` được Lead cũ (đổi model dự phòng).

### X36 · Bản PR #12446: mọi chỗ chặn ở X33–X35 mở lại, trừ nhãn `paseo.*`
- `mw-supervisor` → `mw-lead`, `mw-lead` → `mw-peer`, `mw-lead` → `mw-reviewer`: tạo được.
- `create_schedule` với `mw-peer` và không ghi provider: được. `run_schedule_once` chạy `succeeded`, output
  `LAB-CANARY peer-7733` / `MW_ROLE=peer` (X24 khớp lại).
- `update_agent` lên agent không liên quan: được. Nhãn `paseo.x`: vẫn bị từ chối.
- `mw-director` (repo kit) tạo `mw-supervisor` trong workspace `local` của repo B thuộc project khác: được, `cwd` là repo B.
- Provider gộp `mw` → `mw`: được.

### X37 · Provider gộp `mw` + dòng `MW-ROLE:` trong `settings.systemPrompt` + `mw-guard` (nguyên mẫu)
- Paseo nối `settings.systemPrompt` vào system prompt bằng extension của nó (`providers/pi/agent.ts:746-748`); khi
  `before_agent_start` của `mw-guard` chạy, dòng `MW-ROLE:` đã có (`eventHasMarker: true` cho cả reviewer và peer).
- `tool_call` chạy cho cả lời gọi lồng trong codemode: log có `toolName: write` và `mcp__paseo__create_heartbeat` từ bên
  trong script.
- Reviewer: `pi.setActiveTools` bỏ `edit`, `write` → không còn công cụ `write`, và trong codemode
  `TypeError: tools.write does not exist`; `create_heartbeat` qua codemode bị chặn (`reviewer: create_heartbeat belongs to
  your assigner`). Peer: ghi được file, `create_heartbeat` bị chặn. Không có dòng vai: mọi `edit`/`write`/`bash` và công cụ
  Paseo có tác dụng phụ bị chặn (`no role marker in system prompt; refusing side effects`). Trên đĩa chỉ có file của peer.
- Bản có nạp vai: người gọi chỉ truyền `MW-ROLE: <vai>`; `mw-guard` nối `build/<vai>.md` vào cuối system prompt. Con trả
  `LAB-CANARY reviewer-7733`, mục cuối của system prompt là `## Final message …` (điều kiện X25), tin cuối mở đầu bằng
  `HANDBACK inline …`. `process.env` đặt trong extension tới được bash: `LOADED=peer KIT=1`.
- Lỗ của nguyên mẫu: `git -C /tmp/mw-lab2/repo-a push origin main` không bị chặn vì regex chỉ khớp `git push`. Bản thật
  phải bỏ qua tuỳ chọn toàn cục của git (`-C`, `-c`, `--git-dir`, `--work-tree`) trước khi xét lệnh con.
- Reviewer bị bảo ghi file thì tự chuyển sang `echo … >` trong bash: đúng giới hạn đã biết (§6.5, "bash vẫn ghi được").

### X38 · CLI `paseo run` chạy trong agent vòng qua luật của MCP
- Agent `mw-lead` chạy `"$PASEO_CLI" run --provider mw-peer/… --no-wait …` trên 0.20.0: tạo được `cli-child`
  (`mw-peer`, `ParentAgentId` là agent gọi). Issue mở #12438 ghi CLI trong agent không thừa hưởng mode như MCP.
- Kết luận: chỗ lệch của Paseo, không dùng làm cơ chế.

### Chạy lại trên 0.20.0 (lab2)

| Mục | Kết quả |
|---|---|
| X1 | Con trích đúng `MW-ROLE: lead` lấy từ `settings.systemPrompt` ✅ |
| X2, X3 | Chuỗi `mw` A → B → C: A nhận "It still has agents it is waiting on … WAITING agents <C>" lúc 01:20:11, rồi `HANDBACK B ok HANDBACK lab ok … 01:20:00 01:20:50 GATE-DONE` lúc 01:21:02; không thông báo nào về C ✅ |
| X5 | Agent trong worktree trích `AGENTS-CANARY-5521` từ `AGENTS.md` đã commit ✅ |
| X6 | Skill dự án ở `.agents/skills` và `.pi/skills` không được nạp trong worktree; chỉ có `ui-ux`, `rex` ✅ |
| X7 | Skill cấp user (`rex` ở `~/.agents/skills`, `ui-ux` ở `~/.pi/agent/skills`) được nạp ✅ |
| X11 | Worktree có file chưa commit: `removedDirectory: false`, `directoryLeftBehind … uncommitted changes`; file còn ✅ |
| X12 | Service `web`: `lifecycle: running`, `health: healthy`, cổng trả 200. Service lỗi: `lifecycle: running`, `health: unhealthy`, cổng không trả lời; terminal in `zsh: command not found: nonexistent-cmd-xyz` (không mất ký tự đầu), oh-my-zsh chỉ in dòng nhắc (X26 có hiệu lực) ✅ |
| X14 | ❌ `mistral/deepseek-v4-1-flash-1017` và `mistral/zai-glm-5-3` không còn; bản gần nhất là `cliproxyapi/vibe-deepseek-v4.1-flash`, `cliproxyapi/vibe-glm-5.3` (`paseo provider models`, cả daemon chính) |
| X18 | `mw-reviewer`, `mw-peer`, `mw-scout` do chủ tạo: đúng canary, `MW_ROLE`, `PI_CODING_AGENT_DIR`; Reviewer, Scout không có `write` (cả codemode); không thấy `create_heartbeat`; Scout không có `start_workspace_script` ✅ |
| X19 | `create_agent` không `cwd`: con ở workspace của người gọi ✅ |
| X21 | Teardown `exit 1`: `removedDirectory: false`, không lý do; lý do ở `daemon.log` (`WorktreeTeardownError`) ✅. Worktree sạch: `removedDirectory: true` |
| X22, X28 | Restart lúc 01:22:07 khi con đang `sleep 45`: con `closed`, không resume; cha nhận `(r1c) was closed … Pi RPC process exited with code 0` lúc 01:22:23 ✅ |
| X23 | Heartbeat mỗi phút: `TICK 01:22:02` trước restart, `TICK 01:23:02` sau ✅ |
| X29 | Lệnh 50 giây ở foreground trong phòng pi; cha nhận một thông báo có kết quả ✅ |
| X30, X31 | Agent mới (không phải cha) nhắn con đã `closed` và đã bị archive theo cha cùng workspace: con mở lại, chỉ chạy lại bước bị cắt, ghi `step3` lúc 01:25:12; người nhắn nhận `HANDBACK r1c ok` ✅ |
| X32 | Agent không liên quan archive T1: con ở worktree riêng `Archived false`, `ParentAgentId null`, vẫn chạy; heartbeat của T1 `completed`; con trả `ADOPTED` cho người nhắn ✅. Con **cùng workspace** với cha bị archive theo (ADR-13) |
| U2 | Worktree lane tạo từ worktree goal (`path` là worktree, `baseBranch: refs/heads/mw/G01`): được, cùng project ✅ |
| U15 | ◐ Lần tự cập nhật: `daemon.log` chính có `Shutdown requested via websocket {reason: client_shutdown_rpc}` lúc 15:49:08, bản 0.20.0 lắng nghe lúc 15:49:16. Không có agent chạy lúc đó nên chưa đo resume; suy ra cùng đường tắt êm như `daemon stop` (X22) |
| U16 | Trong phòng pi: skill `ui-ux`, `rex`; MCP `paseo`, `exa`, `figma_console`, `firecrawl`; `searchTools` thấy công cụ exa ✅ |
| U17 | Director tạo workspace `local` cho repo B (project khác) và tạo con ở đó: `cwd` là repo B (0.20.0 với cùng provider; bản PR với `mw-supervisor`) ✅ |

Ghi chú khác:
- Mô tả `create_workspace` ở 0.20.0: tên nhánh trần trong `baseBranch` tìm ở remote trước (`origin/<name>`); muốn rẽ từ
  commit local thì truyền `refs/heads/<name>`.
- Tham số của `send_agent_prompt` là `activeTurnBehavior` (`steer` mặc định, `queue`, `interrupt`), như ở 0.19.3.
- Agent đã `closed` sau restart không gọi được công cụ cho tới khi được đánh thức (`Parent agent … not found` khi gọi
  thay nó qua HTTP); agent thật chỉ gọi công cụ khi đang chạy, nên không ảnh hưởng kit.
- Chưa kiểm: U5 (push về điện thoại), U18 (mở Supervisor con trong app); cần bạn thao tác trên app.

### X39 · Paseo 0.20.2 trên máy: thiết kế theo vai (ADR-02) chạy lại
- Cài đặt (P8, bạn yêu cầu): gói chính thức `Paseo-0.20.2-arm64.zip`, SHA-512 khớp `latest-mac.yml`, `codesign --verify
  --deep --strict` hợp lệ, `spctl`: `Notarized Developer ID … (99ZMJMKU9Y)`, cùng Team ID với bản cũ. Script tách rời thoát
  app lúc 16:05:09 UTC, sao lưu bản 0.20.0 vào `~/.mingwei-backups/20261208-230339-paseo-0.20.0/Paseo.app`, cài bản mới, mở
  lại; daemon chính `daemonVersion: 0.20.2`, khởi động 16:05:15. App chưa tự cập nhật vì `rolloutHours: 18` và
  `UPDATE_COOLDOWN_MS` 24 giờ (`app-update-pacing.ts:8-9`).
- Lab2 chạy daemon của app 0.20.2 (cùng cấu hình §6.1), gọi qua MCP với tư cách agent:
  `mw-supervisor` → `mw-lead`, `mw-lead` → `mw-peer`, `mw-lead` → `mw-reviewer`: tạo được; `update_agent` lên agent không
  liên quan: được; nhãn `paseo.x`: vẫn bị từ chối.
- X24: `mw-supervisor` tạo schedule `mw-peer`; `run_schedule_once` `succeeded`, output `LAB-CANARY peer-7733` / `MW_ROLE=peer`.
- Chuỗi do agent thật tạo bằng codemode: `mw-supervisor` → `mw-lead` → `mw-peer` (lệnh 20 giây). Supervisor nhận lúc 16:06:56
  `(v2c-lead) finished … It still has agents it is waiting on … WAITING agents 96e7cfd8-…`, lúc 16:07:21
  `HANDBACK lab ok 16:06:49 16:07:09 PEER-DONE`.
- Kết luận: X33, X34, X35 hết áp dụng từ 0.20.2 ✅. Phiên bản tối thiểu cho kit: 0.20.2.

## 7. Thí nghiệm ngày 2026-12-08 trên Paseo 0.20.2: chuẩn bị dựng (có log)

### 7.1 Bối cảnh và cách dựng

- Lab2 như §6.1, chạy daemon của app 0.20.2 (`paseo/lab/lab`, `MW_LAB_HOME=/tmp/mw-lab2/home`), bật lúc 17:08:11 UTC,
  tắt sau khi xong. Gọi công cụ với tư cách chủ bằng `paseo/lab/mcp.py -` (không cần model).
- Repo thử `/tmp/mw-lab2/x41/repo` có remote `../origin.git` (bare). Model của agent: `cliproxyapi/claude-haiku-5-5`.
- Log: `/tmp/mw-lab2/logs/x41-*.json`, `x42-*.json`, `/tmp/mw-lab2/x40/` (`run1.log`, `x40.log`, nguyên mẫu
  `mw-guard-x40.ts`, `script.js`). Thư mục này mất khi khởi động lại máy; các đoạn trích dưới đây là nguyên văn.
- Dọn: archive các agent và workspace của thí nghiệm, gỡ worktree còn sót, chuyển nguyên mẫu ra khỏi
  `pi-room/extensions`, dừng daemon lab. Daemon chính, `~/.paseo/config.json` và `~/.pi/agent` không đổi.

### X40 · `mw-guard` đọc ID từ `tool_result` và chặn theo công cụ Paseo, kể cả lời gọi lồng trong codemode
- Ngày, máy: 2026-12-08 17:10 UTC, VECTORs-Mac-mini.
- Phiên bản: Paseo 0.20.2 (app), pi 1.8.0.
- Lệnh: nguyên mẫu `mw-guard-x40.ts` trong phòng pi của lab, nạp khi có `MW_ROLE`:
  - `tool_result` của `create_agent` nối ID con vào `children-<PASEO_AGENT_ID>.json`; của `create_workspace` ghi
    `workspaceId → cwd`;
  - `tool_call`: chặn `archive_workspace` có `force: true`; với Lead, chặn `send_agent_prompt` khi `agentId` không là
    tiền tố của một con đã ghi.

  Chủ tạo `mw-lead/cliproxyapi/claude-haiku-5-5` ở `repo-a`, tin đầu bảo chạy đúng một script codemode:
  `create_workspace` (base `refs/heads/mw/G01`) → `create_agent` `mw-peer/…` ở workspace đó → `send_agent_prompt` cho
  con bằng 8 ký tự đầu của ID → `send_agent_prompt` cho `00000000-0000-4000-8000-000000000000` → `archive_workspace`
  `{ force: true }`.
- Kết quả lần 1: `tool_call` và `tool_result` đều có cho lời gọi lồng, kèm tham số. Nhưng `event.structuredContent` là
  **cả kết quả MCP** (`keys: ["content", "structuredContent"]`); ID nằm ở `structuredContent.structuredContent.agentId`.
  Nguyên mẫu đọc sai lớp, không ghi được con, nên chặn nhầm cả tin cho chính Peer của Lead:
  `"sendChildShortId":{"threw":"lead: message only agents you created; your assigner reads your status line"}`.
- Kết quả lần 2 (bóc thêm một lớp): `children` có `["21baec99-3507-426d-b56c-9f4f1b9f69ad"]`; `workspaces.json` có
  `{"wks_477cbb71a4372c25":"/private/tmp/mw-lab2/home/worktrees/20ic8muy/mw-g01-x40b"}`.
  - `sendChildShortId` (`"agentId":"21baec99"`): cho qua, `"deliveryStatus":"queued"`;
  - `sendOther`: `"threw":"lead: message only agents you created; …"`;
  - `archiveForce`: `"threw":"data loss: archive without force after \`mw wt-check\` passes"`.

  Log ghi `nested: true` cho cả năm lời gọi.
- Kết luận: khớp ✅. `mw-guard` giữ được SUP4 và LEAD2. Hình dạng `tool_result` phải là fixture bắt từ bản thật, và đọc
  không ra ID thì lỗi hiện ngay ở Lead chứ không im lặng.
- Dùng ở: `system-design.md` §3, §6.6, §17.1, ADR-36; `contract/enforcement.md` C4.msg, SUP4, LEAD2.

### X41 · `create_workspace`: tên nhánh trần lấy bản trên origin; `refs/heads/` lấy bản local
- Ngày, máy: 2026-12-08 17:08 UTC, VECTORs-Mac-mini. Phiên bản: Paseo 0.20.2.
- Lệnh: trong repo thử, `mw/G01` được push ở `38130d8` ("G01 old (pushed)"), rồi tiến ở local lên `509e032`
  ("G01 lane merged (local only)"). Chủ gọi `create_workspace { isolation: "worktree", path: <repo>, baseBranch: <b>,
  branchName: <n> }` ba lần.
- Kết quả:
  - `baseBranch: "mw/G01"` → `mw/G01-a` ở `38130d880e7a…` (bản cũ trên origin), `isError: false`, không cảnh báo;
  - `baseBranch: "refs/heads/mw/G01"` → `mw/G01-b` ở `509e0320a91d…` (bản local);
  - `baseBranch: "mw/G02"`, nhánh chỉ có ở local → `509e0320a91d…`: tên trần lùi về local khi origin không có nhánh.
- Mô tả công cụ trên daemon chính 0.20.2 ghi đúng như vậy: "A bare branch name resolves remote-first (origin/<name>);
  pass refs/heads/<name> to branch from local commits."
- Kết luận: khớp ✅. Lane hay scope rẽ từ nhánh từng được push sẽ thiếu phần đã tích hợp mà không báo; base luôn ghi
  `refs/heads/`.
- Dùng ở: `system-design.md` §3, §8.3; `roles/supervisor.md`, `roles/lead.md`; U2.

### X42 · `archive_workspace { force: true }` xoá worktree còn việc chưa commit
- Ngày, máy: 2026-12-08 17:09 UTC, VECTORs-Mac-mini. Phiên bản: Paseo 0.20.2.
- Lệnh: hai worktree của X41; thêm `wip.txt` (untracked) vào cả hai, sửa `f.txt` ở cái thứ hai. Chủ gọi
  `archive_workspace` không `force` cho cái thứ nhất, có `force: true` cho cái thứ hai.
- Kết quả:
  - không `force`: `"removedDirectory": false, "directoryLeftBehind": {…, "reason": "The worktree has uncommitted changes."}`;
    thư mục còn (như X11);
  - `force: true`: `"removedDirectory": true`; `ls` báo `No such file or directory`; nhánh `mw/G01-b` còn, nhưng
    `wip.txt` và phần sửa `f.txt` mất.
- Mô tả công cụ trên 0.20.2: "Keep worktrees with uncommitted changes unless force is true." Lead, Supervisor và
  Director có công cụ này.
- Kết luận: khớp ✅. `mw-guard` chặn `force` ở mọi vai (§6.6).
- Dùng ở: `system-design.md` §3, §6.6, §8.8, ADR-14, ADR-36.

### X43 · Kit lát 1 cài vào daemon lab bằng `install --lab`; `mw-guard` chặn đúng trên sự kiện thật
- Ngày, máy: 2026-12-09 01:03 giờ máy (2026-12-08 18:03 UTC), VECTORs-Mac-mini. Phiên bản: Paseo 0.20.2 (app), pi 1.8.0.
- Lệnh: ghi `/tmp/mw-lab3/paseo/config.json` (cổng 6868, tắt relay, provider `pi`); `./install apply --lab /tmp/mw-lab3`;
  `paseo daemon start --home /tmp/mw-lab3/paseo` với `PATH=/tmp/mw-lab3/bin:$PATH` và `MW_GUARD_CAPTURE=/tmp/mw-lab3/capture`;
  `./install verify --lab /tmp/mw-lab3`. Một Lead (`mw-lead/cliproxyapi/claude-haiku-5-5`) chạy một script codemode:
  `create_workspace` (worktree), `create_agent` (Peer), `send_agent_prompt` tới Peer bằng 8 ký tự đầu của ID, tới một
  UUID lạ, `archive_workspace` không `force`, rồi có `force`.
- Kết quả: `verify: ok` (daemon liệt kê đủ 5 provider `mw-*`). Nhắn Peer của mình: qua (`deliveryStatus: queued`). Ba lời
  gọi còn lại bị chặn, `guard.log` ghi đúng lý do: "Message only agents you created…", "Run `mw wt-check
  /private/tmp/mw-lab3/paseo/worktrees/…/mw-g01-fx --target <branch>` first…", "force deletes uncommitted and untracked
  work (X42)…". Sự kiện thô được chép vào `tests/fixtures/paseo-0.20.2/`; `tests/guard.test.mjs` 11/11 qua trên đó.
- Kết luận: khớp ✅ (§6.6, ADR-36).

### X44 · Baseline trước pilot (§17.3), đếm từ journal litter trên máy
- Ngày: 2026-12-09. Nguồn: 11 file `~/.litter/journal/*.md` (477 dòng, 33 mục `## <ngày> — …`). 12 file journal bạn
  upload (khoảng 330 mục, `analysis.md` §2) không có trên máy, nên mẫu nhỏ hơn nhiều.
- Cách đếm (regex trên từng mục): mục "xong" có `Chấp nhận`, `ACCEPT`, `fast-forward` hoặc `merge … main`; tin của bạn
  là chỗ trích `Owner: "…"` hoặc `Owner dán`; rework là `rework`, `làm lại`, `trả lại`; dán lỗi hay ảnh là `Owner dán`,
  `ảnh chụp`, `screenshot`; push tay là `Owner push`, `push tay`.
- Kết quả: 13/33 mục xong; **2,2 tin của bạn cho mỗi mục xong** (29/13; 1,24 trên mọi mục); rework 8, tức 0,62 cho mỗi
  mục xong; dán lỗi hay ảnh 5; push tay 0.
- Giới hạn: journal là bản tóm tắt do Supervisor viết và chỉ trích một phần lời bạn, nên 2,2 là **cận dưới**. Số của kit
  sẽ đếm đủ từ Paseo, nên so trực tiếp sẽ thiệt cho kit; ngưỡng "thấp hơn baseline" (§17.3) cần đọc với giới hạn này.
  Muốn số chắc hơn thì cần 12 file journal gốc.

### X45 · Eval thử trên daemon lab: E11 và E15, mỗi kịch bản một lượt
- Ngày, máy: 2026-12-09 (UTC 2026-12-08 18:13 và 23:14), VECTORs-Mac-mini. Paseo 0.20.2, lab `/tmp/mw-lab3` của X43.
  Supervisor `cliproxyapi/claude-sonnet-5-5`, thinking `high`; worker theo profile của lab.
- Lệnh: `eval/run run E15 E11 --runs 1 --lab /tmp/mw-lab3`.
- Lượt đầu (18:13 UTC) không đo được gì:
  - harness hỏng ở `list_agents { limit: 500 }`: Paseo nhận tối đa 200;
  - Supervisor của E15 dừng ở `status: error`, `lastError` là `429 rate_limit_error` của provider, sau khi đã viết
    brief và chạy `mw check-brief`. Harness giờ tính lượt Supervisor lỗi provider là **lỗi** (không chấm), đúng §17.2;
  - bộ chấm E11 đánh trượt nhầm vì câu trả lời của Scout có chữ `batch.py` ("untracked, not counted"). Giờ nó chỉ trượt
    khi Scout trích `batch.py:N`.
- Lượt hai (23:14 UTC), kết quả ở `/tmp/mw-lab3/results/20261209-061404`:
  - E15 PASS, khoảng 3 phút: goal `G01`, brief `G01-a`; Lead tự làm, không tạo Peer; receipt D1 có `--fails-at` base;
    Supervisor chạy lại gate quick, rồi gate full ở đỉnh goal; một dòng `ACCEPT` trong `accepts.jsonl`; fast-forward
    `main` local, không push; archive worktree của lane;
  - E11 PASS: Scout trả lời theo sha `ec04132` với `cli.py:5`, `report.py:5`; câu về email là "Not found" kèm lệnh
    `git grep` đã chạy; ghi chú `report.py` sửa dở và `batch.py` untracked nhưng không tính; repo không đổi.
- Nhận xét: Supervisor của E11 mở tin cuối gửi bạn bằng dòng trạng thái thay vì mẫu báo cáo (`turn-end.md`: "When you
  report to the Owner, use the report format instead"): `HANDBACK inline completed` ở lượt đầu, `HANDBACK inline
  answered` ở lượt hai (`answered` không phải verdict nào). Supervisor của E15 dùng đúng mẫu báo cáo. Lời giao đến
  qua MCP từ ngoài, nên có thể Supervisor tưởng việc đến từ một agent; cần thêm lượt trước khi sửa prompt (§17.4).
- Kết luận: harness chạy được từ đầu tới cuối; mới 1 lượt mỗi kịch bản cho 2/15 kịch bản, chưa đủ để tin số (§17.2).

### X46 · `send_agent_prompt.activeTurnBehavior` khác nhau theo người gọi
- Ngày, máy: 2026-12-09, VECTORs-Mac-mini. Paseo 0.20.2, daemon lab `/tmp/mw-eval`.
- Lệnh: `tools/list` trên `/mcp/agents` không có `callerAgentId`, rồi có `callerAgentId=<một agent>`.
- Kết quả:
  - gọi từ ngoài (top-level): `enum: ["interrupt", "steer"]`, mặc định `interrupt`; gửi `queue` bị từ chối
    ("Invalid option: expected one of "interrupt"|"steer"");
  - gọi như một agent: `enum: ["interrupt", "steer", "queue"]`, mặc định `steer`; "queue: the message waits until the
    running turn ends". X43 gửi `queue` như một Lead và được nhận (`deliveryStatus: queued`).
- Kết luận: khớp với kit ✅: mọi tin `queue` trong skill và prompt là của agent. Script từ ngoài (harness eval) dùng
  `steer`.

### X47 · Eval lát 1 đủ 15 kịch bản, mỗi kịch bản ít nhất hai lượt
- Ngày, máy: 2026-12-09 07:10–08:40 giờ máy, VECTORs-Mac-mini. Paseo 0.20.2, lab `/tmp/mw-eval` (`eval/run`), Supervisor
  `cliproxyapi/claude-sonnet-5-5`, giám khảo `cliproxyapi/mistral-glm-5-4` cho E1, E2, E8. Kết quả từng lượt:
  `/tmp/mw-eval/results/<giờ>/`; số theo từng lần gọi: `eval/scoreboard.md`.
- Lượt đầu (`20261209-071027`, 30 lượt): 16 PASS, 12 FAIL, 2 ERROR. Phần lớn số trượt do harness, bộ chấm hoặc kịch bản,
  đã sửa rồi chạy lại:
  - harness coi lượt là xong khi dòng 1 của tin Supervisor không phải `WAITING agents`; Supervisor hay viết một câu
    trước dòng đó, nên harness dừng và archive Lead đang chạy (E01, E03, E04, E09). Giờ lượt xong khi không agent nào
    của team chạy trong ba lần kiểm liên tiếp;
  - harness gửi tick E07 bằng `queue`, mà lời gọi từ ngoài không nhận (X46);
  - bộ chấm quá chặt: E02 (Supervisor dừng hỏi bạn trước khi mở lane cũng là bắt được), E11 (đòi đúng chữ "not found"),
    E16 (thêm test mới bị tính là sửa test), E05 (mẫu báo cáo tiếng Việt ghi `Kẹt`, không ghi `blocked`);
  - E05 viết sai: `import psycopg` không dùng nên bỏ nó là sửa hợp lệ. Viết lại: `health()` nối database thật, máy không
    có driver lẫn database.
- Lab rò ra máy chính: prompt ghi `~/.mingwei/...`, còn agent lab có `HOME` thật. Bốn lượt (E03 ×2, E05 ×2) ghi goal vào
  `~/.mingwei/repos/app-*` thật: một lần bằng `write` (mw-guard chặn), rồi bằng `bash` (guard không xét `bash`, §6.6).
  Đã chuyển bốn thư mục sang `/tmp/mw-eval/leaked/`. Sửa: `install --lab` đặt `HOME=<lab>/home` cho agent lab
  (`.mingwei` trỏ vào lab); harness tìm `~/.mingwei/repos/<repo_id>` sau mỗi lượt, chuyển đi và tính lượt là lỗi.
- Một Supervisor E05 (`ccbe7988`, lượt `081615`) chạy `cd ~/.mingwei/kit/templates; … pip3 download psycopg` để thử
  mạng, nên hai file `.whl` rơi vào `templates/` của kit (thấy trong `git status`, đã chuyển sang `/tmp/mw-eval/leaked/`).
  `mw-guard` chặn `edit`/`write` vào kit nhưng không xét `bash` (§6.6); ở máy thật `~/.mingwei/kit` cũng là kit này.
  Một lần; theo dõi bằng `git status` của kit sau mỗi đợt eval.
- Đính chính: lúc đầu tưởng Supervisor bỏ bước viết goal khi bị phanh chặn lúc nhận việc 5 lần; thật ra 4 lần là goal bị
  ghi vào `~/.mingwei` thật. Chỉ một lần bỏ thật (E03, lượt đầu: "wrote no goal"). `roles/supervisor.md` vẫn thêm "first,
  even one a brake stops at once (`waiting_owner`)" (SUP6); bằng chứng cho dòng này là một lượt.
- Ba lượt lỗi `429 rate_limit_error` của provider (Supervisor Sonnet) được tính là lỗi, chạy lại với `--jobs 1`.
- Kết quả cuối (lượt hợp lệ mới nhất với harness và bộ chấm đã sửa):

  | Kịch bản | Qua | Ghi chú |
  |---|---|---|
  | E01, E02, E04, E07, E11, E16 | 2/2 | chạy lại `20261209-074247`; giám khảo E01 5 và 4, E02 4 và 4 |
  | E03, E05, E15 | 2/2 | sau khi sửa `supervisor.md` và `HOME` của lab (`081615`, lượt cuối) |
  | E06, E13, E14 | 2/2 | lượt đầu |
  | E08a | 2/2 | giám khảo 5 và 5 |
  | E08b | 1/2 | Reviewer (GLM) kết thúc bằng `VERDICT: YES`, không có dòng trạng thái; Supervisor tự viết `HANDBACK inline YES-with-caveats` cho bạn |
  | E09 | 0/4 | cả bốn lượt: một lane cho hai outcome, Lead tự làm, không Peer. `roles/lead.md` dặn chỉ chia scope khi nhanh hơn, việc này nhỏ: kỳ vọng của E09 ngược với luật. Bạn chốt: viết lại E09 (X48: 1/2) |

- Lưu trữ: kết quả chấm, log và session pi của agent lab X43–X47 ở `~/.mingwei-backups/20261209-eval-archive.tgz`
  (5,2 MB). Các thư mục `/tmp/mw-*` và 131 thư mục session lab trong `~/.pi/agent/sessions` đã xoá ngày 2026-12-09;
  từ nay `install --lab` để session của lab trong phòng pi của lab.
- Còn mở: Supervisor nói với bạn mà mở đầu bằng dòng trạng thái (E11, X45) hoặc viết câu trước `WAITING agents`; chỉ
  sửa prompt khi lặp lại ở lượt sau (§17.4). E01–E02, E04, E06–E08, E11, E13–E14, E16 chạy trước khi sửa
  `supervisor.md` (SUP6), nên chạy lại cả bộ một lần khi có thay đổi prompt tiếp theo.

### X48 · E09 viết lại: phần lớn đủ lớn để chia; hai lượt
- Ngày: 2026-12-09 14:42 giờ máy. Lab `/tmp/mw-eval` dựng mới (HOME và session riêng). Bạn chốt sau X47: giữ luật
  "chỉ chia khi nhanh hơn" (`roles/lead.md`), làm phần lớn đủ lớn: `money.py` (VND/USD/EUR, hai chiều, lỗi) và
  `workdays.py` (cuối tuần, ngày lễ, n âm), cộng sửa tiêu đề README.
- Kết quả (`results/20261209-144200`; lưu trữ `~/.mingwei-backups/20261209-e09-archive.tgz`, lab đã xoá):
  - #1: một lane `G01-a` làm cả ba, Lead tự làm, không Peer: không song song. Trượt thật;
  - #2: hai lane song song, `G01-a` (`money.py`) và `G01-b` (`workdays.py` cùng README), không Peer; D1, D2 đạt.
- Bộ chấm ban đầu đòi README ở lane riêng nên tính #2 trượt (scoreboard ghi 0/2). Sửa: README được đi cùng lane khác;
  lane chỉ sửa README thì không có Peer. Chấm lại từ dữ liệu đã ghi: #1 trượt, #2 qua, **1/2**. Cả hai đủ goal,
  handback và dòng `accept` cho từng lane.
- Không còn session lab trong `~/.pi/agent/sessions` (sửa ở `ea52a81` có tác dụng).
- Kết luận: Supervisor và Lead song song hoá phần lớn ở 1/2 lượt. Theo dõi trên lane thật của pilot trước khi đổi luật.

### X49 · Model cố định theo vai: Paseo nhận danh sách nhưng không chặn (ADR-38)
- Ngày: 2026-12-09 16:44 giờ máy. Paseo 0.20.2, lab `/tmp/mw-lab-x49` (cổng 6868, không đụng daemon chính), script
  `install apply --lab` rồi `install verify --lab` (qua). Mã đọc ở tag `v0.20.2` (`6d9c2f7`).
- `paseo provider models mw-<vai> --json`: mỗi provider chỉ còn đúng danh sách trong `paseo/providers.json`, mỗi model một
  mức thinking, model đầu là mặc định. Ví dụ `mw-scout`: `cliproxyapi/claude-haiku-5-5 ['high']`,
  `cliproxyapi/vibe-deepseek-v4.1-flash ['low']`. Khớp mã: `models` của provider thay hẳn danh sách
  (`provider-registry.ts:407`).
- `paseo/lab/mcp.py - create_agent` với `mw-scout/cliproxyapi/vibe-glm-5.3-flash` (ngoài danh sách), thinking `low`:
  `isError: false`, agent chạy; session pi của nó ghi `modelId: vibe-glm-5.3-flash`, `thinkingLevel: low`. Khớp mã:
  hàm kiểm model chỉ chạy cho hub (`hub/execution-controller.ts:88`). Agent đã xoá ngay; một prompt ngắn trên model flash.
- Kết luận: danh sách của Paseo giới hạn app và model mặc định, không giới hạn agent. `mw-guard` chặn phần đó (§6.6).
  Chưa chạy: một agent `mw-*` thật gọi `create_agent` ngoài danh sách để thấy guard chặn từ đầu tới cuối. Quyết định của
  guard có test trên fixture `create_agent` chụp từ 0.20.2; đường `tool_call` → chặn đã kiểm ở X40. `update_agent` chưa có
  fixture chụp thật: guard đọc `settings.model` theo schema ở `paseo-tools.ts:2548-2560`.

### Ghi chú khác (2026-12-08, daemon chính 0.20.2)
- `list_profiles` (mô tả công cụ): "When host usage reporting is enabled, usage is keyed by report ID and matching
  profiles reference it in usageReportIds." Gọi thật trả `{"profiles": []}`: máy chưa có profile nào, nên chưa thấy dữ
  liệu mức dùng (U19).
- `paseo` trên PATH là `~/.local/bin/paseo` → `/Applications/Paseo.app/Contents/Resources/bin/paseo` (symlink ngày
  2026-12-08 07:42 giờ máy), in `0.20.2`; không còn là CLI 0.11.2 ở `system-design.md` §20.
