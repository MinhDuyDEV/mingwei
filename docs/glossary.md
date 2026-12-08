# mingwei: thuật ngữ

Mỗi từ một định nghĩa ngắn và chỗ tra tiếp trong `system-design.md`. Giá trị trạng thái (`PASS`, `ACCEPT`,
`waiting_owner`…) chỉ định nghĩa ở §13; file này không lặp lại.

## Người và vai

| Từ | Nghĩa | Xem |
|---|---|---|
| Bạn (Owner) | Người duy nhất ra quyết định sản phẩm và mở phanh. Lời bạn được chép nguyên văn qua mọi tầng | §6 |
| Supervisor | Agent giữ một goal trong một repo: chia lane, nghiệm thu, tích hợp, báo bạn. Không viết code | §6.2 |
| Lead | Agent giữ một lane: tự làm hoặc chia scope cho Peer, nghiệm thu scope | §6.2 |
| Peer | Agent làm một scope. Không tạo agent khác | §6.2 |
| Reviewer | Agent chỉ đọc, đưa verdict `ok` / `not_yet`. Không có công cụ ghi file | §6.2, §8.7 |
| Director | Cửa thứ hai bạn mở từ repo kit, cho việc trải nhiều repo hoặc khi muốn một chỗ để giao và hỏi: chia goal M thành phần, giao mỗi phần cho một Supervisor con, ra lệnh hạ cánh theo Order. Không viết code | §8.10, §12.4 |
| Supervisor con | Supervisor do Director tạo cho một phần. Kết thúc lượt bằng dòng trạng thái, không có heartbeat, chỉ hạ cánh khi Director bảo | §8.10 |
| Scout | Agent chỉ đọc, trả lời một câu hỏi về code ở một sha, kèm `path:line`, ngay trong tin cuối. Không khuyến nghị, không chạy build hay test | §8.12 |
| Bên giao / bên nhận | Hai đầu của một cạnh giao việc (ví dụ Supervisor giao, Lead nhận; Director giao, Supervisor con nhận). Mọi cạnh dùng cùng một hợp đồng | §6.1 |

## Việc và giấy tờ

| Từ | Nghĩa | Xem |
|---|---|---|
| Goal (`G07`) | Một yêu cầu của bạn, viết thành file: lời bạn, outcome, tiêu chí D#, phanh, Granted | §8.1, `templates/goal.md` |
| D# | Tiêu chí xong của goal (`D1`…`Dn`), kiểm được. Chỉ người giao goal sửa: bạn, hoặc Director với goal của một phần | §8.1 |
| Goal M (`M03`) | Goal của Director, có thể trải nhiều repo: lời bạn, D#, Shared contract, Order, bảng Parts | §8.10, `templates/multi-goal.md` |
| Phần (`M03-a`) | Phần việc của goal M trong một repo, giao cho một Supervisor con; thành một goal `G<nn>` của repo đó | §8.10 |
| Shared contract | Contract giữa các repo của goal M, chép y hệt vào MUST HOLD của mọi phần dùng nó | §8.10 |
| Order | Thứ tự các phần của goal M, cũng là thứ tự hạ cánh. Phần cung cấp contract chung đi trước | §8.10 |
| Lane (`G07-a`) | Một phần của goal giao cho một Lead, chạy trong worktree riêng | §8.2 |
| Scope (`G07-a1`) | Một phần của lane giao cho một Peer | §7.1 |
| Round (`r1`, `r2`) | Lần giao thứ mấy của cùng một lane/scope. Handback mang round cũ bị từ chối | §7.1 |
| Brief | File giao việc cho lane, scope hoặc phần: outcome, giới hạn, tiêu chí A#, base, đường dẫn handback | `templates/brief.md` |
| A# | Tiêu chí nghiệm thu trong brief. Mỗi A# ghi loại bằng chứng (`proof`) cần có | §10.2, §14 |
| Handback | File bên nhận trả việc: trạng thái, từng A# kèm bằng chứng, rủi ro | `templates/handback.md` |
| Receipt | File JSON do `mw verify` ghi sau khi chạy một check: lệnh, commit, kết quả, hash của log | §10.1 |
| Gate (`gate.quick`, `gate.full`) | Lệnh kiểm "xanh" của repo, khai trong `.mingwei.json` ở commit base | §8.8, §15.2 |
| Nghiệm thu | Bên giao kiểm handback (check-handback, recheck, delta, có thể review) rồi quyết `ACCEPT` / `REWORK` / `BLOCKED` | §8.5 |
| Rework | Giao lại cùng lane ở round mới kèm lý do. Tối đa 2 vòng; vòng 3 giao agent mới | §8.6 |
| Reopen | Bên nhận phản biện tiền đề của brief, kèm bằng chứng | §8.6 |
| Hạ cánh | Đưa nhánh goal vào base ở local khi `mw check-goal` qua. Push là việc khác (P5). Phần của goal M chỉ hạ cánh khi Director bảo, theo Order | §8.8, §8.10 |
| Journal | Nhật ký chỉ-nối của repo trong `~/.mingwei/repos/<repo>/journal/`; của Director trong `~/.mingwei/director/journal/` | §7.2 |

## Quyền

| Từ | Nghĩa | Xem |
|---|---|---|
| Phanh (P1–P8) | Loại việc phải hỏi bạn trước: dữ liệu thật, bảo mật, contract công khai, tiền, push/deploy, tin ra ngoài, đổi định nghĩa "xanh", cấu hình toàn máy | §6.3 |
| Granted | Bạn mở một phanh cho một phạm vi có tên, trong một goal | §6.3 |
| Standing grant | Quyền thường trực của một repo, ghi ở `grants.md` | §6.3, §7.2 |
| Bậc niềm tin | Mức tự chạy của một repo (0–5). Goal dài qua đêm từ bậc 4; lùi một bậc khi chỉ số xấu đi | §15.5 |

## Cơ chế

| Từ | Nghĩa | Xem |
|---|---|---|
| Kit | Repo mingwei: luật, prompt, template, `mw`, installer. Không phải sản phẩm | §4, §18 |
| Lát 1 / lát 2 | Hai đợt dựng kit: lát 1 cho việc một repo, rồi 5 lane thật lấy số go/no-go; lát 2 thêm Director và việc nhiều repo | §19.3, ADR-35 |
| `mw` | CLI Python của kit, tạo và kiểm bằng chứng (`verify`, `recheck`, `check-handback`…) | §10 |
| `mw-guard` | Extension pi chặn lệnh theo vai (ví dụ Peer không được `git push`) | §6.6 |
| Provider `mw-<vai>` | Cấu hình Paseo chạy pi kèm luật của vai, `MW_ROLE` và danh sách công cụ bị tắt | §6.5 |
| Profile | Bộ provider/model/thinking có tên trong Paseo, chọn khi mở agent | §19.1 |
| Phòng pi | Thư mục `~/.mingwei/pi-room` thay `~/.pi/agent` cho agent của kit, để lệnh dài không bị đẩy ra nền | §6.5 |
| L0–L4 | Năm lớp chỉ dẫn agent nhận được, từ luật chung của bạn (L0) tới việc cụ thể (L4) | §5.1 |
| Dòng trạng thái | Dòng đầu của tin cuối mỗi lượt (`HANDBACK …`, `HANDBACK inline …`, `QUESTION …`, `WAITING agents …`), để bên giao đọc bằng máy | §8.11 |
| Lượt | Một lần agent làm việc từ khi nhận tin tới khi dừng. Cấp trên được báo khi lượt của cấp dưới kết thúc, trừ lượt chỉ do thông báo của cấp dưới nữa khi Paseo đang theo | §8.11 |
| Lắng | Agent hết việc chờ: không còn agent con chạy, không còn tin trong hàng đợi. Paseo báo cấp trên lần cuối rồi thôi theo | §8.11 |
| Tick | Một lần Supervisor (30 phút) hoặc Director (60 phút) tự thức dậy theo heartbeat để xem goal, nghiệm thu, mở việc kế | §8.9, §8.10 |
| Heartbeat | Lịch đánh thức chính một agent của Paseo (`create_heartbeat`); sống qua restart | §8.9 |
| Schedule | Lịch chạy một prompt trên một agent mới của Paseo (`create_schedule`), ví dụ gate ban đêm | §12.5 |
| Worktree | Bản checkout riêng của một nhánh git, để các agent không giẫm lên nhau | §7.1 |
| Workspace | Đơn vị của Paseo gom agent, terminal, service quanh một thư mục (thường là một worktree) | §7.3 |
| `queue` / `steer` | Hai cách gửi tin cho agent đang chạy: chờ hết lượt / chen vào lượt | §8.6 |
| Compaction | pi tóm tắt lịch sử khi ngữ cảnh đầy; tin nhắn cũ bị nén, system prompt thì không | §5.1, §9 |
| `resumeOnStartup` | Cài đặt Paseo để làm tiếp agent sau restart. Với pi không cứu được lượt bị cắt (X22) | §9 |
| Daemon lab | Một daemon Paseo riêng (`/tmp/mw-lab*`) để thử mà không đụng daemon chính; script ở `paseo/lab/` | `experiments.md` §3.1, §6.1 |
| `repo.json` | File `mw` ghi trong `~/.mingwei/repos/<repo>/` lần đầu chạy trong repo: `repo_id` và checkout, để Director tìm repo | §7.2 |

## Ký hiệu trong docs

| Ký hiệu | Nghĩa |
|---|---|
| ✅ / ◐ / ⚠️ | Có bằng chứng kiểm lại được / đã quan sát nhưng chưa có log / chưa kiểm hoặc suy luận |
| Must / Should / Could | Mức ưu tiên. Must và Should đều được dựng, theo hai lát; Could chỉ dựng khi điều kiện ghi ở mục đó xảy ra |
| [T] [P] [S] [G] [K] [X] [J] [L] [E] [A] | Nguồn tham khảo; bảng ở đầu `system-design.md` |
| ADR-nn | Quyết định thiết kế (§19.4) |
| Xnn | Thí nghiệm (`experiments.md`) |
| Unn | Điều chưa kiểm (§21) |
| Qnn | Câu hỏi cần bạn chốt (§19.5) |
