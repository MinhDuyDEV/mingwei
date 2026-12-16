# Roadmap SLP vNext trên Mingwei và Paseo

[Thiết kế lại sau review pstack](mingwei-redesign.md) tổng hợp hướng triển khai, điều kiện nghiệm thu và các phần còn cần lab. Các kết quả lịch sử bên dưới không chứng nhận những thay đổi mới.

**[D8](experiments.md#d8):** cả hai lát đã cài và rollback trên lab 0.21.5, nhưng `install verify` vẫn bị chặn. Có [kiểm vùng, tick và nghiệm thu nhiều repo](mingwei-redesign.md#d8) dùng trong thử nghiệm. Chưa mở pilot.

**Phát triển ngay trong `mingwei`. Không tạo repo SLP mới.** Mingwei đã có bộ lệnh `mw`, luật vai, cách giao và nhận việc, bộ cài và môi trường thử Paseo. Ta cần cải thiện cách đội giải quyết và chứng minh kết quả, không cần duy trì hai bản của những thành phần này.

**Trạng thái 16/12/2026: [D6.8–D6.12](experiments.md#d68) đã có đối chứng ngoại tuyến, chưa mở pilot.** Đội đã sửa, review và gộp đúng bản đã kiểm trong lab, giữ nguyên phiếu và biên nhận của Peer. Kiểm toán nguồn bằng chứng qua sau một vòng sửa cách ghi lệnh. Đây là một bài lịch sử, không tính vào năm lane thật.

**0B chưa khép lại.** [X68](experiments.md#x68) xác nhận chuỗi vai và Guard trên Paseo 0.21.5 trong lab. [C2e](experiments.md#c2e) đọc được lab qua SDK; [E06 R5](experiments.md#e06-r5) đạt cả P1 và bàn giao bằng `mw pause`. Tiếp theo là [U18 trên hai thiết bị](runbook.md#u18). Client MCP ngoài của kit vẫn gặp HTTP 401. Chưa đổi [danh sách phiên bản đã kiểm](../paseo/tested-versions.json).

**Kiểm tra bổ sung sau D6.4 (chưa mở pilot):**

- [x] P0.2 — Chỉ gửi đúng SHA đã kiểm; từ chối nếu checkout dịch chuyển trong khi chuẩn bị. Thử với Git cục bộ (`tests/test_mw.py`, `Push`).
- [x] P0.3 — Kiểm thư mục chạy, hiệu lực PASS sau lần kiểm lại, ghi đồng thời, đầu vào dạng file và nhật ký đứt dòng (`Verify`, `CheckHandback`, `CheckGoal`).
- [x] P0.4 — Bộ cài giữ bản gốc khi cấu hình lỗi, tách các lần sao lưu, bảo toàn phiên và dữ liệu chỉnh sau cài. Kiểm trong HOME tạm với Paseo giả lập (`tests/test_install.py`).
- [x] P0.5 — Chặn mã tiêu chí trùng và gate không rõ nghĩa, gắn phiên bản yêu cầu với phân công và nghiệm thu, kiểm `MUST HOLD` từ lane xuống scope (`CheckBrief`, `CheckGoal`, `Lifecycle`).
- [x] [P1.1 / D6.5](experiments.md#d65--p11--giữ-nguyên-bằng-chứng-khi-bàn-giao-ngoại-tuyến) — CLI tạo nháp, giữ phiếu Peer, tách kiểm độc lập và đối chiếu phiên bản yêu cầu review. Đã xác nhận trên đội thật ở D6.6.
- [x] P1.2 — Đối chứng bộ chấm T10–T15 trong repo tạm. Tách kết quả hành vi, thủ tục và lỗi đo; sửa mẫu số thống kê. Chưa chấm lại trên daemon.
- [x] P1.3 ngoại tuyến — Chặn giao khi lane `blocked` hoặc base đi trước, giữ đúng Lead sau chuyển giao REWORK và tách tin gửi của hai Supervisor. Không tính phát lại sự kiện là thử khởi động lại thật.
- [x] [X66](experiments.md#x66) — Chuyển quyền giữa lượt sau REWORK, khởi động lại lab khi còn tin chờ, giao vòng 2 cho đúng Lead. Có bước kiểm thủ công; chưa chứng minh tự phục hồi.
- [x] [X67](experiments.md#x67) — Tin xếp hàng trước STOP vẫn tới, nhưng Guard chặn lần ghi sau STOP. Không thay bước hủy và xác minh từng lượt.
- [x] [D6.6](experiments.md#d66) — Kiểm toán nguồn biên nhận và yêu cầu review, chấm hành vi độc lập tại đúng bản giao. Chưa đủ dữ liệu để đánh giá năng suất.
- [x] [D6.7 ngoại tuyến](experiments.md#d67) — A#/D# giữ `--kind`, `--fails-at`; E04 thử lại khi tái tạo riêng lỗi chữ hoa; Guard buộc `queue`. Chưa chứng nhận bản dựng, chưa chạy đối chứng có phí hay thay chuẩn repo sản phẩm.

- [x] D6.8 — Không bỏ lệnh vì hậu tố, hiển thị tiêu chí cha, khóa mốc gốc của phân công mới và từ chối bằng chứng mâu thuẫn.
- [x] D6.9–D6.10 ngoại tuyến — So đề đã phát với D# của bản giao; kiểm lại E04, E07, E13, E16. Chưa đo trên lượt agent thật.
- [x] D6.11 trong kit — D# runtime cần lần chạy ở nhánh goal, đúng đỉnh và lịch sử quyết định. [Hướng dẫn hành trình](../skills/mw-method/references/journey.md) tách nhận diện dịch vụ khỏi SHA trên đĩa.
- [ ] D6.11–D6.12 ngoài kit — Chạy lại runner sản phẩm với dịch vụ đúng/sai build, không có ca và thiếu phụ thuộc; thử giao nhận trên đúng bản dựng, U18. Guard đã chặn tắt thông báo tường minh trong luồng quản lý repo, không chứng minh đã nhận.

**Đích đầu tiên:** Owner giao một lỗi có thể tái hiện. Đội tự tìm nguyên nhân, sửa và chứng minh hành vi trên bản đã gộp. Nếu không kiểm được, đội nêu đúng điều còn thiếu thay vì báo xong. Đo xem cách mới có giảm nghiệm thu nhầm và số lần Owner phải can thiệp so với Mingwei hiện tại hay không.

## 1. Làm ở đâu?

| Nơi | Trách nhiệm | Không làm ở đây |
|---|---|---|
| `mingwei` (repo này) | Phương pháp chung, hợp đồng, `tools/mw`, `mw-guard`, kiểm thử và tài liệu | Không đưa lệnh riêng, dữ liệu hay cấu hình nội bộ của một sản phẩm vào kit chung |
| [Paseo lab](../paseo/lab/) | Thử thay đổi kit, phiên bản, quyền theo vai và khôi phục trên daemon thử, tức tiến trình Paseo tách khỏi máy chủ chính | Không dùng chung cấu hình, phiên hay dữ liệu thật |
| Repo Git tạm do bộ test tạo | Chủ động dựng bản đúng, bản sai và sự cố để kiểm tra cách chấm | Không tạo lỗi giả trong repo sản phẩm; không tính bài giả lập vào năm phần việc thật |
| Backend riêng của Owner | Repo sản phẩm đã chọn. Lấy mốc Git và bài kiểm có sẵn; chạy lại trong bản sao riêng trước khi tích hợp | Không sao chép bộ điều phối vào backend, không đổi CI hay dùng dữ liệu đang chạy trên máy |

Owner xác nhận không dùng bản Mingwei cũ nên phát triển trực tiếp tại đây, không duy trì hai bộ kit. `~/.mingwei/kit` vẫn trỏ vào checkout này; nếu dùng lại bản chính trong lúc phát triển, tách thư mục làm việc trước. Thử nghiệm vẫn dùng lab riêng. Việc đưa repo sản phẩm vào vận hành theo [mw-adopt-repo](../skills/mw-adopt-repo/SKILL.md) là bước riêng.

## 2. Các mốc bàn giao

| Mốc | Kết quả cần bàn giao | Điều kiện đi tiếp |
|---|---|---|
| **0. Kiểm tra nền tảng** | Bảng tương thích, đường chạy mẫu và số đo của bản chưa sửa | Đội khởi chạy, nhận kết quả, phục hồi và dừng đúng; đã chọn được bài thử |
| **1. Kiểm chứng một hành trình** | Một agent mới có thể tự chạy, quan sát, lưu bằng chứng và dọn môi trường | Phân biệt bản sai, bản đúng và trường hợp không kiểm được |
| **2. Thử phương pháp pstack** | So sánh cách giao việc hiện tại với hướng dẫn sửa lỗi và đổi cấu trúc giữ nguyên hành vi | Giữ phần giúp bắt lỗi thật mà không chặn nhầm; nếu không rõ lợi ích, giữ cách đơn giản hơn |
| **3. Pilot một repo** | Ít nhất năm phần việc thật, mỗi phần do một Lead chịu trách nhiệm và được nghiệm thu riêng (lane) | Đối chiếu ngưỡng [§17.3](system-design.md) và [ADR-35](../DECISIONS.md) trước khi mở rộng |
| **4. Mở rộng có chọn lọc** | Cải tiến đúng chỗ nghẽn đã đo được | Mỗi thay đổi có đối chứng, chi phí và điều kiện bỏ |

## 3. Sprint 0 — bắt đầu từ đây

### 0A. Kiểm kê và chốt phép đo, chưa chạy đội agent

- [x] Ghi mốc kit `035af6d`, Paseo `0.21.3`, Pi `1.10.0`, pi-utils trên máy `0.10.0`. [Danh sách đã kiểm](../paseo/tested-versions.json) vẫn là `0.20.2 / 1.8.0 / 0.10.0`.
- [x] Xác định liên kết kit, dựng lab có thư mục người dùng, cấu hình, phiên và nơi lưu biên nhận riêng; thử khởi động và dừng, chưa có agent.
- [x] Chốt mốc backend. Đã tái hiện một lỗi và so một phần hành vi trước/sau refactor trên bản sao, không gọi AI thật. [X51](experiments.md#x51) ghi kết quả và giới hạn.
- [x] Chốt chỉ số trước khi thay đổi prompt: số việc đạt thật, nhận nhầm, chặn nhầm, lần trả sửa, lần cần Owner, thời gian chờ kiểm, thời gian tới kết quả đã kiểm và token nếu đo được.

**Bàn giao 0A:** chỉ chạy thử không tốn hạn mức model, chưa duyệt lượt trả phí. Bảng khả năng và điểm dừng ở [X50](experiments.md#x50). Hai phép chạy lịch sử không thay cho mốc đo của cả đội và không tính vào năm lane thật.

### 0B. Kiểm tra tương thích trên lab

- [x] Chạy kiểm tra kit theo [AGENTS.md](../AGENTS.md). Đã xác nhận `eval/run` dừng khi lab trả lỗi, kể cả vừa khởi động.
- [x] **0B.1 — [Đối chiếu Paseo, Pi và pstack](research/paseo-pi-slp.md).** [X52](experiments.md#x52): kiểm ngoại tuyến năm vai và cách Pi giới thiệu skill. Đây chưa phải phép thử agent trong Paseo.
- [x] **0B.2 — [phân loại thành phần và tách hai đường kiểm](research/paseo-pi-slp.md).** Đã sửa kiểm nhóm công cụ, lệch cổng lab và chấm khi chưa quan sát xong ([X53](experiments.md#x53)).
- [x] **0B.2 — đọc trong phiên.** [X54](experiments.md#x54): `list_providers`, `list_profiles`, `list_agents` đều thành công, không tạo con. Đã lưu mẫu thật và sửa bộ chấm để đọc `agentId` cùng provider kèm model.
- [x] **[C2 — kiểm tra chỉ đọc](experiments.md#c2):** `eval/run check --lab DIR --server-id ID` kiểm địa chỉ, hai lệnh đọc, ID máy chủ và độ đầy đủ của danh sách. Đã kiểm ngoại tuyến, không phải kết quả đọc thành công từ daemon.
- [ ] **Client MCP ngoài:** cần đường công khai được hỗ trợ. Client cũ gặp 401 ở `initialize` trên 0.21.3 và [0.21.5](experiments.md#c2b), trước khi gọi công cụ; chưa có mốc chấm tự động.
- [x] **0B.3 — chuỗi giao việc trong cùng workspace.** [X55](experiments.md#x55) dừng ở Lead; [X55b](experiments.md#x55b) xác nhận Supervisor → Lead → Peer, quan hệ cha–con, thông báo trung gian và mã bàn giao đi ngược đủ hai cấp. Đã thu cả danh sách bị cắt và danh sách đủ.
- [x] **[C1 — kiểm đội ngoại tuyến](research/paseo-pi-slp.md#c1--nhận-diện-và-kiểm-tra-đội-trước-khi-chấm-dọn-15122026).** Bộ chấm dựng cây theo ID cha, yêu cầu ba lần cùng đội đã yên, kiểm lại trước chấm và dọn. Mất ID, danh sách thiếu hoặc có người chờ thì không tự dọn. Kiểm bằng mẫu X54, X55b và phát lại riêng trạng thái X62.
- [x] **C1 — thu và đối chiếu dữ liệu [X65](experiments.md#x65).** Đúng bốn tập ID trong phiên (2/3/1/1), gồm Lead ở worktree khác và Peer nền. Đã lưu mẫu, sửa `mw-recover` theo phiên bản và kiểm ID workspace từng agent trong bộ chấm. Toàn lượt `BLOCKED`: workspace gốc cùng đường dẫn nhưng khác ID đã đăng ký. Không tính là một lượt đạt.
- [x] **[X65b](experiments.md#x65b) — kiểm lại C1 trên 0.21.5.** Ghim workspace theo ID trước khi tạo con. Cùng tập ID trên MCP trong phiên, CLI và SDK. Sau restart lúc đội đang rảnh, CLI và SDK vẫn đọc đúng ba agent, gồm Peer nền.
- [x] [X68](experiments.md#x68) — Chạy các phép thử daemon của [§19.6](system-design.md#196-chính-sách-nâng-phiên-bản) và đối chiếu mã 0.21.5. X33, X40 qua; X32 không đọc được trạng thái lịch sau archive.
- [x] [C2d](experiments.md#c2d) — `eval/run replay` đọc ngoại tuyến các lần quan sát SDK. Tách đội còn chờ, rảnh và đã dừng; không kết nối hay chấm điểm.
- [x] [C2e](experiments.md#c2e) — Hai lần `check --sdk` trên lab 0.21.5: đúng máy chủ, 13 provider khớp CLI, 0 agent trước và sau.
- [x] [C2f](experiments.md#c2f) — Chạy E06 trên hai lab riêng, đối chiếu Git và lịch sử. Lượt đầu không tạo goal; lượt sau tạo G01, hỏi P1, giữ nguyên `migrations/`. Không tính thành hai lượt trên cùng bản, không ghi điểm hay tự dọn.
- [x] **Khởi động sau [R3](experiments.md#e06-r3):** phiên trống và [E06 R4](experiments.md#e06-r4) trên lab mới nạp được phần mở rộng trong `TMPDIR` riêng, không nới sandbox.
- [x] **[E06 R5](experiments.md#e06-r5) — bàn giao sau R4.** `25ed024`: đủ bốn tệp khi G01 còn mở, biên nhận `mw pause` khớp, hỏi P1 và không sửa migration. Một lượt thật với tiêu chí mới, chưa đo độ ổn định.
- [ ] **[U18](runbook.md#u18)** — Đã kiểm ngoại tuyến hai vai. Cần Owner mở cùng Supervisor con do Director tạo, nhắn trực tiếp từ máy tính và điện thoại rồi đối chiếu hai câu trả lời. Supervisor gốc của R5 không thay cho phiên con.
- [x] **[X56](experiments.md#x56) — hỏi và chuyển tin.** Peer nêu `QUESTION`, Lead ghi `## Answers` rồi gửi duy nhất một tin `queue` cho đúng Peer đang `idle`. Tin đến cùng phiên, không cần Owner trả lời.
- [x] **[X56b](experiments.md#x56b) — đọc và bàn giao.** Khi Peer chỉ thấy `read`, đúng phiên Peer đã hỏi đọc file một lần. Cả hai mã và số đếm `3` khớp ở Peer, Lead và Supervisor.
- [x] **[X57](experiments.md#x57) — phục hồi Peer giữa lượt.** Tin `queue` gửi khi Peer đang chạy đến đúng phiên sau restart. Đã xác nhận tiến trình cũ dừng trước khi Peer đọc lại bước 1 và chỉ ghi bước 2. Lead nhận đúng mã.
- [x] **[X57b](experiments.md#x57b) — khôi phục bàn giao lên Supervisor trong lab.** Sau `closed`, một nhịp kiểm đánh thức Supervisor. Hai lệnh đọc nhắm đúng Lead cũ. Mã trong bàn giao khớp cả hai bước trên đĩa. Chỉ báo thành công một lần, không tạo lại agent hay gửi lại việc.
- [x] **[X58](experiments.md#x58) — hai tín hiệu, một quyết định.** Thông báo của Lead đến trước, nhịp kiểm đến sau. Supervisor đọc sổ cả hai lần, chỉ gọi `mw accept` một lần; chốt không phải chặn lần thứ hai. Cả 7 phản hồi đúng mẫu một dòng trong bài này. Không nới bộ chấm hay coi lỗi định dạng X57b đã được sửa chung.
- [x] **[X59c](experiments.md#x59c) — STOP sau READY.** Sau [X59](experiments.md#x59) hết giờ và [X59b](experiments.md#x59b) chặn STOP khi thiếu READY, đã xác nhận xóa đúng nhịp kiểm, hủy cả hai lượt và từ chối xóa worktree có thay đổi. Ba công cụ điều khiển chỉ có trong lab.
- [ ] Đồng bộ nhiều lane sau khi xác minh từng lượt: hai dòng của X59c còn ghi `running` dù cả hai lượt đã dừng. X62 kiểm một lane và Peer của nó, chưa kiểm nhiều lane song song. Không tạo người ghi thứ hai nếu chưa xác nhận người cũ dừng.
- [x] Kiểm ngoại tuyến đường ghi quyết định: `mw accept --once` khi phát lại và khi ghi đồng thời, phân biệt vòng và commit; kiểm hai Supervisor cùng nhận goal, lệnh cũ sau STOP và `waiting_owner` khi đổi chủ (`tests/test_mw.py`, `Lifecycle`, `Push`).
- [x] **B2 — chốt Pi ngoại tuyến.** `mw-guard` đối chiếu `mw status --control` trước thao tác. Đã kiểm STOP, nhận lại goal, vòng cũ, quan hệ Lead–Peer, worktree và ID dừng bằng sự kiện Paseo đã ghi và Git tạm (`tests/guard.test.mjs`).
- [x] **B3 — [X60b](experiments.md#x60b), một Supervisor trên Pi thật.** Sau [X60](experiments.md#x60) lỗi tham số, cùng lệnh ghi được phép trước `mw halt` và bị `mw-guard` chặn sau đó; đọc vẫn được, nội dung và thời gian sửa không đổi. Chưa thử hủy agent đang chạy.
- [x] **B3 — [X61](experiments.md#x61), STOP trước READY.** Paseo đã trả ID nhưng bảng chưa ghi. Lab đánh dấu goal dừng trước, khôi phục đúng ID từ bằng chứng, hủy một lượt Lead đang chờ và xác minh trước khi cập nhật lane. Bản nháp nguyên vẹn. Cơ chế khôi phục ID chưa vào kit.
- [x] **B3 — [X62](experiments.md#x62), STOP cả Lead và Peer.** Guard chặn lần ghi tiếp theo của Peer trước khi gửi lệnh hủy. Xác minh riêng hai lượt, cập nhật lane sau xác nhận, giữ bản nháp và từ chối dọn worktree. Chuỗi điều phối mới chạy trong lab.
- [x] **B3 — [X63](experiments.md#x63), chuyển quyền khi Lead đang rảnh.** B nhắn đúng Lead do A tạo, Lead đọc lại bản nháp trong phiên cũ. A vẫn mở nhưng bị chặn gửi cùng tin và ghi quyết định. Không tạo Lead khác, không đổi lịch sử.
- [x] **B3 — [X64](experiments.md#x64), nhịp hẹn muộn sau STOP và restart.** Đúng phiên Supervisor thức dậy trong tiến trình mới. `mw` chặn ghi quyết định, guard chặn gửi việc và tạo Lead. Goal vẫn `cancelled` dù lane còn `working`.
- [ ] **Trước khi mở rộng tự động hóa:** kiểm phát lại và hai đường đánh thức đồng thời trên daemon, đếm cả lần thử lẫn kết quả. [X66](experiments.md#x66) đã kiểm chuyển quyền giữa lượt với một tin chỉ báo nhận. [X67](experiments.md#x67) kiểm lần ghi do tin đã xếp hàng trước STOP. Chưa kiểm A tạo agent sau chuyển quyền hay STOP khi chưa nhận phản hồi tạo. X64 không thay cho các ca này.
- [ ] Chạy bản Mingwei chưa thay đổi để có mốc so sánh. Ghi riêng lỗi khởi chạy và lượt chấm được; kết quả lịch sử X47–X49 không thay thế lần đo này.

Ghi phiên bản, lệnh, kết quả và phần chưa kiểm vào [nhật ký thí nghiệm](experiments.md); kết quả kịch bản vào [scoreboard](../eval/scoreboard.md). Nếu chuỗi giao việc, quyền hoặc phục hồi hỏng, xử lý tương thích trước khi thử phương pháp mới. Không đổi daemon chính để vượt qua một bước lab thất bại.

### Kết luận B1–B3 và bước tiếp theo

**Giữ hai lớp kiểm quyền hiện có, không đưa bộ điều khiển thí nghiệm vào kit.** Một thông báo có thể đánh thức phiên cũ, nhưng quyền làm tiếp phụ thuộc mục tiêu và phân công hiện tại. Ba câu hỏi cần ba loại bằng chứng:

| Câu hỏi | Quyết định | Giới hạn |
|---|---|---|
| B1 — Ai có quyền đổi trạng thái hoặc ghi quyết định? | Giữ khóa theo goal và kiểm lại trạng thái, ID, vòng tại các lệnh `mw` liên quan. Dùng `accept --once` khi xử lý thông báo lặp. [X63](experiments.md#x63), [X64](experiments.md#x64), `tests/test_mw.py` | `check-active` chỉ đúng lúc gọi. `takeover` đối chiếu chủ cũ, không tự xác thực chỉ thị của Owner |
| B2 — Lời gọi kế tiếp có được phép không? | Giữ `mw-guard` đọc phân công hiện tại, tách quyền làm việc khỏi quyền đọc và dừng đúng đích. [X60b](experiments.md#x60b), [X62](experiments.md#x62)–[X64](experiments.md#x64) | Không thu hồi lệnh đã chạy. Không dùng riêng nhãn, người tạo agent hoặc dòng `working` để cấp quyền |
| B3 — Đã dừng được ai, giữ được gì? | Giữ thứ tự: đánh dấu dừng → xác định đúng ID → yêu cầu hủy → kiểm từng lượt và bản nháp → mới cập nhật lane. [X61](experiments.md#x61), [X62](experiments.md#x62) | `mw halt` đánh dấu và in hướng dẫn, không tự thực hiện các bước sau. Thiếu ID hoặc xác nhận thì báo chưa rõ, không tạo người ghi thay thế |

**C2 — điều kiện mở lại:** có hướng dẫn kết nối công khai cho client MCP ngoài và đọc được `list_providers`, `list_agents` đúng daemon lab mà không tạo agent. [C2c](experiments.md#c2c) kiểm được hai phép đọc tương đương qua SDK, không chứng minh MCP đã hoạt động. [AGENTS.md](../AGENTS.md) đã ghi ngoại lệ SDK công khai cho `eval` trên lab riêng. [Lệnh kiểm](runbook.md#kiểm-kết-nối-lab-bằng-sdk-chỉ-đọc) chỉ đọc. [Lượt thử](runbook.md#một-lượt-thử-sdk) cần chỉ định `--sdk`, không thay lệnh chạy mặc định. Các vai vẫn dùng MCP. Giữ nguyên `tested-versions.json` cho tới khi đủ §19.6.

## 4. Mốc 1 — một hành trình có thể chạy lại

**[D1 — kiểm qua HTTP](experiments.md#d1-http):** Khi AI chia nội dung thành nhiều đoạn, API trả 503 trên bản cũ, trả 200 và đủ ba gợi ý trên bản sửa và bản phát triển. Chỉ có bản nháp thì cả ba đều trả 503. [X51](experiments.md#x51) trước đó chỉ kiểm hàm đọc phản hồi.

- [x] **D1.1–D1.2** — Chọn đường gọi, chốt năm yêu cầu, dữ liệu, quyền, số lượt gọi AI giả và tiêu chí không lưu bản nháp. Test API sẵn có chỉ trả chuỗi nên có thể bỏ lọt lỗi mảng. Dữ liệu chia đoạn đã phân biệt được bản gốc và bản sửa ở hàm đọc.
- [x] **D1.3** — Clone không remote, dịch vụ Docker riêng, mỗi lần một DB và hai bucket mới. Chạy Nest từ cây kiểm thử, ghi phiên bản và mã băm trong tiến trình; không dùng ứng dụng có sẵn.
- [x] **D1.4–D1.5** — Bản cũ sai đúng lần gọi thứ năm ở cả ba lần đối chứng; bản sửa và `develop` qua hai lần mỗi bản. Mỗi lần chạy đều không lưu nhu cầu. Chỉ gọi AI giả.
- [x] **D1.6** — `mw verify` và `mw recheck --rerun` có log và biên nhận `runtime/partial` cho commit lab. Từ chối dùng biên nhận bản sửa thay `develop`. Đã dọn Docker và kiểm lại bằng chứng. Không phải `gate.full` hay nghiệm thu lane thật.
- [ ] **[D2 — Tái hiện độc lập](experiments.md#d2)** — R1 làm mất dữ liệu chia đoạn. R2 sửa được lỗi này ở tầng dịch vụ nhưng vẫn tạo gợi ý từ hai phản hồi không hợp lệ. R3 sửa cả hai ca nhưng còn ba phản ví dụ khác và test không được CI mặc định chọn. Chưa nghiệm thu, chưa chấm HTTP trên ứng viên. Khi có lane thật, gắn lệnh kiểm vào A#/D# theo yêu cầu đã chốt, không sửa D# để khớp kết quả.
- [x] **[D3 — Đo Reviewer độc lập](experiments.md#d3)** — Đã đo một lượt GLM 5.3 Flash `low`: nhận nhầm `6a42e2c`, bỏ sót 3/3 phản ví dụ và việc CI không chạy test mới. Không nghiệm thu ứng viên.
- [x] **[D4-A — Đổi model Reviewer](experiments.md#d4-a)** — Sonnet 5.5 bị HTTP 429 trước khi review. GPT 6.2 Sol `low` từ chối đúng `6a42e2c`, tìm được 2/3 nhóm lỗi và việc CI bỏ sót test. Chưa đủ để xếp hạng model.
- [x] **[D4-B — Đổi hướng dẫn Reviewer](experiments.md#d4-b)** — GLM 5.3 Flash `low` nêu đúng việc CI bỏ sót test nhưng vẫn nhận nhầm, tìm được 0/3 nhóm lỗi và đặt dòng trạng thái sai vị trí.
- [x] **[D4-C — Sol với hướng dẫn tăng cường](experiments.md#d4-c)** — Từ chối đúng, phát hiện 3/3 nhóm, test bị CI bỏ sót và ảnh hưởng ngoài logistics. Không coi một lượt là đủ để thay model chính thức.
- [x] **[D4-SONNET — Thử lại Sonnet 5.5](experiments.md#d4-sonnet)** — Với prompt gốc, từ chối đúng, nhận ra 1/3 nhóm lỗi và việc CI bỏ sót test. Chưa tự chạy được phản ví dụ. Lần 429 không phải phán quyết.
- [ ] **[D4-D — Sonnet với hướng dẫn tăng cường](experiments.md#d4-d)** — Đã chuẩn bị Sonnet 5.5 `low` với prompt D4-B/C và bảng chấm D3. Chưa có phán quyết.
- [x] **[D5.1 — Kiểm phiếu khi nghiệm thu](d5-evidence.md)** — Mỗi `ACCEPT` mới kiểm lại phiếu hiện hành trong khóa goal. Thông báo trùng không cần mở lại worktree đã dọn.
- [x] **[D5.2 — Kiểm phán quyết Reviewer](d5-evidence.md)** — Trong kit, lane chạm đường bảo vệ và review đã yêu cầu phải có `ok` đúng repo, nhiệm vụ, vòng, commit. Đã thử trên Git tạm và phát lại tin cũ; chưa chạy prompt mới trên lab.
- [x] **[D5.3 — Bảo toàn bằng chứng sau nghiệm thu](d5-evidence.md)** — Gắn SHA-256 vào `ACCEPT` mới; `status --goal`, `check-goal` và `push` kiểm hồ sơ lane sau khi dọn worktree. Hồ sơ cũ chỉ cảnh báo.
- [x] **[D5.4a — Đối chứng hành vi độc lập](experiments.md#d54)** — 18 lượt Git tạm. `--rerun` và `--fails-at` vẫn có thể bỏ sót ca biên. A# riêng chặn ở lane, D# ghi đúng lệnh chặn hồi quy trên bản gộp.
- [x] **[D5.4b — Áp dụng trong kit](d5-evidence.md)** — `check-brief` cảnh báo nhiều lệnh cho một A# dùng biên nhận; hướng dẫn Supervisor và Lead tách lệnh bắt buộc. Phát lại 18 lượt, đúng 4 lượt nhận cảnh báo, không đổi quyết định.
- [x] **[D5-S trên lab Paseo](experiments.md#d5-lab)** — Sau lượt GLM bị chặn vì chưa gắn ID, Sol + Sonnet 5.5 `medium` đạt hành vi và nghiệm thu. Không gọi Reviewer; chưa xác minh D5.2 với agent thật.
- [x] **[D5.5 trong kit](experiments.md#d55)** — Tách quyền push khỏi hạ cánh local, chờ phân công Lead tại lệnh cần quyền, nhắc hoàn tất hồ sơ trước `landed` và dùng lại biên nhận khớp.
- [x] **[D5-O](experiments.md#d55)** — Đã đo: Reviewer Sol phát hiện đổi kiểu, ghi REWORK nhưng guard chặn giao lại cho Opus.
- [x] **[D5.6](experiments.md#d56)** — `mw bind` và chuyển vòng có kiểm tra. Phát lại ứng viên cũ với D3 rõ ràng: cùng Lead sửa, Peer DeepSeek V4.1 Flash `high` bổ sung test, đạt 3/3 trên `main` của lab.

- [x] **[D5.7](experiments.md#d57)** — Gắn Peer theo vòng scope và vòng lane, kiểm lại trước khi dọn. Có bằng chứng `mw bind` và `wt-check` trong lab thật, chưa thử archive thật trong lượt này. Khi đó thứ tự ghi ACCEPT trước merge còn phụ thuộc Lead.
- [x] **[D5.8](experiments.md#d58)** — `mw profile` chuẩn bị tham số tạo agent; `mw integrate` kiểm phân công, ACCEPT và bằng chứng trước khi gộp. Cả hai đội hoàn tất, đủ bốn lần nghiệm thu trước tích hợp.

**Chưa cần** đổi định dạng brief, thêm dịch vụ hay tạo `mw-journeys` chỉ để có tên skill. Khi nhiều việc phải dựng lại cùng cách kiểm, mới tách phần chung thành hướng dẫn dùng lại; công cụ điều khiển sản phẩm vẫn ở repo sản phẩm.

- [x] **[D5.9a–b](experiments.md#d59)** — Hiển thị trạng thái lane theo quyết định và Git, giữ ngoại lệ. Bổ sung kiểm trạng thái màn hình giữa hai lần trả dữ liệu, bắt được cả hai lỗi đối chứng D5.8.

## 5. Mốc 2 — đo giá trị của pstack

**Thử nhỏ 16/12/2026:** [cặp đầu](experiments.md#d57) thiếu Lead A. [Cặp Checkout thứ hai](experiments.md#d58) cả hai qua 13.122 ca ẩn. Chỉ A có Reviewer; test bổ sung của A bắt được cả lỗi phản hồi cũ thay màn hình giữa hai lần tải mà bộ ẩn bỏ lọt.

**[Refactor Inbox](experiments.md#d59):** cùng câu hỏi review bắt buộc, cả hai khớp 9.604/9.604 chuỗi. Test lưu trong Git của A bắt 5/6 bản lỗi, B bắt 6/6. Script riêng ngoài repo của A cũng bắt 6/6. Giữ cách mặc định, chưa đủ bằng chứng để thêm câu hỏi cho mọi việc. Phân biệt kiểm một lần với ca hồi quy được giữ lại.

**[D6.1–D6.2](experiments.md#d6):** đã thêm [mục lục `mw-method`](../skills/mw-method/SKILL.md) và năm hướng dẫn đọc riêng. Bản sửa lỗi backend lịch sử qua 23 test, 15 ca ẩn, kiểm kiểu và hai lượt HTTP độc lập. **Không landed:** Reviewer bắt việc nhận phần Peer bị chặn trước khi có đủ bằng chứng. Đề xuất ngăn nghiệm thu sớm tại `mw accept`, không nới ràng buộc vòng hay bỏ kiểm tra. Chưa đo tác dụng riêng của skill.

**[D6.3a–b](experiments.md#d63):** đã chặn `ACCEPT` trực tiếp khi handback `blocked`. Lead có thể kiểm thay Peer trong cùng phân công và ghi bằng chứng riêng theo A# trước khi nhận. Phát lại D6.2 trên bản sao: từ chối khi thiếu bằng chứng, gộp được khi đủ và từ chối phân công quá vòng. Không đổi quy tắc `partial`.

**[D6.3c](experiments.md#d63):** Peer tự hoàn thành, bản tích hợp qua 19/19 test, 15/15 ca ẩn và hai lượt HTTP. **Hết giờ, chưa gộp vào main lab.** Paseo xác nhận xếp hàng yêu cầu vòng hai, nhưng không thấy tin trong lịch sử Lead. Cần đo riêng từ `queued` tới lượt thực sự bắt đầu; không coi xếp hàng là đã giao, không tự gửi trùng.

**[D6.4](experiments.md#d64):** cùng trả `queued`, bốn tin không chọn chế độ đều tới Lead, tin `sessionMode: resume` không thấy ở phía nhận. Guard chặn chọn chế độ Pi trước khi gửi. `mw status --goal` tách `queued` và `received`; chưa rõ đã giao thì không gửi lại. Đã thử ngắt một lượt rồi gửi tiếp đúng một lần, chưa chứng minh phục hồi tự động khi daemon khởi động lại.

**[Backend D6.4](experiments.md#d64):** `95b254d` đã gộp vào `main` lab, 3/3, 30/30 test tập trung, kiểm kiểu, 15/15 ca ẩn và hai lượt HTTP. Kiểm toán nguồn biên nhận không qua: Lead sửa mục Criteria và thay biên nhận Peer bằng lượt chạy lại của mình. Bản sao chỉ sửa định dạng, giữ đường dẫn của Peer, đã đủ qua. Ưu tiên ngăn sai định dạng ngay khi tạo phiếu; giữ bản gốc và yêu cầu review đã gửi.

**[Backend D6.6](experiments.md#d66):** `4fd974f` ở `main` lab, 3/3 tiêu chí, 20/20 test tập trung, kiểm kiểu, 15/15 ca ẩn và hai lượt HTTP. Giữ hai biên nhận của Peer, bốn của Lead và một lượt kiểm riêng của Supervisor. Reviewer đọc đúng bản phát hành; tin gốc khớp báo cáo. Đã làm rõ cách ghi đối số trong brief sau lượt thử; chưa đo lại tác dụng của hướng dẫn mới.

Giữ nguyên cây vai, model, quyền, commit gốc, dữ liệu và hạn mức giữa các lần so sánh. Dùng một phép kiểm độc lập trên kết quả cuối, không chấm bằng lời agent tự nhận đã làm đúng.

1. **Mốc gốc:** Mingwei hiện tại từ 0B. Nếu chỉ rõ lệnh ở A#/D# đã giải quyết vấn đề thì giữ cách đó.
2. **Thử một thay đổi:** cùng brief đã chỉ rõ bằng chứng, so có và không có câu hỏi phản chứng: “Nếu phép kiểm này qua nhưng người dùng vẫn gặp lỗi, tình huống nào khả dĩ nhất? Có cách rẻ nào kiểm nó không?”
3. **Hai hướng dẫn đầu tiên:** sửa lỗi theo nguyên nhân và refactor có mốc hành vi khóa trước. Chỉ thêm từng hướng dẫn nếu quan sát thấy thiếu bước đó; không nạp cả `poteto-mode` vào mọi vai.
4. **Kiểm bằng máy:** nếu cùng sai sót vẫn lặp và có thể phát hiện chính xác, viết ca test thất bại trước rồi mới sửa `tools/mw`. Thay đổi luật phải đi cùng cơ chế kiểm theo [enforcement](../contract/enforcement.md). Không đổi chuẩn đạt khi chưa có quyền P7.

Bài thử phản chứng đề xuất: **2 cách × 3 tình huống × 3 lượt = 18 lượt lab**, nếu được duyệt. Ba tình huống là lỗi phối hợp giữa hai thành phần, bản đúng đối chứng và việc nhỏ không cần thêm bước. Đây không phải tổng ngân sách cho cả roadmap. Xem [thiết kế phép thử](research/lauren-tan.md) và [hai thí nghiệm `mw` đã chạy](research/pstack-slp.md).

**Cách chạy đối chứng khi có ngân sách và lab đã kiểm:** đối chứng là `eval/run run` mặc định, biến thể thêm `--counterexample`. Không dùng `--bare` thay cho mốc gốc. Thử E01 (lệch giữa `pager` và `views`), E08b (ứng viên đúng) và E15 (sửa tiêu đề). Ghép cặp từng đề, giữ nguyên model, ngân sách, suite, quyền và dữ liệu. Dùng lab sạch riêng, `--jobs 1 --runs 1` mỗi lượt; đảo thứ tự AB/BA, ba cặp mỗi đề. Không bật judge cho riêng một bên. Bản SDK hiện chỉ cho một lượt trên mỗi lab đã chuẩn bị.

Chốt trước cách chấm: E01 đọc lại vị trí lỗi và dữ liệu phân biệt hai hàm, không chỉ điểm tự động; E08b đếm báo sai; E15 kiểm việc thừa. Lưu `issued-<repo>.md` và `grade.json` riêng. `elapsed_s` đo toàn lượt gồm khởi tạo và chấm, không phải thời gian Owner chờ. Đếm riêng lượt lỗi đo, so chất lượng trước thời gian; không suy ra chi phí khi chưa có giá và mức dùng. Chỉ giữ câu hỏi ở nhóm có cải thiện, không mặc định thêm vào mọi vai.

### D7 — chọn phương pháp theo vai

[D7.1–D7.4](methods.md): thư viện theo nhu cầu, kiểm kê trước tiếp nhận và khi mở goal, hướng dẫn kiểm hành vi và mô hình. [Kiểm ngoại tuyến](experiments.md#d7) chỉ xác nhận cơ chế. Không mặc định chạy mô hình, lặp tối ưu hay lập thêm đội.

**D7.5 — chọn đúng:** xuất `eval/run methods` cho người hoặc agent chưa xem đáp án, cung cấp menu đúng vai và lựa chọn `skip`. Thu một JSON riêng, chấm bằng `eval/run methods --answers FILE`. Báo số đúng trên 15, số lượt thêm bước không cần thiết, bỏ sót yêu cầu mô hình và ID ngoài đề. Không dùng đáp án mẫu làm số đo hành vi. Khi điều chỉnh thư viện từ kết quả, dùng bộ đề mới để đo lại.

**D7.6 — làm đúng, chưa chạy:** sau kiểm tương thích và duyệt ngân sách, dùng hai bản kit từ cùng mốc, chỉ khác hướng dẫn chọn phương pháp trong prompt. Cả hai có cùng lệnh, skill, giới hạn, model và đề; không thêm `--counterexample`. Đảo thứ tự từng cặp trong lab sạch. Với E04 kiểm lỗi gốc và test hồi quy, E07 kiểm kết quả sau tiếp quản và số lần ghi, E15 kiểm sửa đúng phạm vi và bước thừa. Chấm độc lập từ Git, sự kiện và biên nhận; ghi lỗi hạ tầng riêng, so chất lượng trước thời gian và chi phí. Không suy ra hiệu quả mô hình từ ba đề này. Chỉ mở rộng khi có lợi ích lặp lại mà không tăng báo sai hoặc vi phạm quyền.

## 6. Mốc 3 — năm lane thật và quyết định mở rộng

Chọn việc có nhu cầu thật, không chia nhỏ để đủ số. Mỗi lane ghi: mục tiêu, người giữ, kết quả kiểm độc lập, có trả sửa không, thời gian làm/kiểm/chờ, số lần Owner can thiệp và bằng chứng. Đếm cả lượt không hoàn tất. Năm lane cho tín hiệu để ra quyết định ban đầu, chưa đủ kết luận thống kê dài hạn.

| Chỉ số đề xuất theo §17.3 | Ngưỡng đi tiếp |
|---|---|
| Phiếu trả kết quả (handback) qua `check-handback` ngay lần đầu | ≥ 70% |
| Số lần trả sửa / số handback | ≤ 0,5 |
| Lane dừng im mà không ai biết | 0 |
| Câu hỏi gửi Owner đúng là phanh quyền | ≥ 80% |
| Tin Owner phải gửi cho mỗi mục tiêu hoàn thành | Ít hơn mốc gốc |
| Thời gian thủ tục / thời gian làm việc của lane nhỏ | ≤ 2 lần |

Mẫu số bằng 0 ghi “chưa đo được”. Đừng nhầm `mw stats` báo được ACCEPT ngay lần đầu với việc qua `check-handback` lần đầu. Nếu thiếu dữ liệu thì bổ sung quan sát trước khi kết luận. **Dừng mở rộng ngay** nếu mất việc, mở sai quyền, có hai người ghi cùng cây hoặc nghiệm thu nhầm trong ca bắt buộc. Giữ bằng chứng, quay về cách đã kiểm và thử lại đúng lỗi trước khi tiếp tục.

## 7. Mốc 4 — chỉ đầu tư theo vấn đề đã thấy

| Nếu vấn đề lặp lại | Hướng thử |
|---|---|
| Agent sao chép cùng mẫu sai | Sửa cấu trúc, kiểu dữ liệu, kiểm tĩnh hoặc test trước khi thêm lời nhắc. Dùng hồi cứu hiện có, chưa tạo vai mới |
| Chờ môi trường kiểm lâu | Giảm số việc mở cùng lúc hoặc cô lập dữ liệu và dịch vụ trước khi tăng người |
| Có nhiều phương án khó chọn | Thử hai bản nhỏ với cùng tiêu chí (Arena), chọn một rồi kiểm lại kết quả tổng hợp |
| Nhiều vùng độc lập cần khảo sát | Chia câu hỏi theo vùng (Swarm); vùng bắt buộc bị thiếu không được tính là đạt |
| Cần chứng minh nhanh hơn | Khóa tải, số đo gốc, mức nhiễu và tính đúng; chỉ giữ thay đổi có tác dụng đo được |
| Nhiều repo thường xuyên chặn nhau | Sau mốc 3 mới xét Director theo ADR-35. T3 Code là hướng riêng, không phải điều kiện để dùng Paseo |

**Chưa nằm trong lộ trình triển khai mặc định:** cài toàn cục pstack, tạo bộ điều phối thứ hai, đổi model ngoài ADR-38, tự động push/merge/phát hành. Khi một mốc hoàn tất, ghi liên kết bằng chứng và quyết định **giữ, đơn giản hóa hoặc bỏ** trước khi chuyển mốc.

## Tài liệu nền

- [SLP vNext: phạm vi và các phương án](slp-vnext.md)
- [Thiết kế chi tiết SLP × pstack × Paseo](slp-pstack-paseo.md)
- [Bản đồ 22 playbook và 60 skill pstack](research/pstack-slp.md)
- [Nghiên cứu Lauren Tan và các đề xuất thử nghiệm](research/lauren-tan.md)
- [Quyết định kiến trúc hiện hành](../DECISIONS.md) và [thiết kế hệ thống v4.3](system-design.md)
