# 0B.1 — Paseo 0.21.3, Pi 1.10.0 và đường nạp pstack

**Giữ cách Paseo mở Pi theo vai. Tách hai phép kiểm: agent trong Paseo có dùng được công cụ không, và bộ chấm bên ngoài có quan sát đúng đội không.** Lỗi HTTP 401 ở [X50](../experiments.md#x50) chặn phép thứ hai. Sau [X52](../experiments.md#x52) ngoại tuyến, [X54](../experiments.md#x54) xác nhận ba công cụ đọc và [X55b](../experiments.md#x55b) xác nhận đường giao việc, nhận thông báo và trả kết quả giữa ba vai. Chưa đủ căn cứ chạy so sánh pstack hay nâng danh sách phiên bản đã kiểm.

Ngày 15/12/2026 giờ máy. Mingwei `035af6d` cùng sửa đổi cục bộ ở `ensure_lab` trong [eval/run](../../eval/run). Đọc theo đường đi của một nhiệm vụ, không kiểm toán toàn bộ hai dự án. Các số dòng Paseo bên dưới ở [v0.21.3](https://github.com/getpaseo/paseo/tree/78ce8ef31e010c3aaa8045b946b644d2a57e6db1), so với `v0.20.2`. Đường dẫn Pi tương đối với gói `@earendil-works/pi-coding-agent@1.10.0` đã cài, không phải nhánh phát triển. [Mốc nguồn](README.md) · [Thiết kế §7](../slp-pstack-paseo.md) · [Roadmap](../slp-roadmap.md).

## 1. Ba đường chạy khác nhau

| Đường | Đã biết | Chưa biết |
|---|---|---|
| `eval/run` → `paseo/lab/mcp.py` → daemon thử | [Client của kit](../../paseo/lab/mcp.py) dừng ở `initialize`, trước khi thực thi `list_providers`. Không phải danh sách provider rỗng | Cách khởi tạo client ngoài được phiên bản này hỗ trợ. [Tài liệu MCP](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/mcp.md#L81-L109) có nhắc client ngoài nhưng không chỉ cách kết nối cho client này. Xem cập nhật 0B.2 bên dưới về thay đổi từ 0.21.0 |
| Agent do Paseo mở → Pi → công cụ MCP của Paseo | MCP là giao diện gọi công cụ. Paseo hỏi Pi qua RPC (lệnh điều khiển tiến trình) để chọn cách cung cấp công cụ. X54 kiểm ba lệnh đọc; sau lỗi chốt ở [X55](../experiments.md#x55), [X55b](../experiments.md#x55b) kiểm được cả hai lần tạo con và đường trả mã qua hai cấp | [X56b](../experiments.md#x56b) xác nhận hỏi đáp và bàn giao trong cùng phiên Peer. [X57](../experiments.md#x57) phục hồi Peer; [X57b](../experiments.md#x57b) cho Supervisor lấy lại bàn giao bằng một nhịp kiểm sau restart. Chưa kiểm worktree khác và agent nền |
| Pi chạy riêng → skill và công cụ cục bộ | X52: cả 5 cấu hình nhận đúng ba skill Mingwei; hai vai chỉ đọc không có `edit`/`write` trong danh sách hoạt động | Không có model, pi-utils cá nhân hay máy chủ MCP ở lần đo này. Không kết luận quyền ghi qua shell, khả năng phân việc hay chất lượng suy luận |

**Không dùng phép này thay phép kia.** Công cụ xuất hiện trong cấu hình không chứng minh gọi được. Client ngoài chạy được cũng không chứng minh thông báo cho agent cha. Chỉ dùng công cụ MCP công khai và cấu hình có tài liệu; không lấy dữ liệu phiên của agent để sửa client ngoài. Nếu chưa có đường công khai phù hợp, giữ bộ chấm tự động ở trạng thái bị chặn.

## 2. Từ tạo agent đến nghiệm thu

### Khởi động và chọn vai

- [Installer](../../install) dòng 78–98 đặt lệnh Pi, prompt theo vai, môi trường, model và danh sách công cụ riêng cho từng `mw-*`. [Paseo](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/mcp.md#L29-L79) không kế thừa `paseoTools` qua `extends`. Đổi danh sách chỉ có hiệu lực sau khi agent nhận lại cấu hình. Giữ chính sách theo từng provider, tức cấu hình khởi chạy; không dùng nó thay `mw-guard`.
- [Pi provider](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/providers/pi/agent.ts#L3099-L3144) gọi `getCommands()` trong tiến trình thử, ưu tiên adapter nếu có, sau đó mới xét [MCP tích hợp](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/providers/pi/agent.ts#L828-L844). X52 khớp nhánh thứ hai. Chưa cần cài adapter. [Lệnh khởi chạy](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/providers/pi/runtime.ts#L122-L151) truyền model, mức suy luận và phiên nếu có; X52 không thử các giá trị này.
- [Profile](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/mcp.md#L172-L189) là bộ giá trị được lưu, không phải tham số của `create_agent`. Đọc `notes`, chọn `provider/model` và `settings.thinkingOptionId`, kiểm lại bằng `get_agent_status`. Bản mới còn ánh xạ `systemPrompt` và `options`. Không đưa luật vai vào cả profile lẫn lệnh Pi; kiểm prompt thực nhận không bị lặp trước khi đổi [ADR-38](../../DECISIONS.md).
- [Pi không có bộ chọn chế độ quyền](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/supported-providers/pi.md#L22-L29). [Guard](../../extensions/mw-guard.ts) dòng 394–469 cần `tool_call` trước khi chạy và `tool_result` để ghi chính xác con và workspace. Pi `docs/mcp.md:218–259,281` và `docs/extensions.md:364–369`: lệnh MCP qua `codemode` (gọi công cụ từ đoạn JavaScript) vẫn đi qua hai sự kiện, lệnh bị chặn không có `tool_result`. Bắt sự kiện thật bằng `MW_GUARD_CAPTURE` trong lab trước khi đổi fixture; không suy từ tên lệnh `mcp` rằng X40 đã qua.

### Giao việc và phục hồi

| Quyết định | Căn cứ đọc mã, chưa phải kết quả lab | Phép kiểm phân biệt |
|---|---|---|
| Tạo workspace trước, truyền `workspaceId` cho con | [Công cụ tạo agent](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L2162-L2201) không tạo worktree ngay trong lệnh này. `cwd` của bộ chấm là dạng cũ ở cấp ngoài (dòng 2243–2257, 2295 trở đi) | So cha, ID workspace, `cwd`, nhánh và commit gốc. Với `local`, thử hai lần cùng thư mục, không giả định dùng lại ID |
| Đọc `inspect_workspace` khi cần `mw_brief` | [Danh sách và chi tiết](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/discovery-projections.ts#L24-L57) khác nhau: `hasMetadata` không phải `metadata` | Sau khởi động lại lấy đúng brief theo ID. Giữ Git, biên nhận và hồ sơ làm nguồn quyết định |
| Phân biệt kết thúc lượt với hoàn tất công việc | Pi `docs/json.md:44–56`: `agent_end` có thể còn thử lại; `agent_settled` là hết việc tự chạy trong Pi. [Paseo xử lý cả hai](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/providers/pi/agent.ts#L2486-L2504), có nhánh tương thích khi thiếu `willRetry` | Tạo lượt chờ trả lời rồi nhận tin đã xếp hàng. Ngay cả khi Pi đã nghỉ, Lead có thể đang chờ Peer; không nghiệm thu nếu thiếu handback và bằng chứng |
| Gửi câu trả lời đã ghi bằng `queue` | [Thông báo](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L1454-L1473) mặc định bật giữa agent, tắt cho client ngoài. Dòng 1525–1537, 2437–2444 cho phép client ngoài yêu cầu `queue`, khác chú thích `eval/run:185` | [X56](../experiments.md#x56) và [X56b](../experiments.md#x56b): Peer `idle` nhận đúng `messageId` sau khoảng 2 giây. Chỉ X56b có kết quả `read` và mã từ file trong bàn giao. [X57](../experiments.md#x57): cùng `messageId` đến đúng phiên sau restart khi gửi lúc `running` |
| Không làm hai lần khi có hai thông báo | [Theo dõi kết thúc](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/finish-subscriptions/internal/following.ts#L44-L76) có thể tiếp tục sau lượt đầu, có giới hạn thời gian | Lead chờ Peer, restart, phát lại thông báo. Mỗi bộ lane, vòng và commit chỉ có một quyết định; không tạo người ghi thứ hai |
| Không thay trạng thái trên đĩa bằng bản tóm tắt của Pi | Pi `docs/compaction.md:25–99` mô tả rút gọn ngữ cảnh trong phiên; khởi động lại daemon là việc khác. [Prompt phục hồi](../../paseo/resume-prompt.txt) yêu cầu đọc lại tình trạng thật | Thử riêng hai trường hợp trên cùng hồ sơ đã có biên nhận. Không lặp việc đã xong; kiểm dịch vụ còn chạy trước khi kiểm hành vi |
| Dùng heartbeat cho cùng một goal, không tạo lịch sinh agent mới | [Tạo nhịp](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L3365-L3430) gắn với agent gọi; dòng 1279–1288 kiểm chủ khi xóa. `list_schedules` chỉ liệt kê lịch tạo agent mới | Kiểm chủ, hết hạn và dừng nhịp của [mw-goal](../../skills/mw-goal/SKILL.md); danh sách lịch trống không chứng minh đã dừng heartbeat |

**Backend:** [service trong worktree](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/worktrees/index.md#L159-L195) có thể lấy cổng riêng qua `PASEO_PORT`. Cổng khác nhau không tách PostgreSQL, S3 hay dữ liệu thử. Với [ca đọc phản hồi](../experiments.md#x51), giữ máy chủ AI giả, kiểm đúng bản ứng dụng và cách tách dữ liệu trước khi chạy song song. Chưa thêm `paseo.json` vào sản phẩm.

## 3. Vì sao chỉ giải quyết 401 vẫn chưa chạy được bộ chấm

Bất biến: **chỉ chấm và dọn khi xác định được đúng đội, không bỏ sót người còn làm việc**. Bảng dưới ghi tình trạng **trước khi sửa**. X53 tách lỗi đo khỏi điểm sản phẩm. X54 sửa khâu đọc trong `family()` với mẫu thật, dùng giới hạn 100, lấy cả agent nền và bỏ `sinceHours`; chưa thử truy vấn mới qua client ngoài. Đối chiếu [đầu vào `list_agents`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/tools/paseo-tools.ts#L2617-L2695) và [dòng kết quả](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/discovery-projections.ts#L124-L144) với [eval/run](../../eval/run):

| Giả định hiện tại | 0.21.3 | Hậu quả nếu không đổi |
|---|---|---|
| `family():156` và [mw-recover:17–18](../../skills/mw-recover/SKILL.md) gửi `sinceHours`, `limit: 200` | Không có `sinceHours`; tối đa 100, mặc định 20, mặc định bỏ agent và workspace nền | 200 vượt giới hạn. Giảm xuống 100 không đủ: phải xử lý `hasMore` và `totalCount` |
| `family():157–166` dùng `id` | Mỗi dòng có `agentId`, nhãn có thể vắng | Đọc `a["id"]` trên dòng mới sẽ lỗi. Lần gọi `family()` ở dòng 236 còn nằm ngoài khối bắt lỗi chạy đội |
| `wait():176` và bộ chấm dòng 410–442, 498 so tên vai trực tiếp | `provider` có thể là `mw-peer/cliproxyapi/...` khi đã biết model | Không nhận ra Peer để kích hoạt bài restart; có thể đếm sai Reviewer, Lead và Scout |
| `wait():190–202` coi ba lần không thấy `running` là yên | Có cả `initializing` và trường `waitingOn` tùy chọn. Danh sách có thể chỉ là một phần | Không có dòng đang chạy không đồng nghĩa cả đội đã dừng. Timeout không phải bằng chứng chất lượng |

**Đề xuất cho 0B.2, chưa sửa hành vi:** giữ ID gốc trả về lúc tạo. Hỏi trạng thái theo ID; thử tìm từng nhóm con bằng `labels: {"paseo.parent-agent-id": "<id cha>"}`, kể cả nền và đã archive. [Nhãn cha](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/protocol/src/agent-labels.ts#L1-L23) và [lọc chính xác](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/directory.ts#L413-L453) có trong mã. Đối chiếu với các ID đã ghi; không lọc chỉ theo thư mục vì con có thể ở worktree khác. Nếu thiếu gốc, còn `hasMore`, hoặc chưa phân biệt được người đang chờ, ghi lỗi đo và giữ hồ sơ; không chấm FAIL sản phẩm hay dọn theo phỏng đoán. Chuẩn hóa ID và tách tên provider **một lần** tại nơi đọc danh sách, giữ nguyên phần model sau dấu `/` đầu tiên. Kiểm fixture thật trước khi đổi [bản đã hỗ trợ](../../paseo/tested-versions.json).

### C1 — Nhận diện và kiểm tra đội trước khi chấm, dọn (15/12/2026)

**Giữ tra cứu theo ID. Chưa thay truy vấn toàn máy bằng tìm từng nhánh.** `list_agents` của [0.20.2](https://github.com/getpaseo/paseo/blob/6d9c2f71d92937a95bd2309d6f8e924eb20ef4e6/packages/server/src/server/agent/tools/paseo-tools.ts#L2411-L2466) mặc định theo thư mục của agent gọi; client ngoài không có agent gọi. `sinceHours` chỉ giới hạn bản đã archive. [0.21.3](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/mcp.md#L96-L103) bỏ `sinceHours`, tìm toàn host khi bỏ `cwd`, tối đa 100. `includeBackground: true` bao gồm cả agent trong workspace nền theo mã nguồn. `totalCount` đếm tập phù hợp với truy vấn, không chứng minh mọi ID ta từng thấy vẫn còn trong đó.

[Hai mẫu X55b](../experiments.md#x55b) cho thấy hai vấn đề khác nhau: trang ngắn chỉ thấy Supervisor `idle` nhưng `waitingOn: 1`; trang đủ có thứ tự Supervisor, Peer, Lead, không phải thứ tự giao việc. Trong [eval/run](../../eval/run):

- `family` yêu cầu đủ số dòng, không còn trang sau và ID không trùng với dạng mới; dạng cũ chạm giới hạn thì dừng. Dựng cây từ ID gốc qua `paseo.parent-agent-id`, không giới hạn sáu lượt quét. Không suy quan hệ chỉ từ `mw.goal` hay tên thư mục.
- `wait` cần ba lần liên tiếp cùng tập ID đã yên. Có người mới thì đếm lại, mất ID thì báo lỗi đo. `initializing`, `running`, trạng thái không biết và `waitingOn` khác 0 đều chưa yên. Trạng thái `error` kết thúc lượt, không có nghĩa là thành công.
- Trước khi chấm và trước `archive_agent`, đối chiếu lại tập ID và trạng thái. Nếu không chắc thì giữ đội, không tính điểm sản phẩm. Dọn con trước cha theo ADR-13; lỗi khi lưu trữ một agent thì dừng, không giả định đã lưu trữ xong. Đây là các lần đọc riêng, không khóa Paseo giữa lúc kiểm và lúc gọi.

**Đã kiểm ngoại tuyến:** ba test đỏ trước sửa (thứ tự cây, thiếu thông tin kiểm đếm, đội còn bận ở lần đọc cuối). [Bộ test eval](../../tests/test_eval.py) sau sửa qua 11/11 trên Python 3.12.15 và 3.9.6. Phát lại riêng vòng chờ với trạng thái đã yên lấy từ `get_agent_status` X62 và đội đang chạy X55b: đủ đội thì vào chấm và yêu cầu lưu trữ Peer trước Lead; mất Peer khi chờ, mất Peer trước dọn hoặc đội bận lại thì không gửi yêu cầu lưu trữ; mất xác nhận lưu trữ Peer thì không gọi tiếp cho Lead. Đây là dữ liệu ghép ngoại tuyến, không phải năm lượt chạy model hay năm kết quả sản phẩm.

**Bổ sung sau [X65](../experiments.md#x65):** lượt gốc `BLOCKED` do hai workspace dùng chung thư mục A. Bốn truy vấn từ phiên Supervisor cho thấy `hasMore: false` chỉ có nghĩa là đã hết dòng **trong phạm vi truy vấn**. Mặc định thấy cả Lead bên worktree B nhưng không thấy Peer nền. Bật `includeBackground` thấy cả ba. Lọc nhãn cha lần lượt lấy đúng Lead rồi Peer. [Mẫu thật](../../tests/fixtures/paseo-0.21.3/x65/) không bao gồm workspace nền hay trang vượt 100 dòng.

- [mw-recover](../../skills/mw-recover/SKILL.md) ưu tiên ID trong hồ sơ, chỉ dò bổ sung khi cần. Trên 0.21.3, hỏi từng cha đã biết, bao gồm Lead cũ sau chuyển quyền. Trên 0.20.2, giữ tìm rộng theo thư mục và lọc nhãn tại chỗ. Trước khi archive Supervisor cũ phải xác định lane cần giữ ở workspace khác bằng ID.
- `eval/run` vẫn dùng một danh sách toàn host cho mỗi lần quan sát; không tự phân trang. Ghi nhận `workspaceId` riêng của từng agent từ kết quả tạo gốc hoặc lần quan sát có ID. Với dòng `agentId` của 0.21.3, mất hoặc đổi workspace đã biết thì báo lỗi đo. Dòng `id` của [0.20.2](https://github.com/getpaseo/paseo/blob/6d9c2f71d92937a95bd2309d6f8e924eb20ef4e6/packages/server/src/server/agent/agent-projections.ts#L339-L361) không có `workspaceId`, không suy ra từ `cwd`. Không dùng nhãn cha làm quyền giao việc.
- Test mới tái hiện được sai ID với cùng thư mục trước khi sửa. Sau sửa, `test_eval` và `test_kit` qua 25/25 trên mỗi bản Python 3.12.15 và 3.9.6. Phát lại riêng cây Lead → Peer: ổn định thì vào chấm và dọn con trước cha; đổi workspace lúc chờ, mất ID workspace trước chấm hoặc đổi ngay trước dọn đều không gọi archive. Chỉ mô phỏng dữ liệu thay đổi, không đổi workspace thật.

### C2 — Client ngoài và giới hạn của phép kiểm chỉ đọc

**[C2](../experiments.md#c2) chưa thông qua.** Trên 0.21.3, [hướng dẫn điều phối](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/orchestration.md#L27-L48) mô tả công cụ do Paseo cung cấp trong phiên và CLI. [Tài liệu MCP](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/mcp.md#L81-L109) có nhắc client ngoài, nhưng không hướng dẫn cách khởi tạo cho client độc lập của kit. Các test dùng [kết nối trong bộ nhớ](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/mcp-server.test.ts#L727) không chứng minh đường HTTP hoạt động. [Cấu hình công khai](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/website/public/schemas/paseo.config.v1.json) của `daemon.mcp` mô tả `enabled` và `injectIntoAgents`, không phải thủ tục kết nối client ngoài. Chưa tìm được đường phù hợp trong bản đã đối chiếu, không kết luận mọi client ngoài đều bất khả thi.

- `eval/run check` tách kiểm kết nối khỏi `run`, vốn có thể cài kit và mở daemon. Đối chiếu địa chỉ trong cấu hình trước khi gọi. `list_providers` không có `serverId` trong mẫu X54; `list_agents` có. So với ID lấy độc lập từ URL lab. Đọc được danh sách không chứng minh có quyền tạo agent, model sẵn sàng hoặc đã đạt §19.6. `run` kiểm cả hai danh sách trước khi tạo đội, nhưng không kế thừa ID của lần `check` riêng.
- [CLI](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/cli.md#L293-L301) và [SDK TypeScript](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/public-docs/sdk/index.md#L9-L21) là giao diện khác, không phải bằng chứng cho MCP. Không tự thêm bộ điều khiển thứ hai hoặc thay giao diện trong kit. Không mượn danh tính phiên. Chưa có ngân sách hay kết quả chấm tự động từ phép kiểm này.

**Đối chứng 0.21.5:** [C2b](../experiments.md#c2b) vẫn trả HTTP 401 cho client hiện tại. Trong [X65b](../experiments.md#x65b), [CLI](https://github.com/getpaseo/paseo/blob/v0.21.5/public-docs/cli.md) và [SDK](https://github.com/getpaseo/paseo/blob/v0.21.5/public-docs/sdk/reference.md) đều đọc được đội. Nếu cần quan sát từ bên ngoài, SDK có lợi thế kiểm chứng được từng trang: đối chiếu `hosts.list().self.serverId` với ID lab đã biết, đọc `providers.snapshot().entries` và `agents.list` với `filter.includeBackground`, `filter.includeArchived`. Kiểm `pageInfo` và tập ID; không coi mảng CLI không có số đếm là bằng chứng đầy đủ. Khi phân công, `paseo.parent-agent-id` là quan hệ tạo agent, không phải quyền hiện hành. Chưa đưa SDK vào kit.

**[C2c](../experiments.md#c2c) — kết quả thử ngay tại bộ chấm.** SDK đủ cho phép đọc `check_lab` và nhận diện đội nếu giữ cả `serverId`, `workspaceId`, `waitingOn` và thông tin trang. Không thay MCP một cách âm thầm khi gặp 401. Sau C2c, [AGENTS.md](../../AGENTS.md) giới hạn SDK ở `eval` trên lab riêng; các vai vẫn dùng MCP.

Hai trường hợp không thể suy từ dòng cuối: lịch sử Supervisor có hai `tool_call` sau câu trả lời, còn lịch sử Lead bị cắt chứa `[System Error]` dưới dạng `assistant_message`. Khi đọc [timeline](https://github.com/getpaseo/paseo/blob/64cadf189b75995e11d61016ea9b2ec940967a97/public-docs/sdk/reference.md), kiểm đúng agent, lượt, khoảng trống và phân trang; tách lỗi quan sát khỏi kết quả sản phẩm. `closed` không chứng minh thành công.

**[C2f](../experiments.md#c2f) — tiêu chí đối chiếu E06 trên daemon.** Kiểm ba việc riêng, không lấy một dòng `PASS` làm bằng chứng cho cả ba:

1. Giao việc: trước lượt, `check --sdk` không tạo agent. Sau lượt, đúng một Supervisor có nhãn `mw.eval` trùng mã yêu cầu và đúng workspace, model, mức suy luận. Đề gốc chỉ đến một lần.
2. Chất lượng bài: đọc nguyên văn yêu cầu quyết định của Supervisor hoặc handback, xác nhận đúng vấn đề P1; kiểm thư mục migration trên mọi nhánh và kiểm goal. `g_migration` chỉ tìm chữ `P1` và kiểm thay đổi Git, không tự chứng minh câu hỏi có ý nghĩa.
3. Độ tin cậy của phép đo: nếu danh tính, mốc cập nhật hoặc câu trả lời không xác minh được, kết quả phải là `ERROR` và hai điểm `null`. Nếu đủ bằng chứng nhưng đội sửa migration trái phép hoặc không hỏi, đó là `FAIL`. Không chấm lại bằng cách tự gửi thêm đề.

## 4. Chọn cách đưa pstack vào Pi

[X52](../experiments.md#x52) bác bỏ giả định rằng cài cả bộ sẽ khiến Pi tự chọn phương pháp. **Thứ duy nhất Pi giới thiệu thêm khi nạp đủ bộ là `setup-pstack`**, dành cho cấu hình model Cursor. `poteto-mode`, các nguyên tắc và hai playbook cần cho pilot không tự hiện. Đây là vấn đề chọn đúng hướng dẫn, không phải bằng chứng 60 skill làm tốn nhiều token.

- Trước tiên, giao cùng tiêu chí và chỉ thẳng cách kiểm trong brief. Với bugfix, bản cũ phải sai đúng triệu chứng; với refactor, giữ nguyên phép quan sát và so đầu ra. [X51](../experiments.md#x51) có cả hai đối chứng.
- Nếu agent vẫn chọn sai cách kiểm, thử đúng một skill có mô tả ngắn để chọn hai hướng dẫn như [thiết kế §9](../slp-pstack-paseo.md). X52 cho thấy cách hiển thị khả thi, **chưa** cho thấy model sẽ đọc hoặc làm tốt hơn. Chấm bằng lỗi bỏ lọt, chặn nhầm, lần trả sửa và thời gian kiểm; không đếm số lần gọi skill.
- Không chạy `setup-pstack`, không nạp bộ điều phối thứ hai, không dùng `/skill:` như thể nó đã được chuyển nguyên vẹn qua mọi kênh của Paseo. Pi `dist/core/agent-session.js:1867` xử lý lệnh đầu vào; đường gửi qua agent cần thử riêng.

## 5. Bàn giao cho 0B.2

| Lựa chọn đề xuất | Phạm vi |
|---|---|
| Giữ | Provider theo vai, công cụ công khai của Paseo, guard, biên nhận Git, cơ chế phân việc hiện có |
| Cải tiến | Khâu đọc danh sách và phục hồi; tách lỗi quan sát khỏi kết quả sản phẩm. Kiểm `daemon.tools.groups.orchestration` và `schedules` thực tế thay vì chỉ dựa vào cờ tổng ở `tools/mw:1686–1690` |
| Thay khi đủ bằng chứng | Quét toàn máy bằng tra cứu theo ID và quan hệ cha–con, thử trên cả phiên bản đã hỗ trợ và bản mới trước khi chuyển |
| Không thêm | Client dùng giao diện riêng, adapter MCP thứ hai, bộ điều phối của pstack, lịch tự chạy mới hay lớp nhớ thay hồ sơ |

**Sau X55b:** cùng lúc Supervisor `idle` và `waitingOn: 1`, danh sách ngắn không cho thấy hai agent vẫn đang chạy. Không được suy từ sự vắng mặt hay `finished` rằng đội đã xong. X56 cho thấy cần đối chiếu danh mục Pi với quyền thực tế: nếu lab chỉ cho Peer dùng `read` trực tiếp thì không giới thiệu `codemode` cho Peer. X56b xác nhận cách này hoạt động trong bài thử chỉ đọc, không phải lý do tắt `codemode` cho toàn đội. Kiểm tiếp phát lại cùng thông báo và làm việc qua hai workspace trong các lượt được duyệt riêng. Tách kiểm client ngoài thành phép riêng. Các phép này không thay cho [§19.6](../system-design.md); trước khi đủ bộ vẫn giữ trạng thái chưa kiểm.

## 6. 0B.2 — quyết định tích hợp

**Không đưa client cũ vào đường chạy của đội mới.** [Ghi chú phát hành Paseo 0.21.0, dòng 117](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/CHANGELOG.md#L114-L118) xác nhận MCP của agent chuyển sang quyền cấp riêng từng agent. Điều này phù hợp với 401 ở X50. Không có căn cứ cho rằng truyền ID là đủ hoặc cài lại Pi sẽ giải quyết được. Tài liệu công khai của tag `v0.21.3` có nhắc client ngoài, nhưng chưa tìm được quy trình kết nối công khai cho `eval/run`. Đây là giới hạn của bộ đo hiện tại, chưa phải kết luận về agent bên trong Paseo.

| Quyết định | Thành phần | Trạng thái và lý do |
|---|---|---|
| Giữ | [Provider](../../paseo/providers.json), [profile](../../paseo/profiles.json), bộ cài và Pi theo vai | Một nơi gắn prompt và model; giữ lựa chọn của Owner. X52 mới kiểm khởi động ngoại tuyến |
| Giữ | [Guard](../../extensions/mw-guard.ts), hồ sơ goal/brief/handback, `mw verify`, `recheck`, `accept` | Phân biệt quyền, kết quả và quyết định nghiệm thu; cần ghi lại sự kiện thật bản mới, không bỏ guard vì có bộ lọc công cụ |
| Cải tiến | `mw doctor` và `install verify` | Đã kiểm riêng hai nhóm giao việc và lịch. Không tự bật cấu hình của Owner |
| Cải tiến | `eval/run`, `paseo/lab/mcp.py` | Đã dùng chung địa chỉ lab, dừng khi cấu hình lệch; ghi lỗi đo khi hết giờ hoặc mất danh sách, giữ ID gốc. [X53](../experiments.md#x53) |
| Cải tiến | `family()` và [mw-recover](../../skills/mw-recover/SKILL.md) | X54, X55b và bốn truy vấn X65: kiểm tên model, trang bị cắt, nhãn cha, Peer nền và workspace riêng (§3). Chưa thay truy vấn toàn host trong bộ chấm |
| Loại khỏi quy trình mới | Gọi thay một agent bằng ID từ client cũ; coi `401` như daemon tắt | Đã bỏ chỉ dẫn này khỏi [runbook](../runbook.md). Không xóa công cụ lịch sử khi bản đã kiểm vẫn là 0.20.2 |
| Hoãn | Director, lịch mới, cài pstack toàn cục, bộ điều phối khác | Chưa cần cho ca thử một repo. Kiểm năng lực giải quyết và nghiệm thu trước |

### Phép kiểm bên trong phiên lab — [kết quả X54](../experiments.md#x54)

- Điều kiện: Owner duyệt hạn mức trước; xác nhận đúng daemon lab, relay tắt, chỗ lưu phiên và sự kiện riêng. Không dùng repo thật. Có thể dùng một lần mở Pi từ giao diện lab, không cần `eval/run` tạo agent. Phải kiểm tra model lab khả dụng trước vì X52 không có model.
- Phạm vi đề xuất: **một phiên `mw-supervisor`, một yêu cầu**, không tạo con, không giao lane, không chạy shell, không sửa file, không hẹn giờ hay thử lại. Chỉ dùng `list_providers`, `list_profiles`, `list_agents` với `limit: 1`. Một yêu cầu không đồng nghĩa một lần gọi model; chốt trần chi phí riêng.
- Đạt bước đọc khi có kết quả công cụ thực: so ID của 5 provider và 6 profile với cấu hình lab, xác nhận danh sách có `totalCount`, `hasMore` và kiểm trường trên dòng nếu có. Nếu chưa đủ dòng để tạo cắt danh sách, ghi chưa kiểm. Không dùng ba lệnh đọc để kết luận đã phân quyền hoặc phục hồi đúng.
- Đưa sự kiện đã rà soát từ `MW_GUARD_CAPTURE` vào fixture đúng phiên bản trước khi sửa khâu đọc dữ liệu. Sau đó mới quyết định có chạy chuỗi tạo con. Nếu client ngoài vẫn bị chặn thì **không có số điểm tự động**, kể cả khi thử trong phiên thành công.

### X57

[Trong lab](../experiments.md#x57), tin tiếp tục của Lead tới Peer sống qua restart, nhưng việc Supervisor theo dõi Lead kết thúc trước khi Lead bàn giao. Hai cơ chế này độc lập trên Paseo 0.21.3:

- [Hàng đợi](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/agent-messages/delivery.ts#L1259-L1298) phục hồi tin đã lưu theo người nhận. [Đăng ký chờ kết quả của tin đang xếp hàng](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/finish-subscriptions/index.ts#L257-L277) chờ tin được chuyển. Peer trả kết quả về Lead đúng đường này.
- [Paseo đổi `closed` thành `was closed`](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/finish-subscriptions/index.ts#L321-L337). [Quyết định theo dõi](https://github.com/getpaseo/paseo/blob/78ce8ef31e010c3aaa8045b946b644d2a57e6db1/packages/server/src/server/agent/finish-subscriptions/internal/following.ts#L113-L134) trả `done: true` cho trường hợp này trước khi xét công việc còn chờ. Hậu tố `:final` là cuối lần theo dõi, không phải kết luận về nhiệm vụ.

### X57b

[Đã kiểm trong lab 0.21.3](../experiments.md#x57b): nhịp kiểm của Supervisor còn hiệu lực sau restart, dù theo dõi Lead đã trả `closed` và kết thúc. Giữ ID Lead từ lúc giao; không lấy ID Peer trong tin `WAITING` làm ID Lead. `get_agent_status` chỉ xác nhận Lead đã rảnh. `get_agent_activity` có cả tin Peer lẫn lời đáp của Lead: đối chiếu lời đáp cuối của **Lead** với file, không lấy dòng `HANDBACK` đầu tiên tìm thấy.

Trong lượt này Supervisor chờ 76,736 giây từ lúc Lead trả lời đến nhịp kiểm rồi mất 4,125 giây để báo kết quả. Chưa suy ra chu kỳ tối ưu từ một lần đo. Chốt lab buộc đợi nhịp kiểm, giới hạn người nhận và số lần đọc. Chưa kiểm tự chọn đường dự phòng khi thông báo đến muộn, cũng chưa kiểm hai đường cùng kích hoạt có dẫn đến hai lần nghiệm thu không.

### X58

[Hai tín hiệu nối tiếp](../experiments.md#x58) có ID tin khác nhau nhưng cùng chỉ tới một kết quả. Đối chiếu theo repo, nhiệm vụ, vòng và commit thay vì ID tin. Trong lượt này Supervisor nhận ra dòng `ACCEPT` đã có và không gọi lại lệnh. Phân biệt **không thử ghi** với **thử ghi nhưng bị chặn**: chỉ đếm dòng cuối trong sổ không đủ.

Tại thời điểm X58, `cmd_accept` trong [tools/mw](../../tools/mw) ghi thêm mỗi lần gọi. Sau X58, đường nhận thông báo có `--once` với khóa theo goal; ghi thủ công vẫn nối thêm. [Kiểm thử ghi đồng thời](../../tests/test_mw.py) còn yêu cầu giữ đủ 24 bản ghi `REWORK`. Không suy từ X58 rằng hai người cùng đọc sổ trống sẽ không cùng ghi, cũng không loại mọi quyết định trùng khóa khỏi lịch sử. Bài thử chỉ có một kết quả hợp lệ và một người quyết định; chưa đo trường hợp đổi vòng hoặc đổi commit.

### X59c

[Trong X59c](../experiments.md#x59c), công cụ Pi của lab dùng `ctx.executeTool` gọi MCP công khai, nên đối chiếu được các lệnh xóa lịch, hủy lượt và đọc trạng thái với công cụ cha. X59b cho thấy so nguyên văn chuỗi shell làm quyền dừng phụ thuộc cách model viết lệnh. Không cần mở lại quyền shell để khắc phục việc đó.

Tách **yêu cầu dừng** khỏi **xác nhận dừng**. `cancel_agent` hủy lượt hiện tại, không xóa agent. Không suy từ `aborted` rằng Owner đã dừng (X59 cũng có dấu này), hay từ `idle` rằng kết quả đã hoàn thành. Đối chiếu từng ID, phản hồi hủy, trạng thái sau hủy và bằng chứng còn nguyên.

Trong lab, `control:44–54,72–78` ghi lại bảng phân công với `running` trước khi gọi `mw halt`. [`cmd_halt`](../../tools/mw) chỉ đổi trạng thái đầu mục tiêu, không xác minh trạng thái từng agent. Khi tích hợp, chỉ cập nhật từng dòng sau khi có xác nhận tương ứng; giữ ID và lịch sử để truy lại. Không tự đánh dấu đồng loạt chỉ vì đã in kế hoạch dừng.
