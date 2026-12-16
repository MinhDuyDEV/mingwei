# Bản đồ nguồn pstack cho SLP và hai thí nghiệm nghiệm thu

**Phần nên mang sang đầu tiên là cách tạo một phép kiểm có thể bác bỏ kết quả của chính người viết.** Sau đó mới đến cách chia việc, so phương án và tự động hóa. Tài liệu này giải thích các lựa chọn của [thiết kế SLP trên Paseo](../slp-pstack-paseo.md), bổ sung chứ không thay [17 nhận xét trước](pstack.md).

## 1. Nguồn và mức đọc

Bản gốc: [cursor/plugins tại `0a7e681e52d45436846fd182ca728e7d5b5f7435`, thư mục `pstack/`](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack). Mọi đường dẫn upstream bên dưới tính từ thư mục này. Hai manifest `plugin.json` và `.cursor-plugin/plugin.json` ghi 0.15.51. Giấy phép MIT, xem [LICENSE](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/LICENSE). Đây là phân tích bằng lời riêng, không đóng gói mã hay prompt upstream.

**Mốc của bản nháp và mốc nghiên cứu cũ có cùng nội dung.** Mã định danh cây Git, tức dấu vân tay của cả thư mục, ở `e8c120c` và `0a7e681` đều là `defc4895e1ba72b7192d051a9560ee9d0c6ad363`. Đừng suy từ việc commit của kho plugin đã đổi rằng pstack đã có quy trình mới.

| Nhóm file không trùng nhau | Số | Mức đối chiếu trong lượt này |
|---|---:|---|
| Ngoài `skills/` | 38 | Manifest, README, hai agent, hướng dẫn chuyển môi trường, mục lục guide và các phần liên quan của Benny; 7 ảnh chỉ kiểm kê |
| `skills/poteto-mode/` | 41 | Đọc 22 playbook, quy tắc router và worker; tra tham chiếu và các điểm quyết định trong script, không chạy script |
| `skills/statechart/` | 498 | Đọc cách dùng, giới hạn, cấu trúc mã, xem mẫu báo cáo đúng/sai; 443 file thuộc `scripts/test/`, không đọc tay từng đầu ra mẫu |
| `SKILL.md` khác hai nhóm trên | 58 | Đối chiếu tên, mô tả và phần liên quan của từng skill; đọc sâu nhóm thiết kế, chia việc, kiểm chứng, đo lường và học từ lỗi |
| Tài liệu và helper còn lại dưới `skills/` | 8 | Ba file bản đồ tính năng mẫu, hai tham chiếu trợ giúp, mẫu TSV và script nhật ký, mẫu TypeScript |
| **Tổng** | **643** | Đã duyệt danh sách và đọc bằng chương trình toàn bộ file để thống kê. Không đồng nghĩa đã thẩm định từng dòng của 643 file hoặc chạy plugin |

Có 60 `skills/*/SKILL.md` ở cấp chính, gồm 24 `principle-*`, 35 skill khác và `poteto-mode`. 59/60 khai báo `disable-model-invocation: true`; riêng [`setup-pstack`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/setup-pstack/SKILL.md#L1-L8) không đặt cờ. [X52](../experiments.md#x52) xác nhận khi nạp cả bộ vào Pi 1.10.0, cả 60 có lệnh gọi nhưng chỉ skill cấu hình model Cursor được giới thiệu tự động. Ba `SKILL.md` trong Benny ở ngoài tập này. 22 playbook là file con của `poteto-mode`, **không phải** 22 skill độc lập nữa. Đếm theo thư mục test để tránh hiểu sai: phần lớn số file của pstack không liên quan tới việc điều phối agent.

Tái lập trên bản clone `cursor/plugins` có hai commit, không phải trong Mingwei:

```bash
a=e8c120c934bfba4e95da2644a9fa573181c92bff
b=0a7e681e52d45436846fd182ca728e7d5b5f7435
git rev-parse "$a:pstack" "$b:pstack"
git diff --stat "$a" "$b" -- pstack
git ls-tree -r --name-only "$b:pstack" | wc -l
git ls-tree -r --name-only "$b:pstack" | rg '^skills/[^/]+/SKILL.md$' | wc -l
git show "$b:pstack/skills/poteto-mode/playbooks/bug-fix.md" | nl -ba
```

## 2. Đọc từ điểm vào: pstack thực sự chạy như thế nào?

1. [`README.md:45–108,215–225,261–269`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/README.md#L45-L108) giới thiệu cách gọi. Có thứ được nhắc nhưng **không đi kèm**: `control-ui`, `control-cli`, `deslop` thuộc `cursor-team-kit`; `create-skill` do Cursor cung cấp. Chép thư mục pstack không làm xuất hiện cách lái ứng dụng thật trên Paseo.
2. [`skills/poteto-mode/SKILL.md:13–29,31–72,74–110`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/poteto-mode/SKILL.md) chứa cả cách chọn phương pháp **và** quyền tự chủ, cách mở agent, chọn model, viết câu trả lời. Phần sau không tương thích trực tiếp. Chỉ số hữu ích không phải bao nhiêu nguyên tắc được nhắc, mà nguyên tắc đã đổi quyết định nào.
3. [`agents/poteto-agent.md`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/agents/poteto-agent.md) yêu cầu agent con tự đọc router. [`skills/poteto-mode/worker.md:1–11`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/poteto-mode/worker.md) truyền kỳ vọng của người vận hành. Bài học: con không tự có ngữ cảnh cha. Trong Mingwei, luật nền đi theo provider; nhiệm vụ đi theo brief; kết quả đi theo `turn-end`. Không truyền bản `worker.md` gốc vì nó còn chỉ đạo mở PR, hạn chế hỏi và tự định mức đạt.
4. `agents/comment-sicko.md` có tính cách, câu mở đầu riêng và phạm vi xóa bình luận. Câu mở đầu xung đột với dòng trạng thái được máy đọc. Nếu cần, Reviewer chỉ ra bình luận nào che giấu vấn đề thiết kế, người giữ code quyết định trong phạm vi. Không giao bot quyền dọn cả repo.
5. `docs/harness/claude-code.md` minh họa đổi tên công cụ, tham số, model và cách mở skill khi đổi môi trường. Bản chuyển sang Paseo cần đổi **ngữ nghĩa** nữa. Ví dụ `Task` nền trả về theo cách khác với thông báo kết thúc **một lượt** trên Paseo. Không suy một lượt xong là cả cây con dừng.
6. `docs/guide/01-setup.md` đến `10-recipes-and-pitfalls.md` lần lượt đưa người đọc qua thiết lập, router, hiểu code, thiết kế, viết/dọn, kiểm/phát hành, chạy dài, nguyên tắc, tùy biến và công thức. Dùng làm tài liệu học; không nạp cùng lúc vào mọi agent. `docs/guide/README.md` là chỉ mục, không phải hợp đồng chạy mới.

### Những xung đột cần giải quyết một lần

| Hai chỉ dẫn dễ xung đột | Giải pháp cho SLP |
|---|---|
| `opening-a-pr` nói được gọi ở cuối các playbook; `investigation`, `prototype`, `multi-phase-plan` lại kết thúc ở câu trả lời hoặc phương án | Đầu ra do Owner giao quyết định. PR không phải hậu xử lý mặc định, kể cả khi làm code |
| `feature` yêu cầu Arena khi có nhiều cách; `architect` nhấn mạnh bài lớn, đang tranh luận | Luôn cân nhắc phương án khi quyết định có hậu quả. Chỉ chi tiền cho đối chứng độc lập nếu phép thử rẻ không phân biệt được |
| `autopilot-full` thay agent mắc kẹt ngay; một worktree Mingwei chỉ có một người ghi | Xác nhận dừng trước thay. Im lặng, quá thời gian hoặc mất tên trong danh sách không phải xác nhận |
| `shipping` có thể giữ kết luận theo patch-id qua rebase; `mw` kiểm đúng commit | Giữ ghi chú để giải thích, không giữ PASS thay cho bằng chứng tại SHA mới |
| `tdd` cho bỏ test đắt; Peer có yêu cầu hồi quy trên base | Đổi sang phép tái hiện thi hành được khi hợp đồng cho phép. Nếu không thể, trả `blocked` hoặc `reopen`; không tự hạ chuẩn |
| `interrogate` chỉ giữ phát hiện đã chạy; Reviewer Mingwei còn cho bằng chứng đọc | Phân biệt lỗi hành vi đã chạy, sai tài liệu có nguồn trực tiếp và rủi ro chưa tái hiện. Đừng gọi giả thuyết là lỗi đã xác nhận, cũng đừng bỏ qua phanh vì chưa chạy |
| `show-me-your-work` có định dạng và đánh giá chéo riêng | Dùng nhật ký và biên nhận hiện có. Không thêm định dạng bắt buộc khác, không cho người ngoài phạm vi đọc transcript |

## 3. Ma trận 22 playbook

Mỗi tên dưới đây là một file [`skills/poteto-mode/playbooks/<tên>.md`](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/poteto-mode/playbooks). **Dùng** nghĩa là lấy quy trình kỹ thuật, không lấy quyền hay câu kết tự động. **Đổi** nghĩa là giữ mục đích nhưng làm bằng cơ chế SLP. **Giữ ngoài** nghĩa là không bật hành động tự động trong đội.

| File | Khi dùng và điều đáng lấy | Quyết định cho SLP, đầu ra bắt buộc |
|---|---|---|
| [`investigation`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/poteto-mode/playbooks/investigation.md) | Cần hiểu đường đi hoặc lý do; chỉ đọc | **Dùng.** Scout trả dữ kiện, Supervisor/Lead tổng hợp kết luận, độ chắc chắn, điểm chưa biết. Không sửa |
| `trace-forensics` | Đã có bản ghi, không cần tái chạy. Chuyển dữ liệu lớn thành dạng truy vấn được, lần khung gọi hoặc chuỗi giữ bộ nhớ | **Dùng.** Xác định nguồn và ký hiệu. Thiếu ánh xạ hoặc thiếu bản đối chứng thì giữ mức giả thuyết. Không giao Scout xử lý dữ liệu ngoài commit |
| `runtime-forensics` | Chưa có bản ghi; thu tín hiệu từ chương trình đang chạy và kiểm cơ chế nghi ngờ | **Đổi.** Lead/Peer dùng môi trường thử được phép, không can thiệp tiến trình thật của Owner. Trả chẩn đoán có nguồn, không tự sửa |
| [`bug-fix`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/poteto-mode/playbooks/bug-fix.md) | Tái hiện đúng nơi, chọn phép thử loại nhiều giả thuyết nhất, xác nhận cơ chế trước khi thiết kế | **Dùng trước.** Bằng chứng sai và đúng của cùng hành trình, thay đổi nhỏ gắn nguyên nhân. Không giữ bản vá phòng xa khi giả thuyết đã sai |
| [`refactoring`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/poteto-mode/playbooks/refactoring.md) | Giữ hợp đồng trước khi đổi cấu trúc, so hai đầu ra, xác nhận ít lớp hoặc ít trạng thái phải nhớ hơn | **Dùng trước.** Chứng minh tương đương, không thay mốc trong cùng bản. Nếu phát hiện tính năng thiếu, tách việc |
| `feature` | Phác hình dữ liệu trước logic; xét bước chặn, phần độc lập, tài nguyên chung và cách chia tối thiểu | **Đổi.** Lead sở hữu thiết kế và bản gộp. Kiểm đúng cửa vào, hành trình lỗi và hiệu ứng phụ; không buộc thêm người cho việc nhỏ |
| `prototype` | Ra quyết định bằng bản thử có thể bỏ; các biến thể cùng một cách chuyển qua lại | **Dùng.** Ghi câu hỏi, quan sát, đánh đổi, lựa chọn. Không dùng code thử làm sản phẩm mặc định |
| `visual-parity` | Hình gốc ở nhiều trạng thái là đặc tả. Di chuyển thành phần dùng chung trước, đo khác biệt từng thành phần | **Dùng khi yêu cầu trùng hình.** Không sửa bộ chụp hoặc hình chuẩn. `0` khác biệt cho yêu cầu chính xác; khác ngưỡng cần thỏa thuận từ trước |
| `perf-issue` | Một vấn đề hiệu năng. Đo dấu vết, tìm việc bỏ được trước khi tăng độ phức tạp | **Dùng.** Dẫn số trước/sau, điểm giới hạn, độ biến động, tính đúng và dữ liệu thô. Không có mốc thì không tuyên bố nhanh hơn |
| `hillclimb` | Một mục tiêu đo được cần nhiều thử nghiệm; một giả thuyết mỗi vòng, đóng băng bộ đo | **Đổi.** Thống nhất mục tiêu, số lần tối thiểu nếu có và trần chi phí. Ghi cả lượt bỏ; không gộp mẹo chưa đo |
| `eval` | So thay đổi workflow/prompt. Đăng ký điều kiện trước, đối chứng, chấm mù, đảo thứ tự, kiểm nhiễm | **Dùng ở lab.** Chấm hành vi bằng code trước, tách lỗi khởi chạy, báo mọi lượt được giao. Không để đề bài tiết lộ tiêu chí chấm ẩn |
| `multi-phase-plan` | Kế hoạch là đầu ra. Mỗi phần có phụ thuộc, phạm vi, tác động và phép kiểm riêng | **Đổi.** Roadmap của goal và báo cáo thiết kế; không mặc định mọi phần đều cần benchmark. Hết kế hoạch thì dừng |
| `authoring-a-skill` | Kiểm tên, mô tả, file tham chiếu, ví dụ và trường hợp kích hoạt | **Đổi.** Kiểm bằng bài đúng/sai của kit, tuân trần prompt và P7. Không giả định có `create-skill` |
| `session-pickup` | Tái dựng chỗ dừng từ nhật ký, phân biệt việc xong và chưa làm | **Đổi.** `mw-recover` đối chiếu Git, receipt, con và người đang giữ goal. Nhật ký ngoài là lời khai cần kiểm, không phải quyền |
| `pause-safely` | Chốt điểm dừng có thể tiếp quản, nêu trạng thái dở và bước đầu khi tiếp tục | **Đổi.** Không tự commit thay đổi của người khác, không tạo PR, không làm tiếp sau STOP. Bảo toàn cây và chứng cứ |
| `autonomous-run` | Chốt điều kiện ra trước vòng đầu; thay đổi nhỏ, đo, giữ hoặc bỏ | **Đổi.** Dùng `mw-goal`, không thêm `/loop`. Việc bên lề ngoài phạm vi ghi lại, không tự mở thêm PR |
| `autopilot-stack` | Phần phụ thuộc xếp theo thứ tự, dừng ở đã kiểm | **Đổi.** Dùng nhánh goal → lane → scope. Không mở, đẩy hoặc sắp xếp lại PR từ một yêu cầu làm việc cục bộ |
| `autopilot-full` | Chủ sở hữu mỗi kết quả, kiểm độc lập, theo dõi trạng thái thật và quyền dừng | **Giữ ngoài.** Không lấy quyền merge, đẩy sớm, thay người đang ghi, hoặc cơ chế agent tự ký duyệt thay Owner |
| `babysit` | Tách xem trạng thái, xử lý thảo luận và theo tới sẵn sàng. Thứ tự xung đột → thảo luận → CI | **Giữ ngoài.** Có thể phân loại khi được yêu cầu; không tự trả lời, xử lý thread, retry tốn phí hoặc merge |
| `shipping` | Kiểm độc lập trên bản sẽ đưa ra, chỉ xét chuỗi liên tiếp từ phần gốc đã đủ điều kiện | **Giữ ngoài.** Mượn thứ tự tích hợp; phân biệt đang chờ, sẵn sàng, đã thực sự gộp. Không tự dùng quyền P5 |
| `opening-a-pr` | Bản tóm tắt ngắn gồm lý do, phạm vi, đánh đổi, ảnh hưởng và kiểm chứng | **Giữ ngoài.** Có thể soạn nội dung trong báo cáo. Soạn khác đăng. Không tự chọn draft hay ready |
| `worktree-cleanup` | Kiểm chủ sở hữu, nhánh, dữ liệu chưa lưu và trạng thái còn dùng trước khi dọn | **Đổi.** Dùng `mw wt-check` và archive có kiểm soát. Cấm kế thừa dọn cưỡng bức, quét chat, xóa mô phỏng hay cache máy |

## 4. 35 skill ngoài router và nhóm nguyên tắc

Quy ước nguồn: mỗi tên là [`skills/<tên>/SKILL.md`](https://github.com/cursor/plugins/tree/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills). Nhóm theo thời điểm quyết định để người thiết kế có thể bỏ cả nhóm không cần mà không phá luồng chính.

### 4.1 Nhận đầu bài và hiểu hệ thống

| Skill | Dùng vào đâu, giới hạn |
|---|---|
| `poteto-help` | Hướng dẫn người dùng chọn việc. Trả ví dụ để họ giao, không tự bắt đầu việc chỉ vì được hỏi cách dùng. Tham chiếu `references/prompting.md`, `recipes.md` |
| `in-your-own-words` | Reviewer tự nói lại mục tiêu để phát hiện hiểu sai. Không thay phần trích nguyên văn Owner trong brief |
| `sharpen` | Làm yêu cầu cụ thể hơn bằng nguồn gốc, phương pháp và dấu hiệu sai. Không tự thêm hạng mục |
| `reframe` | Khi hai bên dùng cùng từ cho hai hành vi, đặt lại tên bằng thuật ngữ của repo và ví dụ phản chứng |
| `how` | Truy luồng đầu vào → nơi sở hữu → thay đổi trạng thái → đầu ra. Scout chỉ ra đường đi tại SHA |
| `why` | Lý do từ commit và quyết định lúc thay đổi, không đoán động cơ từ code hiện tại. Ghi rõ phần thiếu trong lịch sử |
| `blast-radius` | Xác định một hoặc hai sự thật quyết định thay đổi có an toàn không. Nhìn cả dữ liệu nối giữa các tầng, định dạng lưu, thứ tự chạy. Phân cấp nói, dẫn nguồn, lần đường, chạy, tái hiện |
| `teach` | Kết hợp cách hoạt động và lý do thành một lời giải thích phù hợp người đọc. Không giao Scout quyết định nên làm gì |
| `recall` | Gom các luồng việc được phép xem rồi đối chiếu với trạng thái hiện tại. Giới hạn theo goal, không mặc định quét lịch sử hay dịch vụ bên ngoài |

### 4.2 Thiết kế và thực hiện

| Skill | Dùng vào đâu, giới hạn |
|---|---|
| [`architect`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/architect/SKILL.md) | Hai cách đặt dữ liệu và ranh giới module. Chọn nơi mỗi trạng thái có một chủ, ít kiến thức bị đẩy ra phía người gọi nhất |
| `figure-it-out` | Khi không có bài chuẩn: chốt kết quả có thể bác bỏ, đo phạm vi, dựng công cụ kiểm trước, thử điều rủi ro nhất, ghi quyết định, kiểm toàn bộ |
| `arena` | `:11–46`: đặt thước chấm → thử độc lập → đối chiếu giám khảo → chọn nền → ghép phần tốt → kiểm bản mới. Xem §6 bản thiết kế về giới hạn vai |
| `swarm` | `:18–39`: chia vùng khác với đua cùng đề. Với đo lường phải chốt cả SHA, thứ tự, số mẫu. Thiếu vùng thì không tuyên bố phủ đủ |
| `interrogate` | `:11–27`: cố chứng minh quyết định sai. Kiểm lại lệnh và hậu quả, gộp nguyên nhân; không chọn một danh sách thắng như Arena |
| `tdd` | Test nhỏ mô tả hành vi quan sát được, thấy sai vì đúng nguyên nhân, rồi mới sửa và đo lại. Tránh bài chỉ kiểm mock tự dựng |
| `typescript-best-practices` | Chỉ mở khi hợp ngôn ngữ, ví dụ ranh giới dữ liệu của `mw-guard.ts`. `references/patterns.md` không phải luật cho CLI Python |
| `no-comments` | Câu giải thích dài có thể là dấu hiệu thiết kế khó hiểu. Không tự xóa giải thích ràng buộc bên ngoài, tài liệu API hay ghi chú pháp lý |
| `show-me-your-work` | `references/decision-log-template.tsv` và `scripts/log.sh` minh họa nối từng quyết định. Giữ lý do và bằng chứng trong hồ sơ có sẵn, không tạo thêm nguồn trạng thái |

### 4.3 Chứng minh kết quả

| Skill | Dùng vào đâu, giới hạn |
|---|---|
| [`create-verification-skill`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/create-verification-skill/SKILL.md#L11-L42) | Khảo sát app và công cụ sẵn có, kiểm sức khỏe, điều khiển, quan sát, dọn, xác nhận bằng chứng còn. Mẫu `feature-map-example/{README,create-note,search}.md` cho thấy nút, phím tắt và CLI có thể cùng dẫn tới một chức năng |
| `maintain-verification-skill` | `:11–23` và phần Pass: đọc song song, lái app có chủ sở hữu, thử từng chức năng, phân loại tài liệu sai / công cụ sai / app sai. Chỉ sửa tài sản kiểm chứng trong việc bảo trì |
| `benchmark-checklist` | Bảy câu: giới hạn ở đâu, hai bên đã cấu hình tương đương chưa, có vượt giới hạn vật lý không, lỗi bao nhiêu, lặp được không, có ý nghĩa với người dùng không, công việc có thực sự diễn ra không |
| `create-formal-verification-skill` | Chọn một thuộc tính khó thử, ghi giới hạn, nối về code, cố tạo phản ví dụ trên bản thử. Thứ tự sự kiện hợp với mô hình trạng thái; không thay code thật bằng mô hình không đối chiếu được |
| `maintain-formal-verification-skill` | Sau thay đổi, đọc sai biệt từ commit xác nhận gần nhất, kể cả hàm di chuyển và người ghi mới. Phân biệt mô hình cũ, lỗi code thật và không chạy được. Không nới thuộc tính |
| `statechart` | Chẩn đoán đồ thị trạng thái TLA+ hoặc phụ thuộc chứng minh Lean 4. Dùng khi có mô hình, không phải bộ chạy trạng thái của đội. Xem §6 |

### 4.4 Trả lời, học và cấu hình

| Skill | Dùng vào đâu, giới hạn |
|---|---|
| `bro` | Nói lại bằng lời thường khi Owner chưa hiểu, không thêm kết luận |
| `technical-writing` | Tách giải thích, hướng dẫn tác vụ, tra cứu và bài học. Viết đúng tên lệnh; không biến tài liệu thiết kế thành prompt |
| `unslop` | Bỏ câu không có thông tin, giữ số liệu, điều kiện và mức chắc chắn. Không áp máy móc quy tắc tu từ tiếng Anh lên báo cáo tiếng Việt |
| `ketchup` | Tóm tắt từ lần Owner xem gần nhất, từng quyết định đủ dữ kiện để chọn ngay; dùng mẫu báo cáo của kit |
| `ketchup-video` | Chỉ khi người dùng yêu cầu đầu ra video. Không phải một bước bắt buộc hay bằng chứng chạy app |
| `correct` | Lỗi lặp ít nhất hai lần thì tìm cách bỏ nguyên nhân qua cấu trúc, kiểu, kiểm tĩnh, test rồi mới đến tài liệu. Dùng ca cũ kiểm lại |
| `no-prose` | Tách quy tắc máy kiểm được khỏi điều cần phán đoán. Thử bỏ từng đoạn với đối chứng. Không xóa luật vận hành chỉ vì chưa thấy lỗi |
| `reflect` | Đề xuất cải tiến có dẫn chứng; không tự sửa prompt trong lượt làm sản phẩm |
| `automate-me` | Chỉ tạo quy ước cá nhân khi Owner yêu cầu và chỉ dùng nguồn được phép. Không tự biến sở thích thành quyền |
| `setup-pstack` | Tham khảo cách chia ngân sách. Không ghi `~/.cursor/rules`, không thay ADR-38 hoặc cấu hình Pi |
| `make-bot-ui` | Là một sản phẩm giao diện và tích hợp riêng; chưa có lý do tạo thêm cửa giao việc song song với Paseo |

## 5. 24 nguyên tắc: lúc áp dụng và điều phải thay đổi

Tên ở cột đầu nối vào `skills/principle-<tên>/SKILL.md`. Đây là chỉ mục tra cứu khi gặp tình huống, không phải danh sách 24 mục buộc agent khai đã đọc.

| Tên | Khi nào | Quyết định có thể quan sát được |
|---|---|---|
| `attack-the-premise` | Hai cách cùng trượt | Viết tiền đề chung và thử ca cho kết quả khác nếu tiền đề sai trước lần sửa tiếp |
| `boundary-discipline` | Dữ liệu đi qua biên hệ thống | Kiểm ngay nơi tiếp nhận, đưa dạng đã hiểu vào lõi thay vì lặp kiểm tra khắp nơi |
| `build-the-lever` | Thao tác nhiều bước có quy tắc | Làm mẫu một phần, thử công cụ chạy lại trên phần đó. Ưu tiên công cụ tất định hơn nhiều người sửa tay |
| `encode-lessons-in-structure` | Nhắc lại cùng lỗi | Thay lời nhắc bằng ràng buộc có ca thử; giữ lời giải thích khi vẫn cần phán đoán |
| `exhaust-the-design-space` | Không có tiền lệ hoặc phải đánh giá cảm giác sử dụng | So vài hướng cụ thể cùng điều kiện, không liệt kê biến thể chỉ khác tên |
| `experience-first` | Thêm tùy chọn hoặc trạng thái UI | Thử hành trình chính, phản hồi, lỗi, trạng thái trống trước khi thêm tùy chọn |
| `explain-the-number` | Một số đo có thể đổi quyết định | Chốt trước mức nhiễu và quyết định, chứng minh điểm giới hạn, loại trừ làm thiếu việc |
| `fix-root-causes` | Triệu chứng xuất hiện xa nơi gây lỗi | Tìm bước sai đầu tiên. Trạng thái hợp lệ thì xử lý; trạng thái không nên tồn tại thì sửa nơi tạo |
| `foundational-thinking` | Nhiều phần dựa trên cùng cấu trúc | Chốt cách truy cập dữ liệu, hợp đồng, bộ kiểm trước khi chia phần phụ thuộc |
| `guard-the-context-window` | Dữ liệu lớn làm đầy ngữ cảnh | Trả phát hiện có con trỏ và giới hạn; dùng Scout đúng vai, không dồn log vào prompt cha |
| `laziness-protocol` | Sắp thêm tầng hoặc cấu hình | Một nguồn quyết định, thay đổi nhỏ nhất giải được vấn đề, không bỏ kiểm tra bắt buộc |
| `make-operations-idempotent` | Thông báo lặp, restart giữa chừng | Lặp thao tác vẫn về cùng kết quả. Phân biệt đã nhận, đã gộp, đã kiểm để chỉ chạy phần thiếu |
| `migrate-callers-then-delete-legacy-apis` | Đổi giao diện nội bộ đã biết mọi người gọi | Chuyển người gọi và kiểm liên kết cũ. Không áp cho hợp đồng bên ngoài chưa có quyền P3 |
| `minimize-reader-load` | Đánh giá refactor | So số lớp phải đi qua và lượng trạng thái ẩn cần nhớ; không thay bằng đếm số dòng |
| `model-the-domain` | Nhiều cờ có thể mâu thuẫn | Biểu diễn trạng thái và chuyển tiếp hợp lệ thay vì nhiều cờ rời |
| `never-block-on-the-human` | Gặp lựa chọn đảo ngược được | Tự xử lý trong quyền, tiếp tục phần độc lập. Không vượt phanh hoặc quyết thay ưu tiên sản phẩm |
| `outcome-oriented-execution` | Đổi theo nhiều bước | Cho phép bước trung gian có chủ đích trong cây cô lập; không gộp bản dở hoặc đổi D# |
| `prove-it-works` | Sắp tuyên bố xong | Quan sát chính sản phẩm. Nếu xanh quá dễ, kiểm lại cách đo trước |
| `redesign-from-first-principles` | Nhiều bản vá cùng một điểm | So với cách thiết kế nếu làm lại hôm nay; chuyển dần trong phạm vi, không tự viết lại cả repo |
| `separate-before-serializing-shared-state` | Hai người có thể ghi chung | Tách thư mục, khóa dữ liệu và phiên trước. Còn bất biến chung thì một người ghi hoặc làm nối tiếp |
| `sequence-verifiable-units` | Nhiều bước hoặc nhiều nhánh | Mỗi bước có phép kiểm riêng. Ghi mốc trước thay đổi, khóa hợp đồng trước di chuyển |
| `subtract-before-you-add` | Chuẩn bị thêm cấu trúc | Bỏ phần thừa mà thay đổi làm mất tác dụng, không tranh thủ dọn phần không liên quan |
| `test-behavior-not-implementation` | Viết hoặc đánh giá test | Thử hai biến thể: hành vi sai phải đỏ; đổi nội bộ giữ hành vi phải xanh |
| `type-system-discipline` | Hai giá trị cùng kiểu nhưng khác ý nghĩa | Phân biệt repo, goal, agent, SHA ở biên; kiểm đủ biến thể. Không buộc thêm thư viện kiểu cho Python |

## 6. Các gói đi kèm dễ hiểu nhầm

### Statechart: dùng cho một bất biến, không dùng làm bộ điều phối

`skills/statechart/SKILL.md:11–39,80–98,114–137` phân biệt mô hình TLA+ (khám phá trạng thái trong phạm vi xác định) và Lean 4 (phân tích một chứng minh). `scripts/statechart.ts` là điểm vào; `frontends/` đọc dữ liệu, `ir.ts` định hình trung gian, `passes/` phân tích đường đi và nhãn, `backends/` dựng báo cáo và sơ đồ. `scripts/lean/` có luồng riêng, gồm `Extract.lean`, kiểm và thu gọn phụ thuộc, hiển thị. Đừng lấy hình rút gọn làm toàn bộ bằng chứng.

- 443 file test gồm 356 file `corpus/`, 59 file `lean-corpus/` và 28 file còn lại. Trong dữ liệu mẫu [`TwoPhase/report.md`](https://github.com/cursor/plugins/blob/0a7e681e52d45436846fd182ca728e7d5b5f7435/pstack/skills/statechart/scripts/test/corpus/TwoPhase/report.md), có chuỗi 5 bước dẫn tới hai bên có kết quả khác nhau; `TwoPhaseFixed/report.md` ghi thuộc tính nhất quán giữ được. Đây là **báo cáo mẫu upstream**, không phải kết quả kiểm Mingwei. `Counter/report.md` còn cho thấy một luật chỉ được kiểm lúc khởi đầu, không phải ở mọi trạng thái.
- Một hình có thể gộp trạng thái, bỏ bước, không vẽ toàn bộ đồ thị lớn; phải xem `report.md`, thuộc tính không được kiểm và giả định giới hạn. Nhánh Lean có trường hợp dùng giả định chưa chứng minh hoặc bước lỗi. Kiểm trình biên dịch và bằng chứng trực tiếp vẫn là việc riêng. Lần chạy đầu có thể cài công cụ; không mặc định có quyền đó.
- Ứng dụng đáng cân nhắc cho SLP: mô hình hai writer, hai vòng, một lần khởi động lại. Nếu writer cũ chưa dừng, cho phép writer mới bắt đầu sẽ tạo phản ví dụ. Chỉ mở rộng mô hình nếu nó tìm được thứ tự sự kiện mà bài test tích hợp bỏ lỡ. Không nhập 498 file để thực hiện việc này.

### Benny: tách phân loại và sửa lỗi

`automations/benny/` có 12 file: `FOR_AGENTS.md`, `README.md`, ba skill, bốn tham chiếu và ba mẫu. Đây là gói riêng cho Cursor, không phải slash skill tự kích hoạt. `setup-benny` yêu cầu cấu hình và kiểm năng lực tích hợp; `triage-issue-reports` xác định nguồn, phân loại và tìm trùng; `reproduce-and-fix-issues` chờ phân loại, kiểm người đang xử lý, tái hiện, thu chứng cứ và mới xem có đủ điều kiện sửa không.

Phần có giá trị cho một hàng đợi SLP sau này:

1. Giữ nguồn báo lỗi, phiên bản và triệu chứng. Nhóm trùng theo hành trình, điều kiện và dữ kiện chứ không chỉ theo tiêu đề.
2. Có người đã nhận thì không mở người ghi thứ hai. Có commit khả dĩ thì theo `references/verify-existing-fix.md`: kiểm bản đó so với mốc gốc trước, không tự viết bản cạnh tranh. Tên nhánh hoặc lời “đã sửa” không đủ.
3. Chỉ khi có thể tái hiện, trong phạm vi và không có người ghi khác mới đề xuất lane bugfix. `references/control-adapter.md` và `feature-map.example.md` là đầu mối để lập cách kiểm. Không nối Slack, đăng phản hồi, tạo ticket hay PR nháp theo mặc định. `routing.example.md` là ví dụ, không phải bảng quyền.

### Watcher và cleanup: học quy tắc quyết định, không chạy script

`skills/poteto-mode/scripts/watch-pr/` có 12 file. `github.ts` thu dữ kiện, `policy.ts` phân loại và chọn việc tiếp theo, `render.ts` trình bày, `cli.ts` và `watch-pr` là đường vào; các file kiểu và test giữ hợp đồng. `scripts/bootstrap.ts`, `package.json`, `bun.lock` cho thấy có môi trường phụ thuộc riêng. `references/bugbot-triage.md` tách sửa có căn cứ, bác có bằng chứng và hỏi khi chưa đủ cơ sở.

Bài học cho tick: chụp trạng thái → ưu tiên một quyết định → làm phần hợp lệ → kiểm lại. Đặt STOP và quyền trước mọi quyết định, giải câu hỏi đang mở trước khi coi agent đang chờ, kiểm bằng chứng trước gộp, dọn sau cùng. `scripts/worktree-audit.sh` chỉ gợi ý phân loại; không thay `mw wt-check`. Không mang luồng theo dõi PR, cài phụ thuộc hay dọn ổ đĩa vào lượt code thông thường.

## 7. Thí nghiệm tại Mingwei `035af6d`

Đã chạy cục bộ bằng `python3`, dùng [`Sandbox` và `Goal`](../../tests/test_mw.py) với HOME, `MW_HOME`, repo Git và worktree tạm riêng. Không có remote, không chạy daemon. Dưới đây là cách tái lập từ thư mục gốc Mingwei. Các lệnh chỉ minh họa hành vi phiên bản hiện tại, không phải bài test đã đưa vào CI.

### 7.1 Khác biệt giữa A# và D#

`Goal` có phép cộng và test cộng. Thêm phép nhân và một chương trình chứng kiến `check_mul.py` ở ngoài thư mục được `gate.full` phát hiện. Cố ý để bộ test chung chỉ kiểm phép cộng. Ca sai có `mul(a,b) = a+b`. Bước `g.accept` **chủ động giả lập duyệt nhầm**: không phải `mw` tự nghiệm thu hoặc kết quả đo tần suất sai của model.

```bash
PYTHONPATH=tests python3 -B - <<'PY'
from test_mw import Sandbox, Goal, CALC, last_path
import json
for case in ('generic', 'pin-A', 'pin-D', 'correct'):
    s = Sandbox()
    try:
        run = 'python3 check_mul.py'
        exact = ' — `' + run + '`'
        d = exact if case in ('pin-D', 'correct') else ''
        a = exact if case in ('pin-A', 'correct') else ''
        g = Goal(s, ds=['- D1 2 x 3 = 6' + d], owner='Add mul to calc.', granted=[])
        op = '*' if case == 'correct' else '+'
        files = {'calc.py': CALC + '\ndef mul(a,b): return a ' + op + ' b\n',
                 'check_mul.py': 'from calc import mul\nprint(mul(2,3))\nassert mul(2,3)==6\n'}
        proof = run if case == 'correct' else 'python3 -m unittest tests.test_calc'
        lane = g.lane('G01-a', asks=['A1 2 x 3 = 6' + a + ' (serves D1; proof: receipt)'],
                      files=files, proof=proof)
        assert s.mw('check-brief', lane['brief']).returncode == 0
        out = s.mw('check-handback', lane['handback'])
        witness = s.mw('verify', '--', *run.split(), cwd=lane['wt'])
        print(case, out.stdout.strip(), json.loads(open(last_path(witness)).read())['verdict'])
        if out.returncode == 0:
            g.accept('G01-a')
            g.merge('G01-a')
            g.gate()
            if case == 'correct':
                s.mw('verify', '--', *run.split(), cwd=g.gwt)
            print(s.mw('check-goal', g.path).stdout.strip())
    finally:
        s.close()
PY
```

| Ca | Kiểm độc lập | `check-handback` | `check-goal` |
|---|---|---|---|
| `generic` | FAIL | READY_FOR_REVIEW | READY_TO_LAND |
| `pin-A` | FAIL | FAIL, khác lệnh | Không gộp |
| `pin-D` | FAIL | READY_FOR_REVIEW | NOT_READY, không có PASS đúng lệnh ở đỉnh goal |
| `correct` | PASS | READY_FOR_REVIEW | READY_TO_LAND |

Cả bốn ca có cảnh báo `outside the expected area: check_mul.py`. Vùng dự kiến là gợi ý, không phải tiêu chuẩn đạt. Xem [`tools/mw`](../../tools/mw) ở `commands_in`, `criteria`, `handback_problems`, `goal_state`, `cmd_accept`. Thí nghiệm không chứng minh lệnh đúng tên luôn đáng tin: một bộ kiểm tự so với dữ liệu nó vừa sinh vẫn có thể xanh sai.

### 7.2 `--fails-at` phân biệt được gì?

```bash
PYTHONPATH=tests python3 -B - <<'PY'
from test_mw import Sandbox, last_path
import json
for old in ('print(5)', 'raise ValueError("fixture version")', 'import missing_mw_package', 'print(6)'):
    s = Sandbox()
    try:
        r = s.repo(files={'calc.py': old + '\n'})
        base = s.git(r, 'rev-parse', 'HEAD')
        check = ('import subprocess,sys\n'
                 'value=subprocess.check_output([sys.executable,"calc.py"], text=True).strip()\n'
                 'assert value == "6", "expected 6 got "+value\n')
        s.commit(r, {'calc.py': 'print(2*3)\n', 'tests/check.py': check}, 'candidate')
        out = s.mw('verify', '--fails-at', base, '--', 'python3', 'tests/check.py', cwd=r)
        rec = json.loads(open(last_path(out)).read())
        before = rec['fails_at']
        print(old, rec['verdict'], before['outcome'], open(before['log']).read())
    finally:
        s.close()
PY
```

| Bản cũ | Dấu hiệu gốc | Receipt / `fails_at.outcome` | Kết luận đúng |
|---|---|---|---|
| Trả 5 | `AssertionError: expected 6 got 5` | PASS / `behaviour` | Có bằng chứng đúng sai lệch |
| Lỗi dữ liệu | `ValueError: fixture version` | PASS / `behaviour` | Không tới phép so. Chưa chứng minh lỗi cần sửa |
| Thiếu module | `ModuleNotFoundError` | BLOCKED / `setup` | Thiếu điều kiện để kiểm |
| Đã trả 6 | Không lỗi | FAIL / `passes` | Không phân biệt được bản cũ và mới |

`tools/mw:462–499,598–628` phân loại theo lỗi thực thi, mã thoát và dấu hiệu setup trong log. Vì vậy cần biết trước **đang mong đợi sai điều gì**, không chỉ “có lệnh đỏ”. Tránh thêm danh sách vô hạn các chuỗi lỗi: với bộ kiểm có kết quả cấu trúc, đối chiếu mã trường hợp và giá trị quan sát được; với bộ kiểm khác, người nhận đọc nguyên nhân gốc. Đây cũng là lý do nên thử phương pháp trước khi chốt schema.
