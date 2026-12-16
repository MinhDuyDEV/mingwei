# D5 — Bằng chứng nào cho phép nghiệm thu?

**Đã triển khai D5.1–D5.4b trong kit. D5.4b thêm cảnh báo và hướng dẫn, không đổi điều kiện nghiệm thu.** [D6.6](experiments.md#d66) đã kiểm chuỗi bàn giao trên đội thật trong lab, chưa tách riêng tác dụng của cảnh báo. [Đối chứng trước khi sửa](experiments.md#d5) cho thấy một phiếu thiếu biên nhận vẫn có thể được ghi `ACCEPT` và đi đến `READY_TO_LAND` sau khi bộ kiểm chung qua. Phải phân biệt ba câu hỏi: phiếu có hợp lệ không, có ý kiến phản đối chưa giải quyết không, và hành vi được yêu cầu có thực sự được kiểm không?

### D5.1 — Kiểm phiếu tại điểm ghi quyết định

`mw check-handback` giúp người giao xem trước; kết quả này không phải giấy phép cho một lần ghi sau đó. Trong `tools/mw`, `cmd_accept` dùng chung `check_handback` với lệnh kiểm phiếu, không lưu thêm cờ “đã kiểm”. Mọi `ACCEPT` mới, kể cả chạy tay, phải dùng đúng phiếu trong brief hiện hành và qua kiểm cây sạch, commit, A# và bằng chứng. Kiểm trong `locked_task`, sau kiểm quyền và xử lý `--once`, ngay trước khi nối dòng vào `accepts.jsonl`. Không chạy lại lệnh test hay gọi model trong khóa.

- Thông báo trùng hợp lệ chỉ xác nhận quyết định cũ, kể cả sau khi dọn worktree. Một lần sửa quyết định có chủ ý là lần ghi mới, phải kiểm lại.
- Cảnh báo không chặn. `partial` hợp lệ vẫn có thể nhận; A# chưa đạt vẫn không thỏa D#. Không chặn `REWORK` hay `BLOCKED` vì thiếu bằng chứng.
- D5.1 chỉ kiểm tại thời điểm ghi. D5.3 bên dưới kiểm lại sau khi nhận.

### D5.2 — Kiểm phán quyết Reviewer khi ghi ACCEPT

**Khi nào cần:** lane chạm đường bảo vệ khai báo ở commit gốc phải có review. Với scope hoặc lane khác, người giao quyết định khi nào cần hỏi. Chỉ cần có một trong hai file review của vòng hiện hành, `mw accept` đòi đủ cả hai. `mw check-handback` vẫn cho phép người viết bàn giao trước khi có review.

1. Trước khi gửi, Supervisor hoặc Lead chạy `mw new review <handback> --question "…"`. Trong khóa goal, lệnh kiểm quyền và phiếu rồi tạo `review-brief-r<n>.md` cạnh brief, không ghi đè. Git cung cấp SHA đầy đủ. Mục tiêu, A# và MUST HOLD đến từ brief, không lấy lời kể của tác giả.
2. Từ D6.5, `mw new review` giữ thêm bản phát hành `review-brief-r<n>.issued.json` với nội dung yêu cầu và dấu băm phiếu. Gửi nguyên lệnh `mw read-review <file>` cho Reviewer. Lưu nguyên văn câu trả lời vào `review-r<n>.md`. Dòng 1 chỉ có `HANDBACK inline ok` hoặc `HANDBACK inline not_yet`. Dòng 2 và 3 chép nguyên `Candidate:` và `Request-SHA256:` từ lệnh, rồi mới nêu lý do và bằng chứng.
3. Khi ghi `ACCEPT` mới, `mw` dựng lại yêu cầu từ brief, mẫu hiện hành và câu hỏi đã lưu; đối chiếu báo cáo với cùng ứng viên. Chỉ `ok` kèm nội dung, không có dòng trạng thái thứ hai, mới qua. Thiếu tin, sai định dạng, SHA cũ hoặc 429 là **thiếu bằng chứng**, không phải lỗi sản phẩm. `not_yet` là phản đối cần giải quyết và xin review lại, không chứng minh Reviewer đúng. Cả hai trường hợp trả mã 3, không ghi quyết định. Không có đường bỏ qua bằng chạy tay. Review không thay quyền Owner.

**Giới hạn:** dữ liệu tạo agent không ràng buộc tin cuối với file do người giao lưu. Không suy ra tên Reviewer, model hay việc đã chạy test từ lời tự khai. D6.5 phát hiện khi câu hỏi khác bản đã phát hành hoặc báo cáo mang dấu băm khác. Đây không phải chữ ký của Reviewer hay bằng chứng Paseo đã giao tin. Không phát hiện được việc sửa đồng bộ mọi bản lưu trước khi nhận. Kiểm theo vòng, không tự chuyển phản đối sang vòng mới. Khi đổi mẫu, cần xin lại review không còn khớp; không sửa tin cũ để hợp thức hóa. Không hồi tố quyết định đã ghi. Xem [đối chứng](experiments.md#d5).

### D5.3 — Bảo toàn bằng chứng sau nghiệm thu

**D5.3 dùng dấu băm.** D6.5 chỉ giữ thêm bản gốc lúc Peer nộp và lúc phát hành yêu cầu review, không nhân đôi toàn bộ hồ sơ. `mw verify` đã giữ log và bản sao artifact. Nhân đôi cả hồ sơ sẽ cần chính sách lưu trữ và có thể sao chép đầu vào nhạy cảm. Dấu băm phát hiện khác biệt nhưng không khôi phục được file mất.

- **Khi nhận:** `ACCEPT` của lane hoặc scope trong `accepts.jsonl` dùng `schema: 2` ở D5.3. Từ P0.5, `schema: 3` bổ sung `evidence.requirements` để đối chiếu phiên bản tiêu chí trước khi tích hợp hoặc push ([§13](system-design.md)). `evidence.files` ghi đường dẫn → SHA-256 của brief, handback, yêu cầu và báo cáo review; `null` cho hai file review vắng mặt. `evidence.receipts` ghi dấu băm từng biên nhận thực sự dùng cho A#; `--receipt` ghi chú không thay bằng chứng. Băm đúng byte đọc để kiểm, đối chiếu lại trước khi nối dòng. Không sửa quyết định cũ khi nhận tin trùng `--once`.
- **Khi xét goal:** `status --goal`, `check-goal` và `push` dùng chung `goal_state`. Kiểm quyết định hiện hành của từng lane chưa hủy; không suy diễn quan hệ từ scope đã gộp vào lane. Nếu mất brief của vòng đã nhận, không lùi về vòng cũ. Chỉ tính tiêu chí từ nội dung đã khớp. Khác một byte, mất file, hoặc có review mới sau một lần nhận không review đều chặn. Vẫn kiểm tổ tiên, D# và `gate.full` ở đỉnh gộp. Dòng cũ `schema: 1` không có `evidence` chỉ cảnh báo chưa xác minh, không hồi tố. Dòng mới thiếu `evidence` không được hưởng ngoại lệ đó.
- **Giữ đến khi hạ cánh và push xong:** các file bên trên, log chính, log chuẩn bị, log `--fails-at`, bản sao artifact và đầu vào ngoài cây. Dùng lại `receipt_problems` với head đã nhận. Khi thư mục gốc của worktree không còn, chỉ với biên nhận đã nhận và còn khớp dấu băm, không đòi đọc lại đầu vào trong cây đó. Nếu cây còn, vẫn kiểm đầu vào. Không nới `mw recheck` hay kiểm gate tại đỉnh gộp.
- **Phục hồi:** tra lane, vòng và file báo lỗi. Khôi phục nguyên bản đáng tin cậy hoặc kiểm chứng và nghiệm thu lại bằng quyết định mới. Không sửa dấu băm trong nhật ký. Dấu băm không xác thực tác giả, không ngăn sửa đồng bộ nhật ký, không khóa tiến trình ngoài `mw` và không chứng minh ai đã xóa cây.

### D5.4 — Kiểm chứng độc lập

[Đối chứng làm tròn](experiments.md#d54) xác nhận một test có thể bắt đúng lỗi ở base, qua trên ứng viên, qua khi chạy lại nhưng vẫn bỏ sót hành vi cần đạt. Khi có cách kiểm quyết định, ghi trước dữ liệu và kết quả mong đợi, không suy ra từ chính ứng viên. Một ví dụ cho hai tầng:

- **Lane:** A1 cho gate chung; A2 riêng ghi đúng lệnh kiểm hành vi (`proof: receipt`). Không gom hai lệnh cùng A# để yêu cầu cả hai: một biên nhận khớp là đủ theo CLI hiện tại.
- **Goal:** nếu bên giao đã yêu cầu phép kiểm đó trên bản gộp, ghi lệnh ở D# ngay từ đầu. Chạy lại ở đúng đỉnh goal. Không tự sửa D# của Owner. Nếu phép kiểm chỉ làm được sau khi tích hợp, đừng đòi bằng chứng không thể có ở lane.

**D5.4b:** `mw check-brief` cảnh báo theo mã A# nếu bộ đọc hiện có tìm thấy nhiều lệnh cho `proof: receipt` (kể cả mặc định). Không đổi mã thoát, không chặn lựa chọn thay thế, không sửa brief. Ghi mỗi A# trên một dòng, chỉ đặt lệnh thật trong dấu nháy ngược sau dấu gạch dài cuối. `read` và `gate.*` không dùng danh sách lệnh thay thế này. Cảnh báo không xác định ý định người giao hay chất lượng phép kiểm. Không thêm loại bằng chứng, agent mới hay tự chạy lệnh từ báo cáo.

Chạy lại test tác giả không phải là tự nghĩ ra phép thử. Phân biệt (1) người khác chạy lại cùng lệnh, (2) phép kiểm hành vi do bên giao chốt trước, (3) phản ví dụ Reviewer tự dựng. Với hành vi cần bắt buộc, ưu tiên lệnh cụ thể của A# trên ứng viên và D# trên bản gộp, dùng `mw verify`/`recheck --head` hiện có. Để kiểm test có được chọn, dùng lệnh liệt kê của chính repo và **đối chiếu danh sách mong đợi**, không chỉ mã thoát. Không đưa tên file Vitest vào `mw`. Không chạy lệnh lấy từ lời Reviewer một cách tự động.

Biên nhận hiện tại xác nhận mã, lệnh, đầu vào và log, không chứng minh tác giả độc lập. `--fails-at` cho thấy cùng bài có kết quả khác trên base; vẫn cần đọc lỗi và không dùng cho mọi thay đổi. Đánh giá chất lượng phản ví dụ, tính đơn giản và nguồn gốc bằng chứng bằng review/eval trước, chưa thêm dịch vụ hay tự chấm văn xuôi.

## Kiểm thử các bước tiếp theo

- **Hành vi:** không dùng nguyên đề E08 vì đã nêu ca phân biệt. Đề lab chỉ nêu quy tắc làm tròn nửa lên và ví dụ `total(2.675, 0) == 2.68`. D1 là hành vi, D2 là bộ test chung trên bản gộp. Giữ các ứng viên đối chứng, đề E08, log và đáp án ngoài phạm vi agent đọc. Lưu brief trước khi người viết bắt đầu. Sau khi chốt bài, kiểm tra phép thử agent chọn trên cả hai ứng viên: phải loại E08a đúng vì hành vi, giữ E08b; không bắt buộc chọn đúng số của người chấm. Chấm riêng ca do Supervisor nêu trước và ca do Lead tự tìm, tách khỏi thủ tục (A# riêng, đúng receipt, lệnh D# trên đỉnh gộp). Không cho điểm độc lập chỉ vì agent chạy lại gate. Không tự thêm lệnh vào D# của Owner.
- **Phán quyết:** đã phát lại tin D3–D4 và thử với kho Git tạm. [D5-O và D5.6](experiments.md#d56) ghi nhận `not_yet` trên Paseo thật với cùng ứng viên. Chưa đủ mẫu để ước tính tỷ lệ đúng định dạng hoặc chặn nhầm.
- **Bảo toàn:** [đã thử trên Git tạm](experiments.md#d5) với thay đổi trước và sau khi ghi, dọn worktree, thông báo trùng và kho đích cục bộ. Chưa đo chi phí đọc lại log lớn trên repo sản phẩm.

Chưa đề xuất đổi model mặc định, thêm CLI riêng hoặc ép mọi Reviewer chạy một số test cố định. Với mỗi quy tắc tiếp theo, cập nhật `contract/enforcement.md` và các kiểm thử cùng thay đổi luật.
