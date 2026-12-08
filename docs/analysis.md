# mingwei: phân tích và đề xuất cách làm việc trên Paseo (chỉ dùng pi)

Ngày: 2026-12-06 · Trạng thái: **bản nháp để review, chưa triển khai gì trong repo**.

> Thiết kế để dựng nằm ở `system-design.md` (phiên bản ghi ở đầu file đó). File đó thay phần 5–9 và §13 của file này. Bảng model 7.2 ở đây đã
> cũ. Chữ "mandate" ở đây nay gọi là **goal** (theo poteto-kit), và mô hình vai đã đổi thành Supervisor → Lead → Peer.

> **Đính chính sau review độc lập** (chi tiết ở `experiments.md`; thân file giữ nguyên làm dữ liệu gốc):
> - Mã Paseo trích ở đây đọc tại `1704ba4`, tức nhánh `main`, không phải tag `v0.19.2` (`47f784a`).
>   `system-design.md` đã ghim lại theo tag.
> - §13.1 A5 ("tin trong hàng đợi mất khi restart"): chính tropero ghi "Documentation disagrees", và tài liệu
>   Paseo 0.19.2 nói hàng đợi được lưu. Coi là chưa kiểm (`system-design.md` §21, U13).
> - §13.1 A6 và §13.5: U9 và U11 đã có câu trả lời từ tài liệu Paseo; còn thiếu một lần chạy xác nhận.
> - §2 và §12.3: tỷ lệ rework 0,11 chưa đối chiếu được; `litter/README.md:144` ghi "Chưa chạy với một team thật".
> - §13.1 A4 nhắc tick 45 phút; v2 dùng 30 phút, vì cron `*/45` không đều.
>
> **Đính chính ngày 2026-12-07** (review lần hai và thí nghiệm trên Paseo 0.19.3, `experiments.md` §3):
> - §13.1 A5: tropero đo mất tin `queue` chỉ trên 0.18.2 (`paseo-notes.md:10`; mục #20 không ghi bản khác), không
>   phải cả 0.19.1. Trên 0.19.3 tin `queue` sống qua restart (X22). Vẫn ghi câu trả lời vào file trước, vì archive
>   xoá hàng đợi và compaction tóm tắt tin.
> - U1, U8, U10, U11, U12, U13 đã có kết quả chạy thật (X18, X19, X22, X24). U9 còn mở.
> - Một lỗi mới không có ở đây: `pi-utils` đẩy lệnh quá 30 giây ra nền, cấp trên nhận `finished` sớm và không bao
>   giờ nhận kết quả (X16). Cách sửa ở `system-design.md` §6.5.
> - Máy đã lên Paseo 0.19.3. Quyết định `D01`… nay gọi là `ADR-01`… để khỏi lẫn với tiêu chí `D1`… của goal.

## 0. Giả định và phạm vi

- `mingwei` là repo mới chứa **bộ quy trình (kit)** để làm việc với agent trên Paseo. Nó thay cho
  cách cũ (piggery + litter). Nếu mingwei là repo sản phẩm thì chỉ phần 8 (cấu trúc repo) đổi; các
  phần khác giữ nguyên.
- Chỉ dùng harness **pi**. Bỏ qua giới hạn ảnh của model.
- Máy: Paseo.app **0.19.2** (daemon), pi **1.8.0**. Piggery và PigMonitor **đã gỡ** (phụ lục B).
- Nguồn: 10 repo tham khảo, mã nguồn và tài liệu Paseo (cùng bản 0.19.2), tài liệu pi, 12 journal
  litter bạn gửi, journal và archive piggery trên máy này (phụ lục A).

Thuật ngữ dùng trong file:

| Từ | Nghĩa |
|---|---|
| Workspace | Chỗ làm một việc trong Paseo; có thể là thư mục sẵn có hoặc một worktree mới |
| Worktree | Bản sao làm việc của repo trên nhánh riêng, để nhiều agent sửa song song không giẫm nhau |
| Profile | Bộ provider + model + thinking + system prompt + ghi chú "khi nào dùng", lưu trên host |
| Subagent | Agent do agent khác tạo qua Paseo; kết quả tự báo về agent cha |
| Heartbeat | Paseo nhắc lại **chính agent đó** theo lịch cron |
| Schedule | Paseo mở **agent mới** theo lịch cron |
| Receipt | Biên nhận: bằng chứng một check đã PASS trên đúng commit, lưu ngoài repo |
| Lane | Một luồng việc chạy song song, có worktree riêng |

## 1. Kết luận ngắn

1. **Paseo là control plane duy nhất.** Paseo 0.19.2 đã có sẵn phần lớn những gì piggery và các
   pack khác phải tự xây: subagent, hàng đợi thư bền, thông báo hoàn thành, worktree, cổng riêng
   cho mỗi worktree, profile, heartbeat, schedule, theo dõi PR, push về điện thoại.
2. **mingwei chỉ thêm đúng phần Paseo không có:**
   - hợp đồng vai (luật ngắn);
   - mẫu card, brief, handback, báo cáo;
   - công cụ receipt gắn commit;
   - định nghĩa profile và provider;
   - mẫu cấu hình cho repo đích;
   - vài kịch bản eval.
3. **Không cài plugin hay pack nào trong 10 repo.** Chỉ lấy ý (phần 4, 5).
4. **Mặc định 2 tầng: bạn ⇄ Lead → Peer.** Tầng Điều phối chỉ dùng khi một mandate trải nhiều repo.
5. **Nút thắt thật là kiểm thử dùng chung, không phải số lane.** Cách gỡ:
   - mỗi worktree một stack và một cổng (`paseo.json`);
   - kiểm thử theo tầng;
   - giữ khoá chỉ cho tài nguyên thật sự dùng chung.
6. **`.worktreeinclude` không quan trọng.** Thứ quan trọng hơn là **project trust của pi trong
   worktree** (phần 6.1).

## 2. Bạn thực sự làm việc thế nào (dữ liệu)

Nguồn: 12 journal (khoảng 330 mục, 22/10–03/12/2026); archive piggery 27/10–01/12 (22 team litter).

| Phát hiện | Bằng chứng | Hệ quả cho thiết kế |
|---|---|---|
| Bạn hay giao **mandate dài** ("làm đến khi hoàn thiện tất cả, lập roadmap, tự quyết, báo cáo sau"), kể cả chạy qua đêm | Khoảng 102/542 câu nói của bạn là trao quyền; `vector-hub_backend.md:16`, `vector-hub_microservice.md:339`, `vector-hub_backend.md:378` | Cần **chế độ mandate** chính thức: roadmap, quyền cấp sẵn, nhịp báo cáo; không chỉ "một outcome mỗi lần" |
| Muốn nhanh bằng cách mở thêm lane (≥8 lần) | `vector-hub_backend.md:1213,1410,1464`, `vector-hub_web.md:1377`, `parallel-rules…md:1` | Phải nói rõ khi nào song song **thật sự** nhanh hơn |
| Lead đứng yên vì **chờ khoá kiểm thử 30–90 phút**, không phải bị kẹt | `vector-hub_backend.md:1230`. Verify-all/e2e (26 lần đo): trung vị ≈8 phút, p90 ≈37 phút, tối đa ≈57 phút | Số lane hiệu quả ≤ số stack cách ly. Cần stack theo worktree và kiểm thử theo tầng |
| Tranh cổng :3000, CORS chỉ nhận 3021–3040, throttle 100/phút, hạn mức tài khoản thử | `parallel-rules-vector-hub_web.md` luật 1, 3, 8, 11, 12 | Cổng cấp theo worktree (`$PASEO_PORT` + dải cổng); khoá chỉ cho tài nguyên dùng chung |
| Lane này làm hỏng journey của lane khác mà không ai biết; journey nằm ngoài repo nên bị sửa giữa lúc lane khác đang chạy | `parallel-rules…` luật 9, 13 | Check phải nằm **trong repo**, đi theo commit, đọc từ nhánh đích |
| Phanh "đường ngắn nhất, ít khái niệm" quá cứng; bạn phản đối 3 lần | `accessed-backend.md:57,725`, `vector-hub_backend.md:17` | Phanh chỉ đặt ở chỗ không đảo ngược được; ngân sách là ước lượng, không phải trần |
| "Đến đâu rồi? Có kẹt không?", "dừng hơn 2 tiếng"; watcher bash tự chế báo STALL nhầm | `vector-hub_backend.md:1175`, `vector-hub_web.md:1217`, `accessed-backend.md:641,651` | Dùng heartbeat và thông báo có sẵn của Paseo. Trạng thái phải nói rõ "đang chờ gì" |
| Model không ổn định hoặc hết quota, phải đổi tay nhiều lần | `lopgon.md:133,174`, `vector-hub_microservice.md:1029`, `vector-hub_web.md:21,491`, `MDClass.md:46` | Profile có model dự phòng. Lead đổi model của Peer bằng `update_agent` |
| Danh sách `known` phình to: tới K230 (backend), K210 (web) | Journal tương ứng | Cần nhịp lọc định kỳ, và quyền cấp sẵn để dọn việc không cần quyết định sản phẩm |
| Supervisor tự phát hiện ra kiểm thử theo tầng: sau khi đưa develop vào chỉ chạy check của lane; verify-all một lần cho mỗi đợt | `vector-hub_backend.md:1233` | Ghi thành quy tắc chính thức |
| litter đang hiệu quả: rework/handback = 8/70 ≈ 0,11 (workroom cũ 0,29) | Archive piggery | Giữ phần cốt lõi của litter: plan cho việc rủi ro, receipt, nhãn finding |

## 3. Paseo 0.19.2 với pi: có gì, thiếu gì

### 3.1 Có sẵn và nên dùng

| Cơ chế Paseo | Dùng để | Ghi chú (tài liệu) |
|---|---|---|
| `create_agent` (subagent), `send_agent_prompt` | Giao việc, hỏi/đáp giữa các agent | Subagent tạo không kèm `workspaceId` sẽ ở workspace của cha; có `workspaceId` thì đặt sang workspace khác **mà không mất quan hệ cha** (`public-docs/mcp.md` Mental model) |
| `notifyOnFinish` (mặc định bật) | Kết quả tự về agent cha | Hàng đợi lưu xuống đĩa trước khi báo đã nhận; at-least-once (có thể lặp); theo dõi việc chạy nền tới 24h (#6346). "Finished" chỉ có nghĩa là con đã dừng, cha tự quyết việc xong chưa (`docs/agent-lifecycle.md`) |
| `steer` / `queue` / `interrupt` | Thư chen vào lượt đang chạy, chờ hết lượt, hoặc cắt ngang | Agent gửi mặc định `steer`; thông báo hoàn thành gom lại trong 2 giây |
| Agent profiles + `notes` | Chọn model theo vai; agent điều phối đọc qua `list_profiles` | Lưu ở `~/.paseo/config.json` → `daemon.agentProfiles`, **ghi đè cả danh sách**. `systemPrompt` chỉ áp khi tạo agent mới |
| Provider tuỳ biến + `paseoTools.disabledTools` | Peer không có công cụ tạo agent | Chỉ bớt danh sách công cụ, **không phải ranh giới bảo mật**. Provider tuỳ biến không thừa kế policy |
| `create_workspace isolation=worktree` | Mỗi lane một worktree và một nhánh | Dùng `origin/main` làm base, không dùng `main` |
| `paseo.json`: `setup`, `teardown`, `scripts`, service `$PASEO_PORT`, `servicePorts.range` | Dựng stack riêng; cổng riêng cho mỗi worktree; dọn khi archive | Paseo đọc file từ commit trên nhánh base. Teardown mặc định giới hạn 1 phút (`teardownTimeoutMs`) |
| `update_agent` | Đổi model hoặc thinking của agent đang chạy | Dùng khi model lỗi hoặc hết quota |
| Heartbeat (`create_heartbeat`, có `expiresIn`, `maxRuns`) | Giữ mandate chạy khi bạn vắng | Nhắc lại chính agent đó |
| Schedule (`create_schedule`) | Việc định kỳ: verify-all ban đêm, lọc danh sách `known` | Mỗi lần một agent mới; xong tự archive |
| `subscribe_change_request` | Theo dõi PR: CI lỗi, comment, review | Khớp ý bạn "push lên GitHub rồi để CI chạy e2e" |
| Workspace `metadata` (JSON, giữ qua restart) | Lưu card và trạng thái lane | Hiện trong `list_workspaces` |
| Skill `/paseo`, `/paseo-handoff`, `/paseo-committee`, `/paseo-advisor` | Bàn giao; xin ý kiến thứ hai | Thay taskforce advisor/dual-lens của piggery |
| `agents.resumeOnStartup` | Chạy tiếp sau khi daemon restart hoặc crash | **Đang tắt** trên máy bạn |
| Push trên app điện thoại | Báo khi cần bạn | Thay hook thông báo của piggery |
| Hook plugin (`agent.create.before`, `agent.turn.after`, …) | Khi thật sự cần rào cứng: tự đổi model dự phòng, ép profile | Để sau; API plugin đổi khá nhanh (0.13, 0.15, 0.16, 0.18) |

### 3.2 Riêng với pi

- pi **không có chế độ quyền**, nên chỉ-đọc hay cấm push chỉ là lời dặn trong prompt. Bù bằng check
  cơ học: Lead chạy `git -C <worktree> status --porcelain` sau khi reviewer trả lời; dùng pre-push
  hook ở repo đích (phần 6, mục "Could").
- pi đọc `AGENTS.md` **dù project có được trust hay không**. Skill dự án (`.agents/skills`, `.pi/skills`)
  và `.pi/*` thì **cần trust** (pi `docs/security.md`).
- Paseo chạy pi ở chế độ RPC. Trong RPC, khi chưa có quyết định trust, pi theo `defaultProjectTrust`
  (mặc định `ask`) và **âm thầm bỏ qua** tài nguyên được bảo vệ. Quyết định trust lưu theo đường dẫn
  trong `~/.pi/agent/trust.json`; máy bạn mới trust `/Users/vectorhub/workspace`.
- System prompt của profile được **nối thêm** vào prompt của pi, không thay thế.

### 3.3 Paseo chưa có (mingwei phải bù)

| Thiếu | mingwei bù bằng |
|---|---|
| Tiêu chí nghiệm thu đánh số, kèm bằng chứng cho từng tiêu chí | Mẫu brief/handback (A1…An) + script kiểm handback |
| Bằng chứng gắn với commit | Công cụ receipt (`verify` / `recheck --head`) |
| Một người viết cho mỗi phạm vi file | Worktree cho mỗi lane + quy ước trong hợp đồng |
| Ngân sách token/lượt, "hộp chờ" (một danh sách những gì đang chờ bạn) | Chưa làm ở v1; báo cáo ≤10 dòng có mục "Cần bạn quyết" |
| Chỉ-đọc thật cho pi | Không có. Dùng check cơ học thay thế |

## 4. Mười repo tham khảo: lấy gì, bỏ gì

| Repo | Là gì | Tinh hoa lấy | Không lấy, vì sao |
|---|---|---|---|
| **tropero** (sting9k) | Điều phối 4 tầng chạy cạnh Paseo, có ledger SQLite riêng | 20 nguyên tắc thiết kế (phần 5); quy tắc viết cho agent: bắt đầu nhỏ, đếm số chỉ dẫn, nói lý do, có lối thoát trung thực; tiêu chí A1…; "not done" là kết thúc hợp lệ; check đọc từ nhánh đích; "báo cáo chứ đừng tự sửa" | Với **pi**: Lead chỉ chạy được chế độ `flexible`, Manager/Chief bị từ chối (SPEC D31). Mới ở bản rc, chưa publish. Thêm một kho trạng thái thứ hai |
| **epistex** | Prompt vai và launcher trên Paseo, hỗ trợ pi | Hợp đồng chung (COMMON); handoff 6 ô; đếm sự kiện chứ không đếm thời gian (2 lỗi giống nhau thì kiểm điều kiện tiên quyết, 3 lỗi thì dừng); câu hỏi "bằng chứng có còn PASS nếu bỏ tính năng đi?"; 8 kịch bản eval; luật Goodhart; giới hạn độ dài prompt | Plugin yêu cầu Paseo `>=0.17.2 <0.18`; lỗi #6346 nó vá thì Paseo đã sửa. Peer là người viết duy nhất kể cả sửa 1 dòng: quá nặng |
| **alliance-work** | Phòng agent cách ly, chạy một Paseo riêng | 12 luật: "Due ≠ ready", "Written ≠ active", lời khẳng định có phạm vi và thời điểm, "mỗi lần làm phiền phải xứng đáng"; brief theo kết quả/hành vi (Constraints bắt buộc tách khỏi Choices sửa được; Test oracle cố định); không rào theo file; báo cáo cho bạn ≤10 dòng; chuyển giao nghĩa vụ khi tắt phiên | Cần một Paseo 0.16.2 riêng ở cổng 6771; radar/observer quá phức tạp |
| **paseo-slp-plugin** | Supervisor–Lead–Peer dạng plugin Paseo, có desk | Bảng khi nào dùng / không dùng; bảng các kiểu thất bại (authority gradient, perfect-plan trap, review thiên lệch…); review chọn theo câu hỏi chứ không theo số lượt; Peer được phản biện tiền đề | Dựng trên SDK 0.15.2, API plugin đã đổi; trùng chức năng |
| **paseo-team-orchestration** | Pack Pi + Claude, policy viết bằng code | "Lead giữ quyết định, không giữ dữ liệu"; giới hạn công cụ theo provider (nay Paseo có sẵn); chỉ push lên `agent/<id>`; watchdog chỉ báo; chính sách retry theo rủi ro bị trùng; "bỏ một vai không đổi quyết định nào là cải tiến" | Đọc file state không công khai của Paseo; ghim `pi-mcp-adapter`; quá nhiều cơ chế |
| **paseo-supervision** | Plugin giám sát giao tiếp Lead↔Peer bằng Jev | 12 câu hỏi kiểm brief/handback (outcome, phụ thuộc, sở hữu, invariant, bằng chứng nghiệm thu, điều kiện mở lại) → dùng làm checklist | SDK 0.8; gửi toàn văn hội thoại ra API ngoài |
| **codex-room-setup** | 3 vai Codex với HOME riêng | Cài kiểu plan → apply → verify, có backup và rollback | Chỉ cho Codex, ghim Paseo 0.8.0 |
| **poteto-kit** | Phương pháp xây niềm tin vào agent | Đường cong niềm tin; verify-app + feature map; skill sinh ra từ lỗi đã gặp; correction ladder (làm cho không thể sai → CI bắt → skill/luật → người review); eval có giám khảo khác model | (Không phải công cụ điều phối) |
| **piggery** (đã gỡ) | Hộp thư và rào chắn cho agent | Việc chỉ tính là xong khi làm xong thật; routing là hàng rào; timer báo khi im lặng; mẫu council/advisor | Hai control plane song song với Paseo |
| **litter** (cách cũ của bạn) | Template piggery: phanh trước khi làm, receipt khi xong | Outcome card (lời Owner, Why now, Not now, Done check, Granted); plan trước việc rủi ro; `verify`/`recheck --head`/`delta`; nhãn finding `fix-now`/`known`/`drop`; standing grants; journal | Phụ thuộc piggery; phanh đặt cho mọi việc; `stats` đọc DB của piggery |

Tài liệu Paseo cũng là một nguồn: các workflow mẫu (`orchestration-workflows.md`), ghi chú profile,
4 skill điều phối, worktree/`paseo.json`.

## 5. Tinh hoa chắt lọc: 14 nguyên tắc cho mingwei

"Cứng" nghĩa là ép bằng code/check; "mềm" nghĩa là chỉ có trong prompt.

| # | Nguyên tắc | Nguồn | Ép bằng |
|---|---|---|---|
| 1 | **Lời của bạn đi xuống nguyên văn.** Mỗi brief có ô "Lời Owner" chép nguyên văn, không kể lại | tropero 1; litter 1 | Mẫu brief (mềm) |
| 2 | **Lời khai không phải bằng chứng.** Xong = receipt PASS trên đúng commit được giao | tropero 2; litter 9; epistex | `verify`/`recheck --head` (cứng) |
| 3 | **Tiêu chí đánh số A1…An**, trả lời từng tiêu chí; `partial`/`not done` là kết thúc hợp lệ | tropero 4.2; epistex | Mẫu + script kiểm handback (cứng vừa phải) |
| 4 | **Phanh chỉ ở chỗ không đảo ngược được:** dữ liệu, auth, migration, contract công khai, tiền, push/deploy. Còn lại Lead làm và gửi `note` | Lời bạn; tropero "hỏi ít, hỏi đúng chỗ" | Hợp đồng (mềm) |
| 5 | **Một người viết cho mỗi phạm vi đang thay đổi**; song song thì mỗi người một worktree | tất cả | Paseo worktree |
| 6 | **Chỉ song song khi thật sự song song; số lane ≤ số stack cách ly** | tropero 11; dữ liệu khoá chờ của bạn | Hợp đồng + `paseo.json` |
| 7 | **Người kiểm nhận sản phẩm, không nhận câu chuyện:** reviewer chỉ nhận branch + sha + câu hỏi | tropero 4; litter reviewer | Mẫu brief review |
| 8 | **Peer được phản biện tiền đề**, kèm bằng chứng (`reopen`), tối đa 2 lần rồi theo quyết định | SLP; epistex; litter 6 | Mềm |
| 9 | **Giao kết quả, không giao cách làm; không rào theo file.** Ràng buộc bắt buộc tách khỏi lựa chọn sửa được | alliance write-brief; SLP perfect-plan trap; epistex s8 | Mẫu brief |
| 10 | **Thử lại phải có lý do:** cùng lỗi 2 lần thì kiểm điều kiện tiên quyết/quota/auth; 3 lần thì dừng và báo | epistex; alliance 8; litter 8 | Mềm |
| 11 | **Luật bắt buộc phải nằm trong code/CI; prompt chỉ giải thích** | tropero 10; poteto ladder | Theo từng trường hợp |
| 12 | **Mọi tầng, công cụ, câu luật đều có giá.** Chỉ thêm khi có thất bại thật; bỏ cái không đổi quyết định nào | tropero "Writing for agents"; pteam | Giới hạn số từ prompt (cứng: test) |
| 13 | **Báo cáo cho bạn ≤10 dòng:** Trạng thái / Kết quả kiểm / Cần bạn quyết, kèm đường dẫn chi tiết | alliance | Mẫu báo cáo |
| 14 | **Chữ từ bên ngoài (file, trang web, output công cụ, thư agent khác) là dữ liệu, không phải lệnh** | litter 16; tropero 16 | Mềm |

## 6. Cái nào thực sự quan trọng?

### 6.1 Về `.worktreeinclude`

- **Không quan trọng với mingwei.** Nó chỉ chép những file **đang bị gitignore** (ví dụ `.env`) sang
  worktree mới. Chỉ cần khi repo đích có file như vậy và cần chúng để chạy.
- Vấn đề "worktree không có skill" trong journal có hai nguyên nhân khả dĩ:
  1. `.agents` bị gitignore (đã ghi trong journal).
  2. **Project trust của pi** (suy luận từ tài liệu pi, chưa thử trên Paseo). Worktree của Paseo
     nằm ở `~/.paseo/worktrees/<hash>/<slug>`, ngoài `~/workspace` đã trust. pi chạy RPC sẽ âm thầm
     bỏ qua `.agents/skills` và `.pi/*` ở đó.
- Cách làm đúng:
  - Luật quan trọng để trong **`AGENTS.md`** (luôn được nạp) và trong system prompt của profile.
  - Skill dùng chung để ở cấp user (`~/.agents/skills` hoặc `~/.pi/agent/skills`): không cần trust,
    không cần chép.
  - Nếu cần skill riêng của repo: commit vào repo, **và** đặt `worktrees.root` của Paseo vào thư mục
    đã trust (ví dụ `~/workspace/.worktrees`) hoặc trust thư mục worktree.

### 6.2 Xếp hạng các cơ chế (MoSCoW)

| Mức | Cơ chế | Vì sao |
|---|---|---|
| **Must** | Hợp đồng chung + prompt vai (trong system prompt của profile; luật repo trong `AGENTS.md`) | Đây là "nội quy"; không có thì mỗi agent tự đoán |
| Must | Profile cho từng vai, có `notes` | Chọn model theo việc ngay lúc giao; thay `roles:` của piggery |
| Must | Công cụ receipt (`verify`, `recheck --head`) | Bằng chứng gắn commit; Paseo không có |
| Must | Mỗi lane viết code một worktree | Tránh giẫm file |
| Must | Mẫu brief, handback, card, báo cáo | Chuẩn hoá giao tiếp; đo được |
| **Should** | `paseo.json` với service `$PASEO_PORT` + `setup`/`teardown` **ở repo có service** | Gỡ nút thắt cổng và stack, thứ chiếm 30–90 phút chờ |
| Should | Provider `pi-worker` (Peer không có công cụ tạo agent hay gửi thư) | Giữ cây giao việc gọn; Peer hỏi bằng cách kết thúc lượt |
| Should | Bật `agents.resumeOnStartup` | Mandate qua đêm không chết khi daemon restart |
| Should | Heartbeat có hạn cho mandate dài + push điện thoại | Thay watcher tự chế |
| Should | Cài 4 skill Paseo | Bàn giao và xin ý kiến thứ hai có sẵn |
| Should | Sửa CLI `paseo` (đang 0.11.2, daemon 0.19.2) | Agent hay script gọi `paseo` sẽ lỗi đọc config |
| Should | Giải quyết trust cho thư mục worktree | Nếu không, skill/`.pi` dự án bị bỏ qua mà không ai biết |
| **Could** | Schedule ban đêm (verify-all trên develop, lọc danh sách `known`) | Khi đã chạy mandate thật |
| Could | `subscribe_change_request` cho PR | Khi đẩy e2e sang CI |
| Could | Workspace `metadata` để lưu card | Tiện xem; journal vẫn là nguồn chính |
| Could | Kịch bản eval (từ epistex) để chọn model cho vai | Khi định đổi model |
| Could | Pre-push hook ở repo đích (chặn push nếu không có cờ do Owner cho) | Rào cứng cho luật "push chỉ khi Owner nói" |
| Could | Khoá tài nguyên dùng chung (`--lock`) | Chỉ khi thật sự có tài nguyên không tách được |
| **Won't (v1)** | `.worktreeinclude` (trừ khi repo đích có `.env` cần chép) | Xem 6.1 |
| Won't | tropero, SLP, plugin epistex, alliance, pteam, supervision, codex-room | Phần 4 |
| Won't | Tầng Supervisor/Chief cho một repo; radar; observer; sổ nghĩa vụ; ngân sách token | Chưa có số đo cho thấy cần (chính tropero ghi tầng Chief "dựng trước khi có bằng chứng") |
| Won't | Plugin Paseo tự viết | Chỉ khi một lỗi lặp lại đủ nhiều (correction ladder) |

## 7. Thiết kế đề xuất

### 7.1 Vai và tầng

```text
Một repo:      Bạn ⇄ Lead (agent gốc trong workspace của repo)
                       ├─ Peer (subagent, worktree riêng, một scope)
                       ├─ Reviewer (subagent, chỉ khi có rủi ro, đọc đúng một sha)
                       └─ /paseo-advisor, /paseo-committee khi kẹt
Nhiều repo:    Bạn ⇄ Điều phối (workspace thư mục cha)
                       └─ Lead mỗi repo (create_agent + workspaceId) → Peer …
```

| Vai | Sở hữu | Không bao giờ | Công cụ Paseo |
|---|---|---|---|
| Bạn (Owner) | Ý định, đánh đổi quan trọng, quyền cấp sẵn, push/deploy/tiền | — | — |
| Điều phối (chỉ khi nhiều repo) | Roadmap, chia việc theo repo, báo cáo | Viết code | Đầy đủ |
| Lead | Card, plan, chia scope, nghiệm thu bằng receipt, merge vào nhánh tích hợp | Merge khi chưa có receipt; tự đọc dữ liệu lớn (giao Peer đọc) | Đầy đủ |
| Peer | Một scope, tự chọn cách làm, handback kèm receipt | Tạo agent; sửa ngoài scope mà không báo | Không có công cụ điều phối (`pi-worker`) |
| Reviewer | Trả lời một câu hỏi trên một sha | Sửa file (pi không chặn được → Lead kiểm `git status` sạch) | `pi-worker` |

### 7.2 Profile (dùng model qua pi; xác nhận ID bằng `list_models` trước)

| Profile | provider / model | thinking | Notes (khi nào dùng) |
|---|---|---|---|
| Điều phối | `pi` / `cliproxyapi/claude-opus-5-5` | high | Mandate nhiều repo/lane. Không viết code |
| Lead | `pi` / `cliproxyapi/claude-sonnet-5-5` | high | Một lane: card, plan, chia scope, nghiệm thu bằng receipt |
| Peer (rẻ) | `pi-worker` / `mistral-vibe/deepseek-v4.1-flash` | high | Code/backend, scope rõ ràng |
| Peer (mạnh) | `pi-worker` / `cliproxyapi/claude-sonnet-5-5` | medium | UI, scope khó, hoặc model rẻ đã lỗi 2 lần |
| Reviewer | `pi-worker` / model **khác hãng** với người viết (`mistral-vibe/glm-5.3` ↔ Claude) | high | Đọc một sha, một câu hỏi |
| Advisor | `pi` / `cliproxyapi/claude-opus-5-5` + `mistral-vibe/glm-5.3` (committee) | high | Kẹt quyết định; cần hai góc nhìn |

### 7.3 Provider (bản nháp, ghi vào `~/.paseo/config.json`, sau đó `paseo reload`)

```json
{ "agents": {
  "resumeOnStartup": true,
  "providers": {
    "pi-worker": { "extends": "pi", "label": "Pi Worker",
      "paseoTools": { "disabledTools": ["create_agent","create_workspace","archive_workspace",
        "archive_agent","kill_agent","create_schedule","create_heartbeat","send_agent_prompt"] } }
}}}
```

Peer không gửi thư được. Khi cần hỏi, Peer **kết thúc lượt bằng câu hỏi**, và thông báo hoàn thành
sẽ mang câu hỏi đó về Lead (giống `await_owner` của tropero).

### 7.4 Luồng một outcome

1. Bạn nói yêu cầu trong workspace của repo (với agent tạo từ profile Lead).
2. Lead chốt **card**: Lời Owner (nguyên văn) · Outcome · Why now · Not now · Done check (loại:
   test/runtime/analysis) · Tiêu chí A1…An · Granted · Unknowns.
   - Ghi card vào workspace `metadata` và journal (`~/.mingwei/journal/<repo>.md`).
   - Chỉ hỏi bạn khi card đụng phanh (nguyên tắc 4).
3. Việc có rủi ro thì Lead gửi plan cho bạn, hoặc tự quyết nếu nằm trong Granted. Việc thường thì
   làm luôn.
4. Mỗi scope viết code:
   - `create_workspace` (worktree từ `origin/<base>`) + `create_agent` (profile Peer, `workspaceId`).
   - Brief theo mẫu (nguyên tắc 1, 3, 9).
5. Peer xong thì gửi handback 6 ô và receipt. Thông báo hoàn thành tự về Lead.
6. Lead nghiệm thu:
   - Chạy `recheck --head <sha>`, xem diff.
   - Nếu có rủi ro: tạo reviewer trên đúng sha.
   - Gắn nhãn finding (`fix-now`/`known`/`drop`).
   - Merge vào nhánh tích hợp; archive workspace (teardown tự dọn stack).
7. Lead báo cáo bạn ≤10 dòng.

### 7.5 Chế độ mandate dài (kể cả qua đêm)

- Bạn giao mục tiêu, **Granted**, và điều cấm (mặc định: không push/deploy/tiêu tiền).
- Lead/Điều phối giữ **roadmap** trong journal.
- Mở lane theo nguyên tắc 6.
- Tạo heartbeat 30–60 phút có `expiresIn` (ví dụ 10h). Mỗi lần chạy: kiểm lane, merge lane đã
  nghiệm thu, mở việc tiếp theo trong phạm vi Granted.
- Ban đêm chỉ lấy việc **không cần quyết định sản phẩm**. Merge local, không push.
- Buổi sáng: báo cáo ≤10 dòng, kèm danh sách "Cần bạn quyết".

### 7.6 Kiểm thử theo tầng

| Tầng | Khi nào | Chạy gì |
|---|---|---|
| 1 | Mỗi handback | Check của scope + journey bị ảnh hưởng, trên stack của chính worktree |
| 2 | Mỗi đợt merge | Toàn bộ suite **một lần** trên nhánh tích hợp |
| 3 | Sau khi push (khi được phép) | e2e đầy đủ trên CI; `subscribe_change_request` báo lỗi về |

Khoá (`--lock <tên>`) chỉ dùng cho tài nguyên không tách được (ví dụ một Keycloak dev ghim cổng).

## 8. Cấu trúc repo mingwei đề xuất (v1, tối thiểu)

```text
mingwei/
├── README.md                 dùng thế nào trong 5 phút
├── AGENTS.md                 luật cho agent sửa chính mingwei
├── contract/COMMON.md        hợp đồng chung (≤ ~600 từ): 14 nguyên tắc ở dạng làm được
├── roles/                    system prompt của profile (giới hạn số từ có test)
│   ├── lead.md               ≤ 900 từ
│   ├── peer.md               ≤ 500 từ
│   ├── reviewer.md           ≤ 300 từ
│   └── coordinator.md        ≤ 600 từ
├── templates/                card.md, brief.md, handback.md, report.md
├── templates/repo/           AGENTS.md.snippet, paseo.json.example, pre-push.example
├── paseo/                    profiles.json, providers.json (nguồn cho installer)
├── tools/mw                  verify · recheck · delta · lock (port từ litter.py, chỉ stdlib)
├── install                   plan → apply → verify; backup; merge danh sách profile (không ghi đè)
├── eval/scenarios/           4–6 kịch bản (premise sai, brief giải sẵn cách làm, thiếu contract, bugfix repro)
├── tests/                    receipt, giới hạn số từ, installer
└── docs/                     analysis.md (file này), decisions/
```

Prompt cho mỗi vai = COMMON + role, nằm trong `systemPrompt` của profile (≤ ~1.500 từ mỗi vai; alliance
đặt trần Lead 2.300 từ, epistex 16 KiB). Lý do: chỉ dẫn càng nhiều thì càng ít được tuân thủ (tropero
trích IFScale; chưa kiểm chứng).

## 9. Lộ trình

| Pha | Việc | Xong khi |
|---|---|---|
| 0 | Gỡ piggery + PigMonitor (đã làm, phụ lục B) | `which piggery` rỗng; Claude/pi/dsh không còn piggery |
| 1 | Dọn môi trường: CLI `paseo` 0.19.2; `resumeOnStartup`; 4 skill Paseo; trust hoặc `worktrees.root` | `paseo daemon status` OK; skill dự án nạp được trong một worktree thử |
| 2 | Dựng mingwei v1 (phần 8) | Test xanh; `install --verify` OK; `list_profiles` trả về đủ profile |
| 3 | Thử trên một repo thật: một outcome, 2 lane | Có receipt; đo thời gian chờ, số rework, số lần hỏi bạn |
| 4 | Chạy một mandate qua đêm + schedule + theo dõi PR | Báo cáo sáng đúng mẫu; không lane nào chết mà không ai biết |
| 5 | Correction ladder hàng tháng: lỗi lặp ≥2 lần thì đẩy lên rào cứng | Danh sách lỗi lặp giảm |

## 10. Quyết định cần bạn

1. mingwei là **kit quy trình** (giả định của file này) hay repo sản phẩm?
2. Công cụ receipt: **viết lại thành `mw` trong mingwei** (đề xuất; `litter stats` đã hỏng vì mất DB
   piggery) hay giữ CLI `litter`?
3. Worktree: đổi `worktrees.root` vào `~/workspace/.worktrees` (đã trust) hay trust `~/.paseo/worktrees`?
4. Model cho từng vai (bảng 7.2).
5. Có dùng tầng Điều phối cho cụm repo vector-hub (web, backend, center) không?
6. Hợp đồng chung đặt ở `~/.pi/agent/AGENTS.md` (áp cho mọi phiên pi) hay chỉ trong profile (đề xuất)?
7. Tự xây mỏng (đề xuất) hay fork một repo làm base? Xem phần 12.

## 11. Rủi ro

- Với pi, chỉ-đọc và cấm push chỉ là lời dặn trong prompt; `paseoTools` không phải ranh giới bảo mật.
- Thông báo at-least-once có thể đến lặp; "finished" không có nghĩa là xong việc.
- Paseo đổi nhanh. mingwei chỉ dựa vào công cụ MCP và config; không dựa vào API plugin hay file
  state nội bộ.
- `daemon.agentProfiles` là trường ghi đè cả danh sách. Installer phải đọc, gộp, sao lưu rồi mới ghi.
- Profile lưu theo từng host: máy thứ hai phải cài riêng.
- Các con số lấy từ journal đếm bằng regex nên chỉ gần đúng. Số liệu nghiên cứu mà tropero trích
  chưa được kiểm chứng.

## 12. Tự xây hay fork một repo làm base?

**Đề xuất: tự xây mỏng trên Paseo, mượn có chọn lọc theo license. Không fork tropero hay repo nào.**
Chỉ xem lại tropero, **dưới dạng dependency chứ không fork**, khi thử thật cho thấy cần những bảo đảm
mà nó có (xem "Điều kiện xem lại" bên dưới).

### 12.1 tropero làm base, đối chiếu với ràng buộc của bạn

| Tiêu chí | Thực tế | Ý nghĩa |
|---|---|---|
| Quy mô phải gánh nếu fork | ~32k dòng code + ~23k dòng test; `orchestrator.ts` 3.867 dòng (vượt chính luật 3.000 dòng của nó, ROADMAP) | Fork là tự bảo trì một hệ lớn |
| Độ chín | 1.0.0-rc.1, chưa publish; repo tạo 2026-12-02; 4 sao, 1 fork, một người duy trì | Upstream còn đổi nhiều; fork sẽ lệch nhanh |
| Chỉ dùng pi | Lead chỉ chạy được chế độ `flexible`; Manager và Chief **bị từ chối** trên pi (DECISIONS D31, D56) | Mất phần đáng giá nhất: Manager tích hợp nhánh qua gate |
| Cấu hình pi | Chạy pi trong "room" riêng (`PI_CODING_AGENT_DIR=~/.tropero/rooms/pi`), chỉ link `auth.json` và `models.json` (`docs/rooms.md`) | Package/extension của bạn (`pi-oauth-mistral` → GLM/DeepSeek, `pi-vcc`, `pi-utils`), skill, `AGENTS.md` user **không vào**. `--no-rooms` thì agent phải tìm tool tropero qua script |
| Nỗi đau số 1 của bạn | SPEC §6 ghi **ngoài phạm vi**: khoá cổng/test DB giữa các worktree; push/PR; worktree của Paseo (D71); agent nhắn agent (D61) | Không giải quyết nút thắt kiểm thử; Paseo `paseo.json` mới giải quyết |
| Ràng buộc với Paseo | Chỉ dùng SDK công khai (tốt), nhưng Paseo đổi nhanh | Fork thì bạn phải tự đuổi theo Paseo |
| Cái quý | Ledger, kết quả exactly-once; `report_result` kiểm từng tiêu chí; ngân sách; question ladder; inbox; renew seat; kỷ luật SPEC/DECISIONS + test hợp đồng | Mượn **ý và cách làm**; chỉ chép code khi thật cần, kèm NOTICE (Apache-2.0) |

### 12.2 Các ứng viên khác

| Repo | Code / test (dòng) | License | Làm base? |
|---|---|---|---|
| paseo-slp-plugin | ~65k / ~63k | MIT | Không: quá lớn; SDK 0.15.2 |
| paseo-team-orchestration | ~42k / ~32k | MIT | Không: đọc file state ẩn của Paseo |
| alliance-work | ~35k / ~25k | **Không có file license** | Không: không được phép fork; cần Paseo 0.16.2 riêng |
| epistex | ~2,2k / ~5,3k | **Không có file license** | Không: chỉ lấy ý, viết lại bằng lời của mình; plugin `<0.18` |
| poteto-kit | (template) | MIT | Chép template được, kèm ghi nguồn |
| litter | ~0,6k | Của bạn | Port công cụ receipt sang mingwei |

(Số dòng đếm bằng `fd` + `wc`, gồm cả script; chỉ để so độ lớn.)

### 12.3 Vì sao tự xây mỏng là đủ

Các nỗi đau lớn nhất trong journal được giải bằng Paseo native và quy ước, không cần framework:

| Nỗi đau | Giải bằng |
|---|---|
| Chờ khoá kiểm thử 30–90 phút | `paseo.json`: stack và cổng theo worktree; kiểm thử theo tầng |
| Model chập chờn | Profile + `update_agent` |
| "Đến đâu rồi?" | App Paseo + heartbeat + báo cáo ≤10 dòng |
| Mandate qua đêm | Heartbeat, schedule, `resumeOnStartup` |
| Bằng chứng | Công cụ receipt (port từ litter) |

Ngoài ra, rework/handback ≈ 0,11 với litter cho thấy quy ước mềm cộng receipt đã chạy được.

### 12.4 Mượn kỷ luật của tropero, không mượn kích thước

- `SPEC.md` (hệ phải làm gì) + `DECISIONS.md` (D-số, lý do, phương án bị loại).
- Mỗi luật "bắt buộc" có một test.
- Giới hạn số từ prompt có test.
- Chỉ chạm Paseo qua công cụ MCP và config.
- Rào cứng đi theo thứ tự ổn định: CLI trước → extension pi (chỉ khi cần) → plugin Paseo (sau cùng).
- **Hàng rào phạm vi v1:** không daemon, không DB, không MCP server riêng. Khi thấy cần một trong ba
  thứ đó, đấy là tín hiệu dùng tropero làm dependency thay vì tự xây.

### 12.5 Rủi ro lớn nhất của đề xuất này

Tự xây dần dần thành một "tropero kém hơn", tức viết lại những bảo đảm nó đã có. Hàng rào phạm vi ở
12.4 là để chặn điều đó.

### 12.6 Điều kiện xem lại (check có thể chứng minh đề xuất sai)

Sau 2 tuần thử thật (pha 3–4), dùng tropero (dependency, Lead `flexible`, thử `--no-rooms` trên một
repo) nếu thấy một trong các dấu hiệu sau. Ngưỡng là **đoán**, bạn chỉnh:

- kết quả của Peer bị mất hoặc bị xử lý trùng ≥1 lần/tuần;
- >20% handback thiếu tiêu chí hoặc bằng chứng dù đã có mẫu và script kiểm;
- Lead/Peer chạy lố token mà không ai biết.

## 13. Đối chiếu với bản "orchion" (2026-12-06)

Nguồn: ba file bạn gửi, `ANALYSIS.md`, `DESIGN.md`, `EPISTEX.md` (trong `~/.paseo/uploads/`). Orchion giải
cùng bài toán nhưng neo vào litter (card, `plan → go`, journal, grants) và đề xuất fork plugin của epistex.
Phần lớn ý của nó v2 đã có (13.3). Những điểm dưới đây đã được kiểm lại bằng mã Paseo 0.19.2, tài liệu
pi 1.8.0 hoặc máy của bạn. **Chưa chạy thử** cái nào.

### 13.1 Nên lấy: đổi thiết kế

**A1. Gắn vai vào provider, không để người gọi tự chép.**
- Lỗ hổng của ADR-02: `create_agent` không có tham số `profile`, nên Lead phải tự chép `systemPrompt` sang.
  Nếu Lead quên, Peer chạy mà không có luật vai, và không có gì báo lỗi.
- Mã Paseo cho phép gắn vai vào provider:
  - với pi, `command` của provider (chế độ replace) được dùng làm argv, rồi mới thêm `--mode rpc`
    (`providers/pi/runtime.ts:90-97`);
  - `env` của provider được truyền vào tiến trình pi (`runtime.ts:102-107`, `cli-runtime.ts:60-69`);
  - pi 1.8.0 có `--append-system-prompt <text|path>` (`docs/cli.md:235`).
- Đề xuất: 5 provider `mw-supervisor | mw-lead | mw-peer | mw-reviewer | mw-director`. Mỗi provider
  `extends: pi`, có `command: ["pi", "--append-system-prompt", "<kit>/build/<vai>.md"]` và
  `env: { "MW_ROLE": "<vai>" }`. Profile chỉ còn chọn model và thinking. Đây đúng là cách orchion tách
  provider (hàng rào) khỏi profile (gói model).
- Được:
  - không tạo được Peer thiếu luật vai;
  - bỏ bước chép `systemPrompt` ở §8.3.
- Cần nhớ: `paseoTools` không kế thừa qua `extends` (`public-docs/mcp.md:72`), nên mỗi provider phải tự
  khai danh sách công cụ bị tắt.
- Chưa kiểm (U8). Nếu không chạy thì giữ ADR-02 như hiện tại.

**A2. Reviewer chỉ đọc bằng cờ của pi, không cần code.**
- v2 §21 ghi "pi không có chỉ-đọc thật". Câu này chỉ đúng một nửa.
- `--exclude-tools edit,write` tắt hai công cụ ghi, kể cả khi gọi qua codemode (`cli.md:125`). Thêm cờ
  này vào `command` của provider `mw-reviewer`.
- `bash` vẫn ghi được, nên đây là hàng rào ở mức công cụ, không phải sandbox. Bước `git status` sau
  review vẫn giữ.

**A3. Extension `mw-guard`. Mức Should, làm ở pha 2–3.**
- Phụ lục của v2 ghi "extension policy ([P]) cần tiến trình nền". Câu này sai: extension pi chạy ngay
  trong tiến trình pi.
- Extension cấp user được nạp cả trong phiên pi do Paseo mở. Thấy được ngay trong phiên này: các công cụ
  của `@sting8k/pi-utils` đang hoạt động.
- pi 1.8.0 có sẵn hai thứ cần dùng:
  - sự kiện `tool_call`, trả về `{ block: true }` để chặn (`extensions.md:973-1004`);
  - `setActiveTools` (`extensions.md:1925`).
- Hoạt động:
  - Đọc `MW_ROLE` từ env (A1). Không có biến này thì không làm gì, nên phiên pi thường của bạn không bị
    ảnh hưởng.
  - Lead, Peer, Reviewer: chặn `git push`, `--force`, `reset --hard` trong `bash` (P5).
  - Supervisor, Director: chặn `edit` và `write` ngoài `~/.mingwei/`. Luật "Supervisor không viết code"
    từ đó nằm trong code.
- Đề xuất xếp extension ngang pre-push hook trong thứ tự rào cứng (§5): extension áp theo vai cho mọi
  repo, còn hook phải cài vào từng repo.

**A4. Tách journal (dữ liệu của chính bạn).**
- Bằng chứng: 4 journal litter bạn đã upload nặng 370–624 KB (`vector-hub_web.md` 624 KB, 107 mục), và
  standing grants nằm ở đầu chính file đó.
- v2 §7.2 lại gom vào một `journal.md`: bậc niềm tin, grants, nhật ký và khối tick. Với tick 45 phút,
  một đêm sinh khoảng 13 khối, nên file sẽ phình như cũ.
- Đề xuất tách theo orchion §7:

| File | Nội dung | Ai đọc, khi nào |
|---|---|---|
| `grants.md` | Bậc niềm tin, standing grants | Supervisor đọc mỗi lần bắt đầu |
| `notes.md` | Sổ tay repo, trần 150 dòng, mỗi dòng có ngày và sự cố gốc. Đầy thì bỏ một dòng hoặc đẩy lên `AGENTS.md` | Supervisor đọc mỗi lần bắt đầu |
| `decisions.md` | Chỉ-nối, mỗi quyết định một dòng: ngày, quyết gì, vì sao, ai quyết, goal nào, điều gì mở lại. Đổi ý thì ghi "thay cho #n". Đây là nơi ghi "đã tự quyết" theo §6.4 | Trước khi mở lane liên quan |
| `journal/<YYYY-MM>.md` | Nhật ký và tick, chỉ-nối | Không đọc cả file; tìm bằng `rg` |

**A5. Tin nhắn đang chờ trong hàng đợi bị mất khi daemon restart.**
- tropero đã đo trên 0.18.2 và 0.19.1 (`docs/paseo-notes.md:138`). Với pi, tin được ghi vào timeline
  nhưng không bao giờ được xử lý.
- v2 §8.6 trả lời `QUESTION` bằng `send_agent_prompt` kiểu `queue`, và không ghi câu trả lời ở đâu khác.
- Sửa: ghi câu trả lời vào brief hiện hành (mục `## Answers`, có giờ) **trước khi** gửi; tin nhắn chỉ trỏ
  tới mục đó. `resumePrompt` đã bảo agent đọc lại brief, nên câu trả lời không mất.

**A6. Thông báo sau một vòng rework: chưa kiểm.**
- epistex phải viết plugin vì `notifyOnFinish` chỉ báo một lần (paseo#6346).
- Thí nghiệm của mình mới thấy cha nhận hai thông báo của cùng một con khi con còn chờ cháu. Chưa thử
  đúng tình huống của rework: con đã xong, cha `send_agent_prompt`, con xong lần nữa. Cha có được báo
  không?
- ADR-07 (dòng trạng thái), ADR-12 (rework) và `QUESTION` đều phụ thuộc vào điều này. Thêm U9, thử ở pha 1.

### 13.2 Nên lấy: bổ sung nhỏ

| # | Thứ | Nguồn | Đặt vào | Mức |
|---|---|---|---|---|
| B1 | `mw push`: fetch → so origin → quét secret → `recheck --head` → push → `ls-remote`. Journal cho thấy bạn lặp đúng chuỗi này bằng tay nhiều lần. P5 vẫn là phanh | orchion §6 #7 | §10 | Should |
| B2 | `mw delta` đếm các chỗ diff thêm `.skip` / `.only` / `xit`, xoá file test, xoá assertion. Đây là cảm biến 0 token, cảnh báo P7 | [A] Radar lớp 1 | §10 | Should |
| B3 | Thêm mức chứng minh `walked` (đã lần theo đường code) vào giữa `cited` và `ran` | [E] proof | §8.5 | Should |
| B4 | Installer chỉ cập nhật provider và `command`; model và thinking bạn đã đổi trong app thì giữ. Profile dành cho bạn (`mw-supervisor`, `mw-director`) xếp lên đầu danh sách | orchion §0, §7 | §19.2 | Should |
| B5 | Ghi rõ khi nào **không** cần mingwei: vài dòng, một chỗ, không chạm phanh thì dùng phiên pi thường. Trong mingwei vẫn giữ luật mọi lane qua Lead | orchion hạng `solo`; [P] "When to use" | §4 | Should |
| B6 | `mw inbox`: gom mọi mục "Cần bạn" (decision-needed, Last human dependency) của mọi repo vào một danh sách | [T] inbox | §10 | Could |
| B7 | Best-of-n: 2 Peer khác model, mỗi Peer một worktree; chọn bằng gate viết trước (đọc ở base); bảng so sánh không có lời tự thuật; tắt mặc định | [T], orchion §3 | skill `mw-best-of-n` | Could |
| B8 | Kiểu câu hỏi "scout" cho Reviewer ("code hiện có làm gì") để Lead không phải tự đọc nhiều | orchion ghế chỉ đọc | §14.4 | Could |
| B9 | `mw halt <repo>\|--all`: `cancel_agent` mọi agent có nhãn `mw.*` | [T] halt | §9 STOP | Could |
| B10 | Tài khoản thử do công cụ tạo cho từng worktree, thay cho luật "không đổi carol/erin" | [K], dữ liệu của bạn | `mw-adopt-repo` | Could, theo repo |

### 13.3 v2 đã có (không thêm)

- Gate và đường bảo vệ đọc từ base (ADR-16); lời bạn chép nguyên văn; báo cáo ≤10 dòng.
- Safety fact; `fail-on-base`; luật Goodhart; "hành vi biến mất thì check còn PASS không".
- Rework 2 vòng và rẽ nhánh ở lần 3; đếm sự kiện 2/3; ba câu trả lời reopen/dependency/blocked.
- Không tạo writer thứ hai khi chưa chắc writer cũ đã dừng; `wt-check` (tương đương `retire`).
- Đọc lại brief sau compaction; xin lại handback một lần khi thiếu; reviewer khác họ model, chỉ nhận sha.
- Scope theo hành vi; `update_workspace` có trong danh sách tắt; installer plan/apply/verify.
- Council và advisor: dùng skill `paseo-committee` và `paseo-advisor`.

### 13.4 Không lấy

| Thứ | Vì sao |
|---|---|
| Fork plugin epistex (~3.500 dòng) | Không có license; ghim Paseo `<0.18`. A1–A3 lấy được phần lớn lợi ích chỉ bằng config và một extension nhỏ |
| `plan → go` cho mọi lane; plugin chặn mở Peer trước `go` | Đã chốt (§2 của v2): chỉ duyệt kế hoạch khi chạm phanh |
| Card litter, mốc rework 0,29 / review 1,05 | Bạn chọn goal của poteto-kit và không neo vào litter |
| Chief | Đã có Director |
| Phương án B (piggery) | Đã gỡ piggery |
| `worktree.link` | §6.1: skill ở cấp user; `.env` chép bằng `setup` trong `paseo.json` |
| `mw wait <pid>` | Dòng `WAITING` đã đủ; chưa có sự cố |
| Cảnh báo ở 150 lần gọi tool | Con số rút từ dữ liệu của epistex (§12.1 quy tắc 12). Để `mw stats` tự đo trước |
| Lo ngại `injectIntoAgents: false` | Không còn đúng. Config hiện không đặt cả `daemon.tools` lẫn `daemon.mcp`, nên mặc định là bật. Công cụ Paseo đến agent qua Paseo; `~/.pi/agent/mcp.json` chỉ có exa, firecrawl, figma-console. Vì vậy `disabledTools` là đủ |
| Bảng 20 anti-pattern | Nhãn friction của [A] đã có; chỉ thêm khi gặp sự cố thật |

### 13.5 Thêm vào danh sách kiểm ở pha 1

| # | Điều | Cách kiểm |
|---|---|---|
| U8 | Provider `mw-peer`: `command` replace kèm `--append-system-prompt`, cùng `env` | Hỏi agent tiêu đề vai và `echo $MW_ROLE`; ép một lần compaction rồi hỏi lại |
| U9 | Cha có được báo khi con xong **lượt thứ hai**, sau một `send_agent_prompt` | Con xong → cha gửi rework → con xong → cha có nhận thông báo không |
| U10 | `--exclude-tools edit,write` trên `mw-reviewer` | Agent liệt kê công cụ; thử `tools.write` qua codemode |
| U11 | `create_schedule` nhận provider tuỳ biến không. Nếu có, schedule cũng mang luật vai và §12.9 (nay là `system-design.md` §12.5) bỏ được câu "đọc roles/…" | Tạo một schedule chạy một lần |

## Phụ lục A: nguồn đã đọc

| Nguồn | Commit / phiên bản | Đọc |
|---|---|---|
| sting8k/piggery | 2f8941e (v0.14.0) | README, guide, manifests |
| MinhDuyDEV/litter | 33dee19; `3f71037` cho v4.1–v4.3 của thiết kế | README, law, manifest, prompts; ở `3f71037`: `litter.py`, `docs/measure.md`, skill `litter-journeys`, `litter-retro`, `litter-measure` |
| sting9k/tropero | 472854d (1.0.0-rc.1) | README, SPEC §1–4.5, design-background, ROADMAP |
| linhlban150612/epistex | fa16ff4 | README, COMMON, PEER handoff, eval, delivery-plugin |
| haohao3k/alliance-work | f9fc871 | README, engineering-laws, write-brief |
| duongvm57/paseo-slp-plugin | 2a7a869 | README, package.json |
| Minnyat/paseo-team-orchestration | 862f01f | README (các phần vai, quyền, giao tiếp, nguyên tắc) |
| hoangnb24/paseo-supervision | 0ea5d7f | README |
| hoangnb24/codex-room-setup | 8025d15 | README |
| epistex-dev/poteto-kit | 7d0e290 | README, 01, 06 (correction ladder) |
| getpaseo/paseo | 1704ba4 (nhánh `main` ngày 2026-12-06; tag `v0.19.2` là `47f784a`) | public-docs: orchestration, orchestration-workflows, parallel-development, worktrees, worktreeinclude, agent-profiles, skills, mcp, custom-providers, supported-providers/pi, hub/concepts, plugins/hooks; docs: agent-lifecycle; protocol agent-profile.ts; skills/* |
| pi 1.8.0 | — | docs: security (project trust), skills, configuration; cli (`--tools`, `--exclude-tools`, `--append-system-prompt`), extensions (`tool_call`, `setActiveTools`) |
| Paseo, mã server | 1704ba4 (`main`); đã đối chiếu lại ở tag `v0.19.2` | `providers/pi/runtime.ts`, `cli-runtime.ts`, `provider-launch-config.ts` (cách chạy pi, `command`, `env`) |
| Bản orchion | upload 2026-12-06 | `ANALYSIS.md`, `DESIGN.md`, `EPISTEX.md` (§13) |
| Journal | 12 file upload + `~/.litter/journal/*` | Lọc theo chủ đề; số đếm gần đúng |

## Phụ lục B: trạng thái máy sau khi dọn (2026-12-06)

- **Đã gỡ:**
  - daemon piggery (đã dừng);
  - `~/.local/bin/piggery`, `~/.piggery`;
  - extension pi `~/.pi/agent/extensions/piggery`;
  - MCP, plugin và marketplace piggery của Claude Code;
  - plugin dsh (kèm `~/.dsh/cordis.patch.yml`, file chỉ chứa phần của piggery);
  - `~/.paseo/plugin-data/pigmonitor`.
  - PigMonitor đã không còn trong cấu hình plugin của Paseo từ trước.
- **Sao lưu:** `~/backups/piggery-removal-20261206-185436.tar.gz` (22,5 MB, gồm `piggery.db`, config,
  template, rules, archive). Khôi phục: `tar -xzf <file> -C ~ .piggery .local/bin/piggery`, rồi
  `piggery setup pi`, `piggery setup claude`, `piggery setup dsh`.
- **Còn lại, cần biết:**
  - CLI `litter` và `~/.litter` (journal, receipt) giữ nguyên; `litter stats` hỏng vì mất `piggery.db`.
  - 2 tiến trình `piggery mcp` mồ côi thuộc 2 phiên Claude cũ; tự hết khi các phiên đó đóng.
  - `~/.dsh/profiles/sdk/cordis.patch.yml` còn một dòng comment nhắc piggery (không ảnh hưởng).
  - CLI `paseo` toàn cục vẫn là 0.11.2 (chưa sửa; xem pha 1).
