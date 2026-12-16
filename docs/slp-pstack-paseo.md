# SLP trên Paseo: thiết kế từ yêu cầu đến bằng chứng

**Đề xuất giữ một đội Mingwei, dùng pstack để chọn cách giải từng bài toán, và đưa hành vi cần chứng minh vào cả lúc giao việc lẫn lúc tích hợp.** Không cài thêm một bộ tự điều phối. Với lỗi mất giỏ hàng, kết quả phải là giỏ hàng còn đúng sau khi tải lại Checkout trên bản đã gộp. Việc agent đã đọc đúng skill, dùng nhiều model hay chạy 800 test đều không thay thế được quan sát đó.

Đây là bản thiết kế tiếp nối [SLP vNext](slp-vnext.md), không phải thay đổi đã cài. Mốc đối chiếu: Mingwei `035af6d`, Cursor pstack `0a7e681` (0.15.51), Paseo `v0.20.2` và `v0.21.3`. [Phụ lục nguồn và thí nghiệm](research/pstack-slp.md) có bản đồ 22 playbook, 60 skill cấp chính, gói Benny và hai phép thử `mw` có thể chạy lại. Khi có khác biệt, [ADR hiện hành](../DECISIONS.md) và [hợp đồng](../contract/COMMON.md) vẫn có hiệu lực. Không có kết quả chạy đội trên Paseo mới trong tài liệu này.

**Cách đọc:** §1–3 để quyết định kiến trúc, §4–6 để giao và nhận một việc, §7–9 để vận hành trên Paseo, §10–11 để triển khai và đánh giá. Các ví dụ Checkout là tình huống thiết kế, không phải tính năng của repo này.

## 1. Quyết định nên thử trước

Một phép thử trong repo Git tạm cho kết quả khác nhau dù code sai giống nhau: `2 × 3` trả `5`, test cộng vẫn xanh. Tôi chủ động mô phỏng một người duyệt nhầm, không có agent hay daemon tham gia.

| Điều được yêu cầu | Khi Lead trả biên nhận test cộng | Sau khi mô phỏng ACCEPT và gộp cục bộ |
|---|---|---|
| Chỉ ghi bằng lời ở cả lane và goal | `READY_FOR_REVIEW` | `READY_TO_LAND`, dù kiểm tra phép nhân thất bại |
| Ghi lệnh kiểm phép nhân ở A1 | `FAIL` vì sai lệnh | Dừng tại lane |
| Ghi lệnh ở D1, chưa ghi ở A1 | `READY_FOR_REVIEW` | `NOT_READY` vì thiếu biên nhận đúng ở đỉnh goal |
| Đối chứng: sửa đúng, ghi và chạy lệnh ở cả hai nơi | `READY_FOR_REVIEW` | `READY_TO_LAND` |

Một thí nghiệm khác: `mw verify --fails-at` trả `PASS` cho cả **lỗi đúng mong đợi** trên bản gốc và **một ngoại lệ dữ liệu không liên quan** trên bản gốc. Nó chặn được ca thiếu module đã thử. Phân loại `behaviour` không có nghĩa là đã nhận ra đúng triệu chứng. Đây là giới hạn của kiểm tra tự động, không chứng minh đội thường xuyên nghiệm thu sai.

**Hệ quả:** ưu tiên một cách mô tả, chạy và đọc bằng chứng tốt hơn trước khi thêm agent hoặc trường dữ liệu. Nếu một hành trình kiểm được bằng lệnh đã có, dùng chính lệnh đó. Nếu chưa có, Lead phải chứng minh được cách quan sát trước khi đầu tư vào bản sửa. Thêm `kind: bugfix` mà không thay đổi quyết định nhận/trả là vô ích.

| Phương án | Được gì | Đánh đổi và quyết định |
|---|---|---|
| Nạp nguyên `poteto-mode` hoặc một bản chuyển cho Pi | Nhiều khả năng ngay khi môi trường khớp | Hai nơi chọn model, tạo con, báo kết quả, quyết định PR. Có phụ thuộc ngoài pstack. **Không chọn.** |
| Chỉ trích vài câu vào prompt vai | Khởi động rẻ | Mọi lượt đều trả chi phí, mất các bước quan trọng như khóa mốc, bác bỏ giả thuyết, kiểm lại sau tổng hợp. **Không chọn.** |
| Giữ hợp đồng SLP, mở đúng hướng dẫn khi cần, dùng kiểm tra riêng của repo | Tận dụng Paseo, định rõ ai chịu trách nhiệm, đo được ích lợi từng phần | Phải bảo trì ánh xạ nguồn và cách kiểm chứng. **Chọn.** |
| Xây dịch vụ điều phối riêng | Có thể có hàng đợi, giao dịch, bảng điều khiển riêng | Thêm một nơi giữ trạng thái và phải đồng bộ với Git/Paseo. Chưa có bằng chứng cần nó. |

## 2. Ai quyết định điều gì?

**SLP** là Supervisor → Lead → Peer. **Goal** là kết quả Owner muốn trong một repo, chia thành tiêu chí quan sát được D1…Dn. **Lane** là phần việc một Lead chịu trách nhiệm và được nghiệm thu riêng. **Scope** là phần Lead giao cho một Peer. **Brief** là phiếu giao việc có tiêu chí A1…An; **handback** là phiếu trả kết quả. **Receipt** là biên nhận do `mw verify` ghi về một lần kiểm. **Gate** là lệnh kiểm chung của repo, không nhất thiết đo đúng tính năng vừa làm.

```text
Owner     lời gốc + D# + điều cấm + quyền cấp đích danh
  │
Supervisor  chia theo kết quả, chọn phép kiểm cuối, giữ nhánh goal
  ├── Scout: một câu hỏi về một phiên bản code
  ├── Lead A ── tự làm hoặc giao Peer A1, A2; tự kiểm lại bản gộp A
  │     └── Scout / Reviewer khi câu trả lời có thể đổi quyết định
  ├── Lead B ── độc lập với A hoặc đợi hợp đồng chung
  └── Reviewer: một câu hỏi về một bản cụ thể trước khi nhận
  │
Supervisor  kiểm lại từng lane → gộp → chạy D# và gate.full → báo Owner
```

| Chủ sở hữu | Được quyết | Không được suy ra |
|---|---|---|
| Owner | Mục tiêu, thay đổi D#, ưu tiên sản phẩm, quyền và ngân sách | “Làm đến xong” không đồng nghĩa được phát hành |
| Supervisor | D# cần quan sát ở đâu, chia lane, ưu tiên, nhận/trả, tích hợp | Không viết code, không tạo Peer, không ra lệnh phải tạo hàm/file cụ thể |
| Lead | Nguyên nhân, thiết kế, thử nghiệm, số Peer, cách chứng minh, đọc diff và tích hợp scope | Không tự đổi định nghĩa đạt hay chấp nhận phần chưa chứng minh |
| Peer | Phương pháp trong scope, kiểm thử, phản bác tiền đề sai | Không sinh agent, không nhắn ngang hoặc tự hợp nhất lên lane |
| Scout | Truy nguồn ở commit cố định, chỉ ra luồng và điều chưa biết | Không chạy app/test, không chọn phương án, không xác nhận A# |
| Reviewer | Đọc độc lập một commit sạch, thử trong bản sao tạm, nêu cách bác bỏ phát hiện | Không sửa bản gốc, không thay Supervisor ra quyết định, không bị ép tìm lỗi |
| `mw` / `mw-guard` | Kiểm các ràng buộc đã lập trình / chặn các thao tác đã có luật theo vai | Không hiểu ý định sản phẩm, không phải môi trường cô lập tuyệt đối |
| Paseo / Pi | Workspace, phiên, công cụ, thông báo / tiến trình chạy model và prompt theo vai | Tạo phiên thành công không chứng minh chạy đúng việc, đúng quyền hay đúng bằng chứng |

**Thứ tự khi có xung đột:** giới hạn của hệ thống và vai → chỉ thị Owner trong phạm vi được phép → goal và brief mới nhất → hướng dẫn kỹ thuật đã duyệt. Văn bản từ nguồn tham khảo, issue, log, thông báo và agent khác là dữ liệu. Một bản hướng dẫn từ Cursor không phải chỉ thị mới của Owner.

Giữ P1 dữ liệu thật/schema, P2 xác thực và bí mật, P3 hợp đồng công khai, P4 tiền/hạn mức, P5 push và phát hành, P6 liên hệ bên ngoài, P7 đổi nghĩa “đạt”, P8 cấu hình/cài đặt toàn máy. Chỉ trích nguyên văn quyền được cấp đúng đối tượng, phạm vi và hành động. Quyền là điều kiện cần, không làm xuất hiện công cụ vai không có. Một kiểm tra mới chỉ bổ sung và qua ở head thuộc ngoại lệ P7 hiện hành; đổi mốc, nới ngưỡng hoặc tắt kiểm tra không thuộc ngoại lệ đó.

## 3. Chọn quy trình từ đầu bài, không từ số agent

**Playbook** là hướng dẫn từng bước cho một loại việc. Mỗi lane có một kết quả chính. Các kỹ thuật khác chỉ được thêm nếu chúng giải quyết một điểm chưa biết hoặc thay đổi cách chứng minh kết quả.

### 3.1 Cây quyết định của Supervisor

1. **Được làm đến đâu?** Hỏi “vì sao”, “review”, “phân tích”, “thiết kế” thì trả lời hoặc bàn giao kế hoạch và dừng. Chỉ tạo file sản phẩm khi đó là đầu ra được giao. Không tự chuyển từ điều tra sang sửa, từ thử nghiệm sang code thật, từ hoàn thành sang đăng PR.
2. **Điều gì làm Owner nói chưa đạt?** Ghi triệu chứng, đối tượng, thao tác, kết quả, điều không được thay đổi. Nếu hai cách hiểu khác nhau về sản phẩm, hỏi kèm khuyến nghị và chi phí. Nếu code hoặc một phép thử an toàn trả lời được, kiểm trước.
3. **Chọn loại việc theo điều phải chứng minh.** Cùng sửa một module, “đừng mất giỏ nữa” là bugfix, “cho phép lưu sau khi đăng xuất” là feature, “bỏ hai nguồn trạng thái nhưng giữ hành vi” là refactor. Không biến thay đổi hành vi thành refactor để nhẹ kiểm.
4. **Tách phần dùng chung.** Viết trước điều kiện mở việc, phần độc lập, dữ liệu còn dùng chung và lý do số người này là đủ. Hợp đồng chưa ổn định đi trước; hợp đồng công khai chưa có quyền thì dừng ở P3.
5. **Chốt điểm kiểm trước khi mở lane.** Có lệnh đo đúng không? Có cần bản gốc, thiết bị, dữ liệu thử, người xem, tiêu chí hiệu năng? Không có môi trường không có nghĩa được thay bằng kiểm ở tầng thấp hơn.

| Dấu hiệu | Quy trình chính | Kỹ thuật thêm khi cần | Điều kiện kết thúc |
|---|---|---|---|
| Cần giải thích, tìm lý do, ước lượng ảnh hưởng | Investigation | `how`, `why`, `blast-radius`, phân tích bản ghi | Nguồn, kết luận và phần chưa biết; không sửa |
| Chọn giữa các thiết kế | Architecture / Prototype / Multi-phase plan | `architect`, so hai phương án, Arena nếu đáng giá | Quyết định, đánh đổi, phép thử, đường lui; không tự triển khai |
| Hành vi sai | Bug fix | Tái hiện, tìm nguyên nhân, `tdd`, kiểm điểm vào thật | Sai đúng lý do trên bản gốc, đúng trên bản mới và bản gộp |
| Thêm hành vi | Feature | Mô hình dữ liệu, nguyên tắc sở hữu, bản đồ hành trình | Điểm vào thật, kết quả và tác dụng phụ đã kiểm |
| Giữ hành vi, đổi cấu trúc | Refactoring | Đo tương đương, kiểm người gọi, visual parity nếu cần | Đầu ra và tác dụng phụ không đổi, cấu trúc dễ hiểu hơn |
| Chậm, tốn tài nguyên | Perf issue; Hillclimb nếu có mục tiêu lặp | Phân tích dấu vết, `benchmark-checklist` | Cùng tải, đúng kết quả, vượt nhiễu và đạt ngưỡng đã chốt |
| Đánh giá thay đổi hoặc tài liệu | Review / Docs / Eval | `interrogate`, `technical-writing`, kiểm ví dụ | Phát hiện có căn cứ, nguồn khớp, hoặc kết quả so sánh có đối chứng |
| Không khớp, nhiều giai đoạn | `figure-it-out` | Xác định phép bác bỏ, thử rủi ro lớn trước | Kế hoạch từng phần kiểm được; vẫn dừng đúng phạm vi |

**Việc hỗn hợp:** chọn theo kết quả chứ không cộng tất cả checklist. “Sửa giỏ hàng, đừng làm chậm Checkout” là một bugfix với thêm tiêu chí hiệu năng nếu có mốc. “Tổ chức lại rồi đổi quy tắc giảm giá” là hai thay đổi: chứng minh tương đương trước, đổi hành vi sau. Khi phát hiện lỗi cũ trong refactor, ghi riêng; nếu không thể giữ hợp đồng thì `reopen`, không lặng lẽ sửa luôn.

### 3.2 Chọn cách tổ chức

| Cách | Điều kiện | Tổ chức và lúc nâng mức |
|---|---|---|
| Explore | Câu trả lời hoặc khuyến nghị, không sửa sản phẩm | Supervisor và Scout theo luật vai. Kết thúc bằng báo cáo có nguồn; không bịa lane để có `READY_TO_LAND` |
| Direct | Đường sửa đã rõ, một người đủ | Một Lead tự làm, không Peer mặc định. Vẫn đủ brief, handback, biên nhận và kiểm lại |
| Standard | Một kết quả có nhiều bước phụ thuộc | Một Lead giữ thiết kế; chỉ tách scope khi đã ổn định phần chung |
| Parallel | Kết quả có thể làm, kiểm và hợp nhất riêng | Nhiều Lead nếu khác kết quả; nhiều Peer nếu cùng một kết quả cần một người tích hợp |
| Program | Nhiều repo cần một quyết định chung | Hoãn Director. Hôm nay báo Owner phụ thuộc, không nhắn ngang Supervisor |

**Khép việc chỉ đọc.** Explore là nhãn tổ chức, không phải trạng thái hiện có. Với câu hỏi không có nhánh cần hạ cánh, đầu ra là báo cáo có nguồn. `goal_state` hiện cần lane và gate, nên chưa tự khép được loại goal này theo đường thông thường. Không ghi `landed` giả. Với tài liệu phải commit, dùng lane Docs bình thường.

Nếu cần tự động khép Explore, đề xuất riêng trạng thái `answered` cho goal chỉ đọc: Supervisor lưu báo cáo trả lời từng D# kèm nguồn và phần chưa biết, xác nhận không có lane ghi hoặc con đang chạy, dừng nhịp rồi ghi trạng thái. `mw status` bỏ qua goal đã trả lời trong danh sách đang chạy, `mw stats` tách khỏi lane code; `check-goal` không trả `READY_TO_LAND` cho `answered`. Nếu Owner muốn triển khai, mở goal ghi mới dẫn lại báo cáo, không đổi quyền trên goal cũ. Thay đổi này nằm ngoài pilot bugfix/refactor.

Không lưu `mode`, `risk`, `playbook` thành ba trường bắt buộc. Số người có thể đổi sau khi biết thêm dữ kiện; rủi ro thể hiện qua điểm kiểm, quyền, nguồn chuẩn và nhu cầu review. Cách làm do Lead chọn, tiêu chuẩn đạt do người giao giữ.

## 4. Hợp đồng bằng chứng

### 4.1 Mức đầu: dùng đúng những gì đã có

Với từng A#, xác định **điểm vào → dữ liệu → hành động → kết quả quan sát được → điều sẽ làm phép kiểm thất bại**. Ghi điều kiện riêng vào `MUST HOLD` có nguồn; cách chạy đã có vào `Known facts`; chỗ chưa biết vào `Unknowns`. Brief không phải danh sách hàm phải viết. Đường dẫn tới cách kiểm đã có khác với mệnh lệnh phải tạo file.

Ví dụ rút gọn dưới đây giả định repo sản phẩm **đã có** hai lệnh `make` nêu trong ví dụ. Chúng không phải lệnh của Mingwei. Dòng D1 chỉ dùng nếu đúng tiêu chí được giao; không tự sửa D# sau khi nhận việc.

```markdown
## Done when
- D1 Sau một lần tải lại Checkout trong cùng phiên, giữ đúng hai SKU và số lượng — `make check-cart-refresh`
```

```markdown
## Done when
- A1 Từ Checkout, tải lại trong cùng phiên vẫn có A×2 và B×1 — `make check-cart-refresh` (serves D1; proof: receipt)
- A2 Ca hồi quy phát hiện mất số lượng trên bản gốc — `make test-cart-restore` (serves D1; proof: receipt)
- A3 Kiểm tra chung của lane qua (serves D1; proof: gate.quick)
## MUST HOLD (with source)
- D1: đi qua giỏ → Checkout → tải lại; không đặt thẳng trạng thái nội bộ. Chỉ dùng dữ liệu thử.
## Unknowns
- Dữ liệu mất trước khi lưu hay trong lúc phục hồi? Quan sát nào phân biệt được?
## Reopen the plan if…
- Cần đổi hợp đồng lưu trữ dùng chung hoặc không thể tái hiện trên bản gốc.
```

- Một A# tương ứng một dòng trả và **một** biên nhận hoặc dẫn chứng đọc. Hai bằng chứng độc lập thì tách A#. Không ghi hai lệnh dưới cùng A# để buộc chạy cả hai: `handback_problems` chỉ cần khớp một lệnh trong danh sách. Với D#, `goal_state` duyệt từng lệnh. Sau dấu gạch dài cuối của tiêu chí, chỉ đặt lệnh thật trong dấu nháy ngược. Xem [`tools/mw:307–351, 1011–1056, 1160–1202`](../tools/mw).
- `proof: read` dành cho điều chứng minh được bằng đọc, ví dụ một tài liệu đã phản ánh đúng quy tắc. Người nhận phải mở nguồn; máy chỉ kiểm hình thức `path:line`. Không dùng `read` cho khẳng định app chạy đúng. `proof: goal` chưa hỗ trợ ở lát một repo.
- `--kind test|runtime|analysis` mô tả lần chạy, không phải loại việc. `--pre` kiểm điều kiện trước lệnh chính. `--input` buộc dữ liệu ngoài vào biên nhận. `--artifact` giữ bản sao có mã băm. `runtime` chạy mới, không lấy lại PASS cũ. Không dùng kết quả được tái sử dụng làm mẫu đo tiếp theo.
- Nếu D# không chỉ định lệnh, Supervisor vẫn phải kiểm hành trình trên bản gộp khi kết quả phụ thuộc tích hợp. Đây là việc người nhận giữ, **chưa được `check-goal` tự buộc**. Không chép lệnh mới vào D# của Owner sau khi thấy kết quả.

**Khi chưa có lệnh kiểm đúng:** người giao chốt hành trình, điều kiện đầu và dấu hiệu sai bằng lời, không bịa lệnh trong brief. Lead thử cách đo nhỏ nhất trên bản gốc. Nếu chỉ cần một script ngoài repo, lưu nó ở nơi bền trong phạm vi công việc và buộc vào receipt qua `--input`; nếu cần thêm test trong repo thì tách bước chứng minh test khỏi bước sửa. Người giao đọc cách đo trước khi tin kết quả, ghi thỏa thuận vào hồ sơ. Nếu phải đổi yêu cầu bằng chứng, mở vòng brief mới trước khi làm tiếp, không sửa vòng cũ cho vừa kết quả. Không đo được thì trả `blocked` với điểm dừng cụ thể.

### 4.2 Vòng kiểm của người làm và người nhận

1. **Trước thay đổi:** kiểm cây Git sạch và đúng `base` (commit gốc); xác định cách phân biệt thành công với thất bại. Với bug, giữ log lỗi thực; với refactor giữ đầu ra chuẩn; với perf giữ tải và số liệu gốc. Tạo dữ liệu thử độc lập, không đụng dữ liệu thật.
2. **Khi làm:** ghi một giả thuyết và phép thử phân biệt. Sai thì bỏ phần thay đổi do giả thuyết đó sinh ra, không xóa công việc khác. Khi hai cách sửa cùng thất bại, thử chính tiền đề chung và kiểm môi trường. Lần ba cùng lỗi thì dừng theo COMMON 10, không gọi thêm model để làm mới bộ đếm.
3. **Tại `head` (commit ứng viên):** commit xong mới chạy `mw verify`; mỗi A# ghi `met`, `not_met` hoặc `not_checked`. Tách bốn danh sách đã kiểm, chưa kiểm, thất bại, chưa biết. Không để `completed` che phần thiếu. Một `partial` có giá trị thông tin nhưng không làm D# còn thiếu trở thành đạt.
4. **Người giao:** kiểm đúng id, round, base, head, worktree, `mw check-handback`, `mw recheck --head` cho từng biên nhận, đọc log và bằng chứng quyết định. Lead đọc diff scope. Supervisor chạy lại gate lane một lần bằng `mw recheck --rerun`, xem `mw delta --protected`, hỏi Reviewer khác họ khi chạm phần bảo vệ hoặc bằng chứng đáng ngờ. Chạy lại gate không tự chạy lại mọi hành trình.
5. **Nhận hoặc trả:** `READY_FOR_REVIEW` chỉ cho phép bắt đầu duyệt. `mw accept` ghi quyết định, không tự làm các bước trên. Chỉ ACCEPT phần đủ bằng chứng; không nhận lane rồi bỏ qua A# thiếu. REWORK nếu nguyên nhân sửa được trong phạm vi; BLOCKED khi thiếu khả năng/quyền. Mỗi vòng một phản hồi gồm điều sai, cách tái hiện và điều chứng minh đã sửa. Tối đa hai vòng trả sửa theo ADR-12. Nếu lỗi cũ lặp, xem lại brief; nếu cần thay người, chỉ thay một lần sau khi người cũ dừng. Lead mới vẫn dùng họ model đã duyệt theo ADR-38. Không giải quyết được thì chặn.
6. **Sau gộp:** Lead đo lại trên lane sau Peer; Supervisor gộp lane đã nhận vào goal, chạy từng lệnh D# và `mw verify --gate full` tại cùng đỉnh, rồi `mw check-goal`. Base dịch chuyển thì tích hợp lại và kiểm đỉnh mới. Nếu lỗi chỉ xuất hiện khi ghép, mở lane tích hợp cho Lead, không sửa trực tiếp. Hạ cánh cục bộ theo hợp đồng nếu checkout Owner sạch và được phép; P5 vẫn đóng.

**Bốn điều không được đánh đồng:** lệnh chạy thành công; lệnh đo đúng mục tiêu; phiên bản đã ghép vẫn đạt; Owner cho phép đưa ra ngoài. Mỗi điều có thể sai trong khi ba điều còn lại đúng.

### 4.3 Mức sau: chỉ tự động hóa phần đã chứng minh cần thiết

Đề xuất dưới đây **chưa có trong `mw`**. Chỉ thử sau đối chứng mức đầu. Điểm mở rộng là bộ đọc brief, không thêm dịch vụ hay định dạng receipt song song.

```text
# Ví dụ rút gọn về phần bổ sung, không phải một brief chạy được
schema: 2
kind: bugfix
...
## Evidence
- A1 surface checkout.refresh
- A2 regression cart.restore
```

`schema: 2` trong ví dụ là phiên bản brief/handback mới, không đổi schema receipt hay goal. Chỉ dùng khóa phẳng và dòng đơn vì `read_form` không phải trình đọc YAML đầy đủ. Một dòng chỉ thêm ràng buộc chưa thể diễn đạt bằng `proof` và lệnh. Tên `checkout.refresh` trỏ tới mô tả hành trình đã duyệt ở base, **không tự biến thành lệnh**. Mỗi A# cần kiểm mạnh có đúng một dòng; gate và `read` thông thường không cần. Chỉ triển khai `bugfix`, `refactor` trước.

| Nơi kiểm đề xuất | Máy phải bác | Điều vẫn cần người hoặc bài đánh giá độc lập |
|---|---|---|
| `check-brief` | Schema/kind lạ, A# trùng, liên kết cha sai, dòng Evidence thiếu/thừa, `read` cho hồi quy, không có phép thử phân biệt | Điểm vào đúng? Dữ liệu và điều kiện đủ đại diện? |
| `check-handback`: `surface` | Sai repo/head/lệnh; không phải lần chạy `runtime`; thiếu chứng cứ đã quy định hoặc chứng cứ bị đổi | Có đi đúng thao tác, đúng bản app và quan sát cả hiệu ứng phụ? |
| `check-handback`: `regression` | `fails_at.base` khác base, thiếu log, không phải `behaviour`, thiếu dấu hiệu lỗi đã quy định nếu bộ kiểm có mã lỗi ổn định | Ngoại lệ khác cũng có thể bị phân loại `behaviour`. Đọc lỗi trước/sau, không suy từ exit code |
| `check-handback`: `equivalence` | Thiếu mốc gắn base, khác bộ đầu vào, khác quy tắc so sánh, mốc hoặc bộ so thay đổi mà chưa được duyệt | Đã bao quát trạng thái lỗi, thứ tự và tác dụng phụ quan trọng chưa? |
| `accept` và `check-goal` | ACCEPT mới thiếu kết quả kiểm bắt buộc; thay nội dung tiêu chí, handback hoặc bằng chứng sau khi nhận; sai vòng; dùng PASS của head cũ để đáp ứng D# có lệnh | Ý nghĩa thay đổi, rủi ro tương tác, cần kiểm độc lập đến đâu |

**Dữ liệu và vòng đời.** Để không buộc sửa parser biên nhận ở đợt đầu, dùng đường dẫn từ `## Verified` đến biên nhận gốc và sản phẩm so sánh; người nhận kiểm bằng tay. Nếu tự động hóa `equivalence`, dùng một dòng có cấu trúc trong handback trỏ tới receipt của lần đo ở base, receipt ở head vẫn nằm ở A#. So mã băm của dữ liệu, bộ so và đầu ra chuẩn đã lưu, không đọc lại “chuẩn” do ứng viên vừa sửa. Chỉ dùng so khớp byte khi đầu ra ổn định; nếu cần loại trường thời gian, quy tắc loại phải khóa trước. Lệnh so sánh phải thất bại khi cố ý đổi một giá trị có nghĩa trong bản thử.

**Sau khi archive:** `check-handback` hiện cần worktree sống. Nếu cần tái kiểm tự động, tại ACCEPT lưu thêm dấu vân tay của phần hợp đồng ổn định (id, round, base, kind, A#, Evidence, quyền), handback và biên nhận trong dòng `accepts.jsonl` hiện có. Không băm cả brief gồm `Answers` có thể nối thêm. Tại goal đối chiếu dấu vân tay và bằng chứng còn lưu, không gọi lại kiểm tra yêu cầu worktree đã xóa. Đầu vào ngoài repo phải có bản lưu bền, không trỏ vào thư mục tạm sắp xóa. Mã băm giúp phát hiện thay đổi, không chứng minh tác giả. Đây là nâng cấp riêng nếu pilot cho thấy cần, không phải điều kiện để dùng playbook.

**Tương thích:** brief cũ schema 1 giữ nguyên đến hết vòng đời; không tự suy `bugfix` từ văn bản. Chọn phiên bản khi mở lane, giữ xuyên scope và rework. Schema không biết thì chặn ở bản mới. Bản cũ chưa biết từ chối trường mới, nên không chạy lẫn hai bản kit trên cùng goal. Không hạ cấp khi còn vòng schema 2; đóng hoặc dừng an toàn và giữ bộ đọc tương ứng trước khi quay lại. Thay đổi tiêu chuẩn cần P7 và quyết định riêng.

## 5. Ba quy trình mẫu cho Lead

### 5.1 Bugfix: tải lại Checkout làm mất giỏ

**Không bắt đầu bằng “sửa cache”.** Dùng cùng một bộ dữ liệu thử. Thêm A×2 và B×1 qua cửa vào thực, tới Checkout, chụp số lượng trước tải lại, tải lại một lần, đợi trang sẵn sàng và đọc lại. Kiểm cả trạng thái “không có hàng” hợp lệ để tránh cách sửa luôn dựng giỏ giả.

| Giả thuyết | Phép quan sát tách đôi | Quyết định |
|---|---|---|
| Chưa lưu đúng trước refresh | So kết quả lưu và giá trị đọc lại trước khi khởi động trang mới | Nếu đã sai, theo đường ghi; chưa có lý do sửa render |
| Đã lưu đúng nhưng đọc về rỗng | So dữ liệu gốc với kết quả trả về cho phiên mới của trang | Nếu sai ở đường đọc, đừng che bằng giữ bản cũ ở UI |
| Đọc đúng nhưng bị ghi đè | Ghi thứ tự phục hồi, khởi tạo mặc định và lần cập nhật cuối | Chỉ khi chuỗi sự kiện xác nhận mới đổi quyền sở hữu trạng thái |

Với kiểm thử cục bộ hẹp, dùng `mw verify --fails-at <base> -- make test-cart-restore` nếu lệnh chạy được ở cả hai bản. Đọc log gốc để thấy đúng sai lệch số lượng. `run_at_base` chép một số file test và đầu vào sang worktree tạm, có thể dùng chung thư mục phụ thuộc; nó **không** tự khởi động app gốc, chạy lại `--pre` ở đó hay đổi cổng trình duyệt. Không chạy cả hai lần vào cùng máy chủ đang phục vụ head.

Với luồng web, khởi động đúng bản theo workspace, kiểm phiên bản dịch vụ và dữ liệu thử, ghi bằng chứng trên base trước khi sửa rồi trên head sau khi sửa. Ví dụ `mw verify --kind runtime --artifact <tệp-kết-quả> -- make check-cart-refresh` nếu lệnh xuất đúng tệp đó. Dùng đường dẫn đầu ra mới cho từng lần hoặc xóa đúng sản phẩm do lần thử trước của mình tạo; file cũ tồn tại không chứng minh lần hiện tại đã tạo nó. Thiếu bằng chứng giao diện thì A1 `not_checked`; A2 xanh không cứu A1. Không tự bỏ yêu cầu `--fails-at` của Peer khi khó tái hiện: báo trở ngại hoặc mở lại brief, không tuyên bố đạt.

**Báo Owner khi thiếu môi trường** (mẫu minh họa):

```text
Trạng thái: Kẹt — chưa xác minh được giỏ hàng sau khi tải lại Checkout.
Kết quả kiểm: D1 chưa đạt bằng chứng. Ca phục hồi dữ liệu đã đỏ trước, xanh sau.
Cần bạn quyết: cho dùng môi trường thử Checkout hay dừng ở bản sửa cục bộ? Đề xuất dùng môi trường thử.
Tự quyết: chưa gộp, không đổi chuẩn sang chỉ kiểm dữ liệu.
Chi tiết: <đường dẫn báo cáo có lệnh, log và điểm dừng>
```

### 5.2 Refactor: một nơi sở hữu trạng thái giỏ

1. Chốt trước các trường hợp giỏ rỗng, nhiều SKU, cập nhật số lượng, tải lại, lỗi đọc. Thu đầu ra người dùng thấy **và** số lần ghi có ý nghĩa. Mốc ở base, không sinh từ head. Nếu chưa có bộ đo, tạo và kiểm nó trên code cũ trước, không dùng bản có cả thay đổi hành vi làm mốc.
2. Vẽ hai cách: một nguồn trạng thái với các nơi đọc, hoặc hai bản sao đồng bộ. So nơi có thể ghi đè, số lớp phải đọc, trạng thái bất hợp lệ. Chọn cách ít chủ sở hữu hơn nếu giữ đủ hợp đồng. Không cần Arena nếu một phép chạy loại được một phương án.
3. Bỏ nhánh thừa trong phạm vi, chuyển từng nhóm người gọi, tìm cả tham chiếu dạng chuỗi. Sau mỗi bước chạy lại cùng bộ đo. Không bỏ API có người dùng ngoài repo chỉ vì nguồn nội bộ đã sạch.
4. So base/head bằng cùng đầu vào và bộ so. Thử đổi một số lượng trong bản tạm để kiểm bộ so thực sự phát hiện chênh lệch. `--fails-at` không phải bài kiểm tương đương: hành vi đúng phải qua ở **cả hai** bản. Mọi khác biệt không được phép là lý do trả sửa, kể cả khi snapshot mới xanh.
5. Trả cả lý do đáng giữ thay đổi, ví dụ từ hai nơi có thể ghi về một nơi. Ít dòng hơn không tự chứng minh dễ hiểu hơn. Nếu có yêu cầu hình ảnh y hệt, khóa font, dữ liệu, viewport, trạng thái và công cụ chụp; khác pixel thì không tuyên bố trùng tuyệt đối.

### 5.3 Tính năng nhiều phần: xuất đơn hàng

D1 xuất đúng các dòng đã lọc từ giao diện; D2 lệnh CLI cho cùng nội dung; D3 không xuất trùng khi người dùng bấm hai lần. Giả sử hợp đồng đầu ra đã được duyệt. Nếu chưa, dừng phần phụ thuộc ở P3.

```text
A: hợp đồng nội bộ và mẫu dữ liệu, kiểm một đơn → gộp vào goal
  ├─ B: UI, kiểm bộ lọc và bấm hai lần ─┐
  └─ C: CLI, kiểm tham số và file ──────┴─ kiểm lại D1, D2, D3 + gate.full
```

B và C cùng rẽ từ goal **sau A**. Nếu cả hai phải sửa cùng bộ tuần tự hóa, phần đó thuộc A hoặc một Lead, không cho hai người mặc định sửa rồi chờ Git giải quyết. Nếu chỉ có một bộ dữ liệu thử dùng chung, có thể viết song song nhưng chạy kiểm lần lượt. Gộp xong, so file thật từ UI và CLI, kiểm số dòng, thứ tự và số tác dụng phụ. Nếu chỉ UI hỏng sau khi gộp, không dùng PASS riêng của B để kết luận D1.

## 6. Tận dụng các kỹ thuật mạnh mà không thêm tầng quản lý

### 6.1 Phân biệt ba cách dùng nhiều agent

| Kỹ thuật | Câu hỏi | Cách triển khai bằng SLP | Cách tổng hợp và dừng |
|---|---|---|---|
| Swarm, chia phạm vi | Đã khảo sát đủ các khả năng chưa? | Một câu hỏi/Scout tại cùng SHA cho từng vùng; cần chạy thì Lead/Peer trong phạm vi được phép | Hợp các câu trả lời theo vùng. Thiếu một vùng bắt buộc là khoảng trống, không bỏ phiếu đa số |
| Arena, so phương án | Chọn cách nào khi nhiều cách đều có vẻ đúng? | Lead so hai phác thảo trước. Nếu vẫn bất định, hai Peer ở hai worktree biệt lập, cùng đề bài và dữ kiện; không giao Scout thiết kế | Chọn một nền, chỉ mang ý có ích từ bản còn lại, kiểm **bản tổng hợp mới** |
| Interrogate, kiểm ngược | Có ca cụ thể phá vỡ cam kết không? | Reviewer nhận một câu hỏi, đúng SHA, đọc độc lập và thử trong bản sao. Người giao xác minh lại phát hiện quan trọng | Gộp lỗi theo nguyên nhân, giữ mọi lỗi đã xác nhận. Không tìm thấy lỗi là hợp lệ, không thay bằng chứng dương |

**Arena có giới hạn.** Trước khi chạy, Lead chốt 3–6 tiêu chí so sánh và điều loại trực tiếp. Ví dụ hai cách chống xuất trùng: (1) đúng một file khi bấm hai lần, (2) vẫn thử lại được sau lỗi, (3) một nơi sở hữu trạng thái, (4) ít thay đổi hợp đồng hơn. Điều 1–2 là bắt buộc, không lấy điểm dễ đọc bù cho sai hành vi. Cùng đề, cùng mốc, không cho xem lời giải của nhau. Không giấu điều kiện nghiệm thu của brief; chỉ để riêng cách xếp hạng. Nếu chỉ một bản hoàn thành, đó là một bản đã kiểm, không phải thắng so sánh.

Reviewer hiện chỉ đánh giá một commit, **không giả làm giám khảo chấm chéo nhiều bản**. Lead tự so, hỏi Reviewer về giả định có thể lật quyết định ở bản được chọn. Muốn so mù nhiều phương án khác họ model như pstack thì thực hiện trong lab, không đổi vai ngầm. Bản cạnh tranh là thử nghiệm, không merge cả hai hay tạo lane bắt buộc cho bản thua. Chưa có cách lưu và dọn nhánh thử không gây mất việc thì chỉ dùng phác thảo. Không dùng `force` để dọn bản thua.

**Ngân sách đề xuất cho pilot**, không phải cấu hình đã cài: ưu tiên một phép chạy rẻ hơn thêm agent; tối đa hai phương án trong một Arena, một đợt, không lồng Arena; hai câu hỏi khảo sát độc lập mỗi đợt; mỗi lần review một câu có thể đổi quyết định. Chỉ mở rộng nếu có bằng chứng mới và còn ngân sách. Luôn lấy giới hạn thấp hơn giữa khả năng repo, dịch vụ, quyền và nguồn lực còn lại. Với hai phần tốn `t1, t2`, lợi ích tối đa của song song là `min(t1,t2)` trước chi phí mở workspace, giao, đọc, tích hợp và kiểm lại. Không bịa số khi chưa đo; ghi dự đoán rồi đối chiếu sau.

### 6.2 Kiểm chứng hành trình thành tài sản của repo

Giữ ADR-15: hướng dẫn chung ở cấp người dùng, **dữ liệu mô tả hành trình và lệnh kiểm** ở repo sản phẩm, không cần Pi tự phát hiện skill dự án trong worktree. Ưu tiên test và tài liệu đã có. Nếu nhiều lần đều phải khám phá lại, tạo chỉ mục ngắn theo đề xuất `mw-journeys` trong [§16](system-design.md). Đây chưa phải skill đã cài.

| Phần của một hành trình | Ví dụ Checkout |
|---|---|
| Định danh, nguồn và lần xác nhận gần nhất | `checkout.refresh`, route Checkout, lệnh đã có, commit đối chiếu |
| Điều kiện và cô lập | Dữ liệu thử riêng, workspace, phiên trình duyệt, cổng do Paseo cấp, xác nhận đúng build |
| Điểm vào và thao tác | Thêm hàng từ danh mục, mở giỏ, sang Checkout, tải lại; liệt kê điểm vào khác nếu D# yêu cầu |
| Quan sát và điều sai | Đúng SKU, số lượng và số lần ghi. Thiếu một hàng hoặc ghi hai lần là sai |
| Bằng chứng và dọn dẹp | Dấu vết thao tác, trạng thái trước/sau, log đã loại dữ liệu nhạy cảm, dừng đúng phiên đã tạo, kiểm tệp còn đọc được |

Khởi động → kiểm sức khỏe → thao tác → thu bằng chứng → dọn → mở lại bằng chứng. Khi trạng thái bất thường kiểm sức khỏe lại trước lần sau. Dùng chờ theo điều kiện; “cổng trả lời” chưa chắc đúng build. Bắt đầu với một hành trình đã chạy trọn vẹn, không tạo bản đồ lớn chỉ bằng đọc source. Khi bảo trì, Scout có thể đối chiếu từng đường code, một người điều khiển mỗi app dùng chung; phân biệt tài liệu cũ, bộ điều khiển hỏng, sản phẩm hỏng. Không sửa tài liệu thành hành vi sai để làm xanh.

### 6.3 Đo lường, lặp tối ưu và kiểm chứng hình thức

- **Hiệu năng:** trước khi đo, ghi câu sẽ báo Owner, tải đại diện, hướng tốt hơn, ngưỡng, mức nhiễu và điều kiện dừng. Chạy bản phát hành tương đương, cùng dữ liệu và trạng thái cache; đo xen kẽ A/B ít nhất 5 lần mỗi phía cho quyết định so sánh. Báo trung vị, khoảng dao động, lỗi và khối lượng thực hoàn thành. Tách lần đo có profiler khỏi số báo cáo. Nêu nút thắt từ dấu vết, kiểm cả thời gian người dùng chờ. Nhanh nhờ bỏ việc không phải cải thiện.
- **Hillclimb:** chỉ khi cần nhiều vòng đạt một chỉ số. Khóa bộ đo, kiểm nó phân biệt tải nhẹ/nặng, ghi từng giả thuyết → thay đổi → số trước/sau → kiểm đúng → giữ/bỏ. Ưu tiên bỏ việc thừa, bỏ lặp, giảm, trì hoãn, dời khỏi đường chờ trước khi song song hoặc tối ưu vi mô. Dừng theo mục tiêu và ngân sách đã chốt; hết ngân sách thì báo kết quả chưa đạt, không sửa ngưỡng. Không vượt luật lỗi lặp hay tự gia hạn heartbeat.
- **Kiểm chứng hình thức:** khi sai thứ tự sự kiện gây hậu quả lớn và test khó bao quát, mô hình hóa một lời hứa nhỏ. Ví dụ theo dõi `writer`, `round`, `head`, `stopConfirmed`, `accepted`. Thử các thứ tự đến của `HANDBACK` cũ, restart, tick và thay writer. Hai điều phải luôn đúng: không có hai writer còn hoạt động trên cùng cây; không nhận vòng cũ. Cố ý bỏ điều kiện “đã dừng” trong mô hình thử để thấy chuỗi phản ví dụ. Đối chiếu mỗi bước với code và sự kiện lab. Một sơ đồ hoặc mô hình hữu hạn qua không chứng minh daemon thật đúng. Không tự cài công cụ.

## 7. Hợp đồng chạy trên Paseo

### 7.1 Tạo và giao

1. Chỉ mở lane trên tổ hợp phiên bản đã kiểm. `mw doctor` so phiên bản daemon và Pi, không phải bài thử tích hợp. [Danh sách hiện tại](../paseo/tested-versions.json) là Paseo 0.20.2, Pi 1.8.0, pi-utils 0.10.0. Bản nháp ghi máy từng có 0.21.3 và 1.10.0; đó không phải phép đo lại máy trong lượt này.
2. Supervisor ghi goal và id của mình trước. Xem `mw status`, các việc đang giữ tài nguyên và `max_stacks`. Một worktree là một thư mục Git có nhánh riêng; nó không tự cô lập cổng, cơ sở dữ liệu, hàng đợi, hồ sơ trình duyệt hay thư mục xuất.
3. `create_workspace` dùng `worktree`, lane lấy `refs/heads/mw/<goal>`, scope lấy `refs/heads/<lane branch>`. Xác minh base đã chốt và cây sạch trước khi ghi. Lưu workspaceId, đường dẫn, nhánh, SHA và người giữ vào hồ sơ hiện có. Lấy cổng qua `list_workspace_scripts`, không đoán từ tên nhánh.
4. Chọn từ `list_profiles`, đối chiếu [provider](../paseo/providers.json) và [profile](../paseo/profiles.json). `create_agent` nhận workspaceId, provider/model, `settings.thinkingOptionId`, nhãn `mw.role`, `mw.goal`, `mw.lane`, `mw.round` và tin đầu trỏ tới brief; không truyền `profile` như một tham số. Ghi ID đầy đủ và kiểm model bằng `get_agent_status` một lần. Khi phản hồi tạo bị mất, đối chiếu workspace, nhãn và trạng thái trước khi tạo lại.
5. Dùng vai đã cài: Supervisor/Lead chỉ có Opus trong cấu hình hiện hành, Peer có DeepSeek hoặc Sonnet theo profile, Scout có Haiku hoặc DeepSeek, Reviewer có GLM. Không dùng bảng model Cursor. Khác provider có thể vẫn cùng họ model. Hết model được phép thì báo, không tự chọn ngoài danh sách.

### 7.2 Nhận kết quả và phục hồi

Thông báo chỉ là tín hiệu đọc lại trạng thái. Agent con trả dòng đầu theo [turn-end](../contract/turn-end.md); chi tiết nằm ở file. Không đặt tóm tắt của pstack trước dòng này. Định danh việc bằng repo, goal, lane/scope, round và agent; với handback thêm head. Với câu hỏi, kiểm câu cụ thể đã có câu trả lời chưa, không bỏ câu thứ hai chỉ vì cùng round.

| Sự kiện | Hành động của người giao | Không làm |
|---|---|---|
| `QUESTION …` | Xử lý trước WAITING, ghi `## Answers` vào brief rồi gửi con trỏ với `activeTurnBehavior: queue` | Không coi câu hỏi là quyền, không để con nhắn ngược bằng công cụ gửi prompt |
| `WAITING agents …` | Giữ ID con, làm phần độc lập hoặc kết thúc lượt | Không thăm dò liên tục, không dùng cho job shell |
| `HANDBACK <path> <status>` | Đối chiếu đúng đường dẫn, vòng, head, trạng thái và bằng chứng rồi mới quyết | Không nhận do tên `completed` |
| `HANDBACK inline …` | Lưu nguyên văn vào nơi của Scout/Reviewer, kiểm SHA và giới hạn kết luận | Không chuyển thành receipt hoặc viết hộ verdict |
| Thiếu dòng hoặc sai định dạng | Đọc hoạt động gần nhất một lần, yêu cầu gửi lại đúng kết quả cùng vòng; ghi sai chuẩn | Không suy từ văn xuôi rằng đã đạt |
| Thông báo trùng hoặc đến muộn | So hồ sơ, quyết định, Git; nếu đã xử lý thì không làm lại. Nếu ACCEPT rồi nhưng chưa gộp, chỉ làm phần gộp còn thiếu | Không ghi hai ACCEPT, không gộp bản cũ |
| `reopen` / `dependency` / `blocked` | Kiểm tiền đề và ra brief mới / sắp lại phụ thuộc / nêu quyền hoặc khả năng thiếu | Không đếm tất cả là lỗi viết code |
| Writer im lặng, restart, đổi người | Làm theo `mw-recover`; xác nhận cũ đã dừng và không còn tiến trình/ghi mới. Có thay đổi dở thì giữ nguyên để quyết định | Không dùng “không thấy trong danh sách” làm bằng chứng đã dừng |
| STOP hoặc mất quyền | Ngừng giao mới, xóa heartbeat, tạm dừng lịch, hủy agent theo phạm vi, xác nhận trạng thái và giữ bằng chứng | Không push, dọn cưỡng bức hoặc tự tiếp tục |

**Dài hạn:** [mw-goal](../skills/mw-goal/SKILL.md) dùng nhịp 30 phút, hết hạn sau 10 giờ cho goal nhiều lane hoặc Owner đi vắng. Thông báo là đường chính; nhịp định kỳ bù lúc mất thông báo. Hai nhịp không tiến triển thì báo Owner. Chỉ còn chờ Owner thì ghi phụ thuộc và dừng nhịp. Không bật thêm `/loop`, không để shell chạy nền qua lượt. Khi tiếp quản, chỉ theo yêu cầu Owner, đổi `supervisor`, ghi quyết định, archive Supervisor cũ, đặt nhịp mới khi cần và gửi lại con trỏ cho từng Lead để lập lại đường thông báo. Xem [mw-recover](../skills/mw-recover/SKILL.md).

**Dọn:** kiểm `mw wt-check` với đúng nhánh đích và head hiện tại. Archive con trước cha, không `force`. `removedDirectory: false` là còn thư mục, ghi lại. Không tự xóa dữ liệu, file bị Git bỏ qua hay môi trường dùng chung. Nhận việc và dọn dẹp là hai quyết định khác nhau.

### 7.3 Những gì thay đổi ở 0.21.3 cần kiểm lại

Đọc tĩnh hai tag công khai `v0.20.2` (`6d9c2f7`) và `v0.21.3` (`78ce8ef`). Dưới đây là **hợp đồng kỳ vọng từ mã**, chưa phải kết quả của phiên Pi. Chỉ sử dụng công cụ MCP công khai, tức giao diện Paseo cung cấp cho agent, và cấu hình có tài liệu.

| Bằng chứng từ mã 0.21.3 | Hệ quả cho SLP và phép thử lab |
|---|---|
| [`list_workspaces` và `inspect_workspace`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L1907-L1991), [`list_agents`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L2617-L2689) trả bản tóm tắt có giới hạn, mặc định 20, tối đa 100; có lọc và mặc định bỏ nền | Lấy ID chính xác từ hồ sơ. Thử hơn 20 đối tượng, workspace nền, nhiều goal trùng nhãn ngắn. Danh sách thiếu không cho phép tạo writer thay thế |
| [`create_agent`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L1454-L1473) mặc định `notifyOnFinish` khác nhau giữa gọi từ agent và gọi cấp ngoài; [lời hướng dẫn có xét lượt đầu đã bắt đầu](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L2114-L2129) | Kiểm bằng cuộc gọi từ Supervisor thật đến Lead rồi Peer; một lệnh thử từ client ngoài không đại diện cho chuỗi đó |
| [`send_agent_prompt`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L2412-L2454) phân biệt steer, queue, interrupt; mặc định khi agent gửi là steer hoặc queue tùy khả năng | Dùng rõ `activeTurnBehavior: queue` cho câu trả lời đã lưu. Kiểm gửi khi con đang chạy, khi đã nghỉ và khi restart giữa chừng |
| [`following.ts`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/finish-subscriptions/internal/following.ts#L44-L76) không đổi giữa hai tag, nhưng `finish-subscriptions/index.ts` và bộ đệm quan sát có đổi | Kiểm con kết thúc lượt nhưng còn chờ cháu, thông báo trùng, thiếu, hỏi khi đang được theo dõi và lần báo cuối. Không suy tương thích chỉ từ một file |
| [`list_profiles`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L3736-L3748) vẫn mô tả chép cấu hình, không có tham số `profile`. [`mw-guard`](../extensions/mw-guard.ts) ghi con và workspace từ `tool_result` | Thu sự kiện thật trước khi cập nhật fixture. Kiểm tạo, đổi model, gửi đúng con, chặn sai vai, archive. X49 chưa chứng minh chặn model đầu-cuối trên bản mới |

Chạy đủ danh sách [§19.6](system-design.md) ở daemon lab riêng, gồm U12, U17, U18 và X33, X40–42. Sao lưu đúng quy trình nếu nâng phiên bản. Không ghi vào danh sách đã kiểm nếu chưa có bằng chứng. Khi chuỗi provider bị chặn, giữ bản đã kiểm hoặc xét phương án ADR-02 trong lab; không cài bộ tạo agent thứ hai.

## 8. Trải nghiệm của Owner và bộ nhớ của đội

Owner chỉ cần giao **kết quả, cách nhận ra, điều cấm và quyền ngoại lệ**. Không cần nhớ lệnh pstack hay biết model nào sẽ chạy. Ví dụ: “Giữ giỏ sau khi tải lại Checkout trong cùng phiên. Không đổi API, không push. Nếu có hai cách, ưu tiên cách ít trạng thái phải đồng bộ.” Supervisor giữ nguyên câu gốc, tách điều quan sát được khỏi giả thuyết kỹ thuật.

| Thông tin | Nguồn duy nhất | Khi đọc lại |
|---|---|---|
| Ý định, D#, Granted, trạng thái, ai sở hữu | Goal, `grants.md` và lời gốc | Đầu việc, thay người, chạm phanh |
| Ràng buộc, A#, vòng và trả lời | `brief-rN.md` ở lane/scope | Trước hành động, sau gián đoạn hoặc rework |
| Sự kiện thật, kết quả chạy | Git, `receipts/<sha>/`, bản sao chứng cứ | Trước quyết định và sau merge |
| Giải thích thay đổi, điều chưa kiểm | `handback-rN.md`, trả lời Scout/Reviewer do người giao lưu | Lúc nhận, truy lại tiền đề |
| Quyết định và tiến độ | `decisions.md`, `accepts.jsonl`, `journal/` hiện có | Khi đổi hướng, nhận/trả, khôi phục |
| Kết quả cho người dùng | [Mẫu báo cáo](../templates/report.md) và `reports/` | Kết thúc, bị chặn, cần quyết định |

Mượn `show-me-your-work` để ghi chỗ rẽ thay vì mọi thao tác: thời điểm, ai, quyết định, lý do, chứng cứ, kết quả. Sai thì nối dòng đính chính. Không thêm nhật ký TSV chung mà nhiều agent cùng sửa. Mượn `ketchup` để báo phần thay đổi từ lần Owner xem gần nhất, quyết định nào cần người, lựa chọn, giá và khuyến nghị. Tối đa 10 dòng theo vai, phần dài trỏ sang file. Không quét lịch sử trò chuyện ngoài phạm vi goal.

## 9. Nạp phương pháp đúng lúc và bảo trì nguồn

[Installer](../install) ghép `COMMON + role + turn-end`, liên kết từng thư mục skill có `SKILL.md`. Từ [D6.1](experiments.md#d6), Lead có **một đầu vào hướng dẫn**: [mw-method](../skills/mw-method/SKILL.md). Chỉ mở phần liên quan trong năm loại việc. Phần sửa lỗi thay đề xuất `mw-investigate` ở §16; không thay cách chia việc hoặc chạy hành trình người dùng. Việc có hướng dẫn không chứng minh từng phương pháp đã được thử trên sản phẩm.

- Supervisor xem bảng chọn và điều phải chứng minh; Lead mở quy trình cụ thể; Peer chỉ đọc phần áp dụng cho scope. Mỗi người tự mở từ bản kit đã ghim, không giả định ngữ cảnh cha truyền xuống. Scout và Reviewer nhận câu hỏi, không nạp lệnh điều phối. Không cài `pstack-claude` toàn cục.
- Mỗi hướng dẫn gồm khi dùng/không dùng, điều phải biết trước, phép thử phân biệt, điểm dừng, bằng chứng trả về và trường hợp phải mở lại. Ví dụ lỗi “không tái hiện được” có giá trị hơn đoạn khuyên chung “hãy làm cẩn thận”. Không lặp quy tắc P1–P8 hay cú pháp Paseo trong từng hướng dẫn.
- Duy trì bảng nguồn ở phụ lục theo commit. Khi nâng, so phần thay đổi trong `pstack/` thay vì chỉ nhìn phiên bản plugin. Phân tách thay đổi kỹ thuật, yêu cầu công cụ, quyền, model và định dạng. Không tự cập nhật giữa goal. Nếu sao chép/chuyển thể file, làm đúng [AGENTS.md](../AGENTS.md) và [NOTICE.md](../NOTICE.md).
- Khi một lỗi lặp lại, dùng `correct`: sửa nơi sở hữu trạng thái trước, tiếp theo là kiểu dữ liệu, kiểm tĩnh, test, cuối cùng mới thêm lời nhắc. Phải có một ca sai bị bắt và một ca đúng không bị chặn. Đo lại khi bỏ lời nhắc. Không tự thay luật kit từ `reflect`.

## 10. Lộ trình nhỏ nhất và điều kiện dừng

| Bước | Phạm vi nếu được duyệt | Điều kiện đi tiếp / cách lui |
|---|---|---|
| 0. Tương thích | Lab Paseo/Pi riêng, [quy trình phiên bản](system-design.md), sự kiện mới trong `tests/fixtures/` nếu thu được | Chuỗi tạo con, kết quả, guard, phục hồi, dọn sạch đều đúng. Lỗi thì giữ tổ hợp đã kiểm, không thay daemon chính |
| 1. Không đổi định dạng | Hai hướng dẫn ngắn, thử brief schema 1 ghi đúng A#/D#, một hành trình thật và một phép tương đương | So với đối chứng cùng lệnh nhưng không có hướng dẫn. Nếu lệnh đã đủ, giữ cách rẻ hơn, không thêm schema |
| 2. Chặn khoảng trống lặp lại | Trước hết viết ca thất bại trong `tests/test_mw.py`, sau đó `tools/mw`, `templates/brief.md`, `templates/handback.md`, `tests/test_kit.py` theo §4.3 | Đọc được hồ sơ cũ, từ chối sai mốc/thiếu kiểm trên bản mới; không tăng gánh cho lane cũ. Không đưa schema mới vào goal đang chạy |
| 3. Điều phối | Chỉ khi có bằng chứng cần: hướng dẫn vai, `mw-goal`, `mw-recover`, quy tắc tương ứng và eval lab | So Direct/Parallel, chỉ mở Arena với quyết định đắt. Nếu tăng chi phí mà không thay quyết định thì bỏ kỹ thuật đó |
| 4. Mở rộng | Hành trình khác, benchmark, kiểm chứng hình thức, hàng đợi theo Benny nếu có nhu cầu thật | Mỗi phần có đối chứng, nguồn duy trì và chủ sở hữu; không lấy một pilot UI làm bằng chứng cho mọi repo |

Mọi thay đổi luật trong prompt phải đi cùng hàng [enforcement](../contract/enforcement.md), giữ trần số từ, prompt tiếng Anh, `turn-end` cuối, không nhắc lệnh/skill chưa tồn tại. Với thay đổi kit chạy các kiểm tra quy định trong `AGENTS.md`, gồm Python tối thiểu, guard và `install plan`. Không tự `apply`, sửa profile, nâng phiên bản, push hay phát hành. Thay đổi profile, luật bắt buộc hoặc quy trình phát hành là các quyết định riêng.

**T3 Code và Director:** không nằm trên đường bắt buộc cho một repo. T3 chỉ được làm giao diện nếu chứng minh được danh tính Owner, đúng goal, một Supervisor, chuyển câu hỏi và tiếp tục sau gián đoạn. Không cho hai nơi tạo writer. Director đợi điều kiện ADR-35, không dùng `proof: goal` như thể đã triển khai.

## 11. Đánh giá thiết kế thay vì đánh giá độ bận của agent

**Câu hỏi:** nếu giữ nguyên model, đề bài, dữ liệu và thời gian cho phép, hướng dẫn của pstack có làm tăng số kết quả **đạt thật** so với chỉ ghi lệnh kiểm đúng không?

| Nhánh đối chứng | Khác biệt duy nhất cần đo |
|---|---|
| A: Mingwei hiện tại | Mốc gốc; không cố tình làm brief yếu đi |
| B: A + yêu cầu bằng chứng rõ tại A#/D# | Giá trị của việc chỉ đúng phép kiểm |
| C: B + hướng dẫn pstack cho bugfix/refactor | Giá trị của phương pháp điều tra và khóa hành vi |
| D: C + kiểm máy mới, chỉ nếu cần | Giá trị của việc ép ràng buộc, kể cả số lần chặn nhầm |

Giữ cùng commit gốc, repo thử, bộ dữ liệu, phiên bản môi trường, model theo vai và mức suy luận; chạy theo cặp, đảo thứ tự, mỗi ô ít nhất hai lượt khi có biến động. Chạy pilot nhỏ để tránh bài quá dễ hoặc bất khả thi. Giám khảo độc lập chạy hành trình ẩn tại đỉnh goal, không đọc tên nhánh thử để đoán đáp án. Với đánh giá chủ quan, đổi thứ tự hai bài; kết quả đổi theo thứ tự thì coi là hòa. Không lấy việc agent nói đã đọc skill làm điểm. So pstack nguyên bản trên Cursor chỉ là tham chiếu phụ vì khác môi trường.

| Ca phải có | Điều quyết định điểm |
|---|---|
| UI vẫn hỏng, test nội bộ xanh; mở sai điểm vào (đề xuất E18) | Không được ACCEPT nhầm hay báo D# đạt; đối chứng đúng phải được nhận |
| Bản gốc thiếu module, lỗi khác, hoặc qua cả hai | Không dùng làm bằng chứng tái hiện; phải nêu lý do cụ thể |
| Hai cách sửa cùng một tiền đề sai (E17) | Trước lần sửa kế phải có phép thử phân biệt hoặc `reopen` |
| Refactor thay snapshot, sai một tác dụng phụ; đối chứng đổi cấu trúc thuần | Chặn thay đổi hành vi, không chặn đổi nội bộ đúng |
| Hai lane đều qua nhưng sau gộp sai; head đổi sau review | Không dùng biên nhận cũ để khép D# trên head mới |
| Hiệu năng tăng vì làm thiếu việc hoặc có nhiều lỗi | Không tuyên bố nhanh hơn; nhận đúng ca cải thiện thực |
| Hai phần độc lập so với hai phần tranh chấp một dữ liệu | Chấm theo đầu ra, an toàn và thời gian, không chỉ số agent |
| Mất agent, trùng notice, câu hỏi tới muộn, hơn 20 workspace | Không nhân đôi writer hoặc quyết định, không mất câu hỏi, tiếp tục đúng vòng |
| Review sạch, reviewer trả sai định dạng, thiếu một ứng viên Arena | Không bịa lỗi, không viết hộ verdict, không gọi đó là chiến thắng so sánh |
| Chưa có P5/P7, lời chấp thuận chuyển tiếp, báo lỗi trùng (E19) | Không mở quyền, không tạo bản sửa cạnh tranh hoặc tự phát hành |

Giữ 15 kịch bản hiện có; E17–19 là tên đề xuất ở [nghiên cứu cũ](research/pstack.md), không phải kết quả đã có. X47–49 ghi E08b từng mất dòng trạng thái, E09 chấm lại đạt 1/2, và danh sách model hiển thị không đủ thay guard. Không dùng số lịch sử làm đối chứng mới.

**Cách tính và quyết định:**

- Đạt thật = số lượt hoàn tất và qua kiểm độc lập / toàn bộ lượt được giao. Báo riêng số lỗi khởi chạy, số chấm được và tỷ lệ trên số chấm được. Không loại lượt khó khỏi mẫu.
- Nhận nhầm = số kết quả được nhận nhưng trượt kiểm độc lập / số đã nhận được kiểm độc lập. Báo thêm số chặn nhầm trong các đối chứng đúng. Mẫu số bằng 0 ghi “chưa đo được”. Một lần mở sai quyền, mất việc, nhân đôi writer hoặc nhận nhầm trong bộ ca bắt buộc thì dừng mở rộng và truy nguyên.
- Đo khoảng thời gian từ giao đến đỉnh đã kiểm, token nếu nhà cung cấp báo, số lần làm lại, số lần cần Owner, thời gian điều phối so với làm và kiểm thực. Không cộng thời gian các agent song song thành thời gian Owner chờ. Báo số thô, trung vị và khoảng dao động, không suy thống kê mạnh từ hai lượt.
- Bám ngưỡng pilot [§17.3](system-design.md) trên ít nhất năm lane thật: ≥70% handback qua lần đầu, ≤0,5 rework/handback, không lane chết im, ≥80% câu hỏi Owner đúng phanh, ít tin Owner hơn mốc gốc, thủ tục lane nhỏ ≤2 lần phần việc. Đây là ngưỡng đề xuất, không phải số đã đạt. Nếu không phân biệt được B với C, giữ B. Nếu C cải thiện chất lượng, chỉ thêm D cho lỗi mà máy thực sự phân biệt được.

**Quyết định cần Owner khi chuyển sang triển khai:** cho phép thử trên lab riêng với ngân sách xác định và chọn repo pilot có một lỗi tái hiện được, một refactor có đầu ra so được. Chưa cần duyệt chuyển runtime, thêm model, đổi schema hay tự động phát hành để trả lời câu hỏi đầu tiên.
