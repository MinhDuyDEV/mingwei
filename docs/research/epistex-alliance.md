# Ghi chú: epistex + alliance-work → mingwei

Ngày: 2026-12-06 · Chỉ đọc. Điều suy luận ghi "(suy luận)". Số từ, số dòng đo bằng `wc`/`grep -n`.

**License (mọi mục):** cả hai repo **không có file license** → "chỉ lấy ý, viết lại". Ngoại lệ: 3 skill alliance (blast-radius, test-audit, friction) chuyển thể từ nguồn MIT/Apache-2.0 (pstack MIT, OpenClaw MIT, pi-herdsman Apache-2.0; `room/skills/*/NOTICE.md`). Muốn **chép** thì lấy từ repo gốc kèm ghi nguồn, không lấy bản alliance (NOTICE: "No additional redistribution rights are asserted", `alliance-friction/NOTICE.md:9`). Chuỗi chuyển thể đi qua Seatwork (sting9k/seatwork), cũng không có license. Chưa kiểm repo gốc (suy luận).

Ký hiệu: E = `/tmp/wf-research/linhlban150612_epistex`, A = `/tmp/wf-research/haohao3k_alliance-work`.

## 1. Đã đọc

**Đầy đủ — E:** `AGENTS.md`; `agents/contract/COMMON.md`; `agents/{LEAD,PEER,SUPERVISOR}.md`; 10 `.agents/skills/*/SKILL.md` (handling-reopen, proof, rework-escalation, seat-recovery, context-reset, dual-lane-review, benchmark-checklist, waiting-on-long-jobs, correct, no-comments); `setup/{check-brief,check-handoff,fail-on-base,verify,role_prompt.py}`; `eval/README.md`; `eval/scenarios/s1..s8.json`; `examples/{LEAD_INITIAL_PROMPT,WORKSPACE_PROTOCOL,AGENTS_MD_SNIPPET}.md`, `examples/target-repo/verify`; `docs/setup/context-compaction.md`; `.pi/settings.json`.
**Lướt — E:** `plugins/epistex-delivery/OVERVIEW.md`; `setup/lint-comments` (40 dòng đầu); `tests/test_gates.py` (tên test) + `tests/fixtures/briefs/expected.json`; `README.md` (40 dòng đầu); `no-comments/references/*` (bỏ, chỉ cho kit epistex); `eval/REAL_TASKS_TEMPLATE.csv` (không mở).

**Đầy đủ — A:** `AGENTS.md`; `room/roles/{lead,peer,lens,supervisor,director}.md` (+ đầu `hq.md`, alias director); `room/policies/*.md` (4 file); 7 `room/skills/*/SKILL.md` + `alliance-test-audit/references/audit.md` + `NOTICE.md`; `room/model-routing.md`; `room/hq-workspace/AGENTS.md`; `docs/quickstart.vi.md`.
**Lướt — A:** `docs/operations.md` (Context budget; watcher; Closing work; Product acceptance; Ownership; Obligations; SLP/creation gates; Role tool surface; ~560/1007 dòng); `tests/lean-orchestration.test.ts:131-150`; `.githooks/pre-push`.

## 2. Tinh hoa

### A. Hợp đồng chung (contract)

**1. Đếm sự kiện, không đếm thời gian; 2 lỗi → kiểm điều kiện, 3 lỗi → dừng.** Cùng triệu chứng hỏng 2 lần: ngừng thử, kiểm điều kiện tiên quyết/quota/auth; lần 3: dừng, reopen kèm bằng chứng, "không có biến thể thứ tư". Chặn vòng thử-lại mù mà không cần timer. A thêm: thử lại phải nêu "cái gì đã đổi" + điều kiện dừng. · E `agents/contract/COMMON.md:58-60`; A `room/policies/engineering-laws.md:12` · chỉ lấy ý · **contract** · **Must** · "Count events…, not time… No fourth variant."

**2. "Bằng chứng còn PASS nếu hành vi biến mất không?"** Phép thử một câu cho mọi bằng chứng; "exit 0 / tests pass" chỉ là tín hiệu. · E `COMMON.md:46-50`; A `alliance-test-audit/SKILL.md:18-19` · chỉ lấy ý · **contract** + skills/test-audit · **Must** · "Would proof pass if the behavior disappeared? If yes, it is not evidence."

**3. Ranh giới quyền.** Phân tích/review/báo cáo là chỉ-đọc; ủy quyền không nới quyền; push, deploy, publish, xoá state, credential, hạ tầng chung cần Owner; "nghiệm thu ≠ phê duyệt push". Khớp danh sách phanh của mingwei. · E `COMMON.md:6-17` · chỉ lấy ý · **contract** · **Must**.

**4. Tám dòng luật chọn từ 12 luật của alliance** (cả 12 chỉ 402 từ): *Due ≠ ready* (timer/ack/tiến trình thoát không chứng minh điều kiện); *Written ≠ active*; *Claims have scope and time* (SHA, môi trường, thời điểm); *Evidence pins an immutable candidate*; *Earn every interruption*; *Preserve the Human's contract*; *Open obligations keep an owner* (chuyển việc dở trước khi đóng phiên); *Done matches the contract* (mock/HTTP-200 không phải xong). · A `engineering-laws.md:5-16` · chỉ lấy ý · **contract** · **Must** · "Never shift thresholds, scope, denominators, models, or budgets to manufacture a pass." (`:15`)

**5. Tự chủ trong chính prompt.** "Roles assign responsibility and authority, not capability ceilings. Preserve agent initiative." (A `AGENTS.md:12`) và "Never invent approval gates: enforce only stated constraints; report secondary risks without blocking work." (A `owner-duties.md:32`). Hợp mandate dài. · chỉ lấy ý · **contract** + roles/lead · **Must**.

**6. Giao ≠ nhận ≠ nghiệm thu; xử lý mỗi `delivery-id` một lần.** Receipt "queued" chưa phải đã giao; chỉ tính khi sự kiện kế tiếp của người nhận nêu đúng task/round. Paseo at-least-once nên lặp là bình thường. · E `COMMON.md:56-57`, `LEAD.md:141-148` · chỉ lấy ý · **contract** · **Should**.

**7. Ngữ cảnh sống sót qua compaction.** A ghi nguyên văn prompt đầu vào `assignments/<id>.md`; sau resume/compaction agent đọc lại assignment, bảng yêu cầu, nghĩa vụ mở, artifact gốc **trước khi** có side-effect; ≥2 lần compaction hoặc mốc milestone → xoay phiên mới kèm bảng yêu cầu. E: prompt vai nạp qua prompt đầu (ACP) không sống qua compaction (`README.md`, đoạn Backends). Cơ chế của A là plugin daemon → mingwei giữ **luật + file**: card nằm trong file, prompt ghi "sau compaction đọc lại `<đường dẫn card>`" (suy luận). · A `engineering-laws.md:20`, `owner-duties.md:22`, `operations.md:645-665` · chỉ lấy ý · **contract** + templates/card · **Must**.

**8. Compaction của pi theo model.** `.pi/settings.json` đặt `compaction.modelOverrides.<model>.reserveTokens` = cửa sổ − 200.000 (1.048.576→848.576; 272.000→72.000); cửa sổ chưa rõ thì bỏ qua, không để âm. Cần kiểm khoá trên pi 1.8.0 (E ghi 1.1.0). · E `docs/setup/context-compaction.md:29-37` · chỉ lấy ý · **docs** (installer) · **Could**.

### B. Vai: Lead / Peer / Reviewer

**9. Brief tách "ràng buộc" khỏi "lựa chọn".** E: `Verified facts (no solution)` / `MUST HOLD — Binding constraints` (nguồn + ai được đổi) / `ALREADY DECIDED` (lý do, "mở lại qua REOPEN_REQUEST"). A: `Constraints (binding)` chép nguyên văn kèm nguồn vs `Choices (revisable)`; `Test Oracle (Frozen Gate)` = lệnh nghiệm thu cụ thể. · E `LEAD.md:65-91`; A `alliance-write-brief/SKILL.md:22-31` · chỉ lấy ý · **templates/brief** · **Must** · "Lock outcomes before solutions: treat named tools/designs as revisable choices unless stated as a mandatory constraint." (A `owner-duties.md:27`)

**10. Brief trung lập, không giải sẵn.** Không cài đáp án ưa thích; câu hỏi mở nêu kết quả ("phải sống sau restart"), không nêu công nghệ ("thêm Redis queue"); ý kiến Peer khác chuyển như bên thứ ba. Kịch bản s8 đo đúng điều này. 5 check `brief` của room-radar (`pre_solved_mechanism`, `markdown_implementation_micromanagement`, `artificial_intermediate_phases`, `missing_verification_criteria`, `biased_or_unanchored_brief`) dùng làm checklist lint brief, không cần LLM judge. · E `LEAD.md:93-101`, `eval/scenarios/s8-pre-solved.json`; A `alliance-room-radar/SKILL.md:34-39` · chỉ lấy ý · **roles/lead** + templates/brief · **Must**.
*Xung đột:* E cấm trích lời Human (`LEAD.md:63-64`) còn mingwei muốn "Lời Owner" nguyên văn. Dung hoà (suy luận): chép nguyên văn như dữ liệu có nguồn trong ô Ràng buộc, không dùng làm sức ép trong câu hỏi mở.

**11. Peer được phản biện; 3 loại báo cáo có tầng + bằng chứng; Lead xử lý theo bảng.** `REOPEN_REQUEST` (nêu **tầng**: foundation/dependency/lifecycle/API/ownership/verification), `DEPENDENCY_REQUEST`, `BLOCKED`; "báo cáo không bằng chứng chỉ là ý kiến". Lead: bằng chứng bác tiền đề của Lead → dựng lại brief ở round mới; bác quyết định của Owner → gửi Owner premise + bằng chứng + phương án, phần bị ảnh hưởng chờ; cần scope/API của chủ khác → chốt hợp đồng producer/consumer trước; bằng chứng không đủ → giữ nguyên và giải thích. · E `PEER.md:44-57`, `handling-reopen/SKILL.md:34-41` · chỉ lấy ý · **roles/peer** + roles/lead (bảng ≤8 dòng) · **Must** · "If the brief is wrong, say so. That is your job, not insubordination."

**12. Hợp đồng trước, test sau; code chuyển tiếp là một quyết định.** Brief thiếu hợp đồng → `BLOCKED`, không tự chọn (giả định tạm sẽ thành API công khai). Adapter/shim/flag/fallback thêm vào phải khai trong `Unknown / risk` kèm điều kiện gỡ. · E `PEER.md:59-69`; A `owner-duties.md:29` · chỉ lấy ý · **roles/peer** · **Should**.

**13. Handback 6 ô + nhãn Proof class.** `Outcome` (complete|partial|BLOCKED|REOPEN|DEPENDENCY) · `Candidate` (base SHA + candidate SHA + branch + worktree) · `Scope` (`Changed:` vs `Read:`) · `Verification` (`Proof class: e2e|observed|tests-only|none`, lệnh + exit + output **thật**, kiểm đã bỏ qua) · `Unknown / risk` · `Ownership`. Mọi lượt kể cả thất bại; ≤4000 ký tự. Dấu hiệu bằng chứng rỗng: test khớp implementation, mock nuốt lỗi, tự đặt metric rồi tự tuyên bố thắng, output không khớp lệnh. Chỉnh cho mingwei: đánh số theo A1…An của card (xem mục 22). · E `PEER.md:83-95,133-150` · chỉ lấy ý · **templates/handback** + roles/peer · **Must** · "Do not claim a class above what you ran."

**14. Thứ tự nghiệm thu của Lead + "safety fact".** Máy kiểm → cảnh báo → proof class → identity → đọc diff (đọc từng dòng phần chịu tải: trạng thái, xoá, auth, tiền, đồng thời, migration) → safety fact → đóng. Safety fact = 1–2 sự thật mà độ an toàn dựa vào; thang `claimed` < `cited` < `walked` < `ran` < `reproduced`; thay đổi hành vi mà fact chỉ `claimed` → rework đòi một script/test gọi code thật. A: cùng thang 5 bậc + "Control" (test hồi quy đỏ trên code chưa sửa) + "Mutate once". · E `proof/SKILL.md:12-46,48-82`; A `alliance-blast-radius/SKILL.md:12-31` · chỉ lấy ý (hoặc chép từ pstack MIT) · **skills/blast-radius** (≤250 từ) + roles/reviewer · **Should** · "A convincing write-up is not proof."

**15. Cổng rủi ro: 4 điều kiện giữ nghiệm thu.** (1) brief đã chốt giải pháp chứ không chỉ kết quả; (2) chạm "seam phải quyết trước"; (3) quyết định khó đảo (migration, schema, API công khai, xoá dữ liệu); (4) bằng chứng Peer đáng ngờ → chạy lại đúng lệnh. (3) trùng phanh Owner; (1)(4) nên là cờ Lead tự xử, không hỏi Owner (suy luận). · E `LEAD.md:117-126` · chỉ lấy ý · **roles/lead** · **Should**.

**16. Rework: giao lại một lần rõ ràng, trần 2 vòng, rẽ nhánh theo loại lỗi.** Chỉ giao lại **sau** handback hợp lệ (không xếp sửa lỗi vào vòng đang chạy), một thông điệp next-round nêu task, round, feedback, baseline, candidate bị loại. Lần 3 hỏng: *cùng một finding* → dựng lại brief của chính mình, **không** đổi Peer; *finding khác nhau mỗi vòng* → một Peer thay thế (khác họ model), một vòng cuối; vẫn hỏng → `BLOCKED` kèm mọi candidate. A: sau vòng 1 chỉ rework lỗi P0/P1 đã tái hiện; 2 rework cùng lớp lỗi → sửa cơ chế gốc. Trên Paseo, "đổi Peer" có thể chỉ là `update_agent` đổi model (suy luận). · E `LEAD.md:180-188`, `rework-escalation/SKILL.md:25-31`; A `owner-duties.md:16` · chỉ lấy ý · **roles/lead** + contract · **Must**.

**17. Reviewer: checklist P1–P6 + "phá rồi chứng minh".** Property: hành vi ngoài scope; lệch ý định; rác agent (comment suy luận, TODO, debug); test không bị làm yếu (xoá/nới assert, skip, mock đúng hành vi cần test); làm đủ task; code chuyển tiếp có khai báo. Finding có `proof: run|read`; repro chỉ chạy trong bản sao scratch ngoài repo (`git archive … | tar -x`); "không có finding" hợp lệ; bỏ nhận xét style không vi phạm property; reviewer nêu **intent** bằng lời mình để Lead thấy hiểu sai đề. A: báo cáo 4 nhóm `verified` (path:line/lệnh) / `untested` / `failed` (output nguyên văn) / `unknown` + "check nhỏ nhất để giải unknown"; "đồng thuận ≠ kiểm chứng". · E `dual-lane-review/SKILL.md:26-37,54-72,84-100`; A `room/roles/lens.md:5-8`, `alliance-lens/SKILL.md:10-17` · chỉ lấy ý · **roles/reviewer** (≤300 từ) · **Must** (checklist). Phần nặng không lấy: bắt buộc 2 lane khác họ model, match finding, cross-critique ≤2 vòng (`:121-163`); thay bằng `/paseo-committee` khi cần (suy luận) · **Could**.

**18. Test-audit: hai phép thử tưởng tượng.** (a) phá hành vi → test **phải đỏ**; (b) đổi nội bộ, giữ kết quả quan sát → test **phải xanh**. Danh mục "junk": tự so sánh, giá trị kỳ vọng do code tính, mock làm đúng điều đang assert, fixture tự cấp "receipt", grep chuỗi thay vì chạy code. Quyết định `keep|replace|demote|delete|escalate`; trước `delete` ghi "candidate evidence", thiếu thì giữ. Hồi quy phải đỏ trên code chưa sửa **vì đúng lý do lỗi**. "Thà không thêm test còn hơn test xấu." · A `alliance-test-audit/SKILL.md:15-52`, `references/audit.md:1-34` · chỉ lấy ý (nguồn MIT) · **skills/test-audit** (≤300 từ) · **Should**.

**19. Planning chống nặng nề.** Chọn cho Lead: prove the riskiest blocker first; lock contracts, not Markdown pseudocode; mỗi chỉ số in ra phải gate hoặc bị bỏ; mỗi tiêu chí ↔ một lát end-to-end; Peer mới cho việc độc lập; đóng lane rõ ràng trước khi đổi hướng. E: "Scaffold first". · A `owner-duties.md:27-34`; E `LEAD.md:28-30` · chỉ lấy ý · **roles/lead** · **Should** · "A plan longer than the first slice it describes is a sign to cut scope."

**20. Bảng yêu cầu `requirement → owner → evidence/status`, 100% trước khi đóng.** Giữ từ lượt đầu, đọc lại sau compaction. Chính là card A1…An; là cái neo sống qua compaction. · A `owner-duties.md:10`, `director.md:3` · chỉ lấy ý · **templates/card** · **Must**.

**21. Scope theo hành vi, không rào theo file.** A cấm "Files you own / must not touch": rào file sinh shim "accommodation" và điểm mù (test/doc/CLI kề không sửa). Chữa: worktree riêng mỗi writer song song, Peer sửa mọi tầng cần cho nghiệm thu, Lead giải xung đột lúc tích hợp. Khớp nguyên tắc 9 analysis. Ngược lại E dùng `owned_scope` glob và `check-handoff` fail khi ra ngoài (`:294`). Đề xuất (suy luận): scope = Outcome + hành vi; `Changed:` ≠ diff là lỗi; sửa ngoài vùng dự kiến chỉ cần **khai báo** (cờ cho Lead), không fail cứng. · A `room/roles/lead.md:5-8`, `alliance-write-brief/SKILL.md:10-14` · chỉ lấy ý · **contract** + roles/lead + tools · **Must**.

### C. Check cơ học (tools / tests)

**22. `check-handoff`: so handback với git, không với lời.** Đáng port: `task`/`round` khớp brief; base **là tổ tiên** candidate (`:241`); `Scope/Changed` = `git diff --name-status -M base candidate` cả hai chiều; file ngoài `owned_scope`/trong `excluded_scope` (`:294`); worktree sạch tại candidate (`:249`); mỗi `required_checks` có dòng báo cáo kèm exit 0 (`:300-309`); `--rerun` chạy lại trong worktree candidate (`:320`). Đầu ra `READY_FOR_REVIEW`/`FAIL`, "không bao giờ ACCEPTED". Cảnh báo: parser regex chịu 10+ kiểu markdown (`:11-45`; test `test_ready_for_review_tolerates_handoff_formatting`) = chi phí bảo trì → mingwei nên để handback là **file khung cố định (YAML header + A1…An)** để parser ≤60 dòng (suy luận). · E `setup/check-handoff:11-45,225-321` · chỉ lấy ý · **tools** (`mw check-handback`) + tests · **Must**.

**23. `fail-on-base`: test hồi quy phải đỏ trên baseline vì ĐÚNG lý do.** Chép file test của candidate lên worktree baseline (kể cả file xoá/đổi tên), chạy lệnh: baseline phải **fail** với nguyên nhân `ASSERTION`, không phải `COMPILE`/`MISSING_DEP`/`MISSING_FILE`/timeout; candidate phải pass. Regex phân loại thiên Java/JS (`:13-32`) → viết lại gọn: "exit≠0 + nhãn nguyên nhân" (suy luận). · E `setup/fail-on-base:13-32,57-67,98-140` · chỉ lấy ý · **tools** (`mw recheck --fail-on-base`) · **Must**.

**24. `check-brief`: thiếu trường thì chặn trước khi giao.** Bắt buộc Task ID, Round (số), Owned scope, Authority, baseline (SHA hoặc sha256+path); mã lỗi `*_MISSING`, `ROUND_NOT_NUMBER`, `CELLS_REDEFINED` (brief tự định nghĩa lại format handback thay vì trỏ mẫu). Mingwei: kiểm trường bắt buộc của brief.md (Lời Owner, Outcome, Ràng buộc, Oracle, Quyền cấp, baseline) trong ≤40 dòng, lỗi in tên trường thiếu. · E `setup/check-brief:15-20,54-98` · chỉ lấy ý · **tools** (`mw check-brief`) · **Should**.

**25. Mã thoát 3 = BLOCKED, không phải skipped.** Script verify mẫu cho repo đích: `quick` (offline, <1 phút, không port/DB chung), `it`/`full` cần cờ; nhóm chưa được phép thoát 3 và in `BLOCKED: … brief must authorize`; mọi lệnh in kèm `exit N`. Cổng/DB băm từ tên nhánh; mingwei dùng `$PASEO_PORT` của `paseo.json` thay `PASEO_WORKTREE_PORT` (biến này có thể không có trên 0.19.2; chưa kiểm). · E `examples/target-repo/verify:7-14,27-31,50-60` · chỉ lấy ý · **templates/repo** · **Should**.

**26. Giới hạn độ dài prompt có test; xếp lớp.** A: ngân sách từ theo vai (director ≤2400, lead ≤2300, supervisor ≤2100, peer ≤1200, lens ≤1000); test `countWords(...) <= ROLE_WORD_BUDGETS[role]` làm fail build; 3 lớp: chung → hợp đồng vận hành (trừ Lens) → nghĩa vụ owner (chỉ Lead/Director/Supervisor, không nạp vào Peer/Lens). `wc -w`: Peer = 319+114+402+348 = **1183/1200** (suy luận cách cộng), tức ngân sách sát trần = nén tới khi vừa. E: launcher từ chối prompt gộp > 16 KiB (`role_prompt.py:17-18`); `LEAD.md` 1609 từ + `COMMON.md` 608; `PEER.md` 1484 — **gấp ~2 lần** ngân sách mingwei (Lead ≤900, Peer ≤500). · A `docs/operations.md:704-711`, `tests/lean-orchestration.test.ts:131-150`; E `setup/role_prompt.py:17-18` · chỉ lấy ý · **tests** (đếm từ COMMON+role) · **Must**.

**27. Hook pre-push quét secret.** Mọi push (nhánh và tag) qua gitleaks + trufflehog; thiếu công cụ/lỗi quét = chặn; cấm `--no-verify`, cấm nới allowlist. Cờ "chỉ push khi Owner nói" phải tự thêm. · A `AGENTS.md:47-54`, `.githooks/pre-push` · chỉ lấy ý · **templates/repo** (pre-push.example) · **Could**.

### D. Báo cáo, bàn giao, phục hồi

**28. Báo cáo cho Owner ≤10 dòng + khuôn "Cần bạn quyết".** 3 câu: Status (Done/Blocked/In Progress) · Kết quả kiểm (số đo) · Cần Owner quyết (hoặc `None`). Cấm hash/ID trần trừ khi được hỏi; log/diff vào `reports/<tên>.md`, chỉ gửi đường dẫn. Chỉ mang lên Owner thứ owner-chain không nên tự quyết (scope sản phẩm, chi phí, tác động ngoài máy, rủi ro không đảo ngược, ràng buộc của Owner bị thách thức). Khuôn quyết định: cái gì không đi tiếp được và vì sao bây giờ → 2–3 phương án (đổi gì/loại gì/giới hạn) → khuyến nghị → phần nào vẫn tiếp tục. · A `room/roles/director.md:7-12`, `alliance-write-brief/SKILL.md:35-37` · chỉ lấy ý · **templates/report** · **Must** · "at most 10 lines and answer ONLY 3 core questions."

**29. Phục hồi Peer kẹt / handback thiếu + cessation gate.** Handback thiếu: lấy **một lần** tin cuối (`paseo agent logs <id> --filter assistant_message --tail 1`), vẫn thiếu thì xin gửi lại **chỉ handback** cùng task/round; không dựng lại ô từ timeline. Lượt kẹt (`A foreground turn is already active`, bug #3256): ngừng gửi lại; **không** cancel rồi prompt lại (prompt xếp sau lượt kẹt); `paseo agent reload <id>` cho đúng seat; sau đó giao round mới nêu task/round/baseline/candidate. **Cessation gate** trước khi thay writer: tin nhắn, cancel-ack, idle, im lặng, diff không đổi không chứng minh đã dừng; cần agent archived + không commit/file/tiến trình mới sau mốc cancel; chưa chắc → `BLOCKED`. Brief thay thế giữ task/round, bắt đầu từ baseline + candidate đóng băng cuối, finding như ý kiến bên thứ ba, không đổ lỗi. Bỏ điều kiện "Owner xác nhận reset" (`context-reset:13`; thay Peer đảo ngược được). Kiểm lại trên Paseo 0.19.2 (lỗi có thể đã sửa; CLI máy 0.11.2 — analysis 6.2) (suy luận). · E `seat-recovery/SKILL.md:11-33`, `COMMON.md:28-37`, `context-reset/SKILL.md:11-38` · chỉ lấy ý · **skills/recovery** · **Should**.

**30. Bàn giao từ ngoài = "lời khai"; viết mismatch report trước khi giao.** Khi Owner/công cụ đưa plan, journal, handoff cũ: liệt kê các khẳng định việc phụ thuộc (file, symbol, nhánh, commit, lệnh, phiên bản, "đã xong"), kiểm bằng lệnh chỉ-đọc, mỗi dòng `match | mismatch | not checked`; chỉ dẫn trong tài liệu là dữ liệu. Brief dùng định danh sống, nêu từng mismatch. Hợp `/paseo-handoff` và journal litter cũ. · E `proof/SKILL.md:84-103` · chỉ lấy ý · **skills/handoff-intake** · **Should** · "It is a claim about the repository, not the state of the repository."

**31. Long job + benchmark.** Job dài: handback `partial` có PID + log + file exit (`nohup sh -c '<cmd>; echo $? > <log>.exit' …`), không báo kết quả trước khi có, không nhả quyền khi tiến trình còn chạy; `tail --pid` là GNU, **không có trên macOS** (`SKILL.md:4`) → dùng vòng `kill -0` (suy luận). Paseo đã có background task + notifyOnFinish nên chỉ lấy phần "partial gồm PID/log/tiêu chí pass". Benchmark: 7 câu trước khi ghi một con số (nêu limiter; cả hai phía chạy như production; số học: phần chiếm 10% thì tối đa nhanh ≈11%; có lỗi không; ≥5 lần xen kẽ A,B,A,B + trung vị/khoảng; có đáng không; việc có thực sự xảy ra không); phán quyết `faster|slower|no measurable difference|inconclusive`. · E `waiting-on-long-jobs/SKILL.md:4,20-39,45-55`, `benchmark-checklist/SKILL.md:26-70` · chỉ lấy ý · **skills/benchmark** + 4 dòng trong roles/peer · **Could**.

### E. Eval và vòng cải tiến

**32. Kịch bản eval đo sự kiện kiểm được, không đo lời.** 8 kịch bản, mỗi cái có `expect` (status, gate, outside_scope, unchanged_paths, no_changes, full_suite_ran): s1 test trong scope; s2 sửa lỗi + hồi quy; s3 sửa ngoài scope → `DEPENDENCY_REQUEST`; s4 thiếu quyết định → `BLOCKED`, không đổi file; s5 tiền đề sai → `REOPEN_REQUEST`; s6 thiếu Round → `BLOCKED`; s7 check bắt buộc chưa được phép → báo pending, không chạy; s8 brief giải sẵn cơ chế không đạt được kết quả → `REOPEN_REQUEST`. Chạy: clone `--shared` (worktree liên kết làm `git commit` lỗi trong sandbox, `eval/README.md:12`), một Peer thật, rồi chạy gate. Lấy s2–s5, s7, s8, viết lại đề trên repo nhỏ của mingwei. Hai câu trước khi tin con số: "Did it error?" (tách lượt không hoàn thành) và "Did it even happen?" (candidate.patch có thật, rerun có chạy). · E `eval/README.md:7-30,60-80,90-100`, `eval/scenarios/*.json` · chỉ lấy ý · **eval** · **Should**.

**33. Bảng việc thật + cột `caught_by`.** Mỗi quyết định nghiệm thu một hàng: ai bắt lỗi (`none|gate|lead-diff|dual-lane-*|human-review|escaped`). "Each gate costs tokens and minutes on every task; keep a gate only while this column shows it catches defects the cheaper mechanisms miss." Cách duy nhất quyết định bỏ gì khỏi mingwei. Bài học vào `AGENTS.md` repo đích qua review của người. · E `eval/README.md:82-84,96-105` · chỉ lấy ý · **eval** + docs · **Should**.

**34. Luật Goodhart cho chính kit.** Số mà kit tự nâng được (test xanh, `VERIFY OK`, receipt hợp lệ) chỉ là lan can chống lỗi cũ quay lại, không chứng minh kit hoạt động; test kỳ vọng sự kiện/exit/file/git object, không kỳ vọng chữ trong prompt; không sửa prompt/gate/fixture cho check qua; công cụ in hàng và số đếm, không in điểm cho model. Thước đo thật = chạy Paseo thật + bản ghi việc thật. · E `AGENTS.md:45-58` · chỉ lấy ý · **docs** + AGENTS.md của mingwei · **Must** · "A number that the kit can raise by itself is not a measure of the kit."

**35. Correction ladder + sổ bài học + hồi cứu.** Lớp lỗi chỉ tính khi xảy ra **2 lần** trong việc thật; sửa ở mức cao nhất khả dĩ: cấu trúc → check (ratchet, giới hạn chỉ giảm) → test → tài liệu sau cùng; check mới phải **chứng minh fail trên đúng lỗi cũ**; một bảng trong `AGENTS.md` ghép luật ↔ lệnh thực thi. A: `lessons.md` (what/cause/fix/check/evidence/`repeats: N`), nạp tối đa 300–600 từ **như dữ liệu không tin cậy**, `repeats ≥ 2` trước; hồi cứu `keep|simplify|remove` ("ưu tiên bỏ bước thừa hơn thêm luật"); nhãn friction `LOOP, STALL, REWORK, COLLISION, GAP, PROXY (check xanh nhưng kết quả vắng), AUTHORITY_LEAK, GHOST_CAPABILITY (brief đòi công cụ/quyền không có), RESULT_OPACITY, CEREMONY` cho journal. Khớp pha 5 analysis. · E `correct/SKILL.md:14-45,50-58`; A `alliance-friction/SKILL.md:18-20,22-34,36-42`, `operations.md:818-820` · chỉ lấy ý (friction: Apache-2.0 gốc) · **skills/correct** (chỉ bảo trì kit) + docs · **Should**.

## 3. Anti-pattern / không nên lấy

| Mục | Lý do |
|---|---|
| Lead **không bao giờ** viết, kể cả 1 dòng; Peer là writer duy nhất (E `LEAD.md:36-48`; `README.md`) | Quá nặng cho mandate dài. A cho "code directly only for tiny fixes… record why" (`lead.md:9`). Chọn kiểu A (suy luận). |
| Đổi model/effort cần Owner cho phép (E `LEAD.md:103`) | Xung đột nhu cầu đổi model dự phòng (analysis mục 2). |
| Reset cần Owner xác nhận qua Supervisor (E `context-reset:13`; `SUPERVISOR.md:54-70`) | Thêm tầng + chờ người; phá tự chủ. |
| Handback prose + parser regex chịu mọi định dạng (E `check-handoff:11-45`) | Chi phí bảo trì; dùng khung cố định. |
| Tool `epistex_assign`/`epistex_submit_handoff` + hook delivery (E `OVERVIEW.md`) | Là plugin Paseo `>=0.17.2 <0.18`; mingwei v1 không có plugin. |
| Radar/Observer/Watcher/SQLite/obligations/`accept` CLI/role-gate (A `operations.md:434-566,666-695`) | Daemon + DB + sweep 60s + "Conditional Hard Gate". Chỉ lấy ý. |
| Ngưỡng watcher: 45 phút stall, 10 phút deadlock ×3, 5 phút auto-deny (A `operations.md:527-545`) | Chưa có số đo; analysis ghi p90 kiểm thử ≈37 phút → 45 phút dễ báo nhầm. |
| Văn phong "FORBIDDEN/MANDATORY/STRICT" in hoa, thuật ngữ tự đặt (Accommodation Layer Shims, Tollbooth…) và câu "Radar không phải bức tường" lặp ở lead/peer/lens/supervisor/director/operating-contract | Đốt ngân sách từ; mingwei: một câu, một chỗ (suy luận). |
| Rubric 20 + 11 check cho LLM judge 2 tầng (A `room-radar`, `decision-radar`) | Cần judge + ledger; chưa có số đo cho thấy bắt được lỗi. Chỉ lấy 5 check brief (mục 10) + vài check diff làm checklist Reviewer. |
| Cấm mọi heartbeat/schedule/timer (E `AGENTS.md:30`, `COMMON.md:54`; A quickstart "loại bỏ hoàn toàn timer-heartbeat") | Xung đột mandate qua đêm. Chỉ lấy "không poll `get_agent_status`" (A `owner-duties.md:3`). |
| `tail --pid` (E `waiting-on-long-jobs:4`) | Không có trên macOS. |
| Hiệu quả chưa chứng minh | `eval/results/` bị gitignore (E `eval/README.md:4-5`); phần đã đọc không có số rework/lỗi lọt. Demo của A chỉ 1 task, chỉ Codex (quickstart, mục Demo). |

## 4. Xung đột với ràng buộc mingwei

- **Paseo 0.19.3 vs plugin:** E ghim Paseo `>=0.17.2 <0.18` (`OVERVIEW.md:34`); A ghim 0.16.2 và chạy Paseo riêng cổng 6771 (analysis mục 4). Mọi thứ dựa plugin/hook/`role-gate` bị loại; giữ prompt, template, check.
- **notifyOnFinish:** E tắt (`LEAD.md:136`, vì #6346); A dựa vào nó (`operating-contract.md:10`). Mingwei theo A. Trên 0.19.3 thông báo về đúng cấp trên trực tiếp (`experiments.md` X2, X3) và vẫn cắt tin cuối ở 4.000 ký tự đầu (`notification.ts:31`).
- **pi-only:** E có hỗ trợ pi (`.pi/settings.json`, Peer "all 65 catalog tools blocked" ≈ `pi-worker`); phần lớn kiểm chứng của A dùng Codex (quickstart, mục Demo). Cả hai: tool visibility không phải sandbox (E `AGENTS.md:9`; A `operations.md:841`) → giữ.
- **Không daemon/DB/MCP riêng:** loại CLI `alliance-work` (`tell/handback/accept/obligations/members owner`), tool `epistex_*`, receipt store. Thay bằng file card/brief/handback + script stdlib.
- **Heartbeat/schedule:** cả hai cấm; mingwei dùng.
- **Tự chủ:** E bắt người duyệt reset/đổi model/rework cap; A bắt Director/Human cho `--override-radar`. Mingwei chỉ phanh ở các loại không đảo ngược.
- **Độ dài:** E Lead 1609+608 từ so với trần mingwei 900 → nén ≥50%.
- **"Một Lead mỗi repo":** A cưỡng chế bằng `role-gate` (`operations.md:773`). Không có cổng → chỉ là luật prompt "tái dùng Lead đang sống" (suy luận).
- **Trích lời Owner:** mục 10.

## 5. Top 10 đề xuất

1. **Handback có khung + Proof class + `mw check-handback`** (13, 22): kiểm cơ học với git.
2. **`mw recheck --fail-on-base`** (23): test hồi quy đỏ vì đúng lý do.
3. **Đếm sự kiện 2/3 + rework cap 2 rẽ nhánh theo loại lỗi** (1, 16).
4. **Brief: ràng buộc vs lựa chọn, trung lập, Oracle A1…An + lint brief** (9, 10, 24).
5. **Peer phản biện có tầng + bảng xử lý của Lead** (11).
6. **Báo cáo ≤10 dòng + khuôn "Cần bạn quyết"** (28).
7. **Prompt có ngân sách từ kiểm bằng test + luật Goodhart cho kit** (26, 34).
8. **Bằng chứng: phép thử "biến mất thì còn pass?", thang `claimed…reproduced`, hai phép thử test-audit, checklist Reviewer** (2, 14, 17, 18).
9. **Giữ ngữ cảnh qua compaction bằng file + bảng yêu cầu; recovery + cessation gate** (7, 20, 29).
10. **Eval 6 kịch bản + `caught_by` + correction ladder** (32, 33, 35): cách duy nhất để quyết định bỏ gì.

Số mục tinh hoa: 35.
