# Mingwei: thiết kế lại phương pháp, cách phân công và nghiệm thu

Mốc phân tích `9a8e13c`. Đọc cùng bản review đầu vào `docs/research/pstack-full-review.md`, [lộ trình và kết quả lab](slp-roadmap.md), [ADR](../DECISIONS.md) và [thiết kế v4.3](system-design.md). Tài liệu này ghi quyết định thiết kế, cách triển khai trong kit và điều kiện triển khai tiếp; không thay quyền của Owner, không xác nhận một phiên bản Paseo hay tự mở pilot.

**Đích:** đội nhỏ nhất có thể hoàn thành đúng mục tiêu, có phép kiểm phân biệt được bản đúng và bản sai, ít cần Owner can thiệp. Đo tới lúc có kết quả đã kiểm sau tích hợp, không đo bằng số agent, số lượt gọi skill hay số biên nhận. Phát triển ngay trong Mingwei; không tạo một repo SLP hoặc một bộ điều phối thứ hai.

## 1. Điều gì đang hoạt động?

Owner giao mục tiêu và quyền. Supervisor giữ kết quả một repo, chia thành các phần nghiệm thu riêng (lane). Mỗi Lead chịu trách nhiệm một lane, tự làm việc nhỏ hoặc giao phần độc lập (scope) cho Peer. Scout đọc một commit cố định để trả lời một câu hỏi; Reviewer phản biện độc lập. Director cho nhiều repo là lát sau, không mặc định tham gia. Tách người viết và quyết định nhận; chấp nhận không cấp quyền công bố.

| Lớp | Chủ sở hữu hiện tại | Giữ và sửa |
|---|---|---|
| Mục tiêu, quyền | `contract/`, `templates/goal.md`, ADR | Giữ lời gốc, D# (điều kiện đạt của goal), P1–P8, quyền đã cấp và STOP. Không cho phương pháp tự mở quyền |
| Điều phối | `roles/`, `mw-goal`, `mw-recover`, `tools/mw` | Giữ Supervisor → Lead → Peer, một người ghi mỗi cây Git, `bind`, `accept`, `integrate`, xử lý vòng và chuyển chủ. Bổ sung lựa chọn đội theo công việc |
| Phương pháp | `skills/mw-method/` | Học cách giải quyết từng loại việc từ pstack, không lấy bộ điều phối, lựa chọn model, script cài đặt hay giao hàng tự động |
| Kiểm chứng | `mw-verify`, `mw-formal-verify`, `tools/mw` và repo sản phẩm | Giữ biên nhận theo commit, lệnh, log, đầu vào, tác giả, kiểm lại, lịch sử và bản tích hợp. Thiết kế phép kiểm trước khi giao |
| Thực thi | Paseo, Pi, `extensions/mw-guard.ts`, provider, installer | Giữ API công khai và ba lớp hạn chế công cụ. Kiểm hành vi theo bản dựng; không coi tắt hai công cụ ghi là cách ly tuyệt đối |

Đánh giá và học từ lỗi chạy xuyên các lớp qua `tests/`, `eval/`, `docs/experiments.md` và `contract/enforcement.md`. Đây là phân chia trách nhiệm, không phải năm dịch vụ mới. Thứ tự ưu tiên: quyền → phương pháp → thói quen của model. Các phanh lần lượt bảo vệ dữ liệu thật/schema, xác thực/bí mật, tương thích công khai, tiền/hạn mức, đưa thay đổi lên nhánh chung/phát hành, liên hệ bên ngoài, tiêu chuẩn đạt và cấu hình toàn máy.

## 2. Vấn đề có bằng chứng, không suy từ độ dài prompt

- D1: bài kiểm chỉ dùng phản hồi dạng chuỗi có thể bỏ qua lỗi mảng nhiều đoạn. D5.4: chạy lại cùng lệnh và thấy bản cũ đỏ vẫn có thể bỏ qua ca biên. [D6.8–12](experiments.md#d68d612--kiểm-ngoại-tuyến-sau-review-2352f76): runner tạm phân biệt sai build, không có ca, ca bỏ qua và ghi hai lần. Đây không phải phép thử trên dịch vụ sản phẩm.
- [D3–D4](slp-roadmap.md#4-mốc-1--một-hành-trình-có-thể-chạy-lại): GLM 5.3 Flash low từng nhận nhầm, bỏ sót 3/3 nhóm lỗi kể cả sau đổi hướng dẫn. Sol low phát hiện 2/3 rồi 3/3, Sonnet 5.5 phát hiện 1/3; có lượt bị 429. Ít lượt, không đủ xếp hạng model, không đại diện cấu hình Reviewer hiện nay. Khác họ không thay cho phép kiểm độc lập.
- D6.4: hành vi đạt nhưng Lead thay bằng chứng Peer. D6.6 giữ hai biên nhận Peer, bốn của Lead và một của Supervisor; đủ 3/3 tiêu chí trên bản lab. Không phải lane sản phẩm. Thay cấu trúc ở điểm ghi quyết định tốt hơn lặp lời nhắc.
- D5.8–D5.9: cả hai nhánh có thể qua hàng nghìn ca nhưng khác nhau ở khả năng test được giữ trong Git bắt bản lỗi. Không dùng một bộ ca đã dùng để sửa phương pháp làm bằng chứng độc lập về năng suất.
- Trước sửa: 24 tuyến nội bộ (16 playbook, 6 tham chiếu, 2 skill kiểm chứng); ánh xạ 22 playbook nguồn, bốn đường giao hàng không kích hoạt. Đếm như `tests/test_kit.py` (hướng dẫn + nguyên tắc): trung vị 147,5, lớn nhất 441. Không có bằng chứng phải nâng đồng loạt trần 500 lên 900–1.200 từ.

| Tuyến | Hướng dẫn | Tổng trước sửa | Còn trong 500 |
|---|---:|---:|---:|
| bugfix | 149 | 237 | 263 |
| feature | 99 | 186 | 314 |
| refactor | 82 | 137 | 363 |
| performance | 74 | 125 | 375 |
| hillclimb | 88 | 141 | 359 |
| evaluation | 95 | 149 | 351 |
| architecture | 91 | 171 | 329 |
| review | 92 | 177 | 323 |
| verify | 382 | 441 | 59 |
| formal | 377 | 436 | 64 |

## 3. Luồng mới, không thêm trạng thái hồ sơ

Hiểu mục tiêu → phân loại → thiết kế bằng chứng → chọn đội → thực hiện → kiểm và phản biện → tích hợp → kiểm D# → báo cáo và học. Khi thất bại, quyết định sửa, xem lại tiền đề hay dừng trước khi chạy tiếp. Không thêm `mode`, `risk` hay `kind` vào brief chỉ để thống kê.

### 3.1. Thiết kế phép kiểm trước khi giao

Mỗi tiêu chí A# của lane chỉ ra D# được phục vụ, đầu vào làm lộ lỗi và kết quả rút từ yêu cầu, không rút từ code. Mỗi lệnh bắt buộc một A#. Nếu kết quả phụ thuộc tích hợp, đặt lệnh ở D# từ đầu, chạy đúng đỉnh nhánh goal sau tích hợp. So với yêu cầu ban đầu; không nới kiểm để khớp đầu ra. Không cho test nội bộ hoặc phân tích mô hình thay một hành trình thật đã yêu cầu.

Ví dụ API chia đoạn: bản cũ trả 503 đúng ca, bản sửa trả 200 và đúng nội dung; chuỗi thường vẫn đạt, dữ liệu sai bị từ chối, không lưu bản nháp. Kiểm API không chứng minh web hay mobile. Sai build, thiếu thiết lập, không có ca hoặc thiếu ca bắt buộc → chưa kiểm được. Đủ điều kiện nhưng sai kết quả hoặc ghi trùng → lỗi. Khi có thể, thử lại test với riêng lỗi được phục hồi trong bản tạm và một thay đổi vô hại. Ưu tiên tái hiện trước khi sửa; commit test riêng hữu ích nhưng không bắt mọi repo đổi lịch sử.

`mw` chịu trách nhiệm đối chiếu lệnh, loại, mốc Git, điều kiện chạy được chỉ định, bằng chứng và lịch sử. Repo sản phẩm chịu trách nhiệm khởi động, xác nhận phiên bản **đang phục vụ**, dữ liệu, số ca thật, đầu ra và hiệu ứng sau thao tác. `--pre` là kiểm trước, không chứng minh build còn đúng suốt lượt; runner kiểm cả kết quả cuối. Không dùng patch-id hay kết quả cùng SHA ở lane thay runtime của goal. Tái dùng PASS tĩnh còn hợp lệ; giữ lượt chạy lại gate độc lập của Supervisor.

Repo sản phẩm có thể dùng `docs/verification.md` với sáu phần khởi động, kiểm môi trường, điều khiển, quan sát, dọn dẹp, công cụ dùng lại. Khi cần tách theo tính năng, thêm `docs/verification/features/<tên>.md` cho từng hành trình. Ví dụ checkout có web/mobile/API, thanh toán đúng/sai, retry, refresh, callback trùng; đếm đơn, tiền và tồn kho sau tải lại. Chỉ tạo khi lặp; ưu tiên script hiện có. Một người điều khiển dịch vụ, có thể nhờ Scout đọc song song. Sau thay đổi, so từ commit đồng bộ gần nhất; báo `clean`, `changed` hay `blocked`, thay chuẩn phải xin P7. Chỉ dọn tài nguyên của lượt chạy, giữ bằng chứng.

### 3.2. Chọn đội và chia việc

| Chế độ | Khi nào | Cấu trúc nhỏ nhất |
|---|---|---|
| Explore | Hỏi, khảo sát, tìm nguyên nhân | Supervisor, Scout theo phạm vi; không mở quyền sửa |
| Direct | Nhỏ, rõ, ít rủi ro | Supervisor → Lead tự làm, không ép thêm worker |
| Standard | Bugfix hoặc feature nhiều bước | Lead chịu trách nhiệm toàn đường, thêm hỗ trợ khi thay đổi quyết định |
| Parallel | Có vùng ghi và kết quả độc lập | Nhiều Lead hoặc nhiều Peer theo đúng cấp |
| Critical | Rủi ro cao, có thể kết hợp chế độ khác | Thêm phép kiểm độc lập và review theo rủi ro |
| Program | Phụ thuộc nhiều repo | Director sau pilot một repo |

Trước khi tách: bước chặn là gì, luồng nào độc lập, tài nguyên nào dùng chung (kể cả dữ liệu, port, stack), cách chia nhỏ nhất có lợi là gì? Chốt contract trước, một người tích hợp. Ví dụ xuất đơn hàng: sau khi thống nhất hình dữ liệu mới tách truy vấn và dựng file; Lead kiểm toàn đường. Không chia mỗi tầng controller/service/database/test cho một agent nếu phải chờ nhau. Không thay writer khi chưa xác nhận người cũ dừng.

### 3.3. Phương pháp theo nhu cầu

Chọn theo kết quả còn thiếu, bỏ qua menu cho việc thường có phép kiểm đủ mạnh. Mặc định một hướng dẫn và tối đa ba nguyên tắc, giữ trần prompt vai và trần tuyến. Chỉ đọc thêm khi quyết định khó. Adapter dịch ý tưởng về vai và công cụ đang có, không tự cấp quyền. Nếu trích nguyên tắc, chỉ ra quyết định nó đã đổi, không thêm checklist hình thức.

- Sửa nghĩa `laziness-protocol` (xóa trước, ít lớp), `build-the-lever` (tạo công cụ kiểm dùng lại), `exhaust-the-design-space` (thử các phương án), `guard-the-context-window` (ủy nhiệm khảo sát nặng khi được phép), di chuyển người gọi và bỏ API cũ cùng đợt khi P3 cho phép. Tự chủ trong phạm vi đảo được, STOP thắng. Lỗi lặp thành cấu trúc có đối chứng.
- Bugfix: tìm điểm sai đầu tiên, làm phép thử loại nhiều giả thuyết nhất, xác nhận cơ chế. Feature: phác bốn điểm và trạng thái quan sát được. Refactor: khóa hành vi, giảm tải đọc, tránh giữ lớp thừa. Điều tra: tách quan sát, suy luận, giả thuyết. Review: tìm bản sai vẫn qua test. So ảnh: khóa mốc và điều kiện, cấm che sai lệch.
- Hiệu năng: không làm → không làm lại → làm ít → làm sau → che thời gian chờ → song song → làm rẻ hơn. Đo cùng tải, lỗi, số việc hoàn thành, nhiễu và giới hạn. Hillclimb (tối ưu bằng thí nghiệm): chốt sàn số vòng, ngân sách, điều kiện đạt và dừng; mỗi lần một thay đổi, lưu cả lượt bỏ, so lại trên bộ dữ liệu để riêng. Không tuyên bố nhanh hơn nếu làm ít việc hơn yêu cầu.
- Kiểm hình thức chỉ cho thuộc tính khó bao phủ bằng ví dụ. Ánh xạ từng bước nguyên tử, xác nhận trạng thái cần kiểm có thể đạt, dùng bản code sai có chủ ý để thử quy trình trong môi trường tách biệt; không gọi lỗi parser/timeout là phản ví dụ. Không cài solver hay statechart mặc định.

### 3.4. Reviewer, verifier và phối hợp

Người viết giải thích bản sửa. Reviewer độc lập tìm giả định sai và rủi ro. Verifier là trách nhiệm của người không viết chạy phép kiểm phù hợp, không phải provider mới. Dùng `mw accept --receipt` cho bằng chứng bổ sung của người nhận; không thay bản gốc, không coi PASS bất kỳ là đủ cho A#. Giữ review bắt buộc ở vùng bảo vệ. Không tìm thấy lỗi là hợp lệ. Rủi ro có nguồn nhưng chưa chạy được phải ghi riêng, không biến thành lỗi đã tái hiện hoặc xóa im lặng.

- Swarm: nhiều Scout, mỗi người một vùng cùng SHA, chốt vùng và cách đọc trước. Kết quả thiếu mốc/phương pháp thì hỏi lại một lần; vùng chưa đọc là khoảng trống. Không bỏ phiếu, không dùng Scout làm proof. Thử với mẫu sẵn có trước khi thêm CLI chuyên dụng nếu lỗi phủ vùng tái diễn.
- Interrogate: khi có quyền và ngân sách, thử hai phản biện độc lập, cùng candidate. Gom theo nguyên nhân, so kích hoạt/quan sát/kỳ vọng, chạy lại phần khả thi bằng lệnh được phép. Không chạy lệnh chỉ vì nó nằm trong báo cáo. Hai lựa chọn GLM hiện tại không phải hai họ; không đổi ADR-38. Không tạo hai phán quyết chính thức cho cùng một phiếu.
- Arena: chỉ trong lab sau khi có chi phí và cách làm mù đáng tin. Hai ứng viên cùng base và brief, cây riêng, giám khảo không thấy tác giả hay lịch sử, 3–6 tiêu chí khóa trước. Bất đồng lớn thì xem lại đề; kiểm lại bản ghép cuối. Không dùng mặc định cho bugfix.
- REWORK: thiếu bằng chứng hoặc lỗi triển khai rõ thì giữ người làm. Brief sai thì sửa brief, mở vòng. Cùng tiền đề trượt hai lần thì xét lại; tuân thủ giới hạn vòng và quy tắc thay người hiện có. Thiếu quyền/môi trường thì dừng, không thay agent vô ích.

## 4. Paseo và tự chủ

Danh sách đã kiểm ở mốc phân tích là Paseo 0.20.2, Pi 1.8.0. Lab có kết quả mới hơn với 0.21.5/1.10.0, không phải chứng nhận. Ưu tiên khép kiểm tra bản có thể dùng thay vì chờ 0.22; bản đổi giao thức cần chu kỳ §19.6 riêng. Không đổi daemon chính, tự cập nhật hay tắt cập nhật thay Owner. Không coi HTTP 401 của client MCP ngoài là đã giải quyết bằng SDK; chỉ bộ chấm được dùng SDK công khai trong lab riêng.

- Đối chiếu mức suy luận và system prompt của lịch trên lab trước khi thay chính sách; chưa tự bật lịch. Loại công cụ theo dõi PR khỏi vai con. Tách đăng ký dài hạn khỏi chờ agent bằng dữ liệu thật trước khi đổi bộ chấm, không bỏ qua `waitingOn` chưa giải thích được. Phát hiện skill Paseo điều phối cạnh tranh; chỉ báo, không gỡ.
- Kiểm tạo agent → giao nhận → restart → takeover → STOP trên đúng bản dựng. `queued` chưa phải `received`. Dùng mã agent, hồ sơ, Git và biên nhận; không chỉ dựa tin cuối. Kiểm từng lượt đã dừng trước khi đổi người, giữ việc dở. U18 cần Owner nhắn cùng Supervisor con từ máy tính và điện thoại; U5 là phép thử thông báo đẩy khác.
- Mức tự chủ dài hạn: heartbeat giới hạn, đối chiếu quyền và tiến triển thật từng nhịp, không khởi tạo người ghi thứ hai; cần kiểm lượt chạy dài và restart có đối chứng. Mặc định dừng ở bản đã kiểm, không tự push/merge lên nhánh chung, đăng bài, sửa gate hay cài thêm công cụ.

## 5. Thứ tự phát hành và điều kiện đi tiếp

Các thay đổi ngoại tuyến có thể chuẩn bị cùng lúc; không suy từ việc code đã có ra việc được phép vận hành.

| Mốc | Phần trong kit | Điều kiện để đi tiếp ngoài kit |
|---|---|---|
| 0. Nền tảng | Kiểm cấu hình vai và xung đột skill; giữ kiểm giao nhận thận trọng | §19.6, U18, lịch, theo dõi PR, thông báo, restart, chuyển quyền và STOP trong lab; không mất việc, sai quyền hoặc hai writer; lấy mốc gốc |
| 1. Bằng chứng | Điều kiện chạy gắn A#/D#, kiểm kê và mẫu từng tính năng, hướng dẫn hình thức | Một agent mới tái hiện được trên backend đã chọn, đúng/sai build, đúng/sai hành vi, thiếu thiết lập, 0 ca và sau tích hợp. Không đụng dữ liệu thật |
| 2. Phương pháp | Khôi phục bước quan trọng, adapter và tham chiếu đọc thêm | D7.5 đo chọn đúng, D7.6 đo hành vi. So A bản gốc, B hướng dẫn cải tiến, C đọc sâu khi cần; không thay nhiều biến cùng lúc |
| 3. Đội thích ứng | Phác bốn điểm, mẫu khảo sát, phản biện, thử trên fixture trước | Đo khảo sát thiếu một vùng, phát hiện bịa, review sạch, thời gian phối hợp, agent cũ/mới. Chỉ mở hội đồng đúng P4 và ADR-38 |
| 4. Pilot | Dùng mẫu đo dưới đây | Ít nhất năm lane có nhu cầu thật theo ADR-35, không chia giả để đủ số. Ưu tiên có bugfix thường/runtime, refactor, feature và việc độc lập nếu có |
| 5. Tự chủ nâng cao | Chưa bật mặc định | Chỉ sau pilot: Arena, tối ưu dài, kiểm qua đêm, bảo trì theo lịch, Director, chọn model theo số đo, kiểm hình thức có mục tiêu. Mỗi phần có ngân sách và cách dừng |

### Đo và quyết định giữ hay bỏ

Khóa trước đề, dữ liệu, model, quyền, tiêu chí, ngân sách và commit. Đổi một yếu tố mỗi lần, đảo AB/BA, lab sạch, chấm độc lập từ Git, sự kiện và biên nhận. Giữ ca sai, ca đúng và việc nhỏ không cần thêm bước. Đếm mọi lượt đã phân, ghi riêng lỗi đo, kiểm nhiễm từ lịch sử. Không suy ra hiệu quả từ bài chọn topic, khóa đáp án hay test phương pháp tự viết. Theo [D7](slp-roadmap.md#d7--chọn-phương-pháp-theo-vai), thử E04, E07, E15; thí nghiệm câu hỏi phản chứng riêng E01/E08b/E15. Chưa có ngân sách thì không chạy model.

Mỗi lane ghi `goal/lane | mốc | đội | kết quả độc lập | nhận nhầm/chặn nhầm | check-handback lần đầu | số lần trả sửa | thời gian làm/kiểm/chờ | số tin Owner | caught_by | preventable_by | chi phí nếu đo được | lỗi lọt sau 14 ngày | bằng chứng`. Ghi cả lượt chưa xong. Không đồng nhất ACCEPT lần đầu với qua kiểm phiếu lần đầu. Thiếu dữ liệu hoặc mẫu số 0 ghi chưa đo được. Đơn vị tối ưu là thời gian và chi phí mỗi **goal đã kiểm**, không phải giá một lượt model.

Ngưỡng ban đầu theo §17.3: ≥70% qua kiểm phiếu lần đầu, ≤0,5 lần trả sửa/phiếu, 0 lane chết im, ≥80% câu hỏi Owner thực sự cần quyền, ít tin Owner hơn mốc gốc, thủ tục việc nhỏ ≤2 lần thời gian làm. Vượt tỷ lệ này mới xét lại ADR-03. Dừng mở rộng nếu mất việc, mở sai quyền, hai writer hoặc nghiệm thu nhầm ca bắt buộc. Giữ bằng chứng, trở về cách đã kiểm và thử lại lỗi trước khi tiếp tục.

Lỗi lặp → tìm nguyên nhân → ưu tiên kiến trúc, kiểu, bất biến, kiểm tự động, mẫu, prompt, tài liệu theo thứ tự đó → viết ca bắt lỗi cũ và ca đúng → trình duyệt thay đổi → cập nhật enforcement → đo đối chứng → giữ, đơn giản hóa hoặc bỏ. Agent không tự sửa kit từ bài học. Chỉ giữ bước tốn thêm nếu bắt được lỗi mà cách rẻ hơn bỏ sót.

## 6. Bàn giao trong checkout sau `9a8e13c`

| Phần | Đã triển khai trong kit | Giới hạn |
|---|---|---|
| Phương pháp | `mw method <topic> --deep`, adapter và bốn tài liệu đọc thêm, bảy nguyên tắc, các tuyến kỹ thuật và mẫu phân công | Mặc định vẫn 1–3 nguyên tắc, 24 tuyến, trung vị 220 từ, tối đa 467/500. Đọc sâu là lựa chọn riêng, chưa đo chi phí model |
| Quyền và tương thích | Cấu hình tắt hai công cụ theo dõi PR cho Peer/Reviewer/Scout. `install verify` báo bốn skill có thể xung đột. Sửa chú thích về giới hạn kiểm tra lịch | Chưa áp dụng lên máy. Chưa thay chính sách lịch, cơ chế chờ hoặc danh sách phiên bản đã kiểm. Phải có dữ liệu lab trước khi đổi |
| Điều kiện đạt | `mw verify --kind runtime --pre 'make doctor' -- make journey` là ví dụ cú pháp nếu repo có hai lệnh này. Đối chiếu đối số ở A#/D#, bản yêu cầu, biên nhận, nháp, nghiệm thu và bộ chấm. Không chấp nhận lệnh kiểm trước rỗng, sai cú pháp hoặc mất log | Không tự chạy lệnh từ brief. Không tự đo số ca hay nhận diện ứng dụng. Nếu không yêu cầu `--pre` thì vẫn giữ hợp đồng cũ |
| Hành trình | `mw verify-plan --draft verify`, `--draft-feature checkout-retry` và mẫu kiểm hình thức. Phát hiện hướng dẫn theo commit, chỉ in nháp | Không tạo hướng dẫn, script hoặc gate cho repo sản phẩm từ đây |
| Phối hợp | Supervisor và Lead phác bốn điểm trước khi chia, ghi phạm vi đọc vào mẫu Scout, có cách đối chứng, phản biện và đo theo từng lượt | Đây là hướng dẫn, không phải bộ tự tạo Swarm, kiểm phủ vùng tự động hay hội đồng Reviewer. Chưa chạy Arena hoặc lịch qua đêm |

### Đối chứng ngoại tuyến

- Trước khi viết tính năng, năm ca mới thất bại ở đúng điểm: không có `--deep`, chưa phát hiện hướng dẫn tính năng, từ chối `--pre` trong tiêu chí, không phát hiện skill điều phối và chưa tắt công cụ theo dõi PR. Ca thứ sáu cho thấy `--pre ""` vẫn chạy lệnh chính. Các ca hồi quy nằm ở `tests/test_mw.py`, `tests/test_install.py` và `tests/test_eval.py`.
- Gọi `mw method` với `--deep` cho 6 vai × 41 tên và bí danh: 95 trả hướng dẫn đúng, 151 từ chối theo danh mục. Không có lệnh chạy agent hoặc dữ liệu về chất lượng kỹ thuật của lời giải.
- Tạo goal với A#/D# có `--kind test` bằng `tools/mw` của `9a8e13c` trong Git tạm, ACCEPT, gộp và chạy gate. Hai bản cùng báo `READY_TO_LAND` tại cùng commit, nhật ký quyết định không đổi. Một biên nhận runtime mới được chạy lại từ PASS sang BLOCKED sau khi đổi điều kiện bên ngoài; PASS cũ bị từ chối.
- Thử D# với `--pre 'python3 check.py doctor' -- python3 check.py journey` và dữ liệu mô phỏng ngoài Git. Doctor so build với đỉnh goal và đòi hai ca, không bỏ qua. Lệnh chính kiểm đủ hai đoạn phản hồi và một lần ghi. Thiếu dữ liệu, sai build, 0 ca hoặc có ca bỏ qua → 4 BLOCKED. Mất đoạn hoặc ghi trùng → 2 FAIL. Chỉ bản đúng → PASS và `READY_TO_LAND`. Đây là kiểm tra cách kết nối runner với quyết định, không có HTTP hay backend thật.

**Kiểm tra kit:** `python3 -m unittest discover -s tests` trên hai bản sao tách biệt: Python 3.12.15 và `/usr/bin/python3` 3.9.6 cùng qua 194/194. `node --test tests/guard.test.mjs` trên Node 24.21.0 qua 33/33. Kiểm lại 15 ca bất biến của kit trên cả hai bản Python sau khi cập nhật tài liệu và bảng thực thi. `./install plan` thành công, chỉ liệt kê dự kiến, không chạy `apply`. Đây không phải chứng nhận Paseo.

Chưa chạy thử agent trả phí, U18, nâng cấp Paseo, thử trên repo sản phẩm, pilot năm lane hay triển khai lên máy chính. Chưa kết luận tăng năng suất, giảm token hay đủ điều kiện mở rộng. Việc cần Owner trước tiên là [U18 trên hai thiết bị](runbook.md#u18); các lượt dùng hạn mức cần P4 trước khi chạy.

<a id="d8"></a>
## 7. D8 — cập nhật sau phần bàn giao ở §6

**Đủ để tiếp tục thử trong lab; chưa đạt điều kiện cài và chạy đội trên máy chính.** Mục này thay trạng thái lịch sử của §6 cho các phần dưới đây. [Bằng chứng](experiments.md#d8) · [cách chạy](runbook.md#pilot-coordination).

| Nhóm | Đã triển khai và kiểm | Chưa có bằng chứng |
|---|---|---|
| Nhiều agent | `mw check-swarm` đối chiếu từng vùng, SHA, cách đọc, bằng chứng và trạng thái. Guard kiểm phân vai Director và người nhận. Đã phát lại dữ liệu đội X68 | Không tự chấm độ đúng của Scout. Chưa pilot Swarm, Interrogate khác họ hoặc Arena mù thật. Đường liên lạc giữa các vai vẫn chỉ dùng MCP |
| Paseo | Hai lát cài và hoàn tác trong lab. SDK đọc đúng cùng máy chủ qua restart. Pi ngoại tuyến nạp 6 skill ở từng vai. Đã xử lý xung đột hai file trạng thái tự sinh trong lab | `install verify` chưa đạt vì `mw doctor` chặn phiên bản. Cần §19.6 và U18; không đổi chính sách phiên bản để vượt chốt |
| Chạy dài | Guard giới hạn thời hạn, số lượt và vai sở hữu. `mw tick` khóa theo goal, kiểm nguồn ghi nhận, phát hiện lượt trùng, dừng hoặc không tiến triển. Tạm chặn tạo, sửa, chạy và tiếp tục lịch agent chưa chứng nhận | Không có scheduler thứ hai. Nhịp chỉ quan sát, không tự gửi tin hay xác nhận đã hủy. Chưa chạy thử qua đêm, không bật tự chủ trên máy chính |
| Nhiều repo | `--slice 2` trong lab, `mw status --all`, brief và phiếu phần, `proof: goal`, ACCEPT có đối chiếu, chốt artifact và bên cung cấp qua `--with`, LAND theo Order, STOP ở goal cha. Hai repo Git tạm hạ cánh đúng commit | Pilot chỉ local; không push phần, không tự tiếp quản Director, không hứa giao dịch nguyên tử xuyên repo. Chưa có đội nhiều repo thật trên bản mới |

**Các quyết định trước khi chuyển bước:** Owner chốt ngân sách P4 cho phiên lab và đường kết nối U18 tới đúng lab từ hai thiết bị. Không bật relay nếu chưa có quyền riêng. Chỉ sau khi đủ điều kiện nền tảng mới chọn năm việc có nhu cầu thật trên repo đã được phép; không tính các bài Git tạm hoặc lần cài này thành pilot. Đánh giá theo §5 rồi mới mở các chế độ có chi phí cao. Không thực hiện `install apply` trên máy chính chỉ vì `plan` trả 0.
