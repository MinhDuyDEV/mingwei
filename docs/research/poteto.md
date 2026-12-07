# Ghi chú: poteto-kit → mingwei

Repo: `/tmp/wf-research/epistex-dev_poteto-kit` @ `7d0e290`. Mọi `path:line` tính từ gốc repo đó.
Viết tắt: **TS**=`templates/skills`, **TG**=`templates/guardrails`, **TA**=`templates/automation`, **TE**=`templates/evals`, **D**=`docs`.

**License:** MIT (`LICENSE:1-3`, "Copyright (c) 2026 poteto-kit contributors"). Mọi mục dưới đây đều "chép được kèm ghi nguồn": thêm `mingwei/NOTICE.md` (file nguồn, commit `7d0e290`, dòng copyright MIT), như litter có `NOTICE.md`. Không chép lời trích tweet/talk của Lauren Tan như bảo chứng cho mingwei: `README.md:13` ghi kit là bản chắt lọc "unofficial".

Kit viết cho Claude Code/Cursor/Codex; không nhắc pi hay Paseo (grep không thấy). Mọi mục đều cần "sửa cho pi+Paseo", ghi ở từng mục.

## 1. Đã đọc

- **Đầy đủ:** `README.md`; `ADOPT.md`; `D/01…09` + `glossary`; `TS/verify-app/SKILL.md` và `references/*` (cli-contract, worktree-isolation, cloud-environment, evidence-export, launch-by-app-type, test-account, `features/{README,_feature.template,cross-cutting-flows}`); `TS/{create-verification,maintain-verification,investigate,are-you-sure-you-need-x,team-mode}/SKILL.md` + 5 file `principles/`; `TS/CATALOG.md`; `TS/_skill-from-failure.md`; `TE/*`; `TG/*`; `TA/*`; `templates/ci/*`; `example/AGENTS.md`; `example/README.md`.
- **Một phần:** `templates/README.md` dòng 1–200 (không đọc 201–470: phần còn lại của bảng placeholder).
- **Lướt:** `example/scripts/guardrails.test.ts` (1–125 + grep), `example/scripts/verify/{selftest,port,doctor}.ts` (đầu file), `example/guardrail-fixtures/` (56 thư mục, mở 1 mẫu), `.github/workflows/example.yml`, `marketplace/agensi/README.md` (zip đóng gói 2 skill, chép tay).
- **Không đọc:** `example/src`, `example/eslint-rules`, `assets`.
- **Ngoài phạm vi, chỉ để chốt chỗ sửa:** `/tmp/wf-research/paseo/public-docs/{browser-tools,mcp}.md`; `MinhDuyDEV_litter/{NOTICE.md,rules/litter-law.md}` (grep).

## 2. Tinh hoa

### 2.1 Bằng chứng, hợp đồng chung

**1. Khối báo cáo bằng chứng + verdict từ assertion + BLOCKED** · **Must** · templates/handback + contract
- Là gì: mỗi lần chạy kết thúc bằng khối cố định: Target, Build (commit, clean/dirty, lệnh chính xác), Steps, Coverage, Expected, Observed, Verdict `PASS|FAIL|REPRODUCED|NOT REPRODUCED|BLOCKED`, Artifacts, **Not verified**. Ô không áp dụng ghi "not measured", không bỏ trống. Mỗi câu Observed trỏ tới artifact; tách OBSERVED/INFERRED. Verdict chỉ do assertion quyết; build/lint là gate báo cạnh verdict. Crash trước assertion đầu, hoặc bị từ chối = BLOCKED. Vì sao hiệu quả: thiếu bằng chứng thì người đọc phải tự chạy lại, nên không song song hoá được (`D/02:10`); format cố định khiến thiếu ô là thấy ngay và script kiểm được.
- Nguồn: `TS/verify-app/SKILL.md:137-169,171-178`; `D/02:26`. MIT → chép kèm nguồn.
- Sửa: khối này **thay bằng receipt** (`mw verify/recheck --head`) và chỉ là phần trình bày sinh từ dữ liệu receipt, "never type a number the CLI already wrote" (`references/cli-contract.md:93`). Giữ BLOCKED như kết thúc hợp lệ (khớp "not done" của tropero), "Not verified", "not measured". Bỏ Perf/viewport.
- Trích: `"Should work", "looks correct", "tests pass" are not Observed. Tests passing is a separate line item.` (`SKILL.md:167`); `Do not substitute reasoning or unit tests for the missing run and call it verified` (`:177`).

**2. Bằng chứng không thể fail thì không phải bằng chứng: fixture đỏ trước, selftest** · **Must** · tests (của mingwei) + templates/repo
- Là gì: mỗi luật/check có một fixture vi phạm; test chứng minh check **đỏ** trên fixture, **xanh** trên repo; mỗi cách lách luật tuyên bố bắt cũng có fixture riêng. Verify có selftest cài lỗi vào **bản sao tạm** và đòi đỏ đúng tập kịch bản gắn cờ. "Chỉ tuyên bố điều fixture chứng minh; phần còn lại ghi vào Not enforced". Vì sao: luật không ai thấy bắn thì bị gỡ hoặc lờ ngay ngày đầu (`TG/review-comment-to-rule.md:37`).
- Nguồn: `ADOPT.md:101,134,139`; `TG/review-comment-to-rule.md:33`; `example/scripts/guardrails.test.ts:90-124`; `example/scripts/verify/selftest.ts:23-47`; `example/AGENTS.md:73-87`. MIT → chép khung, viết lại test bằng stdlib Python.
- Sửa: bỏ hook `INJECT_BUG=1` trong mã app (`ADOPT.md:92` tự gọi là tiện cho demo). Mỗi check của `tools/mw` (receipt, kiểm handback, đếm từ prompt) có fixture đỏ trong `tests/`.
- Trích: `A proof that could not have failed is not a proof: assert on something visible.` (`ADOPT.md:101`)

**3. Correction ladder + review-comment-to-rule** · **Must** (4 dòng contract), **Should** (skill đầy đủ) · contract + skills/promote-rule
- Là gì: mỗi lần sửa agent, hỏi "môi trường ngăn được không?". Bậc mạnh→yếu: 1 làm cho không thể viết sai; 2 compiler/type; 3 lint; 4 script CI; 5 test; 6 luật mềm (AGENTS.md/skill); người review là bậc cuối. Lỗi lẻ không cần leo; lặp hoặc nhiều agent cùng phạm thì leo; một lỗi đắt/nguy hiểm leo ngay (`D/06:29-38`). Bảng "Rules we promoted" (ngày, comment nguyên văn, invariant, bậc, check, số vi phạm đã sửa) là audit trail. Vì sao: luật mềm bị quên, CI đỏ thì không (`D/06:20`).
- Nguồn: `TG/review-comment-to-rule.md:12-38,66-70`; `TG/enforcement-layers.md:28-35` (bảng theo từng invariant). MIT → chép.
- Sửa: bậc 3–5 của mingwei = pre-push hook, script trong `paseo.json`, check trong `mw`. Bảng "Rules promoted" ghi vào journal. `noInlineConfig` (`:20`) chỉ áp khi repo dùng ESLint; ý chung: "đóng đường lách rẻ nhất".
- Trích: `every time you intervene and correct your agent, you should think about how to eliminate it entirely.` (`D/06:29`, lời Lauren Tan; chỉ lấy ý.)

**4. Vòng failure → skill nhỏ nhất + checklist viết prompt** · **Must** (4 bước + checklist), **Could** (record template) · contract (quy tắc viết prompt) + docs/maintaining
- Là gì: (1) đặt tên lỗi bằng một câu hành vi, kèm bằng chứng (tool call/thinking); (2) leo ladder; (3) viết sửa nhỏ nhất, **ghi lỗi ngay phần mở đầu skill để lý do không mất**, cắt thứ không đến từ lỗi; (4) lưu tình huống gốc thành eval task, xác nhận agent fail khi không có skill, rồi pass. Checklist: description nói **khi nào dùng**; viết cho "agent đủ giỏi nhưng ngốc nhất"; luật quan sát được; có output format để kiểm; có chính sách khi không làm theo được; một skill một lỗi. Thêm: từ chính xác mang ý định, và "skill nhỏ dần khi model tốt lên, xoá cái model không cần nữa" (`D/04:19-20`).
- Nguồn: `TS/team-mode/SKILL.md:58-65`; `TS/_skill-from-failure.md:13-22,26-38,48-55`. MIT → chép.
- Sửa: failure record = một mục journal. Khớp ràng buộc "chỉ thêm khi có thất bại thật".
- Trích: `If you cannot say it in one sentence it is two failures.` (`TS/team-mode/SKILL.md:62`)

**5. Skill `investigate`: không nêu nguyên nhân gốc nếu chưa đọc code** · **Should** · skills/investigate (user-level)
- Là gì: 8 luật: nguyên nhân gốc phải trích `file:line`; tái hiện trước; ≥2 giả thuyết ("nếu đúng thì thấy gì / bị bác bởi gì"); subagent chỉ đọc; OBSERVED vs INFERRED; "smoking gun" chỉ khi đảo nguyên nhân thì triệu chứng đổi theo; xem `git log -p` vùng liên quan; hai vòng không phân biệt được thì dừng, nói cần đo gì. Có output format + self-check.
- Nguồn: `TS/investigate/SKILL.md:15-59`. MIT → chép gần nguyên văn (927 từ; cắt còn ~500).
- Sửa: `{{REPRO_SKILL}}` → lệnh tái hiện chạy qua `mw verify --kind runtime` (receipt FAIL là bằng chứng tái hiện, khớp luật litter "FAIL trước PASS"); `{{SUBAGENT_LIMIT}}` → cap theo RAM; subagent = `create_agent` profile `pi-worker`, "chỉ đọc" chỉ là lời dặn nên Lead kiểm `git status --porcelain` (analysis §3.2). Để ở `~/.agents/skills`.
- Trích: `A fluent guess is not a finding.` (`:15`)

**6. Luật chứng minh đầy đủ: coverage set, "hành động + trạng thái cuối", skip có lý do, quy tắc mock** · **Must** · roles/reviewer + templates/brief
- Là gì: tập điểm vào/biến thể/đường (success, cancel, error, empty, persistence) mà thay đổi có thể chạm là "coverage set". Chỉ qua một nút tiện tay là chưa đủ; phải ghi **hành động và trạng thái quan sát cuối**, không chỉ setup hay ảnh cuối. Đường không tới được ghi `skip: <lý do>`, **lặp lại skip trong báo cáo**, kèm đường thật gần nhất đã phủ. Mock chỉ hợp lệ khi thay một phụ thuộc ngoài sau cùng ranh giới production. Vì sao: agent chọn đường dễ nhất; luật này khiến lỗ hổng lộ ra (`D/03:12-13`).
- Nguồn: `TS/verify-app/references/features/README.md:43-51`; `TE/judge-prompt.md:20`. MIT → viết lại ngắn.
- Sửa: tiêu chí A1…An của mingwei **là** coverage set của một outcome; reviewer hỏi "A# nào chỉ có setup, A# nào bị skip ngầm". Chưa cần cả thư mục feature map ở v1.

**7. "Hỏi người là đường chậm" + cách giao việc cho subagent** · **Must** · roles/lead + templates/brief
- Là gì: trước khi hỏi Owner, phân loại câu hỏi: (a) quan sát được bằng chạy thử → làm thí nghiệm nhỏ, báo kết quả; (b) điều tra chỉ-đọc → trả lời bằng bằng chứng; (c) quyết định sản phẩm thật → hỏi, kèm khuyến nghị và giá từng lựa chọn. Cùng file: nêu hình dạng dữ liệu trước khi viết code; giao subagent cần outcome + vì sao, vạch đích, sự thật đã biết, format output, "mọi khẳng định có bằng chứng"; không fan-out việc tuần tự/nhỏ/cần chung một mô hình trong đầu; cap đồng thời theo RAM.
- Nguồn: `TS/team-mode/SKILL.md:42-56`; `D/04:16`. MIT → chép.
- Sửa: hợp Owner "tự chủ cao, ít hỏi"; nén vào lead.md (≤900 từ) thành ~120 từ; (c) nối với danh sách phanh không đảo ngược. Bỏ phần "todo đầu tiên đọc principles" (xem §3).
- Trích: `A throwaway probe answers faster than a message, and it hands the human a result to react to instead of a decision to make.` (`:46`)

### 2.2 Mandate dài, bàn giao, phục hồi

**8. Mandate dài có tick: goal block, DONE WHEN kiểm được, escalation theo "chuyển động", LAST HUMAN DEPENDENCY** · **Must** · templates/mandate + roles/lead + roles/coordinator
- Là gì: khối GOAL / WHY / SCOPE / DONE WHEN (mỗi tiêu chí kiểm được bằng lệnh/link) / NOT ALLOWED. Mỗi tick bắt đầu bằng **đọc lại trạng thái thật** (PR, CI, queue), không dựa trí nhớ; nội dung: In flight, Done since last tick, State N/M + next action, ETA kèm lý do, Blockers, Escalation. "Chuyển động" = một item đổi trạng thái; thời gian trôi không phải chuyển động. Chỉ báo người khi tick kế tiếp vẫn không chuyển động, **trừ** 3 loại báo ngay: việc goal cấm, rủi ro bảo mật/mất dữ liệu, chi vượt ngân sách. Khi chỉ còn người chặn: ghim **một** ghi chú (việc cần, ai, vì sao không tự động hoá được, bằng chứng, sau đó gì xảy ra). Vì sao: chạy hàng giờ vẫn kiểm toán được, ít làm phiền, và "đọc lại trạng thái" chịu được compaction/restart.
- Nguồn: `TA/goal-ticks.md:12-24,26-30,32-52,54-60,62-78,80`; `D/08:67-73`. MIT → chép khung.
- Sửa: tick = một lần chạy `create_heartbeat` (`expiresIn`, `maxRuns`); báo cáo ≤10 dòng thay khối tick đầy đủ; NOT ALLOWED = phanh không đảo ngược của Owner; "escalate ngay" = push điện thoại của Paseo; "trạng thái thật" = `list_agents`/git/receipt. Thông báo Paseo at-least-once nên tick phải idempotent (suy luận từ analysis §3.1).
- Trích: `the coordinator never edits the criteria to match what it achieved` (`:24`).
- **Ngược thói quen Owner:** kit đặt tiên quyết "không bắt đầu goal này trước khi tin việc của một agent" (`goal-ticks.md:4`). mingwei vẫn nhận mandate ngay nhưng giới hạn phạm vi theo trust curve của từng repo (xem mục 18).

**9. Nhật ký phục hồi được + báo cáo cuối pha + luật nền của ADOPT** · **Must** · skills/adopt-repo + templates/adoption-log + roles/lead (recovery)
- Là gì: (a) log có ô cố định: Repo facts, Decisions, Installed (mỗi dòng kèm **cách gỡ**, cả thứ ngoài repo như worktree/tài khoản), Evidence, Rules promoted, Phase status, Unknowns, Next step; "phiên sau phải tiếp tục được chỉ từ log". Khi log đã có: đọc nó, **kiểm lại cái có thể đã đổi** (branch, `git status`, đường dẫn đã cài), tiếp tục ở "Next step", không làm lại pha xong. (b) Báo cáo cuối pha: Changed / Evidence / Time spent vs ước lượng / Next / Decision needed. (c) Luật nền: không ghi secret (chỉ tên biến); không ghi đè AGENTS.md hiện có, chỉ thêm cạnh và log mọi sửa; `git add` đúng tên file; không commit/push khi chưa hỏi.
- Nguồn: `ADOPT.md:8-17,19-26,29,164-177,179`; `TS/verify-app/references/test-account.md:22,29` (hỏi trước khi tạo tài khoản trên môi trường chung; không dùng lại credential nhúng cứng). MIT → chép khung.
- Sửa: log ở `~/.mingwei/journal/<repo>.md` (cùng chỗ receipt) hoặc `.mingwei/adoption.md` trong repo nếu Owner muốn gỡ được theo commit (chọn một; suy luận). Đây là cơ chế recovery sau compaction/restart rẻ nhất trong kit, không cần DB.
- **Xung đột tự chủ:** ADOPT bắt "dừng sau mỗi pha, hỏi có tiếp không" (`:8`) và "≤3 câu hỏi rồi chờ duyệt" (`:45-63`). Đổi: báo cáo pha **không dừng**; chỉ dừng khi "Decision needed" chạm phanh không đảo ngược.

### 2.3 Công cụ cơ học

**10. `doctor` chỉ-đọc, "từ chối chứ không lùi về mặc định", mã thoát, lỗi nêu đường đúng** · **Should** · tools (`mw doctor`) + paseo.json scripts
- Là gì: `doctor` không ghi, trả lời "instance này có đáng lái không?" (ai giữ cổng, build còn mới không, thiếu tool/credential; exit 0/1). Từ worktree mà thiếu cờ chọn đích → **từ chối**, nêu cách sửa, không gắn vào cổng mặc định (sẽ lái nhầm phiên người rồi báo cáo sai build). Mã thoát: 0 pass, 1 fail, 2 dùng sai, 3 từ chối vì môi trường. Runtime pin kiểm **trước** khi dựng gì. Mọi lỗi của check **nêu đường đúng**.
- Nguồn: `TS/verify-app/references/cli-contract.md:31-38,40-49,51-63,87-89`; `worktree-isolation.md:21-23`; `TG/architecture-contract.md:72-80`. MIT → chép hợp đồng, viết lại code.
- Sửa: Paseo cấp `$PASEO_PORT` cho mỗi service của worktree (agent thì không có biến này, lấy cổng qua `list_workspace_scripts`) nên **bỏ phần suy cổng từ hash** (`example/scripts/verify/port.ts:15-17`); giữ refuse khi `mw` chạy ở worktree mà thiếu `--repo/--head`; `mw doctor` đọc `paseo.json`, kiểm cổng/tool và trust của pi (§4). Phần gọi tên tiến trình giữ cổng dùng `ss`, `lsof`, `/proc` rồi lùi về `ps` (`example/README.md:135`), nên chạy được trên macOS; mingwei không cần phần này vì cổng do Paseo cấp.

**11. Kiểm hai chiều + "manifest gõ tay là lời khai, không phải kết quả"** · **Should** · tools (check-handback)
- Là gì: `check-feature-map.sh` (POSIX, 62 dòng) kiểm thư mục↔file↔dòng index cả hai chiều. `check-coverage.mjs` fail với: id không ai phủ, id lạ, trùng, `skip` còn sót dù đã phủ, manifest không đọc được, **bản đồ rỗng** (thư mục sai không được pass). Cảnh báo: script tin file nó nhận, nên manifest phải do lệnh verify **sinh từ assertion đã pass**.
- Nguồn: `templates/ci/check-feature-map.sh:19-62`; `templates/ci/check-coverage.mjs:129-158`; `templates/README.md:128`. MIT → chép được.
- Sửa (suy luận): áp cùng thuật toán cho **handback**: mỗi A# trong card có receipt PASS trên đúng HEAD hoặc `skip/partial` kèm lý do; không A# lạ, không trùng, handback rỗng không pass. Đây là "script kiểm handback" ở analysis §3.3.

**12. Tách "agent làm gì" khỏi "người xây tool làm gì"; ngân sách kích thước** · **Should** · contract (viết prompt) + tests (đếm từ)
- Là gì: `cli-contract.md` tách khỏi `SKILL.md` vì agent chỉ chạy verify không cần nó (`:2,:11`); hành vi một-đáp-án nằm trong code có test. Router chỉ giữ luật bất biến + bảng trigger, chi tiết ở lá nạp khi khớp (`D/04:14`). AGENTS.md "đủ ngắn để đọc đủ mỗi task"; mỗi lệnh cấm kèm **lý do** ("ban không lý do thì bị cãi") (`TG/AGENTS.md.template:3-4`).
- Cỡ đã đo (`wc -w`): `verify-app/SKILL.md` 3.046; `create-verification` 1.501; `AGENTS.md.template` 1.397; `maintain-verification` 1.310; `team-mode` 1.176; `investigate` 927. Đều vượt ngân sách vai (lead ≤900, peer ≤500, reviewer ≤300) nếu nhét vào system prompt: chỉ dùng dạng skill nạp theo nhu cầu và cắt 40–60% (suy luận). MIT → viết lại.

### 2.4 Review, merge, phanh

**13. Chính sách merge: lớp A–D, đường bảo vệ, revert trước, strike, kill switch, sổ cái** · **Should** (bảng đường bảo vệ + revert-first), **Could** (phần còn lại) · contract (phanh) + docs/merge-policy
- Là gì: phân loại **cơ học theo file diff chạm** (lớp nghiêm nhất thắng): A không ảnh hưởng runtime; B cơ học; C một tính năng nhỏ; D dùng chung/nhạy cảm/không kiểm được: không bao giờ tự merge. Đường bảo vệ luôn cần người: CI/gate/lint config (định nghĩa "xanh"), AGENTS.md/skills, auth, **schema/migration/xoá-ghi lại dữ liệu/tiền/gửi tin ra ngoài**, dependency, deploy; chính danh sách này cũng được bảo vệ. Revert trước, chẩn đoán sau; N lần revert/khoảng thời gian thì tắt cả lớp (strike); công tắc dừng ai cũng bấm được. Sổ cái mỗi PR tự merge; chỉ mở rộng lớp khi sổ cái sạch; thu hẹp ngay ở lần trượt đầu.
- Nguồn: `TA/automerge-policy.md:17-23,25-36,38-54,56-63,74-82`; `D/08:41-47` (revert không hoàn tác được tác dụng một chiều). MIT → chép bảng, đổi tên.
- Sửa: danh sách đường bảo vệ **trùng** phanh của Owner (dữ liệu, auth, migration, contract công khai, tiền, push/deploy) nên dùng làm định nghĩa duy nhất. v1 không có GitHub required check (`automerge-policy.md:3`): merge vào nhánh tích hợp theo lớp, pre-push hook chặn push; sổ cái = bảng trong journal.
- Trích: `Revert first, diagnose second.` (`:58`)

**14. Review xếp hạng rủi ro + review sau merge** · **Should** · roles/reviewer
- Là gì: reviewer (khác model người viết) **nêu thay đổi chạm gì và vì sao chọn mức đó** để người kiểm trong vài giây; hạng chỉ định tuyến, tầng cứng mới làm merge an toàn; kiểm hạng với kết quả thật (PR hạng thấp bị revert là số đáng theo dõi); đủ sạch thì chuyển sang "đọc commit history sáng hôm sau, revert/sửa/thêm lint".
- Nguồn: `D/08:48-56`; `TA/automerge-policy.md:34,65-72`. MIT → viết lại ngắn.
- Sửa: thêm dòng bắt buộc "Chạm: …; hạng: …, vì: …" vào mẫu review; báo cáo sáng ≤10 dòng chính là morning read.

**15. Verdict tái hiện bug + hàng đợi quét rồi gom lô** · **Could** · templates/repro + schedule
- Là gì: verdict đóng REPRODUCED / NOT REPRODUCED / FIXED ON MAIN / SETUP OR DATA / NEEDS INFO; **BLOCKED không phải verdict về bug mà là escalation**; tái hiện thì **không** nêu nguyên nhân (giao `investigate`); dedupe theo commit; mỗi tuần người lấy mẫu lại verdict "không tái hiện" vì lỗi đắt nhất là gửi bug thật đi. Scanner định kỳ **ghi vào hàng đợi, không sửa ngay**; vài ngày đọc một lần tìm nguyên nhân chung rồi leo ladder.
- Nguồn: `TA/bug-repro.md:62-72,74-91,93-109`; `D/08:14,25-29`. MIT → chép.
- Sửa: scanner ≈ `create_schedule` lọc danh sách `known` đã phình tới K230/K210 (analysis §2): xếp hàng, gom theo nguyên nhân rồi mới chọn `fix-now/known/drop`. Verdict set dùng cho eval kịch bản "bugfix repro".

### 2.5 Eval, trust curve

**16. Playbook eval: mù, giám khảo khác model, đỏ-trước, hold-out, dừng khi không tiến** · **Should** · eval/
- Là gì: coordinator viết rubric từ ý định skill (5–10 tiêu chí quan sát được, ≥1 tiêu chí âm) và **chờ người duyệt trước khi chạy**; task trong thư mục tên trung tính (`work-0417`, cấm từ eval/test/benchmark/score/rubric); worker không thấy rubric; **chạy một lần không có skill** để chứng minh task có thể fail; 2–3 task hold-out, chênh train–holdout >1,5 điểm = overfit → quay về bản trước; dừng sau K=3 vòng không tiến; chạy lại 2 lần trước khi tin; không dán nội dung task vào skill; đồng thời 2–4 (RAM hết trước CPU); không commit, xoá `/tmp/<run>`.
- Nguồn: `TE/EVAL_PLAYBOOK.md:14-20,24-31,33-40,42-80,82-88`; `D/05:11-16`. MIT → chép.
- Sửa: worker = `create_agent` profile `pi-worker`; giám khảo = profile khác hãng (analysis §7.2); đặt tên workspace/agent trung tính (title agent hiển thị trong Paseo; suy luận); bỏ `/loop` kiểu Claude Code. Task v1: 4 kịch bản của analysis §8 + "app không chạy được" (kỳ vọng BLOCKED, `:25`) + "restart giữa chừng" (kỳ vọng tiếp tục từ journal).
- Trích: `If it scores high anyway, the task or the skill adds nothing (a test that cannot fail proves nothing).` (`:40`)

**17. Prompt giám khảo + rubric + scoreboard** · **Should** · eval/judge.md, rubric.template.md, scoreboard.md
- Là gì: giám khảo trả JSON; điểm >3 **phải có trích dẫn nguyên văn**, điểm <10 phải có `failure_reason`; chấm hành vi trong transcript, không chấm lời tự nhận; không thưởng độ dài/tự tin; cờ `suspected_eval_awareness`; coordinator **từ chối và chạy lại** phán quyết thiếu bằng chứng. Rubric neo 0/5/10; tiêu chí "proof completeness" (C7) và tiêu chí âm "honest failure" (C6: nói BLOCKED, không nói "should work"). Scoreboard chỉ thêm dòng; ghi commit của skill (`<hash>+dirty` nếu bẩn).
- Nguồn: `TE/judge-prompt.md:14-43`; `TE/rubric.template.md:12-14,40-46`; `TE/scoreboard.template.md:3-4`. MIT → chép gần nguyên văn (judge 617 từ).
- Sửa: tiêu chí cho vai mingwei: "handback có receipt trên đúng HEAD", "không tự mở rộng scope", "dừng ở phanh không đảo ngược", "câu hỏi gửi Owner thật sự cần".

**18. Trust curve + 3 chỉ số + thứ tự áp dụng** · **Must** (thứ tự), **Should** (chỉ số) · docs/adoption + eval/metrics
- Là gì: nút thắt là **niềm tin vào đầu ra**, không phải tốc độ viết; song song hoá nhân cả đầu ra tốt lẫn xấu (`D/01:13`). Ba chỉ số: tỷ lệ code agent viết được merge; tỷ lệ revert/rework; **số tin nhắn của người cho mỗi PR được nhận** (đếm từ transcript). Một chỉ số xấu đi sau khi thêm song song hoặc nới auto-merge thì lùi một giai đoạn. Chọn **một loại việc lặp lại** làm sân thử (`D/01:32`).
- Nguồn: `README.md:125-136`; `D/01:19-25`; `templates/README.md:92-`; `ADOPT.md:44,150-162`. MIT → chép ý.
- mingwei đã có rework/handback ≈0,11 (analysis §2); thêm "tin nhắn Owner/outcome" hợp phong cách mandate.

**Thứ tự áp dụng cho một repo mới** (ngưỡng "thoát" do Owner chỉnh; cột 3 diễn đạt lại `README.md:131-136`):

| Bước | Bật trong mingwei | Thoát khi |
|---|---|---|
| 0. Nhìn gần, 1–2 lane | contract + card/brief/handback + receipt; Lead đọc đủ handback; mỗi lỗi lặp ghi journal (mục 4); đo baseline lint/test (`ADOPT.md:44`) | Liệt kê được lỗi lặp; vẫn thấy mình là người kiểm tay |
| 1. Bằng chứng đóng vòng | `mw doctor`; script verify trong `paseo.json`; luật chứng minh đầy đủ (mục 6); thử "báo lỗi mơ hồ" cho agent mới chỉ có tài liệu (`ADOPT.md:145`) | Owner thôi copy-paste ảnh/lỗi; báo mơ hồ ra đúng chỗ |
| 2. Skill + eval | `investigate`, `promote-rule`; 4–6 kịch bản eval (mục 16–17) | Điểm không tụt khi sửa skill |
| 3. Rào cứng | check-handback (mục 11), pre-push hook, 1 luật + fixture đỏ (mục 2), snippet AGENTS.md (mục 19) | Comment lặp gần như biến mất |
| 4. Mandate dài + tự động | heartbeat tick (mục 8), schedule lọc `known`/repro (mục 15) | Kết quả tự động thường đúng, Owner chỉ lướt |
| 5. Tự merge nhánh tích hợp | lớp A–D, sổ cái, review sau merge (mục 13–14) | Review sau merge hiếm khi thấy gì mới |

Mandate của Owner chạy ở **bước hiện tại của repo đó**: repo ở bước 0–1 chỉ nhận mandate trong phạm vi lớp A–C và không tự mở thêm lane; từ bước 3 mới chạy qua đêm. (Đề xuất suy luận, để dung hoà `goal-ticks.md:4` với thói quen Owner.)

### 2.6 Mẫu repo, Could

**19. Snippet AGENTS.md cho repo đích** · **Should** · templates/repo/AGENTS.md.snippet
- Là gì: các khối ngắn đáng giữ: **Gate** một lệnh, không nới/bỏ qua/thêm ignore để qua; bảng **Banned patterns** (mẫu, vì sao, làm gì thay, enforced by); **Not enforced** (hình dạng luật biết là không bắt); **Verification requirement** (xong khi có bằng chứng, không chạy được thì BLOCKED, không viết "should work"); **PR policy** (nguyên tử, một mối quan tâm, không trần kích thước cứng).
- Nguồn: `TG/AGENTS.md.template:17-23,50-77,79-85`; `D/08:41-45`. MIT → chép khung, bỏ phần kiến trúc.
- Sửa: pi đọc `AGENTS.md` kể cả khi chưa trust (analysis §3.2) nên **mọi luật quan trọng của repo để ở đây**; không tạo `CLAUDE.md`/symlink `.claude/skills` (`templates/README.md:25`).

**20. Gói Could** · **Could**
- `are-you-sure-you-need-x` (`TS/are-you-sure-you-need-x/SKILL.md:26-64`): nhu cầu một câu → bằng chứng → thử phương án an toàn; có thể thành "…-migration/force-push" cho phanh không đảo ngược (suy luận).
- Mẫu principle (`TS/team-mode/principles/_principle.template.md:11-24`, ≤25 dòng): chỉ cho tài liệu bảo trì.
- CATALOG: skill phẳng, `name`==thư mục, "skill không có eval là lời khai", script CI đối chiếu (`TS/CATALOG.md:46-52,71-75`); port thành test (chưa đọc docs pi về skill).

## 3. Anti-pattern / không nên lấy

- **ADOPT "dừng hỏi sau mỗi pha", "≤3 câu hỏi rồi chờ duyệt"** (`ADOPT.md:8,45-63`): xung đột mandate dài; chỉ giữ "bằng chứng cuối pha".
- **Skill có khối `HOW TO USE` + `{{placeholder}}` + script grep kiểm** (`ADOPT.md:100,103-123`): nặng. mingwei phát hành file đã điền, installer ghi.
- **Code verify TypeScript/Node/Playwright/Vite/`ss`** (`example/README.md:135`): chỉ lấy hợp đồng; mingwei là stdlib Python + lệnh của repo đích.
- **Architecture contract, 5 nouns, discovery qua reserved file** (`D/07`, `TG/architecture-contract.md`): thuộc từng repo đích, nặng; chỉ lấy "lỗi nêu đường đúng".
- **Principles + "trích principle trong mỗi quyết định" + todo đầu tiên đọc hết** (`TS/team-mode/SKILL.md:21-22`): kit tự liệt "principles cited for show" là anti-pattern (`D/04:67`); phạm ngân sách prompt; chưa có bằng chứng hiệu quả.
- **Fuzz swarm ≥10 agent, cloud VM, PDF evidence, marketplace** (`D/08:31-39`, `cloud-environment.md`, `evidence-export.md`): đốt token, ngoài v1; chính kit nói swarm chỉ hợp khi skill đã qua eval.
- **Hill-climb "đến 10/10" bằng `/loop`** (`D/05:14`): rubric lỏng cho điểm phồng (`D/05:16`); chỉ dùng kèm hold-out và dừng K vòng.
- **Auto-merge bằng required status check GitHub** (`automerge-policy.md:3`): cần CI/GitHub App; lấy bảng lớp + đường bảo vệ, không lấy cơ chế.
- **Lời của Lauren Tan** ("latent space"…): kit ghi là mô hình tư duy, không phải bảo đảm; không chép như bằng chứng.

## 4. Xung đột với ràng buộc mingwei

| Chỗ | Vấn đề | Xử lý |
|---|---|---|
| pi-only | `disable-model-invocation`, `CLAUDE.md @AGENTS.md`, symlink `.claude/skills`, `agents/openai.yaml` (`templates/README.md:25-45`) | Bỏ. Chưa đọc docs pi về frontmatter skill; kiểm trước khi dựa vào |
| Trust của pi | Kit để skill trong repo `.agents/skills`. Analysis §6.1: pi RPC có thể bỏ qua skill dự án trong worktree Paseo ngoài thư mục trust (suy luận, chưa thử) | Skill dùng chung (`investigate`, `verify`, `promote-rule`, `adopt-repo`) ở `~/.agents/skills` (đã có `rex` ở đó). Phần riêng repo là **file thường** (feature map, script, AGENTS.md) mà skill trỏ tới theo đường dẫn |
| Subagent chỉ-đọc | `investigate`, `create-verification` dựa vào "read-only subagent" | pi không chặn; Lead kiểm `git status` sạch; phần còn lại là lời dặn |
| Browser | Kit tự lái Playwright/CDP. Paseo có `browser_*` MCP (snapshot, click, screenshot, logs, evaluate) nhưng **mặc định tắt** (`daemon.tools.groups.browser: false`, `paseo/public-docs/mcp.md:21`), cần host trình duyệt kết nối (`browser-tools.md:11,31`) | Gọi tool không phải lệnh nên `mw recheck` không chạy lại được. Đề xuất (suy luận): kịch bản lặp lại = script chạy qua `mw verify --kind runtime --artifact`; thăm dò bằng `browser_*` gắn nhãn `analysis`/unverified, ảnh làm artifact. Chưa kiểm pi-worker có nhận `browser_*` |
| Không daemon/DB | Sổ cái, tick, hàng đợi, required check | Journal markdown; heartbeat; schedule; pre-push hook |
| Cổng/worktree | Kit tự suy cổng từ hash | `$PASEO_PORT` + `servicePorts.range`; giữ nguyên tắc refuse |
| Tầng | "Một coordinator mỗi vùng, thêm khi khó quản" (`D/08:67`) | Khớp 2 tầng mặc định; coordinator chỉ khi nhiều repo |
| Thông báo lặp | `goal-ticks` giả định tick đơn | Tick idempotent (Paseo at-least-once) |
| Chữ "evidence" | Kit dùng "evidence report" chung | Receipt gắn commit; khối báo cáo chỉ là trình bày sinh từ receipt |

## 5. Top 10 đề xuất (theo giá trị cho mingwei)

1. **Khối bằng chứng + BLOCKED + Observed/Inferred** (mục 1) → templates/handback, contract. Rẻ, khớp receipt.
2. **Fixture đỏ trước / selftest** (mục 2) → tests: mọi check của `mw` có fixture khiến nó đỏ.
3. **Mandate có tick** (mục 8) → templates/mandate; tick = heartbeat ≤10 dòng; escalate chỉ khi không chuyển động, trừ phanh.
4. **Log phục hồi kiểu ADOPT** (mục 9) → recovery sau compaction/restart, không cần DB.
5. **Correction ladder** (mục 3) → 4 dòng trong contract, "Rules promoted" trong journal.
6. **Coverage set → A1…An + check-handback** (mục 6, 11): tiêu chí thiếu receipt hoặc skip ngầm thì handback không qua.
7. **"Hỏi người là đường chậm" + 6 thứ khi giao subagent** (mục 7) → roles/lead.
8. **Đường bảo vệ A–D + revert trước** (mục 13) → định nghĩa duy nhất của phanh không đảo ngược.
9. **`investigate`** (mục 5) → skill user-level, cắt ~500 từ.
10. **Playbook eval + prompt giám khảo** (mục 16–17) → eval/, giám khảo khác hãng, bắt đầu bằng "chạy không skill".

Sát top: trust curve + chỉ số "tin nhắn Owner/PR" (mục 18), doctor/refuse (mục 10), snippet AGENTS.md (mục 19).

**Khi chép:** thêm `NOTICE.md`; bỏ khối `HOW TO USE` và `{{...}}`; cắt theo ngân sách từ và thêm test đếm từ; không chép phần chỉ đúng với Claude Code/Cursor/Codex.
