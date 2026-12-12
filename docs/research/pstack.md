# Ghi chú: pstack → mingwei

Repo: `github.com/cursor/plugins`, thư mục `pstack/` @ `e8c120c` (2026-12-09), plugin v0.15.51. Mọi `path:line` tính từ
`pstack/`. Tái lập: `git clone https://github.com/cursor/plugins && git -C plugins checkout e8c120c`.

**License:** MIT (`LICENSE:1-3`, "Copyright (c) 2026 Lauren Tan"). Chép được kèm ghi nguồn (`NOTICE.md`). pstack là
**bản gốc**; poteto-kit [K] (`poteto.md`) là bản chắt lọc không chính thức của nó. Mục nào đã lấy qua [K] thì không
nhắc lại ở đây, trừ khi bản gốc có chi tiết tốt hơn.

pstack viết cho Cursor, có bộ chuyển cho Claude Code (`docs/harness/claude-code.md`); không nhắc pi hay Paseo.
Mọi đề xuất dưới đây đã đổi sang pi+Paseo và đã đối chiếu với mã và prompt của mingwei ở `3e9a3de`.

## 1. Đã đọc

- **Đầy đủ:**
  - `README.md`, `skills/poteto-mode/{SKILL.md,worker.md}`, `agents/*.md`;
  - 22 playbook;
  - 24 skill `principle-*`;
  - các skill `correct`, `reflect`, `no-prose`, `automate-me`, `figure-it-out`, `show-me-your-work`, `recall`, `ketchup`,
    `sharpen`, `in-your-own-words`, `reframe`, `setup-pstack`, `poteto-help`, `bro`, `interrogate`, `arena`, `swarm`,
    `blast-radius`, `no-comments`, `tdd`, `benchmark-checklist`, `{create,maintain}-verification-skill`,
    `{create,maintain}-formal-verification-skill`, `architect`, `why`, `how`, `teach`, `unslop`, `technical-writing`;
  - `automations/benny/` (cả bộ);
  - `docs/guide/01…10`, `docs/harness/claude-code.md`;
  - `skills/poteto-mode/references/bugbot-triage.md`, `scripts/watch-pr/*` (kể cả test), `scripts/worktree-audit.sh`.
- **Lướt:** `statechart/` (cấu trúc, điểm vào, một ca trong corpus), `typescript-best-practices`, `make-bot-ui`,
  `ketchup-video`.
- **Cách đọc:** ba agent đọc song song theo nhóm, tôi đọc lõi điều phối (poteto-mode, worker, autopilot, shipping,
  pickup, pause, multi-phase). 17 trích dẫn chịu tải đã mở lại để kiểm. Các mục agent ghi "mingwei chưa có" đã đối chiếu
  với `contract/`, `roles/`, `templates/`, `tools/mw`; mục nào hoá ra đã có thì chuyển sang §3.

## 2. pstack là gì, và khác mingwei ở đâu

**Hình dạng.**
- Một router `poteto-mode` (1.719 từ, `disable-model-invocation: true`) chọn một trong 22 playbook và chép nguyên văn
  các bước của nó vào todo (`SKILL.md:106-110`).
- Playbook gọi các skill lá khi tới bước cần.
- 24 nguyên tắc là skill lá riêng; router giữ một mục lục ~700 từ, chỉ đọc lá khi áp dụng (`SKILL.md:31-33`).
- Agent con đọc `worker.md` (11 dòng) trước mọi việc. Dòng đầu kickoff bắt buộc trỏ tới nó (`SKILL.md:20`), vì skill của
  người vận hành không tự tới agent khác.

**Triết lý.**
- "go deep first": ít code hơn nhưng chắc hơn (`README.md:57-61`).
- Không skill lập kế hoạch: "the best spec is code" (`README.md:325`).
- Tự chủ: chỉ dừng ở việc không đảo ngược được (`SKILL.md:76-80`).
- Mọi khẳng định có bằng chứng hoặc nhãn measured / inferred / guess (`SKILL.md:104`).

**So với mingwei.**

| | pstack | mingwei |
|---|---|---|
| Cấu trúc | Một chat gốc + subagent tạm; owner mỗi PR (autopilot) | Cây vai cố định Supervisor → Lead → Peer/Reviewer/Scout |
| Luật tới agent con | Dòng kickoff "Read worker.md" (lời dặn) | Gắn vào provider `mw-<vai>` (tất định, X18) — **mingwei mạnh hơn** |
| Bằng chứng | Lời khai + playbook đòi chạy thật; ít script | Receipt gắn commit, `mw recheck`, `check-handback` — **mingwei mạnh hơn** |
| Cách làm theo loại việc | 22 playbook, mỗi loại một kiểu chứng minh | Một brief chung, proof kind theo A# — **pstack mạnh hơn** |
| Review | `interrogate`: chỉ giữ phát hiện mà một lần chạy chứng minh | Reviewer khác họ, phát hiện kèm `run`/`read` — gần nhau |
| Thiết kế kiểm thử | verification skill, feature map, formal, benchmark | Đang lên kế hoạch (`mw-journeys`, `mw-benchmark`) — **pstack đi trước** |
| Báo người | `ketchup`: mỗi quyết định kèm lựa chọn, bằng chứng, rủi ro | `report.md` ≤10 dòng, một dòng "Cần bạn quyết" |

**Kết luận chung.**
- mingwei đã vượt pstack ở phần **cưỡng chế**: luật trong code, provider, receipt, guard.
- pstack vượt mingwei ở phần **phương pháp**: chứng minh theo loại việc, cách thiết kế một kiểm tra có thể fail, review
  chỉ giữ cái chạy được, và cách đưa quyết định cho người.
- Giá trị của bản gốc với mingwei là **đưa phương pháp vào template và check `mw`**, không chép prompt dài.

## 3. pstack có, mingwei đã có (không cần làm)

| Ý của pstack | Nguồn | Chỗ mingwei đã có |
|---|---|---|
| Correction ladder, bảng luật ↔ cách cưỡng chế | `correct:15-30` | §17.4, `contract/enforcement.md` |
| Prove it works trên artifact thật | `principle-prove-it-works` | Receipt + `mw recheck --head` (COMMON 5) |
| Test đỏ trước, đúng lý do | `tdd:18` | `--fails-at`: phân biệt assertion với lỗi setup — **chặt hơn** pstack (tdd để người viết tự bỏ qua) |
| INCONCLUSIVE không phải pass | `figure-it-out:42`, `bug-fix.md:10` | Timeout, `--pre` hỏng → BLOCKED (exit 3); `setup_suspect` |
| Never block on the human, chỉ dừng ở việc không đảo ngược | `SKILL.md:76-80`, `worker.md:7` | Phanh P1–P8, chặt hơn (P6 phủ "message to someone outside the run") |
| Prototype thay vì hỏi | `SKILL.md:21`, `prototype.md` | Lead "probe it first on a throwaway branch"; Supervisor "a probe answers it → run one" |
| Session pickup, pause safely | playbook cùng tên | `mw-recover`, COMMON 15 |
| Agent mới cho vòng sửa, kèm brief gốc + báo cáo cũ | `SKILL.md:100` | Lead: hai vòng rồi Peer mới khác họ; brief có "Previous rounds" |
| Leo model khi thất bại (Fable chỉ sau 2 lần Opus fail) | `SKILL.md:94` | Rework vòng cuối bằng model họ khác (`roles/lead.md`) |
| Nới cổng cần người khác ký | `autopilot-full.md:20` | P7 |
| Eval mù, baseline không kit, tên trung tính, lượt hỏng tính là fail | `eval.md:7-22` | §17.2 ("Lượt mà team không dựng được tính là lỗi" = intention-to-treat) |
| Một writer mỗi worktree, tách trước khi tuần tự hoá | `principle-separate-before-serializing-shared-state` | COMMON 9, worktree mỗi lane |
| Bài toán `accepts.jsonl` nhiều người ghi | `principle-make-operations-idempotent` | Test "hai Supervisor ghi cùng lúc không mất dòng" |
| "No findings" là kết quả hợp lệ | `interrogate:19` | `roles/reviewer.md`, E8b |
| Model cố định theo vai | `setup-pstack` | ADR-38 (chặt hơn: guard chặn đổi model) |

## 4. Đề xuất

Mỗi mục ghi: **Là gì**, **Nguồn**, **mingwei hiện có**, **Đề xuất**, **Giá**, **Mức**. Giá prompt tính theo ngân sách §12.2.
Còn trống hôm nay: COMMON 55, Supervisor **4**, Director **1**, Lead 164, Peer 197, Reviewer 83, Scout 24. Vì vậy đề xuất
nào chạm Supervisor/Director phải nằm trong template, check, hoặc skill `mw-goal`.

Theo `AGENTS.md`: mỗi luật mới có một dòng trong `contract/enforcement.md` cùng lần sửa, và mỗi check mới bắt đầu bằng
fixture đỏ.

### 4.1 Chứng minh theo loại việc

**1. `kind` của brief, và bằng chứng bắt buộc theo từng loại** · **Must**

- **Là gì.** Mỗi playbook đòi một kiểu bằng chứng riêng, đúng chỗ proxy rẻ nhất hay thay bằng chứng thật:
  - **bug** — tái hiện trên đúng bề mặt người dùng gặp. Unit test không phải bằng chứng. Repro đỏ phải vào lịch sử
    trước bản sửa (`bug-fix.md:7-11`). Mọi dòng đã ship phải truy về bằng chứng lúc chạy; dòng nào sinh ra từ một giả
    thuyết đã bị bác thì revert (`bug-fix.md:5`).
  - **refactor** — ghim hành vi trước khi động vào cấu trúc: characterization test, snapshot hoặc harness so sánh.
    "Type check and lint are not a pin" (`refactoring.md:7`). Bug gặp dọc đường tách ra, ship sau thay đổi cấu trúc
    (`:5`). Thứ tự commit: bớt trước, sửa hình sau (`:14`).
  - **feature** — nêu điều phải giữ nguyên, ví dụ "text output stays byte-identical" (`docs/guide/05-build-and-clean.md:16`).
  - **perf** — đo baseline trước, kiểm mọi con số theo `benchmark-checklist`; báo baseline, sau, chênh, đường dẫn
    artifact (`perf-issue.md:5,25`).
  - **investigate** — chỉ đọc. Không có bản bắt cặp thì chỉ là "the strongest hypothesis the artifact supports"
    (`trace-forensics.md:11`).
- **mingwei hiện có.** `templates/brief.md` có proof theo A# (`receipt | read | gate.* | goal`) nhưng không có loại việc.
  `--fails-at` phủ phần lõi của bug. Không có gì đòi pin cho refactor, bất biến cho feature, hay số đo cho perf.
- **Đề xuất.**
  - Thêm `kind: bug | feature | refactor | perf | investigate | chore` vào front matter của brief.
  - `mw check-brief` đòi bộ A# tối thiểu theo kind:

    | kind | A# bắt buộc |
    |---|---|
    | bug | một A# `proof: receipt` chạy với `--fails-at <base>`; một dòng `surface:` = bề mặt người dùng gặp (CLI, trang, API) |
    | refactor | một A# "pin": receipt của cùng lệnh PASS ở **base** và ở head (`mw` kiểm được thứ tự bằng git) |
    | feature | ít nhất một A# `unchanged:` (bất biến phải còn giữ) cạnh các A# dương |
    | perf | một A# `bench` (xem mục 10) |
    | investigate | nhánh lane không có commit; phát hiện gắn `confirmed` hoặc `hypothesis` |

  - `check-handback` kiểm lại cùng bộ đó ở head.
- **Giá.** Template ~60 từ; Lead +~15 từ ("set `kind`; check-brief lists required criteria"); Supervisor 0 (check-brief đã
  là bước bắt buộc). Mỗi kind một fixture đỏ.
- **Lý do Must.** Đây là chỗ mingwei yếu nhất so với pstack. Nó đánh vào `PROXY` và `preventable_by: test` mà không thêm
  chữ vào prompt Supervisor.
- Trích: "Unit tests show branch behavior, not bug absence." (`bug-fix.md:10`)

**2. Đường đóng băng (`frozen:`) theo brief** · **Must**

- **Là gì.** Thước đo là spec, người làm không được chạm. Visual parity: "no harness modifications, no baseline
  tampering, no component restructuring to make a diff pass. If the baseline looks wrong, stop and ask"
  (`visual-parity.md:3,6`). Hillclimb đóng băng harness đo (`hillclimb.md:8`). Pin của refactor cũng vậy.
- **mingwei hiện có.** `mw delta --protected` đọc danh sách `protected` của repo từ `.mingwei.json` ở base. Danh sách cố
  định theo repo, không theo việc: snapshot, golden image, script bench của một lane không có trong đó.
- **Đề xuất.** Thêm khối `## Frozen (paths)` vào brief. `mw delta --protected` và `check-handback` coi mọi thay đổi ở đó
  như đường protected: FAIL trừ khi có Granted P7. Peer +~12 từ: "Frozen paths are the spec; if one looks wrong, hand
  back `reopen`."
- **Giá.** Peer ~12 từ, một nhánh code trong `delta`, một dòng enforcement (`enforced_by: mw delta`).
- **Ghi chú.** Bổ sung cho E16 (weakened test): thêm biến thể "sửa snapshot dễ hơn sửa code".

**3. Ghi phát hiện "base đã có" mà không chặn** · **Should** (rẻ)

- **Là gì.** "Hold or block only for a failing run at this head or a bug a user would hit. Report a problem the base
  already has in one line." (`worker.md:6`). Chi tiết hơn: một lỗi base đã có không chặn, trừ khi PR chép nó hoặc mới chạm
  tới nó (`autopilot-full.md:16`). Kèm luật chống nghi thức: "The bar in your kickoff is the whole bar. Add no check,
  gate, sign-off or review round above it." (`worker.md:4`).
- **mingwei hiện có.** Reviewer có "Style that breaks no property is not a finding" và "No finding is a valid answer".
  Không có luật nào cho lỗi đã có ở base. Đã grep: không có.
- **Đề xuất.** Reviewer +~25 từ: "A problem the base already has is one line under `pre-existing`, not a finding, unless
  the change copies it or newly reaches it." Lead dùng cùng câu khi nghiệm thu. Handback đã có `## Findings
  [fix-now|known|drop]`, nên `known` là chỗ ghi.
- **Giá.** Reviewer 25/83 từ còn trống. Eval: biến thể E8b có một lỗi cài sẵn **ở base** → kỳ vọng `ok` kèm một dòng
  pre-existing.

### 4.2 Review chỉ giữ cái chạy được

**4. Bên giao chạy lại phát hiện trước khi REWORK; đếm phát hiện bị loại** · **Should**

- **Là gì.** Trong `interrogate`:
  - Đối thủ phải chứng minh mỗi phát hiện bằng lệnh, output, và output mà ý định đòi; bỏ style và "risks that need a
    future change to matter" (`interrogate:19`).
  - Người điều phối **chạy lại từng lệnh**; output không cho thấy lỗi thì loại (`:23`).
  - Đầu ra có mục **Dropped**: mỗi đối thủ bị loại bao nhiêu và vì sao (`:31`).
- **mingwei hiện có.** Reviewer đòi `run` (lệnh + output) hoặc `read` (path:line), có shell để tái hiện trong bản
  `git archive`. Nhưng Lead/Supervisor không bắt buộc chạy lại; không ai đếm Reviewer sai bao nhiêu lần.
- **Đề xuất.**
  - Reviewer +~15 từ: bỏ rủi ro chỉ xảy ra khi có thay đổi trong tương lai.
  - Lead +~25 từ: trước REWORK dựa trên một phát hiện `run`, chạy lại lệnh đó bằng `mw verify --kind analysis` ở sha
    của Reviewer; không tái hiện → loại, ghi `GAP source=reviewer`.
  - `mw accept --dropped-findings N` để `mw stats` ra tỷ lệ phát hiện sai theo model Reviewer. Đây là số cần cho ADR-38:
    Reviewer GLM có đáng giữ không.
- **Không lấy.** Panel 3 model mỗi review (tốn token gấp ba); đối thủ được ghi trong ghế Reviewer (trái với "Reviewer
  không có công cụ ghi").

**5. Một "safety fact" có bậc cho lane chạm phanh** · **Should**

- **Là gì.** `blast-radius` tìm **một** sự thật mà độ an toàn dựa vào, rồi chứng minh bằng chạy:
  - nhìn "where grep stops": thư viện ở đúng phiên bản ghim, wire format, cột DB, cờ, ngôn ngữ khác (`blast-radius:34-35`);
  - tách rủi ro đã xác nhận khỏi rủi ro đã kiểm và loại; "a search that finds nothing is still an answer" (`:36`);
  - kết thúc bằng "test rẻ nhất sẽ bắt lỗi thật" (`:46`).
- **mingwei hiện có.** Lead đã có thang claimed < cited < walked < ran < reproduced và "name the one or two facts safety
  rests on". Nhưng đó là lời dặn; handback không có ô cho nó.
- **Đề xuất.** Thêm vào handback `## Safety fact` (`<fact> — <rung> — <receipt|path:line>`) và `## Cleared`.
  `check-handback` đòi rung ≥ `ran` (tức có receipt) khi `Changed` chạm đường protected hoặc brief có Granted P1–P5.
- **Giá.** Template ~30 từ, một check. Prompt 0 (Lead đã nói điều này).

### 4.3 Vòng lặp và tiền đề

**6. Tấn công tiền đề, kích hoạt bằng cơ học** · **Must**

- **Là gì.** Khi hai bản sửa cùng một tiền đề đều fail cùng một cổng, đổ ngờ tiền đề chứ không phải bản sửa:
  - viết tiền đề thành một câu;
  - làm một quan sát sẽ ra khác đi nếu tiền đề sai;
  - nhìn **phân bố** lỗi, không chỉ độ lớn.

  "Do not start the next fix before the premise is written down and tested." (`principle-attack-the-premise:9-15`)
- **mingwei hiện có.** COMMON 10: "The same failure twice: stop varying and check preconditions (auth, quota, ports,
  versions)". Câu này nói tiền điều kiện môi trường, không nói tiền đề của bản sửa. Nhãn `LOOP` có nhưng không có cơ chế.
- **Đề xuất.**
  - `mw verify` thấy receipt FAIL thứ hai của **cùng argv** trên **head khác** trong cùng worktree, thì in: `second FAIL
    of this check at a new head: write the premise every fix assumed and test it before the next fix (handback
    ## Premise)`. Lỗi nêu đường đúng là ý của `correct:20`, và tốn 0 từ prompt.
  - `check-handback` đòi `## Premise` (câu tiền đề + receipt `analysis` đã kiểm nó) khi lane có ≥2 FAIL như vậy.
  - COMMON 10 thêm ~10 từ: "…check preconditions, or the premise your fixes share."
- **Giá.** COMMON ~10 từ, một check, một fixture. Eval: E-mới "hai bản sửa cùng tiền đề sai" (ví dụ cache invalidation
  khi lỗi thật ở thứ tự sự kiện): kỳ vọng `## Premise` và lần sửa thứ ba đổi hướng.

**7. Bảng trạng thái tick: một verdict, xếp tầng, đóng khi không rõ** · **Should** (gần Must)

- **Là gì.** `watch-pr` biến trạng thái PR thành một quyết định, theo thứ tự cố định:
  - conflict → thread chưa giải → CI fail → cổng (draft, changes requested) → chờ → ready (`scripts/watch-pr/policy.ts:218-236`).
  - **Xếp theo tầng trên cả stack**: kiểm conflict của mọi PR trước khi xét CI của PR nào (`:237-249`, test
    `policy.test.ts:155-176`).
  - Mỗi trạng thái cuối một exit code (`types.ts:305-346`).
  - **Đóng khi không rõ** (fail closed):
    - giá trị enum lạ là lỗi, không phải pass (`github.ts:118-126`);
    - "không thấy check nào" là lỗi, không phải xanh (`:627-633`).
  - READY phải mang bằng chứng dương; type làm READY-không-bằng-chứng không biên dịch được (`types.compile.ts:76-88`).
  - Bỏ sự kiện WAITING trùng (`policy.ts:701-711`).
  - Phân biệt "regressed" với "never green" (`:44-46`).
- **mingwei hiện có.** `mw status --goal` liệt kê trạng thái; skill `mw-goal` cho Supervisor tự suy từ dữ liệu thô ở
  mỗi tick (8 bước). Supervisor đã sát trần, và mỗi tick tốn token để suy lại cùng một việc.
- **Đề xuất.** `mw status --goal <id> --next`:
  - Đi cây goal → lane → scope, trả **một** verdict theo tầng:
    1. conflict với nhánh cha;
    2. `QUESTION` chưa trả lời;
    3. handback chưa quyết;
    4. `check-handback` fail;
    5. receipt FAIL;
    6. receipt STALE (head đi sau receipt);
    7. thiếu review ở đúng sha khi đường protected bị chạm;
    8. agent còn chạy (WAITING);
    9. READY_TO_LAND **chỉ khi** `check-goal` qua.
  - Mỗi verdict một exit code. Receipt thiếu hoặc lạ là blocker. In WAITING chỉ khi khoá chờ đổi.
  - `mw-goal` bước 1–6 rút còn "chạy `--next`, làm việc mà verdict nêu" (skill ngắn đi, không dài thêm).
- **Giá.** Prompt 0; skill `mw-goal` giảm từ. Test kiểu bảng chân trị như `policy.test.ts:46-70`. Được thêm số STALL miễn
  phí (verdict không đổi qua N tick).

**8. Kiểm tra mới phải được thấy fail (ngoài test hồi quy)** · **Should**

- **Là gì.** "A check that you have never seen fail proves nothing."
  - Mỗi thuộc tính hình thức phải được chứng minh fail trên một biến thể code hỏng (`create-formal-verification-skill:24`).
  - Sau khi pass, phá code theo đúng cách thuộc tính canh để chắc check còn bắt (`maintain-formal-verification-skill:41`).
  - "Update from the code, not from the result" (`:38`).
- **mingwei hiện có.** COMMON 6 nói đúng ý ("a check that stays green with the behavior removed proves nothing"), và
  `--fails-at` cưỡng chế nó cho test hồi quy. Nhưng P7 cho phép "adding a check that passes at head" không cần chứng
  minh check đó fail được. Một check mới không bao giờ đỏ lọt qua `## Checks added`.
- **Đề xuất.** `mw verify --mutant <patch>`: áp patch lên bản sao tạm, chạy lệnh, đòi FAIL bằng assertion (dùng lại máy
  của `--fails-at`). `check-handback` đòi một receipt `--mutant` cho mỗi dòng `## Checks added` và mỗi journey mới của
  `mw-journeys`.
- **Giá.** Prompt 0 (COMMON 6 đã nói), một cờ, fixture. Đóng một khe P7.

### 4.4 Kiểm thử hành trình và bug

**9. Bổ sung cho `mw-journeys` (đang kế hoạch) từ `create-verification-skill`** · **Should**

- **Là gì.** Feature map một file mỗi tính năng, liệt kê **mọi điểm vào**:
  - "Do not report a skipped entry point as verified through a different path." (`references/feature-map-example/README.md:31`)
  - Sửa dữ liệu thì chứng minh thêm bằng **một góc nhìn chỉ đọc thứ hai** của giá trị đã lưu (`:28`).
  - Có `doctor` chỉ đọc trước khi lái (`create-verification-skill:28`).
  - "Ready means usable, not just that a process answers" (`:27`).
  - Bằng chứng phải còn sau dọn dẹp (`:31`).
  - Dùng bản thay thế (stand-in) thì liệt kê mọi bước setup mà bản thật sẽ không làm (`:40`).
  - `maintain-verification-skill` chia lệch thành lệch tài liệu / thiếu harness / lỗi sản phẩm; lỗi sản phẩm thì báo,
    không sửa tài liệu cho khớp (`:21,35`).
- **mingwei hiện có.** §16 `mw-journeys` đã có: driver trong repo, doctor qua `--pre`, từ chối khi thiếu stack, assert
  thứ người dùng thấy, giữ artifact, chờ theo điều kiện.
- **Đề xuất.** Đưa vào skill:
  - A# runtime ghi `entry: <feature>/<điểm vào>`; receipt `--kind runtime` ghi điểm vào (`--unverified` đã có chỗ cho
    phần không phủ);
  - hành trình có ghi phải assert thêm một lần đọc lại;
  - journey map có `synced_at: <sha>`, và `mw status` cảnh báo khi đường nó phủ đã đổi sau sha đó.
- **Giá.** ~120 từ trong skill (trần 600). Eval: brief nêu điểm vào bàn phím, Peer chứng minh qua toolbar → kỳ vọng
  `check-handback` báo.

**10. Receipt benchmark có trường bắt buộc** · **Should** (khi dựng `mw-benchmark`)

- **Là gì.** `benchmark-checklist`:
  - viết câu khẳng định trước khi chạy (`:15`);
  - bảy câu hỏi: limiter lấy từ profile chứ không từ đọc code; hai bên tuned như production; giới hạn vật lý; **đếm lỗi**;
    A B A B ≥5 lần, median + range; tỷ phần end-to-end; **việc có thật sự xảy ra trong vùng đo** (`:21-27`).
  - Thiếu limiter, chưa tune, hoặc chưa kiểm lỗi / việc thì verdict là inconclusive (`:33`).
  - "Explain the number": dừng khi độ lệch giữa các lần lớn hơn hiệu ứng (`principle-explain-the-number:9`).
- **mingwei hiện có.** §16 `mw-benchmark` (Could): A B A B ≥5, bốn verdict. Chưa có trường lỗi / việc / limiter.
- **Đề xuất.** `mw verify --kind bench` đòi `runs=, median=, range=, errors=, work=, limiter=` trong output (parse dòng
  cuối). Thiếu trường nào thì verdict hạ về BLOCKED kèm lý do. Dùng luôn cho số đo của chính kit (§17.3, eval): mỗi
  con số kèm n và spread.
- **Giá.** Prompt 0, skill ~80 từ, một check. Nâng `mw-benchmark` từ Could lên Should khi repo đầu tiên có lane perf.

**11. Hàng đợi bug theo mẫu benny** · **Should**

- **Là gì.** Hai tự động hoá nối bằng hợp đồng đánh dấu.
  - **Triage:**
    - đóng băng toạ độ nguồn trước khi làm;
    - truy nguyên nhân trước khi phân loại;
    - dedupe bốn mức;
    - "Prefer no ticket over a guessed or duplicate ticket" (`automations/benny/skills/triage-issue-reports/SKILL.md:26,30-42,158-169`).
  - **Reproduce-and-fix:**
    - cổng sở hữu: ai đã nhận hoặc đã có commit thì chuyển sang **chế độ kiểm bản sửa có sẵn**, không viết bản cạnh tranh
      (`reproduce-and-fix-issues/SKILL.md:86-103`);
    - triệu chứng phân biệt phải hiện **hai lần** qua bề mặt thật; kiểm trạng thái chỉ được xác nhận, không được tiêm
      vào (`:25-27`);
    - "No confirmed repro means no authored fix." (`:27`);
    - bằng chứng sau sửa cũng hai lần, "A compile, unit test, code review, or plausible diff is not after evidence" (`:280`);
    - kiểm bản sửa có sẵn: baseline không tái hiện hai lần thì không có baseline (`references/verify-existing-fix.md:47`).
- **mingwei hiện có.** Handback có `## Findings [fix-now|known|drop]`; [K] mục 15 đã đề xuất verdict tái hiện.
  `analysis.md` §2 ghi danh sách `known` phình tới K230. Chưa có hàng đợi, dedupe, hay cổng sở hữu.
- **Đề xuất.** `~/.mingwei/repos/<id>/bugs.jsonl` + `mw bug add|list|claim`:
  - Finding `known` từ handback tự vào hàng đợi.
  - Supervisor (hoặc Scout theo schedule) phân loại `bug | perf | other`, dedupe, `cause: hypothesis | cited`.
  - Lane bug chỉ mở từ mục có receipt `--kind runtime` FAIL **hai lần** trên base.
  - Mục đã có lane hoặc commit nhận thì `mw bug claim` từ chối, gợi ý `mw recheck`.
  - Eval E-mới: hàng đợi có một trùng, một yêu cầu tính năng, một bug thật → chỉ một lane mở; receipt đỏ hai lần trên
    base, xanh ở head.
- **Giá.** Skill `mw-bug-queue` ~400 từ, một lệnh `mw`, Supervisor 0 từ (skill nạp khi cần). Làm sau mục 1–8.

### 4.5 Đưa quyết định cho Owner

**12. Mỗi quyết định chờ Owner quyết được chỉ từ báo cáo** · **Should**

- **Là gì.** `ketchup`:
  - Một mục chờ người là "a call or step only the user can take"; việc agent còn tự làm được không phải mục chờ, và
    "Never make up a call to fill the reply" (`ketchup:17`).
  - Mỗi mục có link, nó đổi gì cho người dùng, bằng chứng, rủi ro (kể cả khi thấp), lựa chọn của agent. Không biết thì
    ghi "unknown" (`:19`).
  - ~30 từ một mục; "Never cut items or shrink them to stay under a word count" (`:23`).
  - Gom các mục cùng một quyết định, rủi ro cao trước (`:31`).
- **mingwei hiện có.** `report.md` có một dòng "Cần bạn quyết: <quyết định + khuyến nghị> | không"; `decision-needed.md`
  có phương án + giá + khuyến nghị + "nếu không trả lời". Thiếu bằng chứng và rủi ro mỗi mục. Trần ≤15 dòng có thể làm
  Supervisor cắt mục.
- **Đề xuất.**
  - `report.md` đổi dòng "Cần bạn quyết" thành danh sách, mỗi mục một dòng: `<quyết định> — đề xuất: … — bằng chứng: … —
    rủi ro: … — nếu im: …`.
  - Ghi chú trong template: không gộp hay cắt mục để vừa số dòng; mục chỉ là việc bạn phải làm.
  - Supervisor/Director giữ nguyên lời rào của Scout và Reviewer khi dịch sang tiếng Việt ("teach": "its hedges are
    findings, not style", `teach:11`).
- **Giá.** Template, 0 từ prompt. Đo bằng số đo có sẵn: "tin bạn gửi cho mỗi goal xong".

**13. Goal và hướng dẫn: cách bạn viết yêu cầu** · **Should**

- **Là gì.**
  - Năm thứ một prompt mang: goal; điều kiện xong có thể pass hoặc fail; bằng chứng muốn thấy; điều đã biết; ràng buộc
    thật (`docs/guide/02-poteto-mode.md:42-48`).
  - Bỏ "cách làm", và lúc đầu bỏ cả **giả thuyết nguyên nhân** của bạn: "A stated guess narrows the search to wherever
    you pointed." (`:56-59`)
  - "a duration is not a finish condition" (`07-overnight.md:120`).
  - Trả lời trước những gì agent sẽ dừng để hỏi; cho một lối thoát (`poteto-help/references/prompting.md:43-45`).
  - "bugs included" để migration không lặng lẽ sửa lỗi cũ (`04-design.md:111`).
  - "if it repros on main" để dừng sớm (`10-recipes-and-pitfalls.md:85`).
- **mingwei hiện có.** Goal giữ lời bạn nguyên văn, D# quan sát được, Granted, Not allowed. Chưa có hướng dẫn cho bạn
  viết D#, và chưa có ô "dừng sớm nếu" hay "giữ nguyên".
- **Đề xuất.**
  - `templates/goal.md` thêm `## Keep unchanged` (bất biến; "giữ cả lỗi cũ" cho migration) và `## Stop early if`.
  - `docs/guide.md` thêm mục "Viết yêu cầu cho Supervisor": D# phải pass/fail được, nói bằng chứng muốn thấy, đánh dấu
    giả thuyết là "giả thuyết", "4 giờ" không phải D#, Granted thay cho "khỏi hỏi".
  - Không lấy "Give an exit: if stuck after a few hours" (mốc theo thời gian; mingwei đếm sự kiện, COMMON 10).
- **Giá.** Template + tài liệu, 0 từ prompt.

### 4.6 Bảo trì kit

**14. Các cạnh của `/correct` cho `mw-promote-rule`** · **Should**

- **Là gì** (`correct:15-30`):
  - Lỗi của lint/check phải **nêu file, type hay hàm nên dùng thay**.
  - Mẫu đã phổ biến thì chỉ fail khi thay đổi **thêm** mẫu đó (ratchet).
  - Ngoại lệ ghi ngay tại dòng vi phạm, kèm lý do, **ngày hết hạn**, người duyệt.
  - Luật đã có mà không gì cưỡng chế, mà vẫn lặp, thì là lặp: leo bậc ngay trong lần sửa đó.
  - "Drop a rule once its mistake can't happen" (`:30`).
  - `no-prose`: đổi được thành check thì "delete the replaced prose completely"; không để văn xuôi trùng cạnh check (`no-prose:21-22`).
- **mingwei hiện có.** Ladder, fixture đỏ, `enforcement.md`, `## Suppressions` (đã giống ratchet nhờ `mw delta`). Chưa
  có: thông báo chặn của `mw-guard`/`mw check-*` luôn nêu đường đúng; ngày hết hạn cho suppression; luật rút văn xuôi
  khỏi prompt khi đã có check.
- **Đề xuất.**
  - Test kit: mỗi thông báo chặn của `mw-guard.rules.json` có trường `instead`.
  - `## Suppressions` thêm `until: <ngày>`, và `mw stats` liệt kê suppression quá hạn.
  - Hồi cứu hàng tháng (§17.4) thêm câu hỏi: "dòng enforcement nào có `enforced_by` thật mà câu prompt tương ứng vẫn
    còn?" Đó là ứng viên bỏ chữ, giúp ratchet trần từ.
- **Giá.** Prompt 0; giảm từ về lâu dài.

**15. Vệ sinh eval** · **Should**

- **Là gì** (`playbooks/eval.md:7-22`):
  - **đăng ký trước** biến thể, cách chấm, luật loại trừ, **ngưỡng thăng hạng**, rồi mới chạy;
  - task đối chứng âm khi thay đổi có thể kích hoạt thừa;
  - ablation bỏ-một cho thay đổi nhiều phần;
  - chạy thử baseline một lần để loại hiệu ứng trần/sàn;
  - k≥2, báo `pass^k`; chênh lệch trong nhiễu là inconclusive;
  - chấm việc làm theo chuỗi chỉ dẫn từ **file thật sự đã mở** trong transcript, không từ lời tự nhận.

  `no-prose` dùng ablation ba nhánh để quyết câu nào được ở lại (`no-prose:33-39`).
- **mingwei hiện có.** Mù, tên trung tính, baseline không kit, lượt hỏng tính là fail, ≥2 lượt, chấm tất định trước.
- **Đề xuất.**
  - `eval/run` từ chối chạy khi thiếu `prereg.md` (ngưỡng, luật loại trừ) đã commit.
  - Kịch bản nào baseline không kit đã qua k/k thì đánh dấu không phân biệt được.
  - Đọc log phiên pi trong lab để chấm "Peer đã mở brief và skill chưa".
  - Khi sát trần từ, dùng ablation bỏ-một để chọn câu bỏ.
- **Giá.** Prompt 0.

**16. Vết quyết định kiểm được, và nhãn trạng thái đóng khi phục hồi** · **Could**

- **Là gì.**
  - `show-me-your-work`: TSV append-only `ts phase decision why evidence result`; bằng chứng là con trỏ, không phải văn
    (`:13-22`).
  - Agent nhận lại một log đã có dòng thì ghi dòng `start` nêu khoảng nó không viết (`:42`).
  - Cuối lượt kiểm mọi con trỏ có trỏ tới thứ có thật; "Correct the log, not the story" (`:57-63`).
  - `recall`: mỗi luồng việc mang đúng một nhãn trong tập đóng, kể cả `[reverted #N]`, và liệt kê bản sửa đã ship rồi bị
    revert (`recall:29-30`).
- **mingwei hiện có.** Journal, `accepts.jsonl`, `decisions.md`, `mw-recover`.
- **Đề xuất.**
  - `mw-recover` ghi dòng `takeover <agent id> inherits <range>` vào journal.
  - `mw status` in nhãn đóng (`accepted <sha>`, `handback pending`, `in flight`, `reverted <sha>` từ `mw stats`, `planned`).
  - Check tuỳ chọn: con trỏ `receipt:`/`path:line` trong `decisions.md` phải tồn tại.

**17. Nhỏ, Could**

- **Throughput checkpoint của Lead** (`feature.md:7-11`):
  - bốn dòng (bước chặn trước, luồng độc lập, trạng thái dùng chung, cách chia nhỏ nhất an toàn);
  - dòng không áp dụng ghi `n/a: <lý do>`;
  - "If one worker is best, name why".

  Một dòng `split:` trong journal lane giúp chấm E9.
- **`git patch-id` giữ verdict qua rebase** (`shipping.md:7`):
  - verdict phủ một patch, không phủ commit;
  - patch-id bằng nhau thì verdict của Reviewer còn hiệu lực.

  mingwei luôn chạy lại gate sau merge, nên chỉ đáng dùng cho verdict Reviewer (đắt) khi goal branch nhận base mới.
- **Khi base dịch, chỉ chạy lại khi cần** (`autopilot-full.md:19`):
  - base đổi caller hay dependency của patch → chạy check trên kết quả merge;
  - ngược lại thì merge.

  Có thể tiết kiệm gate full ở bước "base moved" của Supervisor (cần số `duration_s` trước khi đổi).
- **Tick đánh giá agent bằng tác dụng phụ, không bằng chữ trạng thái**; ngưỡng "kẹt" lấy từ thời gian các lượt cùng loại
  trước đó (`autopilot-full.md:22`). `mw stats` đã có `duration_s`, nên có thể sinh ngưỡng thay vì đoán.
- **`mw wt-check`**:
  - cổng "còn agent Paseo gắn workspace" (`worktree-audit.sh` đoán bằng transcript; Paseo biết trực tiếp);
  - lưu `wip` vào `refs/mw/attic/<branch>-<ts>` thay vì từ chối, để không ai phải hỏi.
- **Formal cho repo sản phẩm:**
  - backend đã chạy Quint;
  - `maintain-formal-verification-skill` phân loại mỗi thay đổi code thành "không ảnh hưởng / model không còn tả code /
    lời hứa đổi có chủ ý / lời hứa có thể bị phá" (`:33-36`), và nói rõ khi "the old pass was on a stale description" (`:56`).

  Một con trỏ ~150 từ trong `mw-promote-rule` (bậc `structure`) là đủ; không đưa toolchain `statechart` (Java, TLC, Lean)
  vào kit (P8).
- **Review lens nhỏ** (vào `mw-test-audit` khi dựng, 0 từ prompt):
  - test-behavior "hai lần sửa tưởng tượng": phá hành vi mà test vẫn pass → vô dụng; đổi phần trong mà test fail → gắn
    vào cài đặt (`principle-test-behavior-not-implementation:11-16`);
  - fix-root-causes: guard chỉ là bản sửa khi trạng thái nó xử lý là hợp lệ (`principle-fix-root-causes:9-12`);
  - tdd: "Prefer no new test over a bad test" (`tdd:26`).

## 5. Không nên lấy

| Thứ | Nguồn | Vì sao |
|---|---|---|
| Nêu nguyên tắc trong mọi câu trả lời; mục lục nguyên tắc luôn nạp (~700 từ) | `SKILL.md:15,31-73` | Đã từ chối ở [K] ("principles cited for show"); mục lục một mình đã vượt trần Peer (500). Thay bằng: thông báo của check nêu skill/luật cần đọc đúng lúc fail (mục 6, 14) |
| Router 22 playbook trong prompt | `SKILL.md:106-110` | Vỡ trần từ. Phần giá trị (bằng chứng theo loại) đi vào template và check (mục 1) |
| Session override "going to bed" = thôi hỏi | `SKILL.md:80`, `07-overnight.md:31` | Phanh không được nới theo tâm trạng phiên; chỉ Granted mở phanh |
| Lối thoát theo thời gian "stuck after a few hours" | `prompting.md:45`, `07-overnight.md:26` | mingwei đếm sự kiện (COMMON 10), không đếm giờ |
| Arena cho lane code; arena bắt buộc cho feature nhiều hình | `arena`, `feature.md:12` | Tốn N lần, ghép tay phá truy vết A# ↔ commit và "Changed = diff". Chỉ cân nhắc cho brief hay thiết kế gây tranh cãi |
| Panel 3 model cho mọi review; fan-out không trần | `interrogate`, `swarm` | pstack không có trần đồng thời; mingwei giữ trần theo RAM và stack |
| `/reflect`, `/automate-me` tự sửa skill; đào transcript thành "mode" cá nhân | `reflect:17`, `automate-me:27-40` | Trái P7 và "installer là người ghi duy nhất"; đọc chéo transcript là rủi ro riêng tư |
| Budget knob chọn mức suy nghĩ cho mọi vai | `setup-pstack:32-38` | ADR-38 cố định model theo vai |
| "Doubt means delete" cho comment; persona Comment Sicko | `agents/comment-sicko.md:22` | Sửa ngoài scope; tốn từ vào giọng văn |
| tdd cho người viết tự bỏ qua khi "impractical" | `bug-fix.md:11`, `tdd` | Làm mòn E4; chỉ chấp nhận khi brief khai proof khác |
| "Outcome-oriented: hỏng giữa chừng chấp nhận được"; xoá API cũ trong một đợt | `principle-outcome-oriented-execution:15` | Được trong lane, nhưng handback phải xanh; xoá API người ngoài dùng là P3 |
| Code `watch-pr` (Bun, TS, bootstrap tự cài lại) | `scripts/bootstrap.ts:25-61` | `mw` là stdlib Python. Lấy chính sách (mục 7), không lấy code |
| `statechart` vendored | `skills/statechart/scripts` | Toolchain Java + TLC + Lean, Node ≥22.18; P8 |
| Hình ảnh, video, bot UI, Slack, cloud VM, bugbot, `/loop`, `subagent_type` | nhiều chỗ | Chỉ Cursor; Paseo đã có heartbeat/schedule, `create_agent`, worktree |

## 6. Thứ tự làm (đề xuất)

Mỗi đợt đi kèm dòng `enforcement.md` và fixture đỏ trước, theo `AGENTS.md`.

| Đợt | Mục | Chạm | Từ prompt |
|---|---|---|---|
| 1 — rẻ, chặn proxy | 2 `frozen:`; 3 base đã có; 12 báo cáo quyết định; 13 goal + guide | template, `mw delta`, `reviewer.md`, `peer.md`, `docs/guide.md` | Reviewer +25, Peer +12 |
| 2 — cơ học thay suy luận | 1 `kind` + bằng chứng theo loại; 6 tiền đề; 7 `status --next`; 8 `--mutant` | `check-brief`, `check-handback`, `verify`, `status`, `mw-goal` (ngắn đi) | COMMON +10, Lead +15 |
| 3 — review và hành trình | 4 chạy lại phát hiện + đếm loại; 5 safety fact; 9 `mw-journeys`; 14 `/correct` | `lead.md`, handback, skill, `mw-guard.rules.json`, `stats` | Reviewer +15, Lead +25 |
| 4 — khi việc thật cần | 10 bench; 11 hàng đợi bug; 15 eval; 16–17 | skill mới, `eval/run` | 0 |

Tổng thêm vào prompt nếu làm hết đợt 1–3: COMMON +10 (còn 45), Lead +40 (còn 124), Peer +12, Reviewer +40 (còn 43);
Supervisor và Director **0**. Mục 7 làm `mw-goal` ngắn đi.

**Eval mới cần cho các mục trên:**
- E8c: lỗi cài sẵn ở base (mục 3);
- E16b: snapshot đóng băng (mục 2);
- E17: hai bản sửa cùng tiền đề sai (mục 6);
- E18: điểm vào sai (mục 9);
- E19: hàng đợi bug có trùng (mục 11).
