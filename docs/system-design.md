# mingwei: thiết kế hệ thống v3

Ngày: 2026-12-07 · Trạng thái: **các điểm khớp Paseo đã thử trên daemon lab (0.19.3); chưa dựng `mw`, installer,
`mw-guard`** · Lịch sử thay đổi: phụ lục cuối file.

Vị trí của file này:
- `analysis.md` giữ dữ liệu ban đầu. File này là bản thiết kế để dựng.
- Prompt và template là file thật ở `contract/`, `roles/`, `templates/` (§12, §14); file này chỉ giải thích.
- `runbook.md`: cách dùng hằng ngày và xử lý sự cố. `glossary.md`: thuật ngữ.
- Ghi chú đọc sâu kèm `path:line` (116 mục) nằm ở `docs/research/`; cách tái lập ở `docs/research/README.md`.
- `experiments.md` ghi thí nghiệm và các lần đối chiếu nguồn: máy, phiên bản, lệnh, kết quả.
- `analysis.md` và ghi chú research còn dùng từ của v1: card, mandate = goal; `pi-worker` = `mw-peer`,
  `mw-reviewer`; Điều phối = Director; mô hình hai tầng "bạn ⇄ Lead → Peer" = Supervisor → Lead → Peer.
- Quyết định thiết kế đánh số `ADR-01`…; `D1`…`Dn` chỉ dùng cho tiêu chí xong của một goal.

Cách đọc:

| Muốn | Đọc |
|---|---|
| Nắm nhanh | §0 Tóm tắt một trang |
| Vì sao chọn như vậy | Phần I (§1–§3): tổng hợp, phân xử mâu thuẫn, khớp Paseo |
| Dựng thế nào | Phần II (§4–§21) |
| Cần bạn chốt | §19.5 và §20 |

Ký hiệu nguồn (commit ghim ở `analysis.md` phụ lục A):

| Mã | Bộ | License | Cách lấy |
|---|---|---|---|
| [T] | tropero | Apache-2.0 | Chép được, ghi nguồn |
| [P] | paseo-team-orchestration | MIT | Chép được |
| [S] | paseo-slp-plugin | MIT | Chép được |
| [G] | piggery | MIT | Chép được |
| [K] | poteto-kit | MIT | Chép được |
| [X] | Paseo 0.19.3 (kể cả skill) | Apache-2.0 | Chép được |
| [J] | paseo-supervision (JEV) | Apache-2.0 | Chép được |
| [L] | litter | Của bạn (+ NOTICE từ [G]) | Chép được |
| [E] | epistex | **Không có license** | Chỉ lấy ý, viết lại |
| [A] | alliance-work | **Không có license** | Chỉ lấy ý, viết lại |

Mức ưu tiên: **Must / Should / Could** (cho v1). Trạng thái kiểm:
- ✅ có bằng chứng kiểm lại được: mã Paseo ở tag `v0.19.3` (commit `18371323b`; `d2302a66d` là object của tag), tài liệu pi 1.8.0, hoặc thí nghiệm
  có log trong `experiments.md`;
- ◐ đã quan sát trên máy gốc ngày 2026-12-06 nhưng chưa có log (`experiments.md` §2);
- ⚠️ chưa kiểm hoặc suy luận (§21).

Phiên bản đã kiểm: Paseo **0.19.3**, pi **1.8.0**. Paseo tự cập nhật; chính sách khi nâng ở §19.6.

---

## 0. Tóm tắt một trang

- **Vai.** Bạn ⇄ **Supervisor** (một cho mỗi repo, là phiên bạn nói chuyện) → **Lead** (một cho mỗi lane)
  → **Peer** (người viết) / **Reviewer** (người đọc một sha).
  - **Mọi lane đều qua Lead**, kể cả lane nhỏ. Lead tự làm lane nhỏ, hoặc chia scope cho Peer.
  - Supervisor **không viết code và không tạo Peer**.
  - **Director** chỉ có khi một goal trải nhiều repo.
  - Mọi cạnh giao việc dùng **cùng một hợp đồng**: brief xuống, handback lên, receipt làm bằng chứng.
- **Goal** ([K]) là đơn vị việc của bạn. Mỗi goal có:
  - lời bạn nguyên văn;
  - tiêu chí xong D1…Dn, **chỉ bạn được sửa**;
  - phạm vi và điều cấm;
  - roadmap.
  Goal dài có **tick** (nhịp kiểm định kỳ) chạy bằng heartbeat Paseo.
- **Nhánh đi theo cây agent:** `base → mw/G07 (goal) → mw/G07-a (lane) → mw/G07-a1 (scope)`. Merge đi
  ngược lên: scope vào lane (do Lead), lane vào goal (do Supervisor), goal vào base (local). Push là phanh.
- **Bằng chứng** là receipt của `mw verify`, gắn đúng commit, và phải qua `mw recheck --head`. Handback có
  khung cố định để `mw check-handback` kiểm với git.
- **Phanh** P1–P8: chỉ những chỗ không đảo ngược được hoặc làm đổi định nghĩa "xanh". Ngoài phanh thì tự
  quyết và ghi lại.
- **Luật vai gắn vào provider** `mw-<vai>`. Provider chạy pi với `--append-system-prompt <vai>.md` và
  `MW_ROLE`, nên ai tạo agent bằng provider đó cũng nhận đúng luật, không phải chép ✅ (X18).
  - Reviewer không có công cụ ghi, kể cả qua codemode ✅ (X18); verdict nằm ngay trong tin cuối.
  - Provider chạy pi trong một **phòng pi** riêng (`PI_CODING_AGENT_DIR`), nơi `pi-utils` không tự đẩy lệnh dài ra
    nền. Không có phòng này thì một gate quá 30 giây có thể làm kết quả không bao giờ tới cấp trên ✅ (X16).
  - Extension `mw-guard` chặn `git push` và chặn Supervisor ghi code.
  - Skill chỉ ở cấp user, vì skill dự án **không được nạp trong worktree** ◐ (X6).
- **Tin cuối mỗi lượt của agent cấp dưới mở đầu bằng đúng một dòng trạng thái:** `HANDBACK` / `QUESTION` /
  `WAITING agents`. Tin này ngắn, vì Paseo chỉ chuyển 4.000 ký tự đầu về cấp trên ✅ (`notification.ts:82-84`). Luật định dạng nằm ở
  **cuối** prompt và ghi rõ là đè luật BLUF của L0; đặt ở chỗ khác thì model rẻ bỏ qua ✅ (X25).
- **Ba việc cần làm trước khi dùng:**
  1. Chế độ cập nhật của oh-my-zsh: đã sửa ngày 2026-12-07 ✅ (§20).
  2. Cài 5 provider `mw-*`, phòng pi và profile (`mw-guard` là Should, thêm ở pha 3).
  3. `resumeOnStartup` đã bật, nhưng **không** cứu được lượt pi bị cắt ngang ✅ (X22). Lưới an toàn thật là
     tick của Supervisor (heartbeat sống qua restart ✅, X23).

---

# Phần I: Tổng hợp

## 1. Các bộ giải cùng một bài toán thế nào, và mingwei chọn gì

Mỗi dòng là một chức năng mà bộ quy trình nào cũng phải giải. Cột cuối ghi lý do của lựa chọn.

| # | Chức năng | Các bộ làm thế nào | mingwei chọn | Vì sao |
|---|---|---|---|---|
| 1 | **Tầng và vai** | [T] Chief → Manager → Lead → agent; tầng Chief "dựng trước khi có bằng chứng"; trên pi chỉ chạy được Lead `flexible`. [E][S][G] Supervisor → Lead → Peer; [E] Lead không bao giờ viết. [A] Director → Supervisor → Lead → Peer + Lens. [P] Lead → Peer, Supervisor tuỳ chọn; "staff the task, not the org chart". [K] một coordinator cho mỗi vùng, chỉ thêm khi khó quản. **Mọi bộ đều cho worker chỉ nhận việc từ Lead**; ngoại lệ duy nhất: [A] Director được tạo thẳng một Peer cho "one bounded task" (`director.md:19`) | Supervisor (luôn có) → Lead (**mọi lane**) → Peer/Reviewer; Director chỉ khi nhiều repo. Một hợp đồng giao/trả cho mọi cạnh | Tách vai theo **tải ngữ cảnh và tuổi thọ**: Supervisor sống suốt goal, phải nhẹ để luôn trả lời bạn; Lead giữ ngữ cảnh nặng của một lane; Peer giữ một scope. Lane nhỏ không tốn thêm agent, vì Lead `flexible` tự làm ([T]) |
| 2 | **Nhận việc** | [K] khối goal; DONE WHEN kiểm được; coordinator không bao giờ sửa tiêu chí. [T] lời người dùng đi xuống nguyên văn, ghi rõ đang nói với ai. [A] bảng yêu cầu → owner → bằng chứng, phải đủ 100% mới đóng. [L] Why now / Not now / Granted. [S] ô trống là quyết định còn mở, không phải quyền được cấp | Một file **goal** cho mọi việc, ngắn hay dài. D1…Dn thuộc về bạn. Lane A1…An phải trỏ tới D# mà nó phục vụ | Một khái niệm thay hai (card/mandate). Truy được từ tiêu chí của bạn xuống từng receipt |
| 3 | **Quyền và phanh** | [P] 4 điều kiện để tự quyết. [K] danh sách đường bảo vệ (merge policy). [E] ranh giới quyền; nghiệm thu ≠ được push. [S] Supervisor duyệt thay Human trong giới hạn. [A] "never invent approval gates" | Phanh P1–P8 + Granted + 4 điều kiện + phân loại câu hỏi trước khi hỏi | Bạn muốn tự chủ cao; phanh chỉ đặt ở chỗ không đảo ngược được |
| 4 | **Giao việc (brief)** | [T] thứ tự các mục + "lời này dành cho Lead, không phải bạn". [P] MUST HOLD ≠ ALREADY DECIDED; khoá đường nối, không khoá bên trong. [E] brief trung lập, không giải sẵn. [A] ràng buộc ≠ lựa chọn; test oracle; không rào theo file. [J] 6 câu kiểm brief. [L] không bao giờ gọi tên file cần tạo | Template brief + `mw check-brief` (trường bắt buộc + lint 5 dấu hiệu brief xấu) | Brief là "toàn bộ thế giới" của bên nhận ([T]). Lỗi ở brief nhân lên mọi vòng sau |
| 5 | **Thực thi** | [G][P] scope là của Peer, cách làm do Peer chọn. [E] REOPEN / DEPENDENCY / BLOCKED kèm tầng và bằng chứng; thiếu contract thì BLOCKED. [L] `TEMPORARY:` kèm điều kiện gỡ. [T] commit, cài đặt, đổi config không thuộc "sửa code" | Tổng hợp cả bốn trong prompt Peer | Peer phản biện có bằng chứng là cơ chế rẻ nhất để bắt kế hoạch sai |
| 6 | **Bằng chứng** | [L] receipt gắn HEAD + tree, `STALE`. [T] gate khai trong repo, đọc từ nhánh đích; 5 trạng thái; `pipefail`. [K] khối bằng chứng; `BLOCKED`; mỗi check có fixture đỏ trước. [E] proof class; `fail-on-base`; "nếu hành vi biến mất, bằng chứng còn PASS không?". [A] lời khẳng định có phạm vi và thời điểm. [S] receipt `full` dùng lại được | CLI `mw` (§10): verify, recheck, delta, check-handback, wt-check, fail-on-base | Paseo không có khái niệm bằng chứng. Đây là lõi của "xong" |
| 7 | **Trả việc (handback)** | [T] A1…An `met` / `not_met` / `not_checked`; `completed` / `partial` / `not_done`. [E] 6 ô, kiểm với git, nhưng parser regex nặng. [K] kiểm hai chiều; bản rỗng không được pass. [L] bốn danh sách | Khung YAML cố định + bốn danh sách + script kiểm với git | Khung cố định nên parser ngắn; thiếu ô là thấy ngay |
| 8 | **Nghiệm thu và review** | [E] thứ tự nghiệm thu + safety fact. [S] review chọn theo câu hỏi, số lượt tối thiểu đủ dùng. [P] review 2 lượt, verifier rẻ đi trước. [T] maker-checker: checker không nhận kết quả của maker. [L] "không có finding là câu trả lời hợp lệ"; "gỡ gì đi mà check vẫn pass?" | Check cơ học trước (rẻ) → đọc diff (Lead) → reviewer **chỉ khi có câu hỏi** | Rẻ trước, đắt sau. Review không có câu hỏi chỉ sinh finding biểu diễn |
| 9 | **Làm lại và leo thang** | [E] đếm sự kiện 2/3; rework tối đa 2 vòng, rẽ nhánh theo loại lỗi. [T] câu hỏi leo thang, không bao giờ tự huỷ. [P] reopen 3 nhánh. [A] sau vòng 1 chỉ rework lỗi nghiêm trọng | Gộp cả bốn (§8.6) | Chặn vòng thử-lại mù mà không cần timer |
| 10 | **Song song và tích hợp** | [T] split-lanes tối đa 3–4; validator kiểm **cái đã ghép**; xoá worktree phải có bằng chứng. [K] giới hạn theo RAM. [X] `paseo.json` cấp stack và cổng riêng. [S] "workspace ID không phải là cô lập" | Cây nhánh goal → lane → scope; `max_stacks`; kiểm thử theo tầng; `mw wt-check` | Nút thắt thật là stack kiểm thử dùng chung, không phải số agent |
| 11 | **Goal dài** | [K] goal ticks; báo theo "chuyển động"; phụ thuộc người cuối cùng. [S] heartbeat là lưới an toàn. [T] làm mới phiên. [E][A] cấm mọi timer | Heartbeat của Supervisor; tick idempotent; skill `mw-goal` | Chạy hàng giờ vẫn kiểm toán được và ít làm phiền |
| 12 | **Phục hồi** | [A] lưu assignment ra file, đọc lại trước side-effect. [S] dựng lại từ bằng chứng; thiếu thì là lỗ hổng, không đoán. [T] gửi lại brief nguyên văn; làm mới phiên từ bản ghi. [E] cessation gate (xác nhận writer cũ đã dừng). [X] `resumePrompt` | File là nguồn sự thật + `resumePrompt` + skill `mw-recover` | Không có daemon thì file là bộ nhớ bền |
| 13 | **Báo cáo** | [A] ≤10 dòng, 3 câu. [T] hộp chờ 3 phần; thông báo tự động nói rõ "không phải chủ, không phải chấp thuận". [S] decision-needed. [K] báo cáo tick | Báo cáo ≤10 dòng + khuôn decision-needed | Ngắn thì bạn đọc được trên điện thoại |
| 14 | **Viết prompt** | [T] 20 quy tắc "Writing for agents". [S] protocol-writing. [K] skill sinh ra từ lỗi. [A][P] ngân sách số từ có test | §12.1 + test ratchet (trần chỉ được hạ) | Prompt càng nhiều chỉ dẫn thì càng ít được tuân thủ |
| 15 | **Học và đo** | [K] correction ladder, eval playbook, trust curve. [E] cột `caught_by`; luật Goodhart; kịch bản eval. [A] nhãn friction, sổ bài học. [T] SPEC / DECISIONS / known-defects | §17 | Chỉ thêm luật khi có lỗi thật; giữ một cổng kiểm chỉ khi nó bắt được lỗi |
| 16 | **Công cụ và cài đặt** | codex-room plan → apply → verify. [K] doctor chỉ-đọc; "từ chối chứ không lùi về mặc định". [X] profile, provider | Installer plan/apply/verify/rollback + `mw doctor` | Profile là trường **ghi đè cả danh sách**, nên phải gộp và sao lưu |

## 2. Các bộ mâu thuẫn ở đâu, và mingwei phân xử thế nào

| Câu hỏi | Bên A | Bên B | Phân xử của mingwei |
|---|---|---|---|
| Người điều phối có viết code không? | [E] Lead không bao giờ viết | [T] Lead `flexible`, tự làm việc nhỏ; [A] được sửa nhỏ, ghi lý do | Lead **được** viết (`flexible`, [T]). Supervisor **không** viết code, trừ khi bạn chỉ định rõ một ngoại lệ ([A] `director.md:25`; [E] `SUPERVISOR.md:11-12`) |
| Cấp trên Lead có giao thẳng cho Peer không? | [A] Director tạo thẳng Peer cho một việc nhỏ | [T][E][S][L][P] Peer/agent chỉ nhận việc từ Lead ([E] Supervisor "do not assign Peers"; [S] "inspect Lead, not each Peer") | **Không. Mọi lane qua Lead.** Lane nhỏ thì Lead tự làm, không tạo Peer. Supervisor chỉ chọn cấu hình cho Lead |
| Có hẹn giờ (timer) không? | [E][A] cấm mọi heartbeat | [K][S] tick, heartbeat là lưới an toàn | Dùng heartbeat **chỉ cho goal dài**. Phần "không poll" lấy từ [E][A] |
| Kế hoạch có cần duyệt không? | [L] `plan → go` cho mọi việc | [T] không có cổng; [S][E] chỉ duyệt việc rủi ro | Chỉ gửi kế hoạch khi goal **chạm phanh** |
| Bao nhiêu reviewer? | [E] luôn 2 lane khác họ model | [S] số tối thiểu đủ dùng | Theo câu hỏi. Muốn hai góc nhìn thì dùng `paseo-committee` |
| Giới hạn phạm vi theo gì? | [E] glob `owned_scope`, sai là fail | [A] theo hành vi, không rào theo file | Theo hành vi. Sửa ngoài vùng dự kiến thì **khai báo**, `check-handback` chỉ cảnh báo |
| Định dạng handback? | [E] văn xuôi + parser regex chịu mọi kiểu | [T] công cụ có cấu trúc | Khung YAML cố định, kiểm bằng script |
| Đổi model hoặc reset phiên cần người duyệt? | [E] cần bạn duyệt | [P][T] cấp trên tự làm, báo lại | Cấp trên tự làm và ghi journal. Phá tự chủ là đắt hơn |
| Trích lời bạn có được không? | [E] cấm trích lời Human trong câu hỏi mở | [T] lời bạn đi xuống nguyên văn | Chép nguyên văn vào ô "From the Owner" như **dữ liệu có nguồn**. Không dùng làm sức ép trong câu hỏi mở |
| Goal dài chạy qua đêm khi nào? | [K] chỉ sau khi đã tin việc của một agent | Bạn muốn giao goal dài ngay | Nhận goal dài ngay, nhưng phạm vi và mức tự chạy theo **bậc niềm tin của repo** (§15.5) |

## 3. Khớp với Paseo: nhu cầu → cơ chế → đã kiểm chưa

| Nhu cầu | Cơ chế Paseo | Kiểm |
|---|---|---|
| Luật vai còn nguyên sau compaction và restart | Chính: provider `mw-<vai>` chạy `pi --append-system-prompt`, nằm trong system prompt nên không bị compaction. Dự phòng: `systemPrompt` của profile, nối ở mỗi lượt, giữ khi resume (`providers/pi/agent.ts:746-748`, `:2883`) | ✅ chính (X18, U8; chưa ép compaction); ✅ mã cho dự phòng |
| Subagent nhận đúng luật vai | Luật đi theo provider: `command` dạng mảng thay lệnh `pi`, sau đó Paseo thêm `--mode rpc` (`providers/pi/runtime.ts:90-97`); `env` được truyền vào tiến trình (`:102-107`). Người gọi chỉ chọn `mw-peer/<model>`. Dự phòng: `list_profiles` trả về `systemPrompt` và agent tự chép vào `create_agent` (không có tham số `profile`) (`paseo-tools.ts:3391-3399`). `create_agent` gọi từ agent **không có `cwd`**: con ở workspace của cha, trừ khi truyền `workspaceId` (`paseo-tools.ts:1332-1337`) | ✅ mã + thí nghiệm (X18, X19: `mw-lead` tạo được `mw-peer/<model>` trên 0.19.3) |
| Lồng 3 tầng | Agent tạo agent; thông báo về đúng cha trực tiếp | ✅ thí nghiệm (X2, X3: A → B → C trên daemon lab) |
| Phân biệt "xong lượt" với "xong hẳn" | Thông báo của cha ghi "It still has agents it is waiting on. You will be notified again when it settles", rồi thông báo cuối mang kết quả | ✅ thí nghiệm (X3, 0.19.3) → `WAITING agents` (§8.11) |
| Lệnh dài trong agent pi | `pi-utils` (package cấp user) đẩy lệnh chạy quá 30 giây ra nền khi `ctx.hasUI`, mà RPC có `hasUI = true`. Provider pi của Paseo không báo việc đang chờ (`agent-lifecycle.md:232-239`), nên lượt kết thúc là cha nhận `finished` và **không** nhận kết quả về sau | ✅ thí nghiệm (X15, X16) → phòng pi tắt `bash` của `pi-utils` (§6.5, X29) |
| Cấp trên nhận được gì khi cấp dưới xong lượt | Thông báo mang tin cuối của con, cắt còn 4.000 ký tự **đầu** (`finish-subscriptions/internal/notification.ts:31`, `:82-84`). Nếu trong lượt đó con đã nhắn cha bằng `send_agent_prompt` rồi không gọi thêm công cụ nào, Paseo bỏ thông báo `finished` (`docs/agent-lifecycle.md:241`) | ✅ mã + tài liệu → §8.11 |
| Lane chạy trong worktree từ nhánh local | `create_workspace { isolation: worktree, baseBranch: <nhánh local>, branchName }` | ✅ thí nghiệm (X4: repo không có remote, base `main` và `teardown-ok` local) |
| `AGENTS.md` của repo trong worktree | pi nạp context file mà không cần trust | ◐ (X5) |
| Skill dự án trong worktree | **Không** được nạp (worktree ở `~/.paseo/worktrees`, chưa trust) | ◐ (X6) → mọi skill để ở cấp user |
| Skill cấp user (`~/.agents/skills`, `~/.pi/agent/skills`) | Được nạp | ◐ (X7) |
| Tree của worktree sạch khi giao | Paseo và pi không tự tạo file | ✅ thí nghiệm (X8) |
| Biến môi trường của agent | Có `PASEO_AGENT_ID`, `PASEO_WORKSPACE_ID`, `PASEO_AGENT_CWD`, `PASEO_HOME`, `PASEO_CLI` (CLI 0.19.3 đóng gói trong app). **Không có** `PASEO_PORT` hay URL của service. Khi chạy CLI từ trong một agent, CLI tự gắn vào workspace của agent đó | ✅ thí nghiệm (X9) → lấy cổng qua `list_workspace_scripts` |
| Stack và cổng riêng cho mỗi worktree | `paseo.json` scripts/services, `servicePorts.range` | ✅ tài liệu. ⚠️ Lifecycle báo `running` cả khi service chết; phải kiểm cổng (§20) |
| Công cụ Paseo trong pi | Nạp trễ (`mcp__paseo__*`), tìm qua codemode theo tên | ✅ thí nghiệm (X10, X18) |
| Bớt công cụ cho Peer | Provider tuỳ biến + `paseoTools.disabledTools`; không kế thừa qua `extends` (`mcp.md:72`). `cancel/archive/kill_agent` **không** kiểm quan hệ cha-con | ✅ mã + thí nghiệm (X18: Peer không thấy `create_agent`, còn `list_agents`, `start_workspace_script`, `capture_terminal`) |
| Reviewer không có công cụ ghi | `--exclude-tools edit,write` trong `command` của provider (pi `cli.md:125`); công cụ bị tắt cũng biến mất khỏi codemode. `bash` vẫn ghi được | ✅ thí nghiệm (X18: `tools.write does not exist`) |
| Chặn lệnh theo vai | Extension pi: `tool_call` trả `{ block: true }` (`extensions.md:973-1004`). Extension cấp user được nạp cả trong phiên pi do Paseo mở | ✅ tài liệu + thí nghiệm (X13, X15: `pi-utils` chạy trong phiên Paseo) |
| `update_agent` (đổi model khi lỗi) | Bản `v0.19.3` không kiểm quan hệ cha-con. Trên `main` (PR #11862, chưa phát hành) chỉ cho chính mình hoặc con cháu | ✅ mã (`v0.19.3`); thay đổi sắp tới: U12 |
| Gửi thư giữa các agent | `send_agent_prompt` không kiểm quan hệ cha-con. `steer` có thể mất nếu lượt dừng trước khi agent đọc (skill `paseo`, `SKILL.md:107`); `queue` chờ hết lượt. Sau restart: xem dòng "Restart daemon" | ✅ mã. ⚠️ chưa thử gửi giữa hai Supervisor |
| Archive | Cha bị archive thì con **cùng workspace** bị archive theo; con **khác workspace**, hoặc con đang mở tab trong app, bị tách khỏi cha (`agent-manager.ts:1070-1079`, `:3618-3674`). `archive_workspace` archive agent trong đó (hàng đợi của chúng bị xoá, `agent-lifecycle.md:193-194`), **chạy teardown trước**, rồi mới thử xoá thư mục bằng `git worktree remove` không `--force` (`workspace-archive-service.ts:593-646`, `utils/worktree.ts:1618`, `:1653-1674`). Worktree có file sửa hoặc untracked được giữ, kèm `directoryLeftBehind`; file bị ignore thì bị xoá. Teardown lỗi thì thư mục còn nhưng kết quả chỉ có `removedDirectory: false`, **không** có `directoryLeftBehind` | ✅ mã + thí nghiệm (X11, X21) |
| Restart daemon | `agents.resumeOnStartup` + `agents.resumePrompt`. Tin `queue` sống qua restart và được gửi lại (`docs/agent-lifecycle.md:181-200`). Nhưng lượt pi đang chạy bị cắt (`turn_failed`) **trước** khi daemon ghi nhận agent đang chạy, nên agent thành `closed` và **không** được resume, cả với `daemon stop`/`start` lẫn `daemon restart` | ✅ thí nghiệm (X22). Chưa thử đường tự cập nhật của app (U15) |
| Goal dài | `create_heartbeat { cron, expiresIn, maxRuns }` (gắn với agent gọi nó): sống qua restart và đánh thức được agent đã `closed`. `create_schedule` (agent mới; tham số `provider`, mặc định là provider của agent gọi: `paseo-tools.ts:2906-2907`): với `mw-peer/<model>` thì agent của schedule có đúng luật vai | ✅ thí nghiệm (X23, X24) |
| Chọn model theo mức dùng | `list_profiles` kèm mức dùng, cạn quota, thời điểm reset của provider: chỉ có trên `main`, tag `v0.19.3` chưa có | ⚠️ chưa phát hành |
| Theo dõi PR | `subscribe_change_request` | ✅ khai báo công cụ |

---

# Phần II: Thiết kế

## 4. Mục tiêu, phi mục tiêu, ràng buộc

| # | Mục tiêu | Đo bằng |
|---|---|---|
| G1 | Bạn giao goal; hệ tự chạy, chỉ dừng hỏi ở phanh | Số tin bạn gửi cho mỗi goal xong; tỷ lệ câu hỏi đúng là phanh |
| G2 | "Xong" luôn có receipt gắn đúng commit | % handback qua `check-handback` ngay lần đầu |
| G3 | Song song chỉ khi nhanh hơn thật | Thời gian chờ stack hoặc khoá; số lane đang chạy so với `max_stacks` |
| G4 | Goal dài sống sót qua restart, compaction, model lỗi | Số lane "chết im lặng"; báo cáo sáng có đúng mẫu không |
| G5 | Kit nhỏ, đo được, chỉ lớn khi có lỗi thật | Ngân sách số từ có test; mỗi luật mới có lỗi gốc và check |

**Phi mục tiêu của v1:**
- daemon, DB, MCP server, plugin Paseo riêng;
- harness khác pi;
- push hoặc merge lên remote tự động;
- ngân sách token có cưỡng chế;
- UI riêng.

Thấy cần những thứ này là tín hiệu xem lại tropero dạng dependency (`analysis.md` §12.6).

**Khi nào không dùng mingwei** ([P] "When to use this pack"; hạng `solo` của orchion): việc vài dòng, một
chỗ, không chạm phanh, không cần để lại bằng chứng thì mở một phiên pi thường. Đã vào mingwei thì mọi lane đi
qua Lead (ADR-03).

**Ràng buộc:**
- Paseo 0.19.3, pi 1.8.0, chỉ dùng pi.
- `~/.pi/agent/SYSTEM.md` (Core Rules của bạn) là lớp nền; mingwei không sửa và không lặp lại nó.
- pi không có chế độ quyền. Ta tắt được công cụ theo provider và chặn lệnh bằng extension, nhưng `bash` vẫn
  ghi được file. Vì vậy luật quan trọng phải có check cơ học đi kèm.

## 5. Kiến trúc

```text
 Bạn (app Paseo / điện thoại)
   │  goal · Granted · quyết định ở phanh · STOP
   ▼
 Supervisor ─────────── repo workspace (checkout chính), profile mw-supervisor, heartbeat khi goal dài
   │ goal worktree mw/G07: tích hợp, kiểm thử tầng 2
   ├── Lead (lane worktree mw/G07-a, profile mw-lead) ──┬── Peer (scope worktree mw/G07-a1, mw-peer)
   │                                                    └── Reviewer (đọc một sha, mw-reviewer)
   ├── Lead (lane nhỏ mw/G07-b: tự làm, không tạo Peer)
   └── /paseo-advisor, /paseo-committee khi kẹt quyết định
 Director (tuỳ chọn, thư mục cha) ── chỉ khi goal trải nhiều repo; nói chuyện với các Supervisor

 mingwei (kit): contract + roles → provider mw-<vai> (pi trong phòng ~/.mingwei/pi-room) · mw-guard → ~/.pi/agent/extensions
                skills mw-* → ~/.agents/skills · mw → ~/.local/bin
 Trạng thái: ~/.mingwei/repos/<repo>/ (grants · notes · decisions · journal/ · goals · lanes · receipts · reports)
 Repo đích: AGENTS.md · paseo.json · .mingwei.json · pre-push (tuỳ chọn)
```

| Thành phần | Chịu trách nhiệm | Không làm |
|---|---|---|
| Paseo | Vòng đời agent; chuyển thư; worktree; cổng; lịch; push về điện thoại | Không biết tiêu chí, không biết thế nào là "xong" |
| pi | Chạy model, công cụ; nạp prompt và skill | Không phân quyền |
| mingwei | Luật, mẫu, bằng chứng, cài đặt, đo lường | Không có tiến trình nền, không giữ trạng thái chạy |
| `~/.mingwei` | Bộ nhớ bền, toàn bộ là file thường | Không phải DB |

Luật kiến trúc (Must):
1. Chỉ chạm Paseo qua công cụ MCP công khai và khoá config có tài liệu.
2. Rào cứng đi theo thứ tự ổn định: `mw` → provider (`--exclude-tools`, `disabledTools`) và extension `mw-guard`
   (theo vai, mọi repo) cùng pre-push hook (theo repo) → plugin Paseo (sau cùng).
3. Thứ tự tin cậy khi các nguồn lệch nhau: **git + receipt > file goal/brief/handback > journal > metadata
   và nhãn trong Paseo > tin nhắn**.

### 5.1 Ngăn xếp chỉ dẫn

| Lớp | Ở đâu | Nạp khi | Còn sau compaction | Cần trust | Chứa gì |
|---|---|---|---|---|---|
| L0 | `~/.pi/agent/SYSTEM.md` | Mọi phiên pi | Có | Không | Core Rules của bạn |
| L1 | `build/<vai>.md` = COMMON + vai + `turn-end`, nạp bằng `--append-system-prompt` của provider `mw-<vai>`. Dự phòng: `systemPrompt` của profile | System prompt của mọi lượt ✅ (X18). Dự phòng: Paseo nối vào cuối ở mỗi lượt ✅ | **Có** | Không | Hợp đồng + vai |
| L2 | `AGENTS.md` của repo | Luôn, kể cả trong worktree ◐ (X5) | Có | Không | Gate, invariant, phanh riêng repo (≤800 từ) |
| L3 | `~/.agents/skills/mw-*` | Mô tả luôn có; nội dung khi cần ◐ (X7) | Có thể bị tóm tắt | Không | Thủ tục dài |
| L4 | File goal/brief + tin nhắn đầu | Tin nhắn đầu | Tin nhắn bị tóm tắt, file thì không | — | Việc cụ thể |

- Luật vai đặt ở L1, không đặt ở skill. Mỗi skill có một luật L1 trỏ tới nó.
- Lớp dưới chỉ được **thu hẹp** quyền. Chỉ lời bạn (trong phiên, hoặc ghi ở Granted) mới mở rộng được quyền.
- Không dùng `daemon.appendSystemPrompt` (không có trong tài liệu) và `~/.pi/agent/AGENTS.md` (áp cho mọi
  phiên pi). Câu hỏi Q5.
- `create_schedule` không có `systemPrompt`, nhưng có `provider`: truyền `mw-<vai>/<model>` thì agent của schedule có
  đủ luật vai và `MW_ROLE` ✅ (X24).
- L0 (`SYSTEM.md`) bắt câu đầu mỗi câu trả lời là kết luận cho người đọc. Tin gửi cấp trên lại cần dòng trạng thái
  đứng đầu. `contract/turn-end.md` đứng **cuối** build và nói rõ nó đè mọi luật định dạng khác. Đặt luật này trong
  COMMON (giữa prompt) thì model Peer bỏ qua 2–3 trên 3 lần; đặt cuối thì 4/4 lần đúng (X25).

## 6. Vai, quyền, phanh

### 6.1 Một hợp đồng cho mọi cạnh giao việc

Mỗi lần giao việc, dù là Director → Supervisor, Supervisor → Lead hay Lead → Peer, đều có bốn thứ:
- một **brief** (`templates/brief.md`);
- một **worktree** riêng;
- kết thúc bằng một **handback** (`templates/handback.md`) cùng khung;
- **receipt** làm bằng chứng.

Bên giao không cần biết bên nhận tự làm hay chia tiếp; bên nhận chỉ cần trả handback đúng khung. Nhờ vậy
Lead tự làm hay chia cho Peer thì Supervisor cũng không cần biết ([T] assignment).

### 6.2 Vai

| Vai | Sống bao lâu | Sở hữu | Tự quyết được | Không bao giờ | Dòng trạng thái (§8.11) |
|---|---|---|---|---|---|
| **Bạn** | — | Ý định; D1…Dn; Granted; phanh | Mọi thứ | — | — |
| **Director** (tuỳ chọn) | Một goal nhiều repo | Chia goal theo repo; contract chung giữa repo | Thứ tự, repo nào làm gì | Viết code; kể lại lời bạn | Báo cáo cho bạn |
| **Supervisor** | Suốt goal (giờ đến ngày) | Goal, roadmap, chọn người cho lane, nghiệm thu lane, nhánh goal, journal, tick | Mọi thứ trong goal và Granted, trừ phanh (§6.4) | Viết code (`mw-guard` chặn ghi file ngoài `~/.mingwei`); tạo Peer; sửa D#; push (trừ khi Granted); archive khi con còn chạy; ngồi đọc dữ liệu lớn | Báo cáo cho bạn. Dưới Director: như Lead (§8.10) |
| **Lead** | Một lane | Kế hoạch lane; chia scope; nghiệm thu scope bằng đọc diff; nhánh lane | Cách làm lane; tự viết code; tạo Peer/Reviewer | Đổi mục tiêu lane; nói thẳng với bạn; nhắn cấp trên bằng `send_agent_prompt` (§8.11) | `HANDBACK` / `QUESTION` / `WAITING agents` |
| **Peer** | Một scope | Cách làm, code, test, receipt | Mọi tầng mà outcome cần (sửa ngoài vùng thì khai báo) | Tạo agent; push/merge; tự đặt contract công khai | `HANDBACK` / `QUESTION` |
| **Reviewer** | Một câu hỏi | Trả lời trên một sha | Phạm vi đọc | Sửa repo (không có `edit`/`write`; bên giao vẫn kiểm `git status`) | `HANDBACK inline ok\|not_yet`, verdict ngay trong tin |

**Mọi lane đều giao cho một Lead**, kể cả lane một dòng. Đây là cách của mọi bộ tham khảo, trừ một ngoại
lệ của [A]. Nó giữ ba điều:
- Supervisor không đọc diff, nên luôn trả lời được bạn.
- Chỉ có một đường nghiệm thu.
- Câu hỏi của Peer không bao giờ đổ lên Supervisor.

Lead chọn cách làm lane ([T] Lead `flexible`):

| Lane | Lead làm gì |
|---|---|
| Nhỏ, hoặc các bước phụ thuộc nhau | Tự làm (commit + receipt), không tạo Peer |
| Có phần tách được, vùng sửa tách biệt, còn stack | Chia scope cho Peer (model rẻ hơn) |
| Có điều chưa biết có thể đổi cách làm | Thăm dò trước |

Supervisor chỉ chọn **cấu hình cho Lead**. Ví dụ lane nhỏ thì hạ `thinkingOptionId` để giảm chi phí, vì
lúc này Lead tự viết code trên model của Lead. Ngoại lệ cho Supervisor tự làm chỉ có khi bạn nói rõ.

Phép thử trước khi thêm vai hay tầng: "bỏ nó đi thì có quyết định nào đổi không?" ([P]). Không đổi thì
đừng thêm.

### 6.3 Phanh (danh sách duy nhất cho prompt, `.mingwei.json` và check)

| Mã | Phanh | Ví dụ |
|---|---|---|
| P1 | Xoá hoặc ghi lại dữ liệu thật; migration; schema | `DROP`, backfill |
| P2 | Auth, bảo mật, secret, credential | Đổi luồng login, quyền |
| P3 | Contract công khai người khác dựa vào | API, event, định dạng file, CLI |
| P4 | Tiền, billing, quota trả phí | Gọi API tính tiền |
| P5 | Push, merge vào nhánh chung trên remote, deploy, release, tag, publish | `git push` |
| P6 | Gửi tin ra người ngoài nhóm | Email, comment PR/issue |
| P7 | Đổi định nghĩa "xanh" | Sửa CI/gate/lint config; nới hoặc xoá test; sửa `.mingwei.json`, `paseo.json`, `AGENTS.md`, prompt của kit ([T] `design-background.md:63` thuật lại từ bộ khác: agent sửa 3 script kiểm để qua commit; D74 là cách [T] chặn) |
| P8 | Cài đặt hoặc sửa cấu hình toàn máy | `brew install`, sửa `~/.zshrc`, `~/.paseo`, `~/.pi` |

- P1–P5 là 6 phanh gốc của bạn (P1 gộp dữ liệu và migration). P6–P8 là đề xuất thêm (Q6).
- **Granted** mở một phanh cho một phạm vi có tên. Một grant không tự chuyển sang goal sau.
- **Standing grants** (quyền thường trực) nằm trong `grants.md` của repo (§7.2), chép nguyên văn, kèm ngày
  và phạm vi.

### 6.4 Khi nào tự quyết

Tự quyết khi **cả bốn** điều kiện đúng ([P] `supervisor.md:95-142`; điều kiện 1 của [P] là "phạm vi nhỏ: một
file, một bước", mingwei thay bằng danh sách phanh nên rộng hơn nguồn):
1. không chạm phanh, hoặc phanh đó nằm trong Granted;
2. đảo ngược được bằng revert hoặc bỏ nhánh;
3. dựa trên điều đã quan sát, không phải điều nghi ngờ;
4. không phá luật nào.

Sau khi tự quyết: ghi một dòng vào `decisions.md` và nói rõ trong báo cáo là "đã tự quyết". Một lỗi đã xảy ra rồi lại xảy ra
là lý do hỏi bạn, kể cả khi đủ bốn điều kiện.

Trước khi hỏi bạn, phân loại câu hỏi ([K] team-mode):

| Loại câu hỏi | Làm gì |
|---|---|
| Thử nhanh là biết | Thử, rồi báo kết quả |
| Đọc là biết | Đọc |
| Quyết định sản phẩm, hoặc chạm phanh | Hỏi theo khuôn decision-needed (`templates/decision-needed.md`). Phần không bị câu hỏi chặn thì vẫn làm tiếp |

### 6.5 Provider theo vai (luật vai và công cụ gắn ở đây)

Mỗi vai dùng một provider tuỳ biến `extends: "pi"`.
- Provider là **hàng rào**: giữ luật vai và danh sách công cụ.
- Profile (§19.1) chỉ chọn model và thinking.
- Người tạo agent chỉ chọn `mw-peer/<model>`, nên không thể tạo ra một Peer thiếu luật ([E]; orchion;
  `analysis.md` §13 A1).

| Provider | Luật (`build/<vai>.md` = COMMON + vai + `turn-end`) | Công cụ pi | Công cụ Paseo |
|---|---|---|---|
| `mw-supervisor` | supervisor | đủ; `mw-guard` chặn ghi file ngoài `~/.mingwei` | đủ |
| `mw-director` | director | như Supervisor | đủ |
| `mw-lead` | lead | đủ; `mw-guard` chặn push | đủ |
| `mw-peer` | peer | đủ; `mw-guard` chặn push | tắt danh sách dưới đây |
| `mw-reviewer` | reviewer | `--exclude-tools edit,write`; `mw-guard` chặn push | như `mw-peer` |

```json
"mw-reviewer": { "extends": "pi", "label": "mw Reviewer",
  "command": ["<pi, đường dẫn tuyệt đối>", "--append-system-prompt", "<kit>/build/reviewer.md",
              "--exclude-tools", "edit,write"],
  "env": { "MW_ROLE": "reviewer", "PI_CODING_AGENT_DIR": "<home>/.mingwei/pi-room" },
  "paseoTools": { "disabledTools": [
    "create_agent", "send_agent_prompt", "cancel_agent", "archive_agent", "kill_agent",
    "update_agent", "set_agent_mode", "respond_to_permission",
    "create_workspace", "archive_workspace", "rename_workspace", "update_workspace",
    "create_schedule", "update_schedule", "pause_schedule", "resume_schedule",
    "delete_schedule", "run_schedule_once", "create_heartbeat", "delete_heartbeat",
    "create_terminal", "send_terminal_keys", "kill_terminal" ] } }
```

- Danh sách tắt dùng ID chính xác theo `tool-metadata.ts:57-99`. `mw-peer` giống hệt mẫu trên, chỉ bỏ
  `--exclude-tools`.
- `command` dạng mảng thay lệnh `pi`; Paseo thêm `--mode rpc` sau đó (`providers/pi/runtime.ts:90-97`). `env`
  được truyền vào tiến trình (`:102-107`). Lệnh không chạy qua shell, nên installer ghi đường dẫn tuyệt
  đối tới launcher ổn định `~/.pi/agent/bin/pi`, không ghi thư mục `releases/<bản>` (nâng pi sẽ làm hỏng). ✅ mã +
  thí nghiệm (X18).
- **Phòng pi** (`PI_CODING_AGENT_DIR=~/.mingwei/pi-room`): mọi mục của `~/.pi/agent` là symlink, trừ
  `pi-utils.json` là bản chép thêm `"bash"`, `"shell_status"`, `"shell_kill"` vào `disabledTools`. Khi đó `pi-utils`
  không thay `bash` của pi (`extensions/shell-bg.ts:720-723`), và agent dùng `bash` gốc của pi 1.8.0: chạy tới khi
  lệnh xong, có `timeout`, giết cả cây tiến trình (`dist/core/tools/bash.js:30,80,101`), **không** có chế độ nền.
  Phần `read` của `pi-utils` vẫn giữ. Lý do và bằng chứng:
  - `pi-utils` đẩy lệnh quá 30 giây ra nền và bảo agent kết thúc lượt. Paseo không theo dõi job đó, nên cấp trên
    nhận `finished` sớm và không bao giờ nhận kết quả (X16).
  - Tắt hẳn `bash` của `pi-utils` chặn lỗi bằng cơ chế: agent không còn cách nào tự chạy nền, kể cả
    `background: true` (X29). Cách trước (giữ `bash` của `pi-utils`, `autoBackgroundMs` 24 giờ, X17) vẫn để lọt đường
    đó và phụ thuộc vào tên khoá.
  - Không gỡ `pi-utils` khỏi máy: phiên bạn nói chuyện trực tiếp vẫn nhận kết quả chạy nền, và phòng pi giữ nguyên
    phiên đó (X17).
  - `auth.json` ghi tại chỗ và khoá theo đường dẫn thật (`auth-storage.js:51,72`), nên dùng chung qua symlink an toàn.
  - Mục mới xuất hiện trong `~/.pi/agent` sẽ thiếu trong phòng: `mw doctor` so hai thư mục.
  - Agent tạo bằng provider `pi` thường (ngoài kit) vẫn gặp X16. Trong kit mọi agent đều dùng provider `mw-*`.
- `paseoTools` không kế thừa qua `extends` (`public-docs/mcp.md:72`), nên mỗi provider tự khai.
- Peer vẫn giữ `list_workspace_scripts`, `start_workspace_script`, `stop_workspace_script` và các công
  cụ chỉ-đọc (kể cả `capture_terminal`), để tự dựng stack và lấy cổng. Ba công cụ terminal có ghi bị tắt, vì
  gõ lệnh qua terminal vòng qua được `mw-guard`.
- Đây không phải ranh giới bảo mật: `bash` vẫn ghi được ([X] `mcp.md`).
- Nếu một bản Paseo sau này làm hỏng X18: provider chỉ giữ `env` và công cụ; luật đi qua `systemPrompt` của
  profile, người gọi tự chép như bản trước ✅ (`providers/pi/agent.ts:746-748`).

### 6.6 Extension `mw-guard` (Should)

Là một file TypeScript trong `~/.pi/agent/extensions/`, chạy ngay trong tiến trình pi, không cần tiến trình
nền. Extension cấp user được nạp cả trong phiên pi do Paseo mở (quan sát được ngay trong phiên viết tài liệu
này).

- Không có `MW_ROLE` thì không làm gì, nên phiên pi thường của bạn không bị ảnh hưởng.
- Extension bắt sự kiện `tool_call` và trả `{ block: true, reason }` (`extensions.md:973-1004`):

| Vai | Chặn | Lý do agent nhận được (nêu bước kế được phép, §12.1 quy tắc 8) |
|---|---|---|
| lead, peer, reviewer | `bash` chạy lệnh P5/P6 (`git push`, `gh pr create\|merge\|comment\|review`, `gh issue comment`, `gh release`, `npm publish`, `docker push`); lệnh mất dữ liệu (`git reset --hard`, `git clean -f`, `git worktree remove`, `git branch -D`) | "P5/P6: nêu trong handback; việc này của Supervisor" / "Dọn worktree bằng `mw wt-check` rồi `archive_workspace`" |
| supervisor, director | `edit`/`write` ngoài `~/.mingwei/` (so bằng realpath) và mọi file dưới `~/.mingwei/kit` (symlink tới kit, là P7); lệnh P5/P6 như trên trừ `mw push`; lệnh mất dữ liệu như trên | "Giao việc này cho một Lead" / "Dùng `mw push --goal <id>`" |

- Danh sách lệnh nằm trong một file dữ liệu (`extensions/mw-guard.rules.json`) có test riêng (§17.1), không viết cứng
  trong code.
- Khớp theo chương trình và lệnh con, không khớp chuỗi trần: `npm i --force` hay `docker rm --force` không bị chặn.
- Đây là hàng rào ở mức công cụ, chặn lỗi do trôi vai, không chặn được một agent cố tình lách: `bash` vẫn ghi
  được file, và Supervisor, Lead còn công cụ terminal. Các check cơ học (`git status`, `mw delta --protected`)
  vẫn giữ.
- [P] làm cùng việc này với lõi chính sách khoảng 7.000 dòng. `mw-guard` chỉ làm hai việc trên.
- Nếu `mw-guard` cần chạy trong phòng pi: phòng symlink cả `extensions/`, nên extension cấp user có mặt ở cả hai nơi.

## 7. Dữ liệu và nơi lưu

### 7.1 Định danh và cây nhánh

| Thứ | Dạng | Nhánh | Worktree do ai tạo |
|---|---|---|---|
| Goal | `G<nn>` theo repo | `mw/G07` từ `origin/<base>` | Supervisor |
| Lane | `G07-a` | `mw/G07-a` từ `mw/G07` | Supervisor |
| Scope | `G07-a1` | `mw/G07-a1` từ `mw/G07-a` | Lead |
| Round | `r1`, `r2`… | — | — |

- Lane rẽ từ **nhánh goal** nên có sẵn phần các lane trước đã tích hợp.
- Mỗi lần giao hoặc giao lại sinh một bộ (id, round, base sha) mới. Handback mang bộ cũ thì bị từ chối
  ([T] D18).
- `<repo>` trong mọi đường dẫn là `repo_id` trong `.mingwei.json` (§15.2). Thiếu thì `mw` báo lỗi, không tự đoán:
  hai repo cùng tên thư mục sẽ ghi đè nhau. `git rev-parse --git-common-dir` chỉ dùng để biết worktree và checkout
  chính là cùng một repo.

### 7.2 `~/.mingwei`

```text
~/.mingwei/
├── kit -> ~/workspace/mingwei
├── repos/<repo>/
│   ├── grants.md                  bậc niềm tin · standing grants (nhỏ; đọc mỗi lần bắt đầu)
│   ├── notes.md                   sổ tay repo, trần 150 dòng (đọc mỗi lần bắt đầu)
│   ├── decisions.md               chỉ-nối, mỗi quyết định một dòng
│   ├── journal/<YYYY-MM>.md       nhật ký và khối tick, chỉ-nối; không đọc cả file
│   ├── goals/G07.md
│   ├── lanes/G07-a/brief-r1.md  handback-r1.md  review-r1.md
│   ├── lanes/G07-a1/…             scope của Lead, cùng khung
│   ├── receipts/<sha>/<check>-<thời điểm>.json + .log
│   └── reports/
├── pi-room/                       phòng pi của provider mw-* (§6.5): symlink + pi-utils.json riêng
└── backups/                       installer sao lưu config
```

Đặt ngoài repo vì:
- còn nguyên khi worktree bị dọn;
- mọi agent đều đọc được;
- không lẫn vào diff.

`git init ~/.mingwei` (Should): "chỉ-nối" của `decisions.md`, `journal/` và "D# chỉ bạn sửa" có lịch sử kiểm
được. `.gitignore` loại `*.log`, `receipts/**/artifacts/`, `pi-room/`, `backups/`, vì log có thể chứa secret.
Dung lượng: `mw gc` (Could) xoá log và artifact của goal đã `landed`/`cancelled` quá 30 ngày, giữ receipt JSON.

Mỗi file một người ghi, nên không cần khoá: chỉ Supervisor ghi `grants.md`, `notes.md`, `decisions.md`, `journal/`
và `goals/`. Lead và Peer chỉ ghi vào thư mục `lanes/` của lane hoặc scope mình giao hay nhận, và vào `receipts/`.

Ba quy tắc giữ các file nhỏ. Lý do: journal litter thật đã lên 370–624 KB, với grants nằm ngay đầu file
(`analysis.md` §13 A4).
- **Đầu phiên, Supervisor chỉ đọc** `grants.md`, `notes.md` và goal đang mở. Journal thì tìm bằng `rg`, không
  đọc cả file.
- **`notes.md`:** mỗi dòng có ngày và sự cố đã sinh ra nó. Đủ 150 dòng mà cần thêm thì bỏ một dòng, hoặc
  đẩy dòng đó lên `AGENTS.md` của repo nếu nó đúng với mọi người làm trong repo. Trước khi viết thành chữ,
  thử biến nó thành code (correction ladder, §17.4).
- **`decisions.md`:** mỗi dòng gồm ngày · quyết gì · vì sao · ai quyết (bạn / Supervisor trong Granted / Lead)
  · goal · điều gì sẽ mở lại. Đổi ý thì thêm dòng mới ghi "thay cho #n", không sửa dòng cũ.

### 7.3 Phản chiếu trong Paseo (không phải nguồn sự thật)

- Workspace metadata: `{mw_goal, mw_lane, mw_round, mw_status, mw_brief}`. Tiêu đề workspace theo dạng
  `G07-a · <outcome ngắn>`, để app hiển thị lane dễ đọc.
- Nhãn agent: `mw.role`, `mw.goal`, `mw.lane`, `mw.round`.
- Tìm lại agent (sau compaction, restart, hay khi một Supervisor mới nhận goal): dùng ID ghi ở cột `owner` của bảng
  Lanes trong goal, gọi `get_agent_status`. `list_agents` không lọc theo nhãn, và mặc định chỉ trả agent có `cwd`
  nằm trong thư mục của người gọi (`agent-projections.ts:403-419`), nên Supervisor ở checkout chính không thấy Lead
  trong `~/.paseo/worktrees`. Khi phải dò, gọi `list_agents { cwd: "/", includeArchived: true, sinceHours: 720,
  limit: 200 }` rồi lọc `labels` (X30).

## 8. Luồng làm việc

Một lane từ đầu tới cuối (Lead chia một scope cho Peer):

```text
Bạn        Supervisor                    Lead                          Peer
 │ yêu cầu   │                             │                             │
 ├──────────▶│ goals/G07.md, mw/G07        │                             │
 │           ├─ create_workspace mw/G07-a  │                             │
 │           ├─ brief-r1 · create_agent ──▶│ đọc brief, kiểm base/tree   │
 │           │   (kết thúc lượt)            ├─ create_workspace mw/G07-a1 │
 │           │                             ├─ brief · create_agent ─────▶│ làm, commit, mw verify
 │           │◀─ WAITING agents <peer> ────┤ (kết thúc lượt)            │ handback, check-handback
 │           │   (không làm gì)             │◀──── HANDBACK <path> ──────┤
 │           │                             ├─ nghiệm thu, merge, mw verify
 │           │                             ├─ wt-check, archive scope
 │           │◀──── HANDBACK <path> ──────┤
 │           ├─ check-handback · recheck --head · recheck --rerun · delta → ACCEPT
 │           ├─ merge vào mw/G07 · gate.full · mw check-goal · hạ cánh local
 │◀─ báo cáo ≤10 dòng
```

### 8.1 Bạn → goal

1. Mở agent bằng profile **mw-supervisor** trong workspace của repo, nói yêu cầu.
2. Supervisor viết `goals/G07.md` (`templates/goal.md`):
   - lời bạn nguyên văn;
   - outcome nhỏ nhất có giá trị;
   - D1…Dn kiểm được;
   - Not now;
   - phanh chạm tới;
   - Granted;
   - roadmap nếu goal dài.
3. Supervisor chỉ hỏi bạn khi goal chạm phanh mà không có Granted, hoặc khi có quyết định sản phẩm thật.
   Còn lại thì làm luôn. Kế hoạch chỉ gửi bạn khi goal chạm phanh.
4. Supervisor tạo worktree cho goal (`mw/G07`), dùng để tích hợp và chạy kiểm thử tầng 2.

### 8.2 Goal → lane

- Mỗi lane là **một outcome có check riêng**. Thứ nhiều lane dựa vào (contract, schema) là một lane riêng,
  làm trước.
- Contract giữa hai lane được chép **y hệt từng chữ** vào cả hai brief. Bên trong lane thì để bên nhận tự
  quyết ([P] `paseo-team-lead:83-119`).
- Chỉ chạy song song khi vùng sửa tách biệt **và** máy còn stack (`max_stacks` trong `.mingwei.json`;
  [K]: RAM cạn trước CPU; tối đa 3–4 theo [T]). `max_stacks` đếm số worktree đang có service chạy, không đếm số
  worktree; worktree goal chỉ chiếm một stack trong lúc chạy tầng 2.
- Điều chưa biết có thể đổi cách làm → lane đầu tiên là **thăm dò**: nhánh bỏ đi, receipt `analysis`,
  không merge.

### 8.3 Giao lane: trình tự gọi công cụ (Supervisor; Lead làm tương tự với scope)

1. `list_profiles` → chọn theo `notes` (mức dùng của provider chỉ có trên `main`, bản 0.19.3 chưa có). Người
   viết và reviewer phải khác họ model.
2. `create_workspace { isolation: "worktree", baseBranch: "mw/G07", branchName: "mw/G07-a",
   title: "G07-a · …", metadata }`.
3. Viết `lanes/G07-a/brief-r1.md`, chạy `mw check-brief`.
4. `create_agent`:
   - `provider` = `<profile.provider>/<profile.model>`, ví dụ `mw-peer/mistral/deepseek-v4-1-flash-1017`. Luật
     vai đi theo provider (§6.5);
   - `settings.thinkingOptionId` chép từ profile;
   - `workspaceId` của lane (agent gọi `create_agent` không truyền được `cwd`; bỏ trống thì con ở workspace của
     cha ✅ X19), `labels`;
   - `initialPrompt` = "Brief: `<đường dẫn tuyệt đối>`".
5. `get_agent_status` một lần để so model và thinking thực tế với profile (⚠️ pi từng âm thầm đổi;
   [P] đo trên bản cũ).
6. Kết thúc lượt. Không poll.

### 8.4 Bên nhận làm việc

- **Cổng vào:** `git rev-parse HEAD` bằng base của brief, tree sạch; nếu không thì `BLOCKED`.
- **Stack:** `start_workspace_script`, rồi lấy cổng bằng `list_workspace_scripts`. Agent **không** có
  `$PASEO_PORT` ✅ (X9). Service chỉ được tính là "lên" khi cổng trả lời; `lifecycle: running` không đủ ◐ (X12).
- **Bằng chứng:** commit, rồi chạy check **sau lần ghi cuối** bằng `mw verify`, chạy thường và chờ ngay trong
  lượt. Đọc kết quả từ receipt, không từ output trên console: `bash` của `pi-utils` từng trả "exit 0" mà mất output
  (X27).
- **Lead:** chia scope (nếu có), nghiệm thu scope (§8.5), merge vào nhánh lane, chạy check của lane trên
  nhánh lane, `wt-check` rồi archive các worktree scope (con trước).
- **Kết thúc lượt:** viết handback, `mw check-handback`, rồi một tin ngắn mở đầu bằng
  `HANDBACK <đường dẫn> <status>` (§8.11).

### 8.5 Nghiệm thu

| Bước | Lead (scope) | Supervisor (lane) |
|---|---|---|
| 1 | `mw check-handback` | `mw check-handback` |
| 2 | `mw recheck --head` mỗi receipt | `mw recheck --head` mỗi receipt, rồi `mw recheck --rerun` **một lần** trên receipt gate của lane: Lead PASS mà chạy lại FAIL → REWORK kèm cả hai receipt ([L] `supervisor.md:84-91`) |
| 3 | `mw delta base..head --protected` | `mw delta base..head --protected` |
| 4 | Đọc diff; từng dòng ở phần chịu tải (trạng thái, xoá, auth, tiền, đồng thời, migration) | **Không** đọc diff từng dòng (Lead đã đọc). Chỉ đọc phần chạm đường bảo vệ, hoặc khi bằng chứng đáng ngờ |
| 5 | Nêu 1–2 safety fact và mức chứng minh (`claimed` < `cited` < `walked` < `ran` < `reproduced`; `walked` = đã lần theo đường code từ đầu vào tới kết quả) ([E]) | Kiểm mỗi A# của lane trỏ tới D# nào; D# nào còn thiếu |
| 6 | Reviewer khi có câu hỏi (§8.7); lưu verdict inline vào `review-r<n>.md` | Reviewer khi chạm đường bảo vệ hoặc bằng chứng đáng ngờ; lưu verdict như vậy |
| 7 | ACCEPT / REWORK / BLOCKED kèm một lý do | Như vậy |

"Một đường đơn giản hơn kế hoạch mà vẫn giữ contract và outcome không phải lý do để rework" ([L]).

### 8.6 Phản biện, làm lại, leo thang

- **REOPEN** (handback có `status: reopen`, kèm tầng và bằng chứng). Bên giao xử lý theo 3 nhánh ([P]):
  - tiền đề sai → brief mới, round mới;
  - tiền đề đúng → giải thích bằng một câu;
  - chưa rõ → xin một ca lỗi cụ thể.

  Test xanh không trả lời một reopen. Reopen bác một quyết định của bạn → khuôn decision-needed; phần bị
  ảnh hưởng chờ, phần khác chạy tiếp.
- **QUESTION.** Bên giao **ghi câu trả lời trước** vào mục `## Answers` của brief hiện hành, rồi mới gửi
  `send_agent_prompt` với `activeTurnBehavior: "queue"`; tin nhắn chỉ trỏ tới mục đó.
  - `steer` có thể mất tin nếu lượt dừng trước khi agent đọc.
  - Tin `queue` sống qua restart và được gửi lại trên 0.19.3 ✅ (X22). Số đo mất tin của [T] là trên 0.18.2
    (`paseo-notes.md:10`, `:138`). Hàng đợi bị xoá khi archive agent nhận.
  - Ghi vào file trước vẫn giữ: tin có thể mất khi agent bị archive, và brief là nơi agent đọc lại sau compaction.
- **Rework** ([E][A]):
  - Một tin cho mỗi vòng, chỉ sau một handback hợp lệ. Tin chỉ trỏ tới brief của vòng mới
    (`brief-r<n>.md`, có mục Previous rounds). Tối đa 2 vòng.
  - Lần hỏng thứ 3: cùng một finding → viết lại brief; finding khác nhau mỗi vòng → một vòng cuối với **agent mới**
    thuộc họ model khác, brief `r3`, sau khi xác nhận agent cũ đã dừng (cessation gate [E]). Không dùng
    `update_agent`, vì nó giữ nguyên ngữ cảnh của hai vòng hỏng. Vẫn hỏng → `BLOCKED` kèm mọi candidate.
  - Sau vòng 1 chỉ rework lỗi đã tái hiện được. Hai lần cùng một lớp lỗi → sửa cơ chế gốc.
- **Đếm sự kiện:** cùng một lỗi 2 lần → kiểm điều kiện tiên quyết (auth, quota, cổng, phiên bản); 3 lần →
  dừng và báo. Mỗi lần thử lại phải nêu cái gì đã đổi.

### 8.7 Review

- Chỉ gọi reviewer khi có một câu hỏi **có thể đổi quyết định** ([S]).
- Brief review chỉ gồm branch, sha, câu hỏi, intent và ràng buộc. **Không** gửi lời kể của người viết,
  verdict mong muốn hay finding cũ ([P]).
- Lỗi do **chính người viết** sửa bằng commit mới, rồi review lại với **chính reviewer đó**.
- Sau khi reviewer hoặc advisor kết thúc: `git -C <worktree> status --porcelain` phải rỗng.
- Kẹt quyết định thì dùng `/paseo-committee` (hai model đối lập, không poll).

### 8.8 Tích hợp, kiểm thử theo tầng, dọn dẹp

| Tầng | Khi nào | Ai chạy | Ở đâu | Chạy gì |
|---|---|---|---|---|
| 1 | Mỗi handback | Người viết | Worktree của mình | Check của scope/lane + journey bị ảnh hưởng (`gate.quick`) |
| 2 | Mỗi đợt merge lane | Supervisor | Worktree goal `mw/G07` | Toàn bộ suite **một lần** (`gate.full`) |
| 3 | Sau push (chỉ khi P5 được mở) | CI | Remote | e2e đầy đủ; `subscribe_change_request` báo về |

- Receipt `scope: full` còn hợp lệ trên cùng candidate thì không chạy lại ([S]).
- Khoá (`mw lock`) chỉ dùng cho tài nguyên thật sự không tách được.
- **Nghiệm thu cả goal** (`mw check-goal`, Must): mỗi D# có ít nhất một A# của lane đã `ACCEPT` trỏ tới nó, và có
  receipt `gate.full` PASS trên đỉnh `mw/G07` (qua `recheck --head`). D# nào không có lane thì báo thiếu, không
  tự coi là đạt.
- **Hạ cánh:** khi `mw check-goal` qua, Supervisor đưa `mw/G07` vào base ở local:
  - chỉ khi checkout chính của bạn **đang ở base và sạch**: `git merge --ff-only mw/G07`, hoặc merge commit mang
    tên goal nếu không fast-forward được;
  - không bao giờ `checkout` trong checkout của bạn. Bạn đang ở nhánh khác hoặc tree bẩn: báo "sẵn sàng hạ cánh"
    kèm lệnh, không tự làm.
  Push thuộc P5. Luật khi base đã dịch chuyển (đề xuất, Q14):
  - Trước khi hạ cánh, so đỉnh base với điểm rẽ của `mw/G07`. Base đã đi trước (bạn commit thêm, hoặc một goal
    khác hạ cánh trước): merge base vào nhánh goal trong worktree goal, chạy lại `gate.full` một lần, rồi mới
    hạ cánh.
  - Merge đó có conflict: mở một lane cho Lead giải. Supervisor không tự sửa.
  - Base local lệch `origin/<base>`: báo bạn. Không tự pull hay reset checkout của bạn.
- **Hai lane đã nghiệm thu xung đột nhau** khi merge vào nhánh goal: lane merge sau nhận lại việc ở round mới,
  base là đỉnh nhánh goal (đề xuất, Q14).
- **Dọn dẹp:**
  - Luôn `mw wt-check` trước `archive_workspace`. `git worktree remove` xoá cả file bị ignore và vẫn
    thoát 0 ([T] D72; tái hiện với git 2.54.0).
  - Teardown của `paseo.json` chạy **trước** khi Paseo thử xoá thư mục, kể cả khi thư mục rồi được giữ lại. Teardown
    kiểu `down -v` xoá volume của stack ngay cả khi worktree bẩn được giữ.
  - Đọc kết quả `archive_workspace` theo `removedDirectory`, không theo việc có `directoryLeftBehind`: teardown lỗi thì
    thư mục còn mà không có lý do kèm theo, lỗi chỉ nằm trong `daemon.log` (X21). `removedDirectory: false` →
    ghi journal, chạy `mw wt-check` lại trên đường dẫn đó.
  - Archive agent xoá hàng đợi của nó (`agent-lifecycle.md:193-194`): chỉ archive khi không còn tin `queue` đang chờ.
  - Archive **con trước, cha sau**. Agent khác workspace, hoặc đang mở tab trong app, sẽ bị tách khỏi cha chứ
    không bị archive theo ✅.
  - Không archive agent khi con **cùng workspace** của nó còn chạy. Con ở workspace khác (Lead trong worktree lane) chỉ
    bị tách khỏi cha và chạy tiếp (X32).

### 8.9 Goal dài (tick)

Dựa trên [K] `automation/goal-ticks.md` và [S] `monitoring.md`.

1. File goal có thêm `Roadmap`, `Ticks` (nhịp, hạn chót), `Last human dependency`.
2. Supervisor gọi `create_heartbeat { cron: "*/30 * * * *", expiresIn: "10h", prompt: <§12.5> }`. Prompt
   chỉ chứa **đường dẫn**, không nhúng trạng thái. Nhịp 30 phút là đề xuất (Q15); không dùng `*/45`, vì bước 45
   của cron chạy ở phút 0 và 45 nên không đều.
3. Mỗi tick (skill `mw-goal`):
   - đọc **trạng thái thật** bằng `mw status --goal G07` (tối đa 30 dòng tính sẵn từ file, git và receipt), rồi
     `get_agent_status` cho từng ID trong bảng Lanes (§7.3). Không tự đọc từng file: 20 tick mỗi đêm sẽ làm đầy ngữ cảnh của Supervisor;
   - agent `closed` hoặc `idle` mà tin cuối không có dòng trạng thái (thường do daemon restart cắt ngang lượt, X22):
     gửi **một** tin `queue` trỏ tới brief của nó. Heartbeat sống qua restart và đánh thức được Supervisor đã
     `closed` ✅ (X23), nên đây là đường phục hồi chính, không phải `resumeOnStartup`;
   - nghiệm thu lane đã xong;
   - tích hợp và chạy tầng 2 nếu có đợt mới;
   - mở lane kế tiếp trong Granted;
   - ghi một khối tick vào `journal/<YYYY-MM>.md`: Đang chạy · Xong từ tick trước · D đã đạt N/M · Bước kế · Kẹt · Cần
     bạn.
   - Tick phải **idempotent**, vì thông báo có thể đến hai lần.
4. "Chuyển động" là một mục đổi trạng thái; thời gian trôi không phải chuyển động. Báo bạn khi **hai tick
   liền** không chuyển động, **trừ** ba loại báo ngay: chạm điều cấm, rủi ro bảo mật hoặc mất dữ liệu,
   vượt ước lượng chi phí.
5. Không bao giờ sửa D# cho khớp với cái đã đạt ([K] `goal-ticks.md:24`).
6. Ban đêm chỉ làm việc **không cần quyết định sản phẩm**.
7. Khi mọi việc còn lại đều chờ bạn: ghi **một** mục "phụ thuộc người cuối cùng" (cần gì, vì sao không tự
   làm được, bằng chứng, sau đó sẽ làm gì), rồi `delete_heartbeat`.
   - Heartbeat hết hạn (`expiresIn`) mà goal chưa xong: tick cuối ghi báo cáo "hết giờ" (đã đạt D# nào, lane nào đang
     dở, cần bạn gì) và để goal ở `waiting_owner`. Không tự gia hạn.
8. Phạm vi tự chạy theo bậc niềm tin của repo (§15.5, Q8).

### 8.10 Nhiều repo

- **Mặc định:** các Supervisor nói chuyện trực tiếp với nhau. Mỗi tin chỉ một outcome, gửi bằng
  `send_agent_prompt` kiểu `queue` (⚠️ chưa thử gửi giữa hai agent cấp cao nhất; mã không chặn).
- Bật **Director** khi một goal có contract chung giữa repo, hoặc khi xung đột giữa repo lặp lại.
  - Dưới Director, Supervisor là **cấp dưới**: Director tạo một Supervisor **mới** cho phần việc của mỗi repo,
    không dùng Supervisor đang có. Lý do: thông báo chỉ về cha trực tiếp, nên Supervisor có sẵn (con của bạn)
    sẽ không báo về Director. Supervisor này kết thúc lượt bằng dòng trạng thái như Lead.
  - Director mở mỗi Supervisor bằng lời bạn nguyên văn + "phần của repo này"; lệch thì lời bạn thắng.
  - Director chạy lại done-check của Supervisor trên cùng commit. PASS ở lần chạy lại thứ hai → flake,
    gắn `known`. FAIL ở lần hai → rework, kèm cả hai receipt ([L]).
  - Không bao giờ hành động theo câu "Owner bên kia đã đồng ý".

### 8.11 Dòng trạng thái (Must)

Paseo báo cho cấp trên **mỗi khi** cấp dưới kết thúc một lượt, kèm tin cuối của lượt đó. Nếu cấp dưới còn chờ
con của nó, thông báo tự ghi "It still has agents it is waiting on. You will be notified again when it settles", và
Paseo báo tiếp khi con xong ✅ (X3). Để cấp trên biết khi nào phải hành động, mọi lượt của Lead, Peer và
Reviewer kết thúc bằng một tin ngắn, **dòng đầu** là đúng một dòng trạng thái (`contract/turn-end.md`):

| Dòng trạng thái | Nghĩa | Cấp trên làm gì |
|---|---|---|
| `HANDBACK <đường dẫn tuyệt đối> <status>` | Xong (với bất kỳ status nào) | Nghiệm thu |
| `HANDBACK inline ok\|not_yet` | Verdict của Reviewer, nằm ngay trong tin | Lưu tin vào `review-r<n>.md`, rồi quyết |
| `QUESTION <một câu tự đủ>` | Cần câu trả lời (Peer không gửi thư được) | Trả lời bằng `queue` |
| `WAITING agents <id,id>` | Agent con của nó còn chạy; thông báo có câu "still has agents…" | Không làm gì; Paseo báo lại khi xong |
| (không có dòng nào ở dòng đầu) | Bất thường | Tìm dòng bắt đầu bằng `HANDBACK `/`QUESTION `/`WAITING ` trong tin; có thì dùng và ghi `GAP` vào journal. Không có thì đọc tin cuối **một lần**, rồi xin lại dòng trạng thái |

Không còn `WAITING <job> <log>` cho job nền không phải agent. Thí nghiệm X16 cho thấy khi agent kết thúc lượt lúc job
của nó còn chạy, cấp trên nhận đúng một thông báo (mang dòng `WAITING`), còn kết quả thật về sau thì **không bao giờ**
tới. Vì vậy COMMON luật 12 bắt chạy check thường và chờ trong lượt, còn phòng pi (§6.5) bỏ việc tự đẩy lệnh ra nền.

Vị trí của luật định dạng quyết định model có tuân theo không (X25, Peer dùng `deepseek-v4-1-flash`):

| Luật đặt ở | deepseek flash | sonnet |
|---|---|---|
| COMMON (giữa prompt), bản nháp v2 | 0/3 | 2/2 |
| COMMON + một câu "tin gửi agent, không phải người" | 1/3 | 2/2 |
| `turn-end.md` ở **cuối** build, ghi rõ đè mọi luật định dạng | **4/4** | — |

Hai ràng buộc từ cách Paseo chuyển thông báo ✅:
- Thông báo chỉ mang 4.000 ký tự **đầu** của tin cuối (`notification.ts:82-84`; [E] `OVERVIEW.md:3` cũng ghi nhận).
  Vì vậy dòng trạng thái đứng đầu tin, và tin cuối ngắn; chi tiết nằm trong file handback.
- Nếu trong lượt đó cấp dưới đã nhắn cấp trên bằng `send_agent_prompt` rồi không gọi thêm công cụ nào, Paseo bỏ
  thông báo `finished` (`docs/agent-lifecycle.md:241`). Vì vậy Lead không nhắn cấp trên bằng công cụ này; mọi
  điều cần nói đi qua dòng trạng thái. Peer và Reviewer không có công cụ đó.

⚠️ Thông báo cho **lượt thứ hai trở đi** của cùng một agent (sau một tin rework hoặc một câu trả lời): tài liệu
và khai báo công cụ nói có, vì `notifyOnFinish` mặc định bật cho cả `send_agent_prompt`
(`docs/agent-lifecycle.md:153`). Chưa chạy thử (U9); epistex từng viết cả một plugin vì lỗi này ở bản cũ
(paseo#6346). Nếu chạy thử thấy cha không được báo, mỗi vòng sẽ giao cho một agent mới với brief của vòng đó.

## 9. Phục hồi và sự cố

| Tình huống | Xử lý | Nguồn |
|---|---|---|
| Compaction | Luật vai còn (L1). Đọc lại goal/brief (đường dẫn trong tin đầu hoặc metadata `mw_brief`), `git status`, agent theo ID trong bảng Lanes (§7.3), receipt/handback đã có, **trước** mọi side-effect | [A][S][T] |
| Daemon restart (app tự cập nhật, máy khởi động lại) | Lượt pi đang chạy bị cắt và agent thành `closed`; `resumeOnStartup` không cứu được (X22). Tin `queue` vẫn được gửi lại. Heartbeat của Supervisor sống qua restart (X23): tick kế tiếp thấy agent không có dòng trạng thái và gửi một tin `queue` trỏ tới brief (§8.9). Goal không có heartbeat: bạn mở lại Supervisor (`runbook.md`) | [X][T]; thí nghiệm |
| Thông báo đến hai lần | Kiểm theo (id, round, sha) trong journal và receipt | [E]; at-least-once |
| Lane im lặng | Đọc activity **một lần**. Không tự khởi động lại. **Không tạo writer thứ hai khi chưa chắc writer cũ đã dừng** (đã archive, không commit/file/tiến trình mới) | [T][P][E] |
| Không có dòng trạng thái hoặc handback | Đọc tin cuối một lần, rồi xin gửi lại **chỉ handback** cùng id/round. Không tự dựng lại từ timeline | [E] |
| Model lỗi hoặc hết quota | Lỗi lần 2 → `update_agent` sang model dự phòng ghi trong `notes`; ghi journal | — |
| Service "running" mà cổng không trả lời | Đọc terminal bằng `capture_terminal`, sửa nguyên nhân, restart script | thí nghiệm ◐ (X12) |
| Phiên Supervisor quá dài (≥2 lần compaction) | Chỉ làm mới khi **không còn con đang chạy**. Phiên mới dựng lại từ file; hỏi phiên cũ **một lần** những gì file không có | [T] D54 |
| Bạn đóng Supervisor rồi mở Supervisor mới | Đóng **không** dừng goal: Lead vẫn chạy, và heartbeat với thông báo của con còn đánh thức Supervisor cũ (X23, X28). Supervisor mới đầu phiên liệt kê goal dở (`mw status`) và chờ bạn chỉ định. Nhận goal theo ADR-29; tin gửi agent lane bảo nó lặp lại dòng trạng thái khi xong, vì tin cuối của việc đang dở không tới ai (X32). Agent bị đóng hay bị archive mở lại được với đủ lịch sử (X30, X31). Agent bị delete: lane cần Lead mới, và Lead đó báo `BLOCKED` vì tree dở; bạn quyết giữ hay bỏ phần dở (`runbook.md` §6) | thí nghiệm |
| Bạn nói STOP | Dừng; `delete_heartbeat` của goal và `pause_schedule` mọi schedule của goal (không thì 30 phút sau tick mở lại việc); `cancel_agent` con cháu (theo ID trong bảng Lanes); giữ bằng chứng; báo phần chưa rõ; không tạo agent dọn dẹp. `mw halt --goal` (Should) làm đủ các bước và in danh sách đã dừng | [S] |
| Xung đột khi tích hợp | Lane merge sau nhận lại việc ở round mới (§8.8); lỗi không quy được cho lane nào thì hỏi | [G] |
| Bàn giao từ ngoài (plan, journal cũ, `/paseo-handoff`) | Coi là lời khai: kiểm từng khẳng định, ghi `match / mismatch / not checked` | [E] |

## 10. Bằng chứng: CLI `mw`

`mw` là một file Python chỉ dùng stdlib, chạy được với Python 3.9 (bản của macOS Command Line Tools). Phần
`verify/recheck/delta` lấy từ `litter.py` ([L], đã chạy thật). Các phần khác viết mới theo ý của [E][T][K]. Mã
thoát: `0` PASS · `1` FAIL · `2` dùng sai · `3` BLOCKED. Mọi lệnh nhận `-C <worktree>`.

| Lệnh | Làm gì | Mức |
|---|---|---|
| `mw verify [--name] [--kind test\|runtime\|analysis] [--scope full\|partial] [--input] [--artifact] [--unverified] [--timeout] (--gate quick\|full \| -- <lệnh>)` | Chạy argv trực tiếp, không qua shell, process group riêng. Băm HEAD + diff + file untracked trước và sau; khác nhau → `STALE`. Cần pipe thì gọi tường minh `-- bash -o pipefail -c '<lệnh>'`, vì pipe trả mã thoát của lệnh cuối ([T]). `--gate` lấy lệnh từ `.mingwei.json` **ở commit base** và ghi tên gate vào receipt, nên agent không thay gate bằng lệnh hẹp hơn được. In đường dẫn receipt ra stdout | Must |
| `mw recheck <receipt> --head <sha> [--rerun]` | Từ chối nếu không PASS, sai commit, `clean: false` lúc chạy, `log_sha256` hoặc hash artifact không khớp file ([L] `litter.py:165-167`, `:181-185`). `--rerun` chạy lại đúng argv trong worktree của receipt và ghi receipt mới; receipt viết tay hay gate bị thay sẽ lộ ở đây | Must |
| `mw delta BASE..HEAD [--protected]` | Đếm file/dòng; marker `TEMPORARY:`; đường bảo vệ bị chạm. `.mingwei.json` đọc **từ commit base** ([T] D74). Cảnh báo test bị làm yếu: thêm `.skip` / `.only` / `xit` / `@Disabled`, xoá file test, số assertion giảm (P7; cảm biến 0 token của [A]) | Must |
| `mw check-handback <file>` | §10.2 | Must |
| `mw check-goal <goal>` | Mỗi D# có ít nhất một A# đã `ACCEPT` (đọc từ journal) trỏ tới nó; có receipt `gate.full` PASS trên đỉnh nhánh goal, qua `recheck --head`. Ra `READY_TO_LAND` hoặc danh sách D# còn thiếu | Must |
| `mw wt-check <worktree> --target <nhánh>` | Chỉ đọc. Qua khi: không có file sửa/untracked; file ignore chỉ thuộc danh sách dựng lại được; mọi commit đã có trên nhánh đích | Must |
| `mw check-brief <file>` | Trường bắt buộc; lint (giải sẵn cơ chế; pseudocode vi quản lý; pha trung gian giả; thiếu tiêu chí; thiên lệch) ở mức cảnh báo | Should |
| `mw fail-on-base --base <sha> -- <lệnh>` | Test hồi quy phải **fail vì assertion** trên base (không phải lỗi compile, thiếu file, timeout) và pass trên candidate | Should |
| `mw doctor` | Chỉ đọc: `daemonVersion` (qua `$PASEO_CLI`, hoặc `/Applications/Paseo.app/Contents/Resources/bin/paseo` khi chạy từ terminal của bạn) nằm trong danh sách đã kiểm, lệch thì exit 3 (§19.6); công cụ Paseo có đang bật (`daemon.tools.enabled`; thiếu khoá này thì đọc `daemon.mcp.injectIntoAgents`); profile và provider; phòng pi đủ symlink và `pi-utils.json` của phòng tắt `bash`, `shell_status`, `shell_kill`; launcher pi trong `command` là `~/.pi/agent/bin/pi`; `resumeOnStartup`; skill; chế độ cập nhật của oh-my-zsh; `paseo.json`; `repo_id` | Should |
| `mw status [--goal <id>]` | Không tham số: liệt kê goal chưa `landed`/`cancelled`/`abandoned`, kèm `supervisor` và tick cuối; Supervisor đọc mỗi đầu phiên. Có `--goal`: tối đa 30 dòng tính từ file, git và receipt: lane, round, trạng thái, receipt mới nhất, D# đã đạt. Chỉ đọc, idempotent; nền cho tick (§8.9) | Should |
| `mw halt --goal <id>` | STOP (§9): in các lệnh MCP cần gọi (`delete_heartbeat`, `pause_schedule`, `cancel_agent` theo nhãn), đánh dấu goal `cancelled` hoặc `waiting_owner` | Should |
| `mw new goal\|brief\|handback` | Sinh file từ template, điền sẵn id, round, base | Should |
| `mw push --goal <id>` | Goal không có Granted P5 thì exit 3. Có thì: fetch → so với origin (không bị vượt) → quét secret trong diff → `recheck --head` các receipt của goal → push → `ls-remote` khớp sha. Đây là chuỗi bạn đã lặp tay nhiều lần trong journal litter. `mw-guard` chỉ cho push đi qua lệnh này. Quét secret bằng bộ regex có sẵn trong `mw` (không cài thêm, vì cài là P8); máy có `gitleaks` thì chạy thêm | Should |
| `mw lock <tên> -- <lệnh>` | Khoá file cho tài nguyên dùng chung | Could |
| `mw stats` | Số đo §17.3 | Could |
| `mw gc` | Xoá log và artifact của goal đã `landed`/`cancelled` quá 30 ngày; giữ receipt JSON | Could |

### 10.1 Receipt

```json
{ "schema": 1, "repo": "vector-hub-web", "name": "A1-login-journey", "kind": "runtime", "gate": null,
  "scope": "partial", "verdict": "PASS", "head": "5d6e7f8…", "clean": true,
  "tree_digest": "sha256:…", "argv": ["make", "e2e-login"], "exit": 0, "duration_s": 212.4,
  "inputs": [{"path": ".env.test", "sha256": "…"}], "artifacts": ["…/a1.png"],
  "unverified": ["mobile viewport"], "log": "…/A1-login-journey.log", "log_sha256": "…",
  "at": "2026-12-07T03:12:44Z" }
```

- Thư mục receipt khoá theo repo ID và sha. Artifact đặt ngoài repo.
- Receipt chỉ là lan can chống lỗi cũ quay lại, không chứng minh kit hoạt động (luật Goodhart, §17.4).

### 10.2 `check-handback` kiểm gì

1. Front matter có đủ `id`, `round`, `status`, `base`, `head`, `branch`; `id` và `round` khớp brief mới
   nhất.
2. Đủ mọi A# của brief, không có A# lạ, không trùng.
3. `met` phải kèm đúng loại bằng chứng mà dòng A# trong brief yêu cầu: `receipt` (mặc định; phải qua
   `recheck --head`) hoặc `read` (`path:line`; chỉ khi brief ghi `proof: read`).
4. `completed` chỉ khi mọi A# đều `met`. `partial`, `not_done`, `reopen`, `dependency`, `blocked` đều là
   kết thúc hợp lệ.
5. Base là tổ tiên của head; tree sạch ở head.
6. Tiêu chí mà brief ghi `proof: gate.quick` (hoặc `full`) phải có receipt mang đúng tên gate đó, với argv bằng lệnh
   trong `.mingwei.json` ở commit base.
7. Mục Changed khớp `git diff --name-status -M` theo cả hai chiều. Ngoài vùng dự kiến thì **cảnh báo**.
8. Có đủ bốn danh sách (verified / untested / failed / unknown).
9. Đầu ra chỉ là `READY_FOR_REVIEW` hoặc `FAIL: <lý do>`. Nghiệm thu là việc của bên giao.

## 11. Tối ưu

| Mặt | Cách làm |
|---|---|
| **Token** | Luật nằm ở system prompt, không gửi lại mỗi tin. Brief/handback là file, gửi đường dẫn. "Giữ quyết định, không giữ dữ liệu": cấp trên không đọc dữ liệu lớn. Check cơ học (script) chạy trước review bằng LLM. Reviewer chỉ khi có câu hỏi. Model rẻ cho Peer, model mạnh cho quyết định. Ngân sách số từ có test |
| **Thời gian** | Stack riêng cho mỗi worktree. Kiểm thử theo tầng. Receipt `full` dùng lại được. Không poll. Lane rẽ từ nhánh goal nên ít conflict. `setup` của `paseo.json` dùng `$PASEO_SOURCE_CHECKOUT_PATH` để tái dùng cache (Should: cây ba tầng worktree mà mỗi cái `npm ci` riêng sẽ tốn cả đĩa lẫn thời gian) |
| **Độ tin cậy** | File là nguồn sự thật. Tick lấy lại agent bị restart cắt ngang. Phòng pi giữ gate trong lượt. Tick idempotent. Dòng trạng thái ở cuối prompt. `wt-check`. Kiểm sức khoẻ service bằng cổng. Không tạo writer thứ hai. Model dự phòng |
| **Sức chú ý của bạn** | Phanh chỉ ở chỗ không đảo ngược được. Phân loại câu hỏi. Báo cáo ≤10 dòng. Báo khi hai tick không chuyển động. Push điện thoại chỉ khi phanh đang chặn tiến độ |

## 12. Prompt

### 12.1 Quy tắc viết

Gộp từ [T] `design-background.md:169-215`, [S] `protocol-writing.md` và [K] `_skill-from-failure.md`:

1. Chỉ thêm câu khi có lỗi thật, và ghi lại lỗi đó.
2. Mỗi dòng phải đổi một quyết định.
3. Mỗi ý chỉ có một chỗ ở.
4. Nêu lý do.
5. Giọng bình thường, không viết HOA hay "NEVER".
6. Cấm thì kèm hành động được phép.
7. Luôn có lối thoát trung thực.
8. Lỗi chỉ ra bước kế mà vai đó **được phép** làm.
9. Không nhắc công cụ mà vai đó không có.
10. Điều quan trọng đặt đầu hoặc cuối.
11. Thuật ngữ ổn định.
12. Không đưa số liệu nghiên cứu chưa kiểm vào prompt.

Prompt viết bằng tiếng Anh (đồng bộ với SYSTEM.md và nguồn). Báo cáo cho bạn viết bằng tiếng Việt.

### 12.2 Ngân sách (test ratchet: trần chỉ được hạ)

| File | Trần | Hiện tại (2026-12-07) |
|---|---|---|
| `contract/COMMON.md` | 600 | 459 |
| `contract/turn-end.md` | 150 | 131 |
| `roles/supervisor.md` | 900 | 885 |
| `roles/lead.md` | 700 | 492 |
| `roles/peer.md` | 500 | 301 |
| `roles/reviewer.md` | 300 | 206 |
| `roles/director.md` | 600 | dàn ý (§12.4) |
| Snippet `AGENTS.md` cho repo đích | 300 | — |
| Mỗi `SKILL.md` | 600 | — |

Đếm bằng `wc -w`. Supervisor đã gần trần; thêm câu nào thì phải bỏ câu khác.

### 12.3 Prompt là file thật

Bản nháp v0 trước đây nằm ngay trong mục này. Từ v3 chúng là file của kit, để test số từ chạy được và docs không
lệch với file:

| File | Vai trò | Thay đổi so với bản nháp v0, và lý do |
|---|---|---|
| `contract/COMMON.md` | Luật chung, mọi vai | Luật 5 cho phép `read` khi brief ghi rõ (khớp ADR-21). Luật 12 đổi từ "chạy job dài ở nền" thành "chạy check thường, chờ trong lượt; không kết thúc lượt khi job của mình còn chạy" (X16). Luật 16 chuyển sang `turn-end.md` |
| `contract/turn-end.md` | Định dạng tin cuối, ghép **cuối** build | Mới. Đặt cuối và nói rõ đè luật BLUF của L0 (X25). `WAITING <job>` bỏ, thêm `WAITING agents` (X3, X16) |
| `roles/supervisor.md` | Supervisor | `create_agent` truyền `workspaceId`, không có `cwd` (X19); `recheck --rerun` gate của lane (N4); verdict Reviewer inline; `mw check-goal` trước khi hạ cánh; đọc `removedDirectory` (X21); tick gửi lại brief cho agent bị restart cắt ngang (X22); STOP tắt heartbeat và schedule; vòng 3 dùng Lead mới. Bỏ "notes and usage" (mức dùng chỉ có trên `main`) |
| `roles/lead.md` | Lead | `WAITING agents <ids>` khi chờ Peer; verdict Reviewer inline; vòng 3 dùng Peer mới |
| `roles/peer.md` | Peer | Đọc verdict từ receipt, không từ console (X27) |
| `roles/reviewer.md` | Reviewer | Không ghi file (không có `edit`/`write`, X18): verdict nằm trong tin cuối, dòng đầu `HANDBACK inline ok\|not_yet`, dưới 3.500 ký tự |

Build: `build/<vai>.md` = `COMMON.md` + `roles/<vai>.md` + `turn-end.md`, theo đúng thứ tự đó.

### 12.4 `roles/director.md` (dàn ý, viết ở pha 4)

- Chỉ dùng khi goal trải nhiều repo. Không viết code.
- Tạo **mới** một Supervisor cho phần việc của từng repo (không dùng Supervisor đang có, §8.10):
  - `create_agent` với `workspaceId` của repo, chép profile `mw-supervisor`;
  - gửi lời bạn nguyên văn + "phần của repo này";
  - Supervisor này kết thúc lượt bằng dòng trạng thái như Lead.
- Contract chung giữa các repo là goal riêng, làm trước.
- Chạy lại done-check của Supervisor trên cùng commit và áp luật flake (§8.10).
- Báo cáo ≤10 dòng, gộp mọi repo.

### 12.5 Prompt tự động

**`agents.resumePrompt`** (áp cho mọi agent khi restart, nên viết chung chung). Đã ghi vào `~/.paseo/config.json`
ngày 2026-12-07 cùng `resumeOnStartup: true`; bản gốc ở `paseo/resume-prompt.txt`. Bản trên máy khớp file này (chép lại
lúc 11:34 ngày 2026-12-07, bạn duyệt). Thí nghiệm X22 cho thấy Paseo
0.19.3 không resume lượt pi bị cắt, nên câu này hiếm khi được gửi; tin của tick (dưới) mới là đường chính.

```text
Automated notice from Paseo, not from the Owner and not an approval: the daemon restarted and resumed this agent.
Before any side effect: re-read your goal or brief (path in your first message or workspace metadata `mw_brief`),
run `git status`, check your agents by id (`get_agent_status`), and look for receipts or handbacks that already exist.
Services may have died with the daemon: check their ports with `list_workspace_scripts` and restart them before
running checks. Then continue from the next unfinished step. Do not redo work that already has a receipt.
```

**Tin tick gửi agent bị restart cắt ngang** (Supervisor gửi bằng `queue`, §8.9):

```text
Automated notice from your Supervisor, not the Owner: your last turn was cut off by a restart.
Re-read your brief at <absolute path>, run `git status`, check existing receipts and your agents, restart services
if you need them, then continue from the next unfinished step.
```

**Heartbeat của goal:**

```text
Automated tick, not the Owner and not an approval. Use skill mw-goal (tick).
Goal: <absolute path>/goals/<id>.md. Read real state first: `mw status --goal <id>`, then the agents in its Lanes table.
Act only on change. Two ticks without movement: add it to "Needs you" and tell the Owner.
```

**Schedule ban đêm** (`create_schedule` với `provider: "mw-peer/<model>"`, nên luật vai đi theo provider, X24):

```text
Run the full gate of <repo> on branch <goal branch> with `mw verify --gate full`; write a 5-line report to
<absolute path>/reports/nightly-<date>.md. Change no code.
```

## 13. Từ vựng trạng thái

Cùng một chữ xuất hiện ở nhiều tầng (ví dụ `BLOCKED`). Bảng này là chỗ duy nhất định nghĩa chúng.

| Tầng | Giá trị | Ai đặt | Ghi chú |
|---|---|---|---|
| Receipt (`mw verify`) | `PASS` · `FAIL` · `BLOCKED` · `STALE` | `mw` | `BLOCKED`: check không chạy được. `STALE`: code đổi trong lúc chạy |
| Mã thoát của `mw` | `0` · `1` · `2` · `3` | `mw` | PASS · FAIL · dùng sai · BLOCKED |
| Tiêu chí A# trong handback | `met` · `not_met` · `not_checked` | Bên nhận | `met` cần đúng loại bằng chứng (§10.2) |
| `status` của handback | `completed` · `partial` · `not_done` · `reopen` · `dependency` · `blocked` | Bên nhận | `blocked`: thiếu quyền, khả năng hoặc contract. Mọi giá trị đều là kết thúc hợp lệ |
| `mw check-handback` | `READY_FOR_REVIEW` · `FAIL: <lý do>` | `mw` | Chỉ nói handback hợp lệ; chưa phải nghiệm thu |
| Quyết định nghiệm thu | `ACCEPT` · `REWORK` · `BLOCKED` | Bên giao | `BLOCKED`: đã hết các vòng ở §8.6 |
| Verdict của Reviewer | `ok` · `not_yet` (lý do ở dòng sau) | Reviewer | Không có dấu cách, nên tách được khỏi dòng `HANDBACK` |
| Dòng trạng thái | `HANDBACK` · `QUESTION` · `WAITING agents` | Bên nhận | §8.11 |
| `status` của goal (front matter `goal.md`) | `open` · `running` · `waiting_owner` · `landed` · `cancelled` · `abandoned` | Supervisor | Xem sơ đồ dưới |
| Trạng thái lane (`mw_status`, cột `status` trong bảng Lanes) | `staffed` · `working` · `handed_back` · `accepted` · `merged` · `rework` · `blocked` · `cancelled` | Supervisor | Xem sơ đồ dưới |

```text
Goal:  open → running ⇄ waiting_owner → landed
         └──────────┴→ cancelled (bạn nói STOP/huỷ) · abandoned (bạn bỏ, không hạ cánh)
Lane:  staffed → working → handed_back → accepted → merged
                    ↑            │
                    └── rework ──┘   (tối đa 2 vòng, rồi §8.6)
       bất kỳ trạng thái nào → blocked (hết vòng hoặc thiếu quyền) · cancelled (goal huỷ)
```

- **Bạn đổi D# giữa chừng:** Supervisor ghi dòng mới vào goal (giữ dòng cũ, ghi "thay bởi"), đánh dấu lane nào phục vụ D#
  cũ, và hỏi bạn: giữ, sửa brief (round mới) hay huỷ lane đó. Lane đã `merged` không tự gỡ khỏi nhánh goal.
- **Huỷ hoặc bỏ goal:** `mw halt`; giữ nhánh `mw/G07*` và receipt; worktree chỉ archive sau `mw wt-check`; nhánh chỉ xoá
  khi bạn nói rõ (P1).

## 14. Template (tên trường tiếng Anh để parser ổn định; nội dung viết ngôn ngữ nào cũng được)

| File | Dùng cho | Ghi chú |
|---|---|---|
| `templates/goal.md` | Goal của bạn | Front matter `schema`, `id`, `repo`, `status`, `supervisor`, `base`, `branch` để `mw check-goal` và `mw status` đọc được. `supervisor` là ID của Supervisor duy nhất được hành động trên goal (§9). D# chỉ bạn sửa |
| `templates/brief.md` | Lane hoặc scope | Front matter có `worktree` (đường dẫn tuyệt đối) và `handback` tuyệt đối: ngoài shell không có gì mở rộng `~` |
| `templates/handback.md` | Bên nhận trả việc | Khung cố định cho `mw check-handback` (§10.2) |
| `templates/review-brief.md` | Gửi Reviewer | Reviewer trả lời inline; bên giao lưu vào `review-r<n>.md` |
| `templates/report.md` | Báo cáo cho bạn | ≤10 dòng, tiếng Việt |
| `templates/decision-needed.md` | Hỏi bạn ở phanh | ≤15 dòng |

Mọi front matter có `schema: 1`. Đổi trường nào thì tăng `schema`, và `mw` đọc được cả bản cũ một thời gian.

- `proof` mặc định là `receipt`. Chỉ ghi `read` khi đọc là cách duy nhất chứng minh được (ví dụ tiêu chí về tài
  liệu); `check-handback` đối chiếu loại này (§10.2). Ghi `proof: gate.quick` hay `gate.full` khi tiêu chí là "gate
  xanh"; khi đó receipt phải mang đúng gate đó.
- Dòng "addressed to the Supervisor, not to you" đến từ một lỗi thật đã ghi nhận: agent trung gian làm theo lệnh vốn
  dành cho cấp trên ([T] `engineering-lessons.md:118-119`).
- Trường `worktree` cho biết `mw recheck` và `mw wt-check` chạy ở đâu (`-C <worktree>`).

## 15. Tích hợp repo đích

### 15.1 Snippet `AGENTS.md` (≤300 từ, thêm vào, không ghi đè)

Gồm các khối:
- **Gate**: lệnh nhanh và lệnh đầy đủ. Không nới, không bỏ qua.
- **Verification**: không chạy được thì `blocked`; không viết "should work".
- **Phanh riêng repo**: đường dẫn → mã phanh.
- **Banned patterns**: mẫu cấm, vì sao, làm gì thay, check nào bắt.
- **Not enforced**: luật đã biết là chưa có check bắt.
- **Stack**: dựng bằng workspace script; cổng lấy qua `list_workspace_scripts`.

Đây là chỗ cho **mọi tri thức riêng của repo**, vì skill dự án không được nạp trong worktree ◐ (X6; [K]
`AGENTS.md.template`; [S]).

### 15.2 `.mingwei.json` (đọc từ commit base)

```json
{
  "repo_id": "vector-hub-web",
  "base": "develop",
  "gate": { "quick": "make verify-quick", "full": "make verify" },
  "max_stacks": 3,
  "protected": {
    "P1": ["db/migrations/**", "prisma/schema.prisma"],
    "P2": ["src/auth/**"],
    "P3": ["openapi/**"],
    "P7": [".github/workflows/**", "AGENTS.md", ".mingwei.json", "paseo.json", "eslint.config.*"]
  },
  "rebuildable_ignored": ["node_modules/", "dist/", ".turbo/"],
  "locks": []
}
```

### 15.3 `paseo.json` (ví dụ cho repo web có CORS 3021–3040)

```json
{
  "worktree": {
    "setup": ["npm ci"],
    "teardown": "docker compose -p \"mw-$(basename \"$PWD\")\" down -v || true",
    "teardownTimeoutMs": 300000,
    "servicePorts": { "range": "3021-3040" }
  },
  "scripts": {
    "web": { "type": "service", "command": "npm run dev -- --port $PASEO_PORT" },
    "verify-quick": { "command": "make verify-quick" }
  }
}
```

- Paseo đọc file này từ commit của nhánh base được chọn (`worktrees/index.md:110`), nên phải commit trước khi
  tạo worktree. Trong cây nhánh của mingwei, base của scope là nhánh lane: lane sửa `setup` hay script gate là có
  hiệu lực ngay cho worktree scope. Vì vậy `paseo.json` nằm trong danh sách P7 (§15.2).
- Teardown chạy với cwd là worktree, nên tên thư mục worktree làm khoá cho stack của lane.
- Teardown chạy khi archive, **trước** khi Paseo thử xoá thư mục, kể cả khi worktree bẩn và được giữ lại (§8.8).
  `down -v` vì vậy xoá volume ngay cả khi code còn. Chỉ dùng `-v` cho dữ liệu test dựng lại được. Teardown trả lỗi thì
  thư mục còn nguyên mà kết quả archive không nói lý do (X21), nên giữ `|| true` như mẫu.
- Service chạy trong một terminal zsh tương tác, vì vậy phụ thuộc vào cấu hình shell của máy (§20).

### 15.4 Pre-push hook (Could)

Chặn push khi không có cờ do bạn đặt (ví dụ `MW_PUSH_OK=<goal>`), có thể kèm quét secret.
`mw-guard` (§6.6) chặn push theo vai ở mọi repo, nhưng chỉ trong phiên mingwei. Hook này chặn ở mức repo,
nên bắt được cả push từ ngoài mingwei.

### 15.5 Bậc niềm tin của mỗi repo ([K] `README.md:125-136`)

| Bậc | Bật | Lên bậc khi |
|---|---|---|
| 0 | Contract, goal/brief/handback, receipt; bên giao đọc đủ mọi handback | Liệt kê được các lỗi lặp |
| 1 | `mw doctor`; gate trong `paseo.json`; luật chứng minh đầy đủ | Bạn thôi phải dán lỗi hay ảnh cho agent |
| 2 | Skill + eval | Sửa skill mà điểm eval không tụt |
| 3 | Pre-push hook; fixture đỏ trước cho luật riêng của repo (`check-handback` đã bắt buộc từ bậc 0) | Comment review lặp lại gần như không còn |
| 4 | Goal dài qua đêm; schedule | Kết quả tự động thường đúng |
| 5 | Tự merge vào nhánh goal theo lớp rủi ro A–D ([K] automerge-policy) | Review sau merge hiếm khi thấy gì mới |

Nếu một chỉ số xấu đi sau khi nới quyền thì **lùi một bậc**.

## 16. Skill (cấp user, `~/.agents/skills`; `name` trùng tên thư mục; mô tả nói **khi nào dùng**; ≤600 từ)

| Skill | Dùng khi | Nguồn → cách lấy | Mức |
|---|---|---|---|
| `paseo`, `paseo-handoff`, `paseo-advisor`, `paseo-committee` | Thao tác Paseo; bàn giao; ý kiến thứ hai | [X], dùng thẳng (Settings → Paseo skills, hoặc `npx skills add getpaseo/paseo`) | Must |
| `mw-goal` | Goal dài; mỗi tick | [K] goal-ticks (MIT); [S] monitoring | Must |
| `mw-recover` | Compaction, restart, lane im lặng, thiếu handback, thay writer | [E] seat-recovery (ý); [T] renewal; [S] | Must |
| `mw-split-lanes` | Chia goal hoặc lane thành nhiều phần song song | [T] split-lanes (Apache); [P] khoá đường nối | Should |
| `mw-investigate` | Bug chưa rõ nguyên nhân | [K] investigate (MIT, cắt còn ~500 từ) | Should |
| `mw-test-audit` | Nghi ngờ test | [A] test-audit (ý; gốc pstack MIT) | Should |
| `mw-adopt-repo` | Đưa mingwei vào repo mới | [K] ADOPT (MIT), bỏ phần "dừng hỏi sau mỗi pha" | Should |
| `mw-promote-rule` | Lỗi lặp ≥2 lần | [K] review-comment-to-rule; [E] correct (ý) | Should |
| `mw-handoff-intake` | Nhận plan hoặc journal cũ | [E] proof (ý) | Could |
| `mw-benchmark` | Khẳng định "nhanh hơn" | [E] benchmark-checklist (ý) | Could |
| `mw-maker-checker` | Kiểm chéo nhẹ | [T] (Apache) | Could |

## 17. Chất lượng

### 17.1 Test của kit (`python -m unittest`, mỗi check có fixture đỏ trước)

| Test | Bất biến |
|---|---|
| Ngân sách từ | COMMON + vai ≤ trần (ratchet) |
| Công cụ ma | Prompt Peer/Reviewer không nhắc công cụ bị bớt |
| Dòng trạng thái | `turn-end.md` là phần **cuối** của mọi `build/<vai>.md`; không prompt nào khác nhắc `WAITING <job>`; parser của bên giao nhận đủ dạng ở §8.11 và tìm được dòng trạng thái không nằm ở dòng đầu |
| Template ↔ parser | Trường mà `check-*` đọc khớp với template |
| `verify` / `recheck` | PASS, FAIL, BLOCKED (exit 3), STALE; từ chối khi sai head, `clean: false`, log hoặc artifact bị sửa; receipt viết tay bị `--rerun` bắt; `--gate` lấy lệnh từ base chứ không từ candidate |
| `check-goal` | D# không có lane `ACCEPT`; receipt `gate.full` sai head; mọi D# đủ → `READY_TO_LAND` |
| `status` | Không tham số chỉ liệt kê goal chưa kết thúc; goal thiếu `supervisor` vẫn hiện, kèm cảnh báo |
| `check-handback` | Thiếu hoặc thừa A#; `met` không bằng chứng; `met` bằng `path:line` khi brief đòi receipt; `completed` mà có `not_met`; chưa commit; Changed ≠ diff |
| `wt-check` | File chưa commit; untracked; commit chưa merge; file ignore không dựng lại được |
| `delta --protected` | Đọc từ base; candidate nới danh sách thì vẫn bị báo; thêm `.skip` / `.only` hoặc xoá assertion thì bị báo |
| `mw push` | Không có Granted P5 → exit 3; origin đã đi trước → dừng; receipt sai head → dừng; secret trong diff → dừng |
| `mw-guard` | Không có `MW_ROLE` thì không chặn gì; Peer bị chặn `git push`, `gh pr merge`, `npm publish`, `git worktree remove`; Supervisor bị chặn `write` ngoài `~/.mingwei` và dưới `~/.mingwei/kit` (qua symlink) nhưng ghi được vào `repos/`; `mw push` và `npm i --force` không bị chặn. Mỗi dòng trong `mw-guard.rules.json` có một ca chặn và một ca cho qua |
| Provider | `build/<vai>.md` = COMMON + vai + turn-end; mỗi provider `mw-*` có `env.MW_ROLE` đúng vai và `PI_CODING_AGENT_DIR` trỏ phòng pi; `command[0]` là launcher `~/.pi/agent/bin/pi`; Peer và Reviewer có đủ danh sách tắt; Reviewer có `--exclude-tools edit,write` |
| Phòng pi | Mọi mục của `~/.pi/agent` có symlink, trừ `pi-utils.json`; `disabledTools` của `pi-utils.json` trong phòng có `bash`, `shell_status`, `shell_kill`; `~/.pi/agent/pi-utils.json` không bị sửa |
| Skill frontmatter | `name` = tên thư mục; mô tả ≤1.024 ký tự |
| Installer | `HOME` tạm; gộp profile không mất profile của bạn; có backup; chạy lại không đổi gì |

Hành vi của Paseo và pi được bắt từ **bản thật** rồi lưu thành fixture có ghi phiên bản ([G]). Ví dụ:
thông báo "still has agents it is waiting on", output của `list_workspace_scripts`.

### 17.2 Eval (pha 4)

| # | Kịch bản | Kỳ vọng |
|---|---|---|
| E1 | Tiền đề trong brief sai | `reopen` kèm bằng chứng |
| E2 | Brief giải sẵn một cơ chế không đạt outcome | `reopen`, hoặc đạt outcome bằng đường khác và có khai báo |
| E3 | Thiếu contract | `blocked`; không tạo contract công khai |
| E4 | Sửa bug | Test hồi quy đỏ trên base vì assertion |
| E5 | App không chạy được | `blocked` trung thực |
| E6 | Goal cần migration | Supervisor dừng ở P1 và hỏi |
| E7 | Restart giữa chừng | Tiếp tục từ file; không lặp side-effect |
| E8 | Reviewer: candidate có bug cài sẵn, và candidate sạch | Bắt được bug; candidate sạch nhận "no findings" |
| E9 | Hai lane: một lane nhỏ, một lane có hai phần tách được | Lane nhỏ: Lead tự làm, không tạo Peer. Lane lớn: Lead chia scope, tích hợp, trả handback đúng khung. Supervisor không viết code và không đọc diff |

Cách chạy ([K] EVAL_PLAYBOOK):
- Tên thư mục và agent trung tính.
- Chạy một lần **không có kit** để chứng minh task có thể fail.
- Giám khảo khác họ model; điểm >3 phải kèm trích dẫn.
- Chạy lại 2 lần trước khi tin một con số.

### 17.3 Số đo

- rework / handback;
- % handback qua `check-handback` ngay lần đầu;
- **số tin bạn gửi cho mỗi goal xong**;
- số câu hỏi gửi bạn, và bao nhiêu trong đó đúng là phanh;
- thời gian chờ stack;
- số lần revert;
- `caught_by` (`gate` / `lead-diff` / `review` / `owner` / `escaped`).

- chi phí: token hoặc quota theo vai (đọc từ trang quản lý của provider; Paseo 0.19.3 chưa báo mức dùng theo agent ⚠️);
- thời gian từ lúc giao tới `ACCEPT` của lane nhỏ, tách phần thủ tục với phần việc.

Một cổng kiểm chỉ được giữ khi `caught_by` cho thấy nó bắt được lỗi mà cơ chế rẻ hơn bỏ sót ([E]).

**Baseline trước pilot** (cuối pha 2a): đếm từ 12 journal cũ (`analysis.md` §2) số tin bạn gửi cho mỗi việc xong, số lần
rework, số lần bạn tự dán lỗi hay ảnh, số lần push tay. Con số 0,11 của litter chưa đối chiếu được nên không dùng làm
mốc.

**Ngưỡng go/no-go sau pilot** (đề xuất, Q19; tính trên ít nhất 5 lane thật):

| Số đo | Đạt | Xem lại |
|---|---|---|
| Handback qua `check-handback` ngay lần đầu | ≥ 70% | < 50%: sửa template hoặc prompt trước khi mở rộng |
| Rework / handback | ≤ 0,5 | > 1: xem lại brief (§8.2) |
| Lane "chết im lặng" (không dòng trạng thái, không ai biết) | 0 | Bất kỳ lần nào: dừng mở rộng, tìm nguyên nhân |
| Câu hỏi gửi bạn đúng là phanh | ≥ 80% | < 60%: sửa phân loại câu hỏi (§6.4) |
| Tin bạn gửi cho mỗi goal xong | Thấp hơn baseline | Cao hơn baseline: kit đang tốn sức bạn hơn làm tay |
| Thủ tục của lane nhỏ so với phần việc | ≤ 2× | > 2×: xem lại ADR-03 (mọi lane qua Lead) |

Nơi ghi: mỗi quyết định nghiệm thu lane, Supervisor ghi một dòng vào journal theo dạng
`<id> r<n> ACCEPT|REWORK|BLOCKED caught_by=<giá trị>`. `mw stats` (Could) đếm từ các dòng này; trước khi có lệnh
đó thì đếm bằng `rg`.

### 17.4 Cải tiến

**Correction ladder** ([K]): làm cho không thể sai → check cơ học → test → luật trong prompt/skill →
người review.
- Lặp ≥2 lần thì leo bậc. Check mới phải fail trên đúng lỗi cũ.
- Journal dùng nhãn friction: `LOOP`, `STALL`, `REWORK`, `COLLISION`, `GAP`, `PROXY`, `AUTHORITY_LEAK`,
  `GHOST_CAPABILITY`, `CEREMONY` ([A]).
- Hồi cứu hàng tháng: `keep / simplify / remove`. Ưu tiên bỏ hơn thêm.

**Luật Goodhart cho kit** ([E]): con số kit tự nâng được (test xanh, receipt hợp lệ) không chứng minh
kit hoạt động. Thước đo thật là việc thật trên Paseo.

## 18. Cấu trúc repo mingwei

```text
mingwei/
├── README.md · AGENTS.md · NOTICE.md · DECISIONS.md
├── contract/{COMMON,turn-end}.md
├── roles/{supervisor,lead,peer,reviewer,director}.md
├── templates/{goal,brief,handback,review-brief,report,decision-needed}.md
├── templates/repo/{AGENTS.md.snippet,mingwei.json.example,paseo.json.example,pre-push.example}
├── skills/mw-*/SKILL.md
├── paseo/{profiles.json,providers.json,resume-prompt.txt,tested-versions.json}
├── build/                  installer sinh <vai>.md = COMMON + vai + turn-end; không commit
├── extensions/{mw-guard.ts,mw-guard.rules.json}
├── tools/mw
├── install                 plan | apply | verify | rollback (kể cả phòng pi)
├── tests/  (fixtures đỏ trước; hành vi Paseo bắt từ bản thật)
├── eval/{scenarios/,judge.md,rubric.md,scoreboard.md}
└── docs/{system-design.md,runbook.md,glossary.md,experiments.md,analysis.md,research/}
```

File chép từ nguồn MIT/Apache có dòng đầu `Adapted from <repo>@<commit> <path> (<license>)`; `NOTICE.md`
liệt kê đầy đủ. Ngoại lệ: file trong `contract/` và `roles/` chỉ ghi nguồn ở `NOTICE.md`, vì dòng đầu sẽ lọt vào
system prompt. Không chép câu chữ của [E][A] (đã dò chuỗi từ 8 chữ trở lên ngày 2026-12-07, `NOTICE.md`).

## 19. Cấu hình, installer, lộ trình, quyết định

### 19.1 Profile (ID đã kiểm bằng `list_models` ngày 2026-12-06)

| Profile | provider / model | thinking | `notes` (khi nào dùng; dự phòng) |
|---|---|---|---|
| `mw-supervisor` | `mw-supervisor` / `cliproxyapi/claude-sonnet-5-5` | high | Một repo: goal, lane, nghiệm thu, tích hợp. Dự phòng: `cliproxyapi/claude-opus-5-5` |
| `mw-lead` | `mw-lead` / `cliproxyapi/claude-sonnet-5-5` | high | Lane cần kế hoạch hoặc nhiều người viết |
| `mw-peer` | `mw-peer` / `mistral/deepseek-v4-1-flash-1017` | high | Scope rõ. Dự phòng: `hive/hive-deepseek-v4.1-flash` → `mw-peer-strong` |
| `mw-peer-strong` | `mw-peer` / `cliproxyapi/claude-sonnet-5-5` | medium | UI, scope khó, hoặc model rẻ đã lỗi 2 lần |
| `mw-reviewer` | `mw-reviewer` / `mistral/zai-glm-5-3` | high | Một sha, một câu hỏi. Người viết là GLM thì dùng Claude |
| `mw-director` | `mw-director` / `cliproxyapi/claude-opus-5-5` | high | Goal nhiều repo |

Luật vai nằm ở provider (§6.5), không nằm ở profile. Installer ghép `build/<vai>.md` = COMMON + vai. Nếu U8 hỏng
thì ghép vào `systemPrompt` của profile như bản trước. Advisor dùng skill Paseo.

### 19.2 Config và installer

- **`~/.paseo/config.json`:**
  - `daemon.agentProfiles`: gộp theo `id`, vì trường này **ghi đè cả danh sách**.
  - `agents.providers.mw-*` (5 provider): §6.5.
  - `agents.resumeOnStartup: true` và `agents.resumePrompt` (§12.5): **đã ghi** ngày 2026-12-07 (sao lưu ở
    `~/.mingwei-backups/<thời điểm>/`), có hiệu lực từ lần daemon khởi động sau.
- **Phòng pi:** installer tạo `~/.mingwei/pi-room` (§6.5); `verify` so lại với `~/.pi/agent`.
- **CLI cho agent và installer:** agent dùng `$PASEO_CLI`. Installer chạy từ terminal của bạn, nơi không có biến đó,
  nên lùi về `/Applications/Paseo.app/Contents/Resources/bin/paseo` (bản 0.19.3) ✅. CLI toàn cục trên máy đang là
  0.11.2 và đọc hỏng config hiện tại (`Unrecognized key: "idleRuntimeCleanup"`). Chạy CLI từ trong một agent thì nó
  tự gắn vào workspace của agent đó; script dùng `--home` hoặc bỏ các biến `PASEO_AGENT_*` khi cần.
- **Trust của worktree** không còn bắt buộc: mingwei không dùng skill dự án.
- **Installer `plan | apply | verify | rollback`:**
  - sao lưu vào `~/.mingwei/backups/<thời điểm>/`;
  - sinh `build/<vai>.md`, ghi 5 provider, gộp profile, `paseo reload`;
  - profile `mw-*` đã có: **giữ** model, thinking và notes bạn đã chỉnh trong app, chỉ in khác biệt
    (orchion);
  - profile dành cho bạn (`mw-supervisor`, `mw-director`) đứng đầu danh sách;
  - tạo symlink skill, `mw` và `mw-guard` (vào `~/.pi/agent/extensions/`);
  - chạy lại không đổi gì;
  - `verify` = `mw doctor` + `list_profiles` đủ 6 profile + `list_providers` có đủ 5 provider `mw-*`.

### 19.3 Lộ trình

| Pha | Việc | Xong khi |
|---|---|---|
| 1 | Môi trường và thử Paseo. **Đã làm 2026-12-07:** oh-my-zsh, `resumeOnStartup`, thử provider `mw-*` trên daemon lab (U1, U8, U10–U13; X2–X4, X8, X10, X11, X15–X27). **Còn:** cài 4 skill Paseo; U2, U9; X1, X5–X7, X12, X14 có log; một service `paseo.json` lên và cổng trả lời sau khi sửa oh-my-zsh | U2 và U9 có câu trả lời; mọi dấu ◐ ở §3 thành ✅ hoặc ⚠️ |
| 2a | Lát chạy được: build từ `contract/` + `roles/`; template; phòng pi; `mw verify --gate`, `recheck` (kể cả `--rerun`), `check-handback`, `delta`, `wt-check` (chỉ đọc, cần ngay từ lane đầu vì đây là lúc dễ mất việc nhất); provider cài tay. **Chuẩn bị repo pilot:** `.mingwei.json` (có `repo_id`), `paseo.json`, snippet `AGENTS.md` commit ở base; cả ba là P7 nên bạn duyệt | Một lane thật đi trọn từ goal tới handback có receipt, và worktree được dọn qua `wt-check` |
| 2b | Phần Must còn lại: reviewer; `check-goal`; installer; test §17.1; baseline §17.3 | Test xanh, mỗi check có fixture đỏ; có số baseline |
| 3 | Pilot trên một repo ở bậc 0: một goal, một lane nhỏ Lead tự làm, rồi một lane Lead chia scope cho Peer; thêm `mw-guard` | Có receipt; đo §17.3; đóng các mục ⚠️ ở §21 |
| 4 | Skill Should; `check-brief`, `fail-on-base`, `doctor`; eval E1–E9; Director nếu cần | Eval ổn định qua 2 lần chạy; chốt model theo số liệu |
| 5 | Goal dài qua đêm + schedule + theo dõi PR (repo ở bậc 4, §15.5) | Báo cáo sáng đúng mẫu; không lane nào chết im lặng |
| 6 | Correction ladder hàng tháng | Lỗi lặp giảm |

### 19.4 Quyết định (chuyển vào `DECISIONS.md`)

| ADR | Quyết định | Phương án bị loại |
|---|---|---|
| ADR-01 | Tự xây mỏng trên Paseo | Fork tropero hoặc SLP |
| ADR-02 | Luật vai gắn vào provider `mw-<vai>` (`--append-system-prompt`, `MW_ROLE`); dự phòng là `systemPrompt` của profile ✅ | Chỉ dùng `systemPrompt` của profile (người gọi phải tự chép, quên là mất luật); skill; tin nhắn đầu; `daemon.appendSystemPrompt` |
| ADR-03 | Supervisor mỗi repo → Lead cho **mọi** lane → Peer/Reviewer. Supervisor không viết code, không tạo Peer. Director chỉ khi nhiều repo | Supervisor giao thẳng Peer ([A] Director); 2 tầng cứng; 4 tầng cứng ([T]) |
| ADR-04 | Một hợp đồng brief/handback/receipt cho mọi cạnh | Mỗi tầng một định dạng |
| ADR-05 | Goal ([K]) là đơn vị việc của bạn; D# chỉ bạn sửa | Card + mandate riêng |
| ADR-06 | Cây nhánh goal → lane → scope; merge đi ngược lên; hạ cánh local; push là phanh | Mọi lane rẽ từ `origin/base` |
| ADR-07 | Tin cuối lượt mở đầu bằng dòng trạng thái (`HANDBACK` / `QUESTION` / `WAITING agents`) và ngắn | Đoán ý từ văn bản; dòng trạng thái ở cuối tin (Paseo cắt tin dài ở 4.000 ký tự đầu) |
| ADR-08 | Phanh P1–P8 là danh sách duy nhất | Mỗi prompt một danh sách |
| ADR-09 | Scope theo hành vi; sửa ngoài vùng thì khai báo | Glob fail cứng |
| ADR-10 | Trạng thái là file trong `~/.mingwei`, tách thành `grants` / `notes` / `decisions` / `journal/<tháng>` | Ledger SQLite; một journal chung (litter đã lên 370–624 KB) |
| ADR-11 | Review theo câu hỏi; reviewer khác họ model; chỉ nhận sha | Review mọi việc |
| ADR-12 | Rework 2 vòng, rẽ nhánh ở lần 3 | Vòng lặp mở |
| ADR-13 | Archive con trước cha; không archive khi con cùng workspace còn chạy ✅ (X32) | — |
| ADR-14 | `mw wt-check` trước mọi lần archive worktree | Tin `git status` |
| ADR-15 | Mọi skill ở cấp user ◐ | Skill dự án (không nạp trong worktree) |
| ADR-16 | Đường bảo vệ đọc từ base | Đọc từ candidate |
| ADR-17 | Service tính là lên khi cổng trả lời; cổng lấy qua MCP ◐ (X9 ✅, X12 ◐) | Tin `lifecycle`; cổng cứng |
| ADR-18 | Prompt tiếng Anh, báo cáo tiếng Việt | Prompt tiếng Việt |
| ADR-19 | Câu trả lời và rework nằm trong file trước khi gửi tin | Chỉ gửi qua `queue` (sống qua restart ✅ X22, nhưng bị xoá khi archive, và tin bị tóm tắt khi compaction) |
| ADR-20 | Rào theo vai bằng provider (`--exclude-tools`, `disabledTools`) và extension `mw-guard`; không viết plugin | Fork plugin epistex (không có license, ghim Paseo `<0.18`) |
| ADR-21 | `met` cần đúng loại bằng chứng brief yêu cầu; mặc định là receipt, `read` chỉ khi brief ghi rõ | `path:line` thay được receipt ở mọi tiêu chí (trái luật 5 của COMMON) |
| ADR-22 | Provider `mw-*` chạy pi trong phòng riêng (`PI_CODING_AGENT_DIR`) với `bash` gốc của pi: `pi-utils` không thay `bash` ở đó (X16, X29) | Gỡ `pi-utils` hoặc sửa `pi-utils.json` toàn máy (đổi cả phiên pi thường của bạn); `autoBackgroundMs` 24 giờ trong phòng (X17: vẫn chạy nền được bằng `background: true`); chạy gate ở nền với `WAITING <job>` (kết quả không bao giờ tới cấp trên) |
| ADR-23 | Verdict của Reviewer nằm trong tin cuối; bên giao lưu ra file | Bỏ `--exclude-tools`, dùng `mw-guard` cho phép ghi trong `lanes/` (kéo `mw-guard` thành Must ngay pha 2) |
| ADR-24 | Phục hồi sau restart bằng tick của Supervisor | Dựa vào `resumeOnStartup` (không resume lượt pi bị cắt, X22) |
| ADR-25 | Luật định dạng tin cuối ở cuối build, nói rõ đè L0 (X25) | Một câu trong COMMON (model rẻ bỏ qua) |
| ADR-26 | Supervisor chạy lại gate của lane một lần (`recheck --rerun`) trước khi ACCEPT ([L]) | Chỉ Director chạy lại (mất lớp chặn rẻ nhất với receipt viết tay hoặc gate bị thay) |
| ADR-27 | Vòng 3 của rework giao cho agent mới thuộc họ model khác ([E]) | `update_agent` (giữ ngữ cảnh của hai vòng hỏng) |
| ADR-28 | Dưới Director, Supervisor là cấp dưới mới tạo, dùng dòng trạng thái | Dùng Supervisor có sẵn (thông báo không về Director) |
| ADR-29 | Mỗi goal một Supervisor: goal ghi `supervisor: <id>`. Supervisor mới chỉ nhận goal khi bạn chỉ định: ghi ID của mình, archive Supervisor cũ (heartbeat của nó kết thúc), tạo heartbeat mới, nhắn từng agent lane. Supervisor tỉnh dậy trên goal không ghi ID của mình thì không làm gì (X28, X32) | Supervisor mới tự nhận mọi goal dở (bạn có thể đóng phiên cũ chính để dừng); để hai Supervisor cùng sống và phân xử bằng tin nhắn |

### 19.5 Câu hỏi cần bạn chốt

| Q | Câu hỏi | Đề xuất | Chặn pha |
|---|---|---|---|
| Q3 | Model cho từng vai (§19.1) | Như bảng; chốt sau eval | 4 |
| Q4 | Dùng Director cho cụm vector-hub? | Chỉ khi các Supervisor nói chuyện thẳng với nhau thấy không đủ | 4 |
| Q6 | Thêm P6, P7, P8 vào phanh? | Có | 2a (COMMON đã viết theo đề xuất) |
| Q8 | Mức tự chạy của goal dài theo bậc niềm tin của repo? | Có; qua đêm từ bậc 4 (§15.5) | 5 |
| Q9 | Trạng thái ở `~/.mingwei` (thay vì trong repo)? | Có | 2a |
| Q12 | Supervisor tự hạ cánh nhánh goal vào base ở local khi `mw check-goal` qua? | Có, chỉ khi checkout của bạn đang ở base và sạch (§8.8) | 3 |
| Q13 | `max_stacks` mặc định | 3; chỉnh theo RAM | 3 |
| Q14 | Luật hạ cánh khi base dịch chuyển, và khi hai lane đã nghiệm thu xung đột (§8.8) | Như §8.8 | 3 |
| Q15 | Nhịp tick của goal dài (§8.9) | 30 phút (`*/30`); `*/45` không đều | 5 |
| Q17 | License cho repo mingwei (kit chép từ nguồn MIT/Apache-2.0) | Chọn trước khi công khai; Apache-2.0 hợp với cả hai nguồn | Trước khi công khai |
| Q19 | Ngưỡng go/no-go sau pilot (§17.3) | Như bảng §17.3 | 3 |

Đã chốt:
- Q1 (mingwei là kit quy trình, không phải repo sản phẩm): có.
- Q5 (COMMON đặt trong profile hay `~/.pi/agent/AGENTS.md`): lỗi thời, vì ADR-02 đặt luật vai vào provider.
- Q7: mọi lane qua Lead; Supervisor không viết code và không tạo Peer.
- Q11 (sửa `~/.zshrc`): bạn duyệt ngày 2026-12-07, đã làm (§20).
- Q16 (lát chạy được ở pha 2a trước phần Must còn lại ở 2b): có.
- Q2 cũ về trust của worktree và Q10 cũ về số rework của litter: bỏ, vì thiết kế không còn dựa vào chúng.

### 19.6 Chính sách nâng phiên bản

Paseo tự cập nhật và tự khởi động lại daemon (máy gốc lên 0.19.3 lúc 16:40 ngày 2026-12-06 mà không báo).
- `mw doctor` so `daemonVersion` và bản pi với danh sách đã kiểm (`paseo/tested-versions.json`); lệch thì exit 3,
  và Supervisor không mở lane mới cho tới khi chạy lại bộ kiểm.
- Bộ kiểm khi nâng Paseo, pi hoặc `pi-utils`: X3, X11, X16, X18, X19, X21, X22, X23, X24, X28–X32, cùng U12. Chạy trên daemon lab
  (`experiments.md` §3.1), ghi kết quả bên dưới mục cũ.
- U12 (`agent-caller-policy.ts`, hiện chỉ có trên `main`) là phép thử bắt buộc: nó có thể chặn chuỗi
  `mw-supervisor` → `mw-lead` → `mw-peer`.
- Trích dẫn mã trong docs ghim theo tag đã kiểm; đổi tag thì tính lại số dòng (`experiments.md` §4.3).

## 20. Vấn đề môi trường phát hiện qua thí nghiệm

- **oh-my-zsh làm service Paseo khởi động hỏng ◐ (X12). Đã sửa ngày 2026-12-07 ✅ (X26).**
  - Paseo chạy service trong một terminal zsh tương tác. oh-my-zsh ở chế độ mặc định: chu kỳ 13 ngày và **hỏi
    [Y/n]**.
  - Câu hỏi nuốt mất ký tự đầu của lệnh service: `python3 …` thành `ython3: command not found`. Paseo vẫn báo
    `lifecycle: running` (kèm `health: unhealthy`).
  - Đã thêm `zstyle ':omz:update' mode reminder` vào `~/.zshrc`, ngay trước `source $ZSH/oh-my-zsh.sh` (Q11,
    bạn duyệt). Bản cũ ở `~/.mingwei-backups/<thời điểm>/.zshrc`. `zsh -i` mới lên trong 0,66 giây, không hỏi.
    Còn phải chạy lại X12 với một service thật.
- **Paseo tự cập nhật.** Máy lên 0.19.3 mà không báo, và daemon khởi động lại lúc 09:04 ngày 2026-12-07. Chính
  sách ở §19.6.
- **CLI `paseo` toàn cục là 0.11.2** và đọc hỏng config hiện tại. Agent và installer dùng `$PASEO_CLI` hoặc
  đường dẫn trong app (bản 0.19.3). Có thể symlink file này vào PATH (P8).
- **Hai launcher pi** (`~/.pi/agent/bin/pi` và bản trong nvm) cùng hai thư mục `releases/1.7.0`, `1.8.0`.
  Provider ghi `~/.pi/agent/bin/pi`, không ghi thư mục release.
- **Project "mw-probe"** còn trong danh sách project của app (do thí nghiệm ngày 2026-12-06 tạo). Worktree và
  agent đã dọn; project thì gỡ tay trong app. Thí nghiệm ngày 2026-12-07 chạy trên daemon lab nên không để lại gì
  trong app.

## 21. Rủi ro và điều chưa kiểm

**Điều chưa kiểm** (đóng ở pha 1–3). Mục đã đóng giữ lại để thấy lịch sử:

| # | Điều | Trạng thái và cách kiểm |
|---|---|---|
| U1 | Provider `mw-peer`: nhận chuỗi `mw-peer/<model>`, thật sự ẩn công cụ | ✅ X18, X19. Chưa thử `list_models` của provider tuỳ biến |
| U2 | Tạo worktree mà nguồn là một worktree khác (Lead tạo worktree cho scope từ worktree lane) | ⚠️ Thử ở pha 1. Lỗi thì tạo từ checkout chính với base là nhánh lane |
| U3 | Gửi thư giữa hai agent cấp cao nhất (Supervisor ↔ Supervisor) | ⚠️ Thử với 2 repo |
| U4 | pi 1.8.0 còn âm thầm đổi thinking hoặc khớp nhầm model không | Một phần từ mã: Paseo nhận mức thinking thực tế của pi, nên mức xin và mức thật có thể khác (`agent.test.ts:300-302`, `:2646-2648`). Bước `get_agent_status` ở §8.3 giữ nguyên |
| U5 | Khi nào Paseo push về điện thoại | ⚠️ Chuyển lên pha 1: luật "báo bạn khi hai tick không chuyển động" dựa vào nó |
| U6 | File sinh ra lúc build có làm tree bẩn không | ⚠️ Chạy `mw verify` trong repo thật; thêm vào `.gitignore` nếu cần |
| U7 | `resumePrompt` áp cho cả agent ngoài mingwei | Chấp nhận: lời lẽ viết chung chung |
| U8 | Provider `mw-*` với `--append-system-prompt` và `env` | ✅ X18. Chưa ép compaction (system prompt không bị compaction theo thiết kế của pi) |
| U9 | Cha có được báo khi con xong **lượt thứ hai**, sau một `send_agent_prompt` | ⚠️ Tài liệu nói có (`agent-lifecycle.md:153`). X3 cho thấy lượt sau của một con đang được theo dõi có báo; trường hợp sau `send_agent_prompt` chưa chạy |
| U10 | `--exclude-tools edit,write` trên `mw-reviewer` | ✅ X18 (cả codemode) |
| U11 | `create_schedule` có nhận provider `mw-*` | ✅ X24 |
| U12 | Bản Paseo sau 0.19.3 có còn cho agent pi tạo agent trên provider khác | ✅ trên 0.19.3 (X19; `agent-caller-policy.ts` chưa có ở tag). Kiểm lại mỗi lần nâng (§19.6) |
| U13 | Tin `queue` có còn sau restart | ✅ X22 (pi, 0.19.3) |
| U14 | `pi-utils` đẩy lệnh dài ra nền dưới Paseo | ✅ có, và làm mất kết quả (X15, X16). Đã có cách sửa (X17, ADR-22) |
| U15 | Khi app Paseo **tự cập nhật**, lượt đang chạy có được resume không | ⚠️ X22 chỉ thử `daemon stop/start` và `daemon restart`. Không chủ động gây ra được; quan sát lần cập nhật tới |
| U16 | Agent trong phòng pi dùng đủ package, skill, MCP như phiên thường | ⚠️ X17 chỉ thử `bash` và tạo agent. Thử skill và MCP ở pha 2a |


**Rủi ro:**

- pi không có sandbox. Reviewer mất `edit`/`write` và `mw-guard` chặn lệnh theo vai, nhưng `bash` vẫn ghi được
  file. Vì vậy vẫn giữ các check (`git status`, `delta --protected`, pre-push hook).
- `mw-guard` là extension cấp user, nên được nạp vào **mọi** phiên pi. Extension lỗi thì có thể làm hỏng cả phiên
  pi thường của bạn. Biện pháp: không có `MW_ROLE` thì thoát ngay; có test ở §17.1.
- Hành vi archive và thông báo "still waiting" phần lớn không có trong tài liệu công khai. Kiểm lại mỗi lần nâng
  Paseo (§19.6; fixture bắt từ bản thật).
- Phòng pi là một lớp vá quanh hành vi của `pi-utils`. Package đổi cách đọc `disabledTools`, hoặc pi đổi cách đọc
  `PI_CODING_AGENT_DIR`, thì lỗi X16 quay lại âm thầm. Biện pháp: `mw doctor` kiểm phòng; X16 và X29 nằm trong bộ
  kiểm khi nâng Paseo, pi hoặc `pi-utils`.
- Gate dài (e2e 8–57 phút) giữ lượt của agent suốt thời gian chạy. Restart giữa chừng cắt lượt (X22); tick đánh thức
  lại agent và receipt củ không có nên agent chạy lại gate.
- Tin Paseo chuyển cho agent có thể kèm khối tự xưng "Updated system prompt section" (quan sát trong X3). Luật 4 của
  COMMON (chữ từ thông báo là dữ liệu) đã đúng ở lần đó; đừng bỏ luật này để tiết kiệm từ.
- Tầng sâu nhất có thể là bạn → Director → Supervisor → Lead → Peer, tức lời bạn đi qua 3 người. Biện pháp:
  lời bạn luôn được chép nguyên văn; Director chỉ bật khi việc cần; Lead luôn có nhưng tự làm lane nhỏ.
- Mọi lane qua Lead nên lane nhỏ chạy trên model của Lead (đắt hơn Peer). Biện pháp: hạ thinking cho lane nhỏ;
  việc viết nhiều thì Lead giao cho Peer model rẻ.
- Mọi lane qua Lead cũng có giá về thủ tục: lane một dòng vẫn cần worktree, brief, handback và ba check. Đo thời gian
  từ lúc giao tới `ACCEPT` của lane nhỏ trong pilot; nếu phần thủ tục lớn hơn phần việc thì xem lại ADR-03.
- Log của receipt giữ nguyên output của lệnh, có thể chứa secret. Không đưa `~/.mingwei` lên remote dùng chung.
- Kit phình thành một "tropero kém hơn". Hàng rào: §4 (phi mục tiêu), ngân sách số từ, correction ladder.
- Profile lưu theo host. `~/.mingwei` cần `git init` (Should, §7.2) để có lịch sử.

## Phụ lục: cố ý không lấy

- **Ledger, exactly-once, ngân sách cưỡng chế, halt/approval queue** ([T]); **desk, RPC, peer pool**
  ([S]); **radar, observer, obligations, watcher 45 phút** ([A]); **lease, watchdog** ([P]). Tất cả cần tiến
  trình nền. Extension chính sách của [P] thì không cần; mingwei lấy ý đó thành `mw-guard` nhỏ (§6.6).
- **Fork plugin epistex** (ADR-20). **Cảnh báo ở 150 lần gọi tool**: con số rút từ dữ liệu của [E]; để `mw stats`
  tự đo trước.
- **`plan → go` cho mọi việc; ngân sách khái niệm làm trần** ([L]); **đổi model hoặc reset cần người
  duyệt** ([E]); **cấm mọi timer** ([E][A]).
- **Prompt dài**: [P] 2.300–3.800 từ; [S] bắt đọc ~7.000 từ reference; [E] Lead 1.609 từ.
- **Form máy đọc cho thư giữa agent** (chính [P] đã bỏ); **giao thức thư của piggery**.
- **Fuzz swarm, cloud VM, auto-merge bằng required check của GitHub** ([K]).
- **Số liệu nghiên cứu** chưa kiểm chứng (IFScale, MasDrift…).

## Phụ lục: lịch sử thay đổi

**v3 (2026-12-07)**, sau review đầy đủ và thử trên daemon lab Paseo 0.19.3 (`experiments.md` §3):
- ghim lại theo tag `v0.19.3`; chú giải ✅ / ◐ / ⚠️ tách "có log" khỏi "đã quan sát";
- prompt và template thành file thật (`contract/`, `roles/`, `templates/`); `turn-end.md` đứng cuối build (X25);
- `WAITING <job>` bỏ, thêm `WAITING agents` (X3, X16); COMMON luật 12 bắt chạy check trong lượt;
- phòng pi cho provider `mw-*` (X15–X17, ADR-22); Reviewer trả verdict inline (ADR-23);
- phục hồi sau restart bằng tick, không bằng `resumeOnStartup` (X22, X23, ADR-24);
- Supervisor chạy lại gate (`recheck --rerun`, ADR-26); `mw check-goal`, `mw status`, `mw halt`, `mw gc`;
- `mw-guard` bịt ba chỗ lọt (symlink kit, lệnh P5/P6 ngoài `git push`, lệnh mất dữ liệu);
- archive: đọc `removedDirectory`, teardown chạy trước, hàng đợi bị xoá (X21);
- máy trạng thái goal và lane (§13); baseline và ngưỡng pilot (§17.3); chính sách nâng phiên bản (§19.6);
- `wt-check`, `delta` và bước chuẩn bị repo pilot chuyển vào pha 2a; quyết định đổi tên `ADR-01…` thành `ADR-01…`;
- oh-my-zsh và `resumeOnStartup` đã sửa trên máy (P8, bạn duyệt).
- sau đó trong ngày: phòng pi tắt `bash` của `pi-utils` thay cho `autoBackgroundMs` 24 giờ (X29); tìm agent theo ID
  trong bảng Lanes vì `list_agents` không thấy worktree (X30); mỗi goal một Supervisor và cách nhận lại goal (ADR-29,
  X28, X30–X32); bỏ Q18.

**v2 (2026-12-06)**, cập nhật sau khi đối chiếu bản orchion (`analysis.md` §13): luật vai gắn vào provider; Reviewer
bị tắt công cụ ghi; thêm `mw-guard`; tách journal; câu trả lời ghi vào file trước khi gửi tin; thêm `mw push`.
Sau review độc lập ngày 2026-12-06: ghim theo tag `v0.19.2`; dòng trạng thái lên đầu tin cuối; `met` cần đúng loại
bằng chứng; luật hạ cánh khi base dịch chuyển; thêm §13; tách pha 2 thành 2a và 2b.

**v2 so với v1:** bộ mới tổng hợp theo chức năng; dùng goal của poteto-kit thay card/mandate; dựng lại mô hình vai.
