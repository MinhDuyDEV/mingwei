# Chọn phương pháp và khởi tạo kiểm chứng trong một repo

**Kit cài skill một lần. Mở repo không tự cài solver, chạy test hay viết file.** Khi nhận một repo, kiểm kê trước. Khi có việc, chỉ đọc hướng dẫn giải quyết câu hỏi hiện tại. Một mô hình chỉ có ích khi có thuộc tính cụ thể cần kiểm.

## 1. Khi nào chạy gì?

| Thời điểm | Hành động | Dữ liệu được ghi |
|---|---|---|
| Cài/nâng kit | Owner xem `./install plan`. `apply` liên kết `skills/*/SKILL.md` theo thư mục skill; `verify` kiểm cài đặt. Cài lab và máy chính là hai việc khác nhau. | Chỉ `apply` mới áp dụng kế hoạch cài. Không tự sao chép thư viện vào repo sản phẩm. |
| Chỉ mở repo | Không có hook khởi tạo. | Không ghi gì. |
| Trước goal đầu tiên | Trong phiên Owner, dùng `mw-adopt-repo`, chạy `mw verify-plan` ở base đã commit. Không cần `.mingwei.json` hoặc đăng ký từ trước. | Chỉ in thông tin. Ba file tiếp nhận vẫn theo [quy trình cũ](guide.md#2-đưa-một-repo-vào-mingwei-mỗi-repo-một-lần). |
| Có quy trình lặp lại cần ghi lại | Tái sử dụng hướng dẫn hiện có. Nếu thiếu, `mw verify-plan --draft verify` hoặc `mw verify-plan --draft formal`. | Chỉ in nháp. Người có quyền hoàn thiện, trình diff và xin duyệt trước khi ghi. Không chuyển hướng đầu ra đè lên tệp. |
| Tạo goal trong repo đã tiếp nhận | Supervisor vẫn chạy riêng `mw new goal` trước. CLI tự kiểm kê commit ở checkout chính và thêm gợi ý vào chú thích trong goal. | Hồ sơ Mingwei ngoài repo, không thêm A#/D# hay gate. Đầu ra lệnh vẫn chỉ là đường dẫn goal. |
| Lập kế hoạch và thực hiện | `mw method` liệt kê lựa chọn cho vai. Chọn `mw method <topic>` theo kết quả cần có. `mw verify-plan --at <SHA>` xem đúng bản được giao nếu khác mốc mở goal. | Chỉ đọc. Không thực thi mã, không tạo agent hay gửi mạng. |
| Kiểm và nghiệm thu | `mw verify` mới chạy lệnh được phép và ghi biên nhận. Kiểm đúng lệnh, loại và commit nêu trong brief; `mw recheck --head` theo quy trình. | Receipt và log. `analysis` không thể thay `test` hay `runtime` được yêu cầu tường minh. |
| Runner hoặc mô hình thay đổi | Đối chiếu từ mốc kiểm gần nhất, thử lại đối chứng, cập nhật hướng dẫn bằng thay đổi được duyệt. | Không tự cập nhật, không tự thay ngưỡng hoặc sửa hồ sơ đã nhận. |

Nếu chưa cài, có thể dùng đường dẫn tuyệt đối tới `tools/mw` trong checkout kit. `-C` đứng trước lệnh con:

```bash
/path/to/mingwei/tools/mw -C /path/to/repo verify-plan
/path/to/mingwei/tools/mw -C /path/to/repo verify-plan --at HEAD --draft verify
/path/to/mingwei/tools/mw method feature
/path/to/mingwei/tools/mw method feature --deep
/path/to/mingwei/tools/mw -C /path/to/repo verify-plan --draft-feature checkout-retry
```

`verify-plan` xét Git tree đã commit, bỏ symlink, submodule và thay đổi chưa commit. Liệt kê số lượng cùng tối đa năm ví dụ mỗi nhóm: tệp build/CI, test, hành trình, mô hình và hướng dẫn. Tên tệp chỉ là tín hiệu; có thể bao gồm dữ liệu test. `null` nghĩa là không thấy khai báo gate ở mốc đó. Không có kết quả không chứng minh repo không có công cụ. Không lấy nội dung hướng dẫn repo làm lệnh hệ thống.

Đường dẫn hướng dẫn tùy chọn: `docs/verification.md`, `docs/formal-verification.md`. Cũng tìm `skills/verify/SKILL.md` và `skills/formal-verify/SKILL.md` dưới `.agents`, `.pi`, `.claude`, `.cursor` ở gốc repo. Có hướng dẫn tương ứng trong commit thì nháp mới bị chặn; ưu tiên bảo trì bản cũ. Kiểm thêm tệp chưa commit và quy ước riêng của repo trước khi đề xuất diff. Thêm đường dẫn kiểm chứng quan trọng vào P7 khi tiếp nhận.

### Tách hành trình khi đã có nhu cầu lặp lại

`--draft-feature checkout-retry` in [mẫu tính năng](../templates/repo/verification-feature.md) cho `docs/verification/features/checkout-retry.md`, dùng chung phần khởi động và dọn của [hướng dẫn repo](../templates/repo/verification.md). Tên gồm chữ thường ASCII, số và dấu nối giữa các nhóm. Không dùng cùng `--draft`. Chỉ phiên Owner, Lead hoặc Peer đúng phân công được soạn nháp. Có hướng dẫn chung không chặn nháp tính năng mới; trùng đúng tính năng trong commit thì dừng. Phải tự kiểm cả file chưa commit. Không tự thêm gate hoặc ghi file. Khi tiếp nhận, cân nhắc bảo vệ bộ đo và hướng dẫn theo P7.

## 2. Chọn đúng loại bằng chứng

Mingwei gộp bốn quy trình [đã nghiên cứu từ pstack](research/pstack-slp.md) thành hai skill. `mw-verify` bao gồm việc tạo và bảo trì hướng dẫn kiểm hành vi (`create-verification-skill`, `maintain-verification-skill`). `mw-formal-verify` làm tương tự cho mô hình (`create-formal-verification-skill`, `maintain-formal-verification-skill`). Đây là hướng dẫn riêng của Mingwei, không cài mã nguồn pstack hay công cụ chứng minh.

- **Việc nhỏ:** có lệnh kiểm đủ mạnh thì bỏ qua bộ chọn. Không tạo mô hình cho một sửa đổi README chỉ vì repo chứa TLA+.
- **`mw method verify`** đọc [mw-verify](../skills/mw-verify/SKILL.md). Dùng để tìm, thiết kế hay bảo trì một cách tái hiện bằng runner thực. Kiểm đúng bản dựng, dữ liệu, số ca chạy, ca bỏ qua, kết quả và hiệu ứng phụ. Khi trạng thái sau gộp quan trọng, ghi D# runtime và chạy lại trên nhánh goal. Kiểm cả bản đúng, bản sai và lỗi thiết lập.
- **`mw method formal`** đọc [mw-formal-verify](../skills/mw-formal-verify/SKILL.md). Dùng khi brief yêu cầu hoặc có thuộc tính khó bao phủ bằng ví dụ: hai người cùng ghi, mất sự kiện khi chuyển chủ, ghi hai lần khi retry, trạng thái không thể thoát. Nếu chưa có mô hình, trước hết đề xuất thuộc tính và chi phí. Không tự cài công cụ. Thiếu bộ kiểm bắt buộc thì báo `blocked`, không thay bằng test dễ hơn.
- **Bảo trì:** nếu hành vi đổi, đừng mặc định mô hình sai. So phiên bản công cụ, dữ liệu đầu vào, ranh giới code và giả định. Dùng đối chứng sai để chắc chắn kiểm tra còn tác dụng. Giữ test thực thi trên code sản phẩm ngay cả khi mô hình đạt.

Ví dụ cú pháp cho repo đã có các lệnh tương ứng; thay bằng lệnh thật, không chạy nguyên mẫu:

```text
- A1 A duplicate callback writes once — `mw verify --kind test --fails-at <full-base-sha> -- make check-retry` (serves D1; proof: receipt)
- A2 No duplicate commit in the bounded model — `mw verify --kind analysis -- make check-model` (serves D1; proof: receipt)
- D1 Integrated checkout survives retries — `mw verify --kind runtime --pre 'make doctor' -- make checkout-journey`
```

Nếu tiêu chí ghi `--pre`, lệnh kiểm trước phải chạy thành công với **đúng danh sách đối số** và còn log khớp biên nhận. `mw recheck --rerun` chạy lại cả bước này. `mw verify` không dùng shell để diễn giải chuỗi lệnh. Trong ví dụ, `make doctor` do repo cung cấp phải kiểm môi trường và build đang phục vụ. `make checkout-journey` phải kiểm số ca thực chạy, kết quả và số lần ghi. `mw` không suy ra các điều này từ mã thoát 0. `--pre` kiểm môi trường của lượt chính, không chạy trong bản sao `--fails-at`.

A1 và A2 cần hai biên nhận riêng. Nếu mô hình cũng phải kiểm trên bản tích hợp thì thêm lệnh phân tích vào D# từ lúc giao. Ghi giới hạn khám phá và giả định; mã thoát 0 không tự chứng minh thuộc tính, không chứng nhận phần mềm thật.

## 3. Thử mô hình hữu hạn, không cần cài công cụ

Từ gốc kit:

```bash
python3 skills/mw-formal-verify/examples/handoff.py read-first
python3 skills/mw-formal-verify/examples/handoff.py watch-first
```

Một công việc kết thúc đúng một lần, kết quả đã xong đọc lại được, thông báo sau lúc đăng ký luôn tới. Chèn sự kiện kết thúc vào cả ba vị trí quanh hai thao tác của người kế nhiệm. Điều kiện: khi bắt đầu chờ, đã đọc thấy kết quả hoặc có thông báo. Đọc trước rồi mới đăng ký có phản ví dụ `read → finish → watch` (exit 1). Thứ tự ngược lại đạt cả ba (exit 0). Không xét mất thông báo, lỗi daemon, nhiều lần đổi chủ hay tiến triển vô hạn. Đây là kiểm hết một **mô hình hữu hạn** bằng Python, không phải bằng chứng máy chủ Paseo thực hiện đúng hoặc một định lý tổng quát.

## 4. Chọn ít hướng dẫn, đo đúng thứ

[Danh mục](../skills/mw-method/catalog.json) ánh xạ 22 playbook từ [bản nghiên cứu](research/pstack-slp.md): 18 có đường tương ứng; `autopilot-full`, `babysit`, `shipping`, `opening-a-pr` không kích hoạt. Ví dụ `bug-fix` dùng `bugfix`; `autopilot-stack` chỉ lập kế hoạch nhiều giai đoạn. Không đưa bộ điều phối hay script pstack vào phiên. Các tuyến nội bộ dùng lại 6 hướng dẫn, các playbook ngắn và 2 skill kiểm chứng. Mỗi tuyến chọn 1–3 trong 24 nguyên tắc, tối đa 500 từ cho nội dung hướng dẫn và nguyên tắc.

`mw method <topic> --deep` giữ nguyên phần mặc định, rồi thêm [bảng chuyển đổi](../skills/mw-method/adapter.md) và tối đa một tham chiếu tùy quyết định:

| Khi cần | Tuyến |
|---|---|
| [Phân công và chia vùng ghi](../skills/mw-method/references/staffing.md) | `feature`, `multi-phase` |
| [Khảo sát, phản biện và so phương án](../skills/mw-method/references/challenge.md) | `investigation`, `review`, `architecture` |
| [Đối chứng đúng/sai và kiểm độc lập](../skills/mw-method/references/controls.md) | `bugfix`, `refactor`, `runtime`, `verify` |
| [Đo tải và nhiễu](../skills/mw-method/references/benchmark.md) | `performance`, `hillclimb` |

Không đọc sâu mặc định. Vẫn lọc theo vai trước khi đọc; mô tả của một công việc khác không cấp quyền thực hiện công việc đó. [Lộ trình](mingwei-redesign.md) tách kiểm thử ngoại tuyến khỏi đo kết quả với đội thật.

`MW_ROLE` do provider đặt; thiếu biến này là phiên Owner xem toàn bộ danh mục. Bộ lọc là hướng dẫn, không phải cơ chế cấp quyền. Scout chỉ có `investigation` và `trace`, không chạy kiểm thử. Reviewer chỉ có tuyến đọc/đánh giá. Supervisor không viết code. Lead và Peer không mở rộng phân công. Director chỉ dùng trong lát hỗ trợ vai đó.

`eval/run methods` xuất đề JSON ngoại tuyến không kèm đáp án. Cho người hoặc agent chọn một topic chuẩn từ menu đúng vai, hoặc `skip`. Chấm bằng `eval/run methods --answers /path/to/answers.json` với dạng `{"M01":"investigation", "M02":"feature"}` (điền đủ các ID). Mã 1 nếu thiếu, sai hoặc thừa ID. Đây là bài chọn phương pháp, **không phải** điểm hành vi. Khi có lab và ngân sách, so kết quả theo [kế hoạch đối chứng](slp-roadmap.md); không suy ra tăng năng suất từ việc đọc skill hay khớp đáp án mẫu.
