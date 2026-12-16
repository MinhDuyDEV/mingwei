# SLP vNext: dùng phương pháp của pstack trong Mingwei trên Paseo và T3 Code

**Đề xuất:** phát triển tiếp trên Mingwei. Giữ cách Litter giao mục tiêu và cấp quyền, dùng Mingwei điều phối và nghiệm thu, lấy từ pstack gốc của Cursor cách giải quyết từng loại việc. Thử trên Paseo trước; chỉ mở rộng sang T3 Code sau khi kiểm tra những khả năng cần thiết.

Đây là bản phân tích ở mốc Mingwei `035af6d`, **chưa phải quyết định triển khai**. Tài liệu không thay thế [thiết kế v4.3](system-design.md), [các quyết định kiến trúc](../DECISIONS.md) hay [hợp đồng đang dùng](../contract/COMMON.md). Các trường dữ liệu, chế độ và phép thử ghi là đề xuất chưa có hiệu lực.

## 1. Bài toán và ranh giới trách nhiệm

SLP là Supervisor → Lead → Peer. Supervisor giữ mục tiêu của một repo; Lead chịu trách nhiệm một phần việc có thể nghiệm thu riêng (lane); Peer nhận phần nhỏ hơn từ Lead. Scout trả lời câu hỏi bằng cách khảo sát; Reviewer kiểm tra độc lập. Owner là người giao việc và cấp quyền. Director điều phối nhiều repo, hiện chưa triển khai đầy đủ trong Mingwei.

Điều cần cải thiện không phải số agent mà là cách chọn phương pháp và chứng minh kết quả. Ví dụ, cùng một dòng “test đã qua” không đủ để kết luận lỗi trên giao diện đã hết, một lần tổ chức lại code giữ nguyên hành vi, hay ứng dụng chạy nhanh hơn.

| Nguồn | Giữ hoặc học gì | Không mang sang nguyên trạng |
|---|---|---|
| [Litter](https://github.com/MinhDuyDEV/litter/tree/3f710372b4a44c74ac66ddaf5d36b338146babf2) | Mục tiêu theo lời Owner, tiêu chí D1…Dn, phanh P1–P8, quyền đã cấp, biên nhận và báo cáo quyết định | Giao thức nhắn tin riêng của Piggery, thêm một bộ card song song với goal |
| [Mingwei](https://github.com/MinhDuyDEV/mingwei/tree/035af6d5ba22323549283a35b44c498523ffb518) | Phân vai, thư mục làm việc Git riêng, `mw-guard`, biên nhận gắn commit, kiểm tra lại và phục hồi | Đưa tên công cụ và quy tắc thông báo riêng của Paseo vào phương pháp kỹ thuật dùng chung |
| [Cursor pstack](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack) | Chọn quy trình theo loại việc, điều tra từ bằng chứng, so sánh thiết kế, kiểm chứng đúng nơi người dùng gặp vấn đề | Một bộ điều phối thứ hai tự chọn model, mở agent, đổi quyền hay đưa code lên nhánh chung |

**Một nơi quyết định cho mỗi vấn đề:** Owner quyết định kết quả và phạm vi được phép; SLP phân công và quyết định dừng; quy trình kỹ thuật (playbook) hướng dẫn cách làm; `mw` kiểm tra phần bằng chứng có thể kiểm bằng máy; người nghiệm thu đánh giá phần còn lại. Paseo hoặc T3 Code cung cấp cách chạy agent, không tự cấp thêm quyền.

## 2. Hiện trạng và khoảng trống

### Đã có trong repo

- [ADR-03, 04, 05](../DECISIONS.md): Supervisor không viết code, mọi lane qua Lead, các cấp dùng chung định dạng giao việc và trả kết quả. Không cần thêm một tầng quản lý để dùng pstack.
- [Brief](../templates/brief.md) nối tiêu chí A# của lane với D# của mục tiêu và chỉ ra loại bằng chứng. [CLI `mw`](../tools/mw) có `check-brief`, `verify`, `recheck`, `check-handback`, `check-goal`, `delta`, `accept` và `status`. `verify --fails-at` đã phân biệt lỗi kỳ vọng trên bản cũ với lỗi do thiếu môi trường chạy.
- [Supervisor](../roles/supervisor.md) và [Lead](../roles/lead.md) dùng trực tiếp công cụ Paseo để lập nhóm, giao việc và thu kết quả. Đường trả kết quả phụ thuộc vào thông báo kết thúc lượt. Đổi giao diện không tự mang theo các bảo đảm đó.
- [Nghiên cứu pstack trước đây](research/pstack.md) đã so sánh 22 playbook và 24 nguyên tắc ở mốc nghiên cứu. Đề xuất ở đây mở rộng hướng đó: chọn một quy trình ngắn khi cần, gắn nó với bằng chứng của brief, không nạp toàn bộ `poteto-mode` vào mọi vai.

### Bằng chứng lịch sử, không phải kết quả chạy lại

- [X47–X48](experiments.md): E09 ban đầu dùng việc quá nhỏ để đánh giá chạy song song. Sau khi đổi bài và chấm lại, một lượt dùng hai lane, một lượt Lead tự làm cả ba phần. [Scoreboard](../eval/scoreboard.md) còn ghi 0/2 theo bộ chấm cũ; X48 giải thích kết quả sửa là **1/2**. Hai lượt chưa đủ để kết luận phải ép chia việc.
- [X49](experiments.md): trên Paseo 0.20.2, danh sách model của provider giới hạn lựa chọn trong ứng dụng nhưng chưa đủ để chặn mọi lệnh tạo agent. Giữ kiểm tra theo vai của `mw-guard` và xác minh lại trên bản mới. Không coi cấu hình hiển thị là bằng chứng về quyền thực thi.

### Quan sát trên máy khi phân tích

| Thành phần | Quan sát | Hệ quả |
|---|---|---|
| Mingwei | `~/.mingwei/kit` trỏ về `~/workspace/mingwei`; có cấu hình `mw-supervisor`, `mw-lead`, `mw-peer`, `mw-reviewer`, `mw-scout` | Thử thay đổi trong môi trường riêng, không thử trên phiên đang làm việc |
| Paseo và Pi | Paseo 0.21.3, Pi 1.10.0; [bản kit đã kiểm thử](../paseo/tested-versions.json) ghi 0.20.2 và 1.8.0 | Không suy ra đã tương thích hoặc đã hỏng; kiểm lại theo §19.6 của thiết kế |
| T3 Code Beta 0.1.16 | `~/.t3/userdata/settings.json` bật Pi, tắt `claudeAgent` và `codex` | Chưa cần cài thêm backend Claude hoặc Codex để thử hướng này |
| Pi của Mingwei | `~/.mingwei/pi-room/settings.json` là liên kết tới `~/.pi/agent/settings.json` | Cài package toàn cục cho Pi có thể làm thay đổi cả phiên của Mingwei |

**Chưa nên cài toàn cục `pstack-claude` để thử tích hợp SLP.** Bản chuyển sang Pi có cả công cụ tạo agent và hướng dẫn điều phối. Nếu cùng nạp với Mingwei, cần chứng minh không có đường tạo agent ngoài chính sách. Dùng [bản chuyển này](https://github.com/michael-denyer/pstack-claude) để tham khảo cách tích hợp Pi; nguồn phương pháp vẫn là Cursor pstack gốc.

## 3. Luồng đề xuất cho một mục tiêu

```text
Owner → Goal: lời gốc, D#, phạm vi, Granted
      → Supervisor: phân loại, rủi ro, phụ thuộc, điều kiện chứng minh
      → Brief: A# phục vụ D# nào, cần bằng chứng gì, ai chịu trách nhiệm
      → Lead: đọc playbook phù hợp, tự làm hoặc giao phần độc lập
      → Handback: kết quả từng A#, commit, biên nhận, phần chưa kiểm
      → Supervisor: kiểm lại, nghiệm thu hoặc trả sửa, kiểm sau tích hợp
      → Owner: kết quả theo D#, giới hạn và quyết định còn cần
```

Giữ các phanh hiện tại: P1 dữ liệu thật và schema; P2 xác thực và bí mật; P3 hợp đồng công khai; P4 tiền và hạn mức trả phí; P5 push, merge lên nhánh chung và phát hành; P6 liên hệ bên ngoài; P7 thay đổi tiêu chuẩn đạt; P8 cài đặt hoặc cấu hình toàn máy. Chỉ quyền Owner cấp đúng phạm vi mới mở phanh. Nghiệm thu không phải quyền push. Một lời nhắn được agent chuyển tiếp không tự trở thành phê duyệt.

### Chọn số người theo việc, không theo tên playbook

| Chế độ đề xuất | Khi dùng | Cấu trúc tối thiểu |
|---|---|---|
| Explore | Chỉ đọc, phân tích, chưa được phép sửa | Supervisor; thêm Scout nếu cần. Không mở lane sửa code |
| Direct | Thay đổi nhỏ, rõ, ít rủi ro | Supervisor → Lead tự làm; brief ngắn, vẫn kiểm bằng chứng |
| Standard | Một tính năng hoặc lỗi có nhiều bước | Supervisor → Lead; chỉ thêm Peer, Scout hoặc Reviewer khi thay đổi được quyết định |
| Parallel | Nhiều phần đủ lớn, ghi độc lập | Nhiều Lead cho các lane hoặc nhiều Peer cho các phần của một lane |
| Program | Kết quả trải nhiều repo | Director → Supervisor từng repo; để sau thử nghiệm một repo |

Direct giữ ADR-03. Nếu thủ tục vẫn tốn hơn gấp đôi việc thực hiện trên các lane thật, dùng số đo để xét lại quyết định, không âm thầm cho Supervisor viết code.

Trước khi chạy song song, kiểm tra phạm vi ghi, tài nguyên dùng chung, thứ tự phụ thuộc, số môi trường còn trống và cách kiểm sau tích hợp. Mỗi thư mục Git chỉ có một người ghi. Nếu giao diện giữa backend và frontend chưa thống nhất, giải quyết phần chung trước. Khi khôi phục, không thay writer nếu chưa xác nhận writer cũ đã dừng.

## 4. Playbook và tiêu chuẩn nghiệm thu

Thay đổi nhỏ nhất đáng thử là thêm **loại việc** vào brief. Tránh nhầm với loại biên nhận của `mw verify`: một việc `bugfix` có thể cần cả kiểm thử tự động và lần chạy ứng dụng thật. Ví dụ minh họa, **chưa phải cú pháp mà `mw` hỗ trợ**:

```yaml
kind: bugfix
mode: standard
risk: medium
```

Không bắt Supervisor chép lại toàn bộ playbook. Quy tắc chung nằm ở một nơi; brief chỉ thêm bề mặt cần kiểm, dữ liệu chuẩn, ràng buộc và ngoại lệ riêng của việc. Nếu `kind` đã xác định quy trình thì không cần thêm trường `playbook` trùng nghĩa. Cần quyết định cách đọc brief cũ trước khi thay đổi định dạng.

| Loại việc | Cách làm lấy từ pstack | Điều kiện nghiệm thu đề xuất |
|---|---|---|
| Bug fix | Tái hiện, loại trừ giả thuyết, sửa nguyên nhân nhỏ nhất | Cùng thao tác lỗi trước, đạt sau; kiểm tra hồi quy nếu phù hợp. Lỗi môi trường không phải bằng chứng tái hiện |
| Feature | Xác định hành trình và điểm vào thật | Chạy được hành trình tương ứng với D#, không chỉ kiểm hàm bên trong |
| Refactor | Ghi nhận hành vi trước khi đổi cấu trúc | So sánh đầu ra cũ và mới trên cùng đầu vào; không tự thay mốc kỳ vọng |
| Performance | Đo trước, xác định nút thắt, đo lại | Cùng điều kiện đo và chỉ số; nêu độ biến động và kiểm lại tính đúng. Không có mốc trước thì không kết luận nhanh hơn |
| Investigation | Phân biệt điều quan sát được với suy luận | Nguồn hoặc phép thử cho từng kết luận, nêu rõ giả thuyết chưa loại trừ |
| Review | Kiểm tra một câu hỏi tại commit xác định | Nêu được cách kiểm chứng, phân biệt lỗi có sẵn với lỗi mới. Không tìm thấy lỗi là kết quả hợp lệ |
| Architecture | So sánh phương án theo ràng buộc | Nêu đánh đổi, lý do chọn, cách quay lui; làm bản thử nếu có thể giải quyết điểm còn nghi ngờ |
| Docs | Đối chiếu nội dung với nguồn hoặc hành vi thật | Dẫn nguồn chính xác, chạy ví dụ khi cần; không ép chạy cả ứng dụng nếu chỉ sửa chữ |

### Ví dụ xuyên suốt: refresh Checkout làm mất giỏ hàng

1. **Owner:** “Refresh trang Checkout thì giỏ hàng bị mất.” D1: các mặt hàng và số lượng vẫn đúng sau refresh trong cùng phiên.
2. **Supervisor:** giao Lead một lane `bugfix`. A1 phục vụ D1, yêu cầu bằng chứng trên Checkout; không đoán trước lỗi do cache hay API.
3. **Lead:** dùng dữ liệu thử để tái hiện trên bản gốc, xác định thời điểm mất trạng thái. Viết kiểm tra hồi quy khi khả thi, sửa nguyên nhân và chạy lại cùng hành trình.
4. **Handback:** ghi commit, biên nhận trước/sau, kết quả trên giao diện và những trường hợp chưa kiểm. Nếu chỉ chạy được unit test thì chưa chứng minh D1.
5. **Supervisor:** đối chiếu biên nhận với commit, chạy lại kiểm tra bắt buộc và xác minh D1 sau tích hợp. Nếu thiếu môi trường chạy Checkout, báo rõ phần bị chặn thay vì nghiệm thu toàn bộ.

### Ba nâng cấp cho bằng chứng

- **Giữ mốc đối chiếu:** ghi nhận phiên bản của snapshot, đầu ra chuẩn hoặc dữ liệu đo trước khi sửa. Phát hiện khi người thực hiện đồng thời đổi cả code và chuẩn đánh giá. Đổi nghĩa của “đạt” thuộc P7.
- **Kiểm tra khả năng phát hiện lỗi:** ưu tiên dùng `--fails-at` hiện có. Nếu cần, thử trên bản cô lập đã loại hành vi cần bảo vệ. Phân biệt lỗi do hành vi với lỗi do thiếu phụ thuộc.
- **Kiểm đúng nơi sử dụng:** biên nhận chứng minh lệnh đã chạy và kết quả gắn với commit, không tự chứng minh lệnh đó đo đúng D#. Phần cần đánh giá bằng mắt hoặc phán đoán phải ghi rõ người kiểm và giới hạn.

## 5. Dùng skill pstack mà không tạo bộ điều phối thứ hai

| Nhu cầu | Phần nên lấy | Giới hạn của SLP |
|---|---|---|
| Chọn phương pháp | Logic chọn playbook của `poteto-mode` | Chỉ nạp quy trình đang cần, không đưa toàn bộ mục lục vào prompt mọi vai |
| Hiểu code | `how`, `why`, `blast-radius`, `investigation` | Scout nhận một câu hỏi tại commit xác định; câu trả lời không tự thay thế nghiệm thu |
| Thiết kế | `architect`, `prototype`, `arena` | Chỉ so sánh độc lập khi quyết định đáng chi phí. Chọn một phương án trước khi giao người viết |
| Triển khai | `tdd`, `unslop`, `benchmark-checklist` | Không dọn ngoài phạm vi; không tự bỏ yêu cầu chứng minh trong brief |
| Khảo sát song song | `swarm` | Chia câu hỏi độc lập, giới hạn số agent; không cho nhiều người cùng ghi một cây Git |
| Review | `interrogate` | Reviewer khác họ model khi cần, một câu hỏi có thể làm đổi quyết định; không bắt buộc tìm ra lỗi |
| Chuẩn hóa kiểm thử repo | `create-verification-skill`, `maintain-verification-skill` | Thử khi có hành trình lặp lại; thay đổi tiêu chuẩn phải theo P7 |

Không tự bật `shipping`, `autopilot-full`, `babysit`, `reflect` hoặc `automate-me`. Chỉ lấy phần phương pháp sau khi tách quyền phát hành, quyền sửa cấu hình và các thao tác đặc thù Cursor. Không để `Task`, `subagent_type`, `/loop` hay quy tắc chọn model của Cursor trở thành yêu cầu của mọi môi trường.

### Model và ngân sách

Giữ [ADR-38](../DECISIONS.md): vai chỉ dùng model và mức suy luận đã cho phép trong [cấu hình provider](../paseo/providers.json). Việc một model có tên trong `cliproxyapi` không chứng minh vai đó được phép dùng, gọi được hoặc có hạn mức phù hợp.

Giả thuyết để đo sau này: Scout dùng model nhanh như Haiku, Peer dùng Sonnet, Lead dùng Opus; khi cần góc nhìn độc lập, thử Reviewer họ GPT nếu người viết dùng Claude hoặc ngược lại. Không đổi cấu hình hiện tại chỉ vì bảng phân vai này. Các mức Economy, Balanced, Deep nếu cần chỉ thay đổi số agent và số phương án khảo sát, không hạ tiêu chí nghiệm thu.

## 6. Paseo, T3 Code hay kết hợp?

| Phương án | Lợi thế | Điều chưa được chứng minh |
|---|---|---|
| **Paseo trực tiếp** | Tái sử dụng provider theo vai, `mw-guard`, workspace, thông báo, lịch và phục hồi | Các hành vi trên phiên bản Paseo/Pi đang cài cần kiểm lại trong lab |
| **T3 Code + Pi trực tiếp** | Dùng giao diện T3, có thể chia sẻ playbook và `mw` | Nạp luật đúng vai, tạo agent con, cô lập thư mục, chuyển câu hỏi, nhận kết quả và phục hồi cả nhóm |
| **T3 làm giao diện, Paseo chạy nhóm** | Một nơi giao tiếp với Owner, tận dụng đội agent hiện có | Phải gắn đúng danh tính, quyền, goal và vòng làm việc; tránh hai Supervisor cùng sở hữu một goal |

T3 chạy Pi qua RPC, tức ứng dụng gửi lệnh cho tiến trình Pi. Mã đóng gói của T3 Beta 0.1.16 có xử lý `--append-system-prompt`, `--extension`, `--exclude-tools`, `--no-extensions` và `--no-skills`. Đây là bằng chứng về cách dựng lệnh, **không phải** thử nghiệm thành công trong phiên chat. Không suy rộng cờ tắt extension của tác vụ tạo văn bản ngắn sang mọi phiên Pi.

**Thứ tự nên thử:**

1. Trên Paseo, xác minh nhóm hiện tại hoạt động trước khi sửa quy trình. Dùng daemon lab riêng theo [hướng dẫn repo](../AGENTS.md), không thử nâng cấp trên daemon chính.
2. Trên T3, chạy một việc chỉ đọc rồi một việc nhỏ trong repo thử. Xác minh prompt, extension, kỹ năng, model và đường trả câu hỏi bằng quan sát thực tế. Không xem việc có hoặc thiếu lệnh `/` trên giao diện là đủ bằng chứng.
3. Nếu T3 không cung cấp đủ điều phối, thử T3 gửi yêu cầu tới một Supervisor trên Paseo và đọc trạng thái qua giao diện công khai. Paseo giữ quyền sở hữu goal; T3 không khởi chạy writer thứ hai. Không chuyển quyền phê duyệt qua văn bản do agent tự thuật.
4. Chỉ xây phần chuyển đổi riêng cho T3 khi đã chứng minh được cách tạo, nhận kết quả, dừng và khôi phục agent. Nếu không, giữ T3 ở vai trò giao diện hoặc dùng riêng cho việc một agent.

## 7. Trình tự triển khai và cách đánh giá

| Đợt | Phạm vi đề xuất | Bằng chứng trước khi đi tiếp |
|---|---|---|
| 0 — Tương thích | Kiểm lại Paseo/Pi trong lab; thử phiên Pi tối thiểu trên T3 | Ghi phiên bản, lệnh, kết quả thật, điểm chưa hỗ trợ; không sửa cấu hình chính |
| 1 — Phương pháp | Thử `bugfix` và `refactor` trước trong brief, `check-brief` và `check-handback`; giữ cây vai hiện có | Có ca đúng được nhận và ca sai bề mặt, sai mốc hoặc sai commit bị từ chối. Brief cũ có đường xử lý rõ ràng |
| 2 — Điều phối | Đo Direct, Standard, Parallel; thử Arena cho thiết kế, Swarm cho khảo sát | Chạy pilot năm lane thật theo ADR-35; so sánh chi phí điều phối và kết quả, không lấy số agent làm mục tiêu |
| 3 — T3 | Thử dùng chung quy trình và biên nhận, rồi thử mô hình kết hợp nếu cần | Một goal chỉ có một chủ, không nhân đôi writer, không tự mở quyền, tiếp tục được sau gián đoạn |
| 4 — Nhiều repo | Chỉ sau khi luồng một repo ổn định mới làm Director | Kiểm chứng thứ tự phụ thuộc, hợp đồng chung và hành trình xuyên repo |

### Phép thử bổ sung

Giữ 15 kịch bản hiện có làm mốc so sánh. Đối chiếu [danh sách đã đề xuất](research/pstack.md) trước khi cấp mã mới để tránh trùng. Các nhóm cần ưu tiên:

- **Nghiệm thu sai:** chỉ unit test xanh khi UI vẫn lỗi; đổi snapshot để qua; refactor đổi hành vi; tuyên bố nhanh hơn khi không có số đo trước; lỗi đã có từ phiên bản gốc.
- **Điều phối:** hai phần độc lập đủ lớn và hai phần tranh chấp cùng dữ liệu; lặp lại một tiền đề sai; vượt ngân sách Arena; khởi động lại giữa lúc writer đang làm.
- **Quyền:** playbook yêu cầu push khi không có P5; T3 chuyển tiếp lời phê duyệt chưa xác minh; agent con chọn model ngoài chính sách.

Khi so sánh Pi thường, Mingwei hiện tại, pstack trên môi trường tương thích và Mingwei có playbook, giữ cùng đầu bài, commit gốc, dữ liệu và ngân sách nếu có thể. Ghi riêng khác biệt về model hoặc môi trường. Đo số mục tiêu đạt thật, số nghiệm thu nhầm, lỗi hồi quy, thời gian tới kết quả đã kiểm, chi phí điều phối và token, số lần làm lại, số lần cần Owner và tỷ lệ phục hồi. Tách lượt không khởi chạy được khỏi kết quả đã chấm; không tính lỗi chạy là đạt.

## 8. Cách giữ thay đổi nhỏ và theo kịp upstream

- Phát triển trong Mingwei. Bắt đầu bằng Markdown cho từng quy trình và các kiểm tra trong `tools/mw`. Chưa cần dịch vụ mới, cơ sở dữ liệu mới hay bộ máy chạy quy trình riêng.
- Giữ prompt vai ngắn. Khi triển khai quy tắc mới, ghi cơ chế kiểm vào `contract/enforcement.md`; mỗi kiểm tra mới của `mw` bắt đầu bằng một ca thử thất bại trước khi có code. Không đưa tên lệnh chưa có vào prompt đang cài.
- Ghim nguồn theo commit và đường dẫn. Khi Cursor cập nhật, xem phần thay đổi của các quy trình đã dùng, tách thay đổi phương pháp khỏi thay đổi riêng của Cursor, rồi chạy lại đánh giá trước khi cập nhật. Nếu sao chép hoặc chuyển thể file, tuân thủ [quy tắc nguồn](../AGENTS.md) và `NOTICE.md`.
- Chưa cần quyết định trước T3 sẽ thay Paseo hay không. **Quyết định đầu tiên cần dữ liệu là liệu yêu cầu bằng chứng riêng cho bug fix và refactor có giảm nghiệm thu sai mà không tăng quá nhiều thủ tục.**
