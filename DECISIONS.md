# Quyết định (ADR)

Chuyển nguyên văn từ `docs/system-design.md` §19.4 ngày 2026-12-09; các mục khác của thiết kế vẫn trỏ tới đây bằng số
ADR. Quyết định mới thêm ở cuối. Không sửa dòng cũ: khi một quyết định đổi, thêm dòng mới ghi nó thay ADR nào và vì sao.

| ADR | Quyết định | Phương án bị loại |
|---|---|---|
| ADR-01 | Tự xây mỏng trên Paseo | Fork tropero hoặc SLP |
| ADR-02 | Luật vai gắn vào provider `mw-<vai>` (`--append-system-prompt`, `MW_ROLE`) ✅ trên 0.19.3 và 0.20.2. Dự phòng: provider gộp `mw`, dòng `MW-ROLE:` trong `settings.systemPrompt`, `mw-guard` nạp vai ✅ (X37), dùng khi Paseo chặn chuỗi provider như 0.20.0 (X33) | Chỉ dùng `systemPrompt` của profile (người gọi phải tự chép, quên là mất luật); skill; tin nhắn đầu; `daemon.appendSystemPrompt` |
| ADR-03 | Supervisor mỗi repo → Lead cho **mọi** lane → Peer/Reviewer. Supervisor không viết code, không tạo Peer. Director là cửa thứ hai (ADR-30) | Supervisor giao thẳng Peer ([A] Director); 2 tầng cứng; 4 tầng cứng ([T]) |
| ADR-04 | Một hợp đồng brief/handback/receipt cho mọi cạnh | Mỗi tầng một định dạng |
| ADR-05 | Goal ([K]) là đơn vị việc của bạn; D# chỉ bạn sửa (goal của một phần: Director, theo D# của bạn ở goal M) | Card + mandate riêng |
| ADR-06 | Cây nhánh goal → lane → scope; merge đi ngược lên; hạ cánh local; push là phanh | Mọi lane rẽ từ `origin/base` |
| ADR-07 | Tin cuối lượt mở đầu bằng dòng trạng thái (`HANDBACK` / `QUESTION` / `WAITING agents`) và ngắn | Đoán ý từ văn bản; dòng trạng thái ở cuối tin (Paseo cắt tin dài ở 4.000 ký tự đầu) |
| ADR-08 | Phanh P1–P8 là danh sách duy nhất | Mỗi prompt một danh sách |
| ADR-09 | Scope theo hành vi; sửa ngoài vùng thì khai báo | Glob fail cứng |
| ADR-10 | Trạng thái là file trong `~/.mingwei`, tách thành `grants` / `notes` / `decisions` / `journal/<tháng>` | Ledger SQLite; một journal chung (litter đã lên 370–624 KB) |
| ADR-11 | Review theo câu hỏi; reviewer khác họ model; chỉ nhận sha | Review mọi việc |
| ADR-12 | Rework 2 vòng, rẽ nhánh ở lần 3 | Vòng lặp mở |
| ADR-13 | Archive con trước cha; không archive khi con cùng workspace còn chạy ✅ (X32) | — |
| ADR-14 | `mw wt-check` trước mọi lần archive worktree; không bao giờ archive với `force`. `mw-guard` giữ cả hai (ADR-36) | Tin `git status`; để luật trong prompt (`force` xoá việc chưa commit, X42) |
| ADR-15 | Mọi skill ở cấp user ◐ | Skill dự án (không nạp trong worktree) |
| ADR-16 | Đường bảo vệ đọc từ base | Đọc từ candidate |
| ADR-17 | Service tính là lên khi cổng trả lời; cổng lấy qua MCP ◐ (X9 ✅, X12 ◐) | Tin `lifecycle`; cổng cứng |
| ADR-18 | Prompt tiếng Anh, báo cáo tiếng Việt | Prompt tiếng Việt |
| ADR-19 | Câu trả lời và rework nằm trong file trước khi gửi tin | Chỉ gửi qua `queue` (sống qua restart ✅ X22, nhưng bị xoá khi archive, và tin bị tóm tắt khi compaction) |
| ADR-20 | Rào theo vai bằng provider (`--exclude-tools`, `disabledTools`) và extension `mw-guard` (thấy cả công cụ Paseo, X40); không viết plugin | Fork plugin epistex (không có license, ghim Paseo `<0.18`) |
| ADR-21 | `met` cần đúng loại bằng chứng brief yêu cầu; mặc định là receipt, `read` chỉ khi brief ghi rõ | `path:line` thay được receipt ở mọi tiêu chí (trái luật 5 của COMMON) |
| ADR-22 | Provider `mw-*` chạy pi trong phòng riêng (`PI_CODING_AGENT_DIR`) với `bash` gốc của pi: `pi-utils` không thay `bash` ở đó (X16, X29) | Gỡ `pi-utils` hoặc sửa `pi-utils.json` toàn máy (đổi cả phiên pi thường của bạn); `autoBackgroundMs` 24 giờ trong phòng (X17: vẫn chạy nền được bằng `background: true`); chạy gate ở nền với `WAITING <job>` (kết quả không bao giờ tới cấp trên) |
| ADR-23 | Verdict của Reviewer nằm trong tin cuối; bên giao lưu ra file | Bỏ `--exclude-tools`, dùng `mw-guard` cho phép ghi trong `lanes/` (kéo `mw-guard` thành Must) |
| ADR-24 | Phục hồi sau restart bằng tick của Supervisor | Dựa vào `resumeOnStartup` (không resume lượt pi bị cắt, X22) |
| ADR-25 | Luật định dạng tin cuối ở cuối build, nói rõ đè L0 (X25) | Một câu trong COMMON (model rẻ bỏ qua) |
| ADR-26 | Supervisor chạy lại gate của lane một lần (`recheck --rerun`) trước khi ACCEPT ([L]) | Chỉ Director chạy lại (mất lớp chặn rẻ nhất với receipt viết tay hoặc gate bị thay) |
| ADR-27 | Vòng 3 của rework giao cho agent mới thuộc họ model khác ([E]) | `update_agent` (giữ ngữ cảnh của hai vòng hỏng) |
| ADR-28 | Dưới Director, Supervisor là cấp dưới mới tạo, dùng dòng trạng thái | Dùng Supervisor có sẵn: nó trả lời người gửi tin đầu (bạn) bằng báo cáo chứ không bằng dòng trạng thái, có thể đang giữ goal khác của bạn, và Director không archive được nó khi xong. (Trước v4 ghi lý do là "thông báo không về Director"; sai, vì tin của Director cũng đăng ký theo dõi, §8.11) |
| ADR-29 | Mỗi goal một Supervisor: goal ghi `supervisor: <id>`. Supervisor mới chỉ nhận goal khi bạn chỉ định: ghi ID của mình, archive Supervisor cũ (heartbeat của nó kết thúc), tạo heartbeat mới, nhắn từng agent lane. Supervisor tỉnh dậy trên goal không ghi ID của mình thì không làm gì (X28, X32) | Supervisor mới tự nhận mọi goal dở (bạn có thể đóng phiên cũ chính để dừng); để hai Supervisor cùng sống và phân xử bằng tin nhắn |
| ADR-30 | Director là cửa thứ hai: bạn mở nó trong workspace của repo kit khi việc trải nhiều repo, hoặc khi muốn một chỗ để giao và hỏi; việc một repo thì bạn vẫn nói thẳng với Supervisor. Mỗi goal M một Director (`director:`); mọi yêu cầu qua Director thành goal M, kể cả khi chỉ một repo | Director là cửa duy nhất cho mọi việc ([A], thêm một chặng và một agent Opus cho việc một repo); Director chỉ bật khi xung đột giữa repo lặp lại (v3) |
| ADR-31 | Scout: agent chỉ đọc, trả lời một câu hỏi ở sha cố định, ngay trong tin cuối; người hỏi lưu và chỉ dùng ở Known facts. Director, Supervisor, Lead được hỏi | Supervisor tự đọc (đầy ngữ cảnh của người trả lời bạn); lane thăm dò cho mọi câu hỏi; Scout chạy test ([P]); Scout đọc working tree |
| ADR-32 | Không nhắn ngang giữa Supervisor của các repo; việc cần repo khác đi qua bạn hoặc Director. Luật ở COMMON luật 4, áp cho mọi vai: chỉ nhắn agent làm việc cho mình (bạn chốt 2026-12-07) | Supervisor nói chuyện thẳng với nhau (mặc định của v3): mỗi bên chỉ thấy repo của mình, và "Owner bên kia đã đồng ý" không kiểm được ([L]) |
| ADR-33 | Nghiệm thu phần bằng `proof: goal`: `check-handback` chạy `check-goal` của repo ở đúng `head` và so D# với A#. Director không chạy lại gate | Director chạy lại done-check (dàn ý v3: giữ Director, người bạn đang nói chuyện, tới 57 phút; lớp chạy lại đã có ở cấp lane, ADR-26) |
| ADR-34 | Cấp dưới không nhắn cấp trên, kể cả khi câu hỏi có thể tới muộn. `QUESTION` đang mở đứng trước `WAITING agents`; tick của cấp trên trả lời câu hỏi chưa được báo (§8.11) | Nhắn lên bằng `send_agent_prompt` với `notifyOnFinish: false`: nhanh hơn, nhưng quên tham số thì hai bên theo dõi nhau và handback có thể im tới 24 giờ |
| ADR-35 | Dựng hai lát: lát 1 là mọi thứ việc một repo cần và mọi thứ prompt của 5 vai lát 1 nhắc tới, rồi 5 lane thật lấy số go/no-go; lát 2 là Director, việc nhiều repo và phần Should không prompt nào nhắc (§19.3; bạn chốt 2026-12-08) | Dựng một lần (chốt 2026-12-07): mọi Must và Should xong trước khi có số đo nào, trong khi Paseo 0.20.0 đã đổi dưới chân thiết kế chỉ sau một ngày (X33), và ngưỡng "thủ tục > 2× việc" của ADR-03 có thể đổi hình dạng mọi thứ phía trên |
| ADR-36 | `mw-guard` xét cả công cụ Paseo: chặn `archive_workspace` có `force` hoặc chưa qua `mw wt-check`; Lead chỉ nhắn agent nó đã tạo, danh sách ghi từ `tool_result` (§6.6, X40, X42) | Để SUP4 và LEAD2 là `GAP` (chỉ có luật trong prompt); tắt hẳn `send_agent_prompt` của Lead (Lead không trả lời được `QUESTION` của Peer); áp luật nhắn cho cả Supervisor (sau ADR-29 nó phải nhắn Lead do phiên trước tạo) |
| ADR-37 | `mw check-goal`: một D# đạt khi mọi A# phục vụ nó `met` trong handback đã ACCEPT và đã merge, và lệnh của D# (nếu có) có receipt PASS ở đỉnh nhánh goal (§8.8) | "Ít nhất một A# đã ACCEPT" cộng `gate.full` (v4.2): một trong hai lane phục vụ D# xong là đủ, A# `not_met` của handback `partial` vẫn được tính, và lệnh của bạn không bao giờ chạy |
| ADR-38 | Model cố định theo vai (bạn chốt 2026-12-09): mỗi provider `mw-<vai>` có danh sách model trong `paseo/providers.json`, mỗi model đúng một mức thinking; installer ghi danh sách vào provider và đặt lại profile nằm ngoài nó; `mw-guard` chặn `create_agent`, `update_agent`, `create_schedule`, `update_schedule` ngoài danh sách (§6.6, §19.1). Lead chỉ có Opus nên vòng 3 của lane là Lead mới cùng model (ADR-27 còn cho Peer); bỏ "giảm thinking cho lane nhỏ" | Profile chỉ là gợi ý (agent tự chép model, chép sai không ai chặn); chỉ dùng `models` của Paseo (`create_agent` qua MCP không kiểm model ở 0.20.2); thêm `--model` vào lệnh provider (Paseo nối `--model` của phiên phía sau); đúng một model mỗi provider (mất model dự phòng, `mw-peer-strong` và reviewer khác họ) |
