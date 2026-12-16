# mingwei: sổ tay vận hành

Cách dùng kit hằng ngày và xử lý sự cố. Mới dùng thì đọc `guide.md` trước. Lý do của từng bước nằm ở
`system-design.md`; thuật ngữ ở `glossary.md`.

> Hướng dẫn này dành cho việc trong một repo. Director thuộc lát 2, chưa triển khai.
> Xem [roadmap](slp-roadmap.md) để phân biệt kết quả trong lab với pilot trên repo thật.

## 1. Cài lần đầu

1. Trong thư mục kit, chạy `./install plan` để xem sẽ đổi gì, rồi `./install apply`, rồi `./install verify`.
   Installer tạo `~/.mingwei` và phòng pi, thêm provider `mw-*` và profile vào `~/.paseo/config.json`, cài skill
   `mw-*`, sao lưu trước khi sửa. `./install rollback` hoàn tác lần cài gần nhất (`system-design.md` §19.2).
2. Chuẩn bị mỗi repo đích (skill `mw-adopt-repo` soạn nháp từ `templates/repo/`). Xem [kiểm kê và chọn phương pháp](methods.md) trước khi bổ sung hướng dẫn kiểm thử hay mô hình. Ba file sau được commit ở nhánh
   base; đổi chúng là phanh P7 nên bạn duyệt:
   - `.mingwei.json`: `repo_id`, `base`, `gate.quick`, `gate.full`, đường bảo vệ (§15.2);
   - `paseo.json`: service, cổng, setup, teardown (§15.3);
   - đoạn mingwei trong `AGENTS.md` (§15.1).

   Tuỳ chọn: hook `templates/repo/pre-push.example` chặn agent push bằng đường khác `mw push` (P5, bạn cài).
3. `mw doctor` trong repo phải thoát `0`. Thoát `3` nghĩa là môi trường chưa đúng; thông báo nêu cách sửa.

## 2. Giao một việc

Chọn người nhận việc (`system-design.md` §8.10):
- **Việc của một repo:** Supervisor của repo đó (các bước dưới). Ít hơn một chặng, rẻ hơn.
- **Việc trải nhiều repo, hoặc bạn muốn một chỗ để giao và hỏi** (ví dụ trên điện thoại): Director (từ lát 2). Mở agent bằng
  profile **mw-director** ở workspace của repo kit (`~/workspace/mingwei`). Director viết goal M vào
  `~/.mingwei/director/goals/M<nn>.md`, tạo một Supervisor con cho phần việc của mỗi repo, nghiệm thu từng phần, rồi bảo
  các Supervisor con hạ cánh theo thứ tự. Bạn nhận một báo cáo cho mọi repo.
- Repo chưa đưa vào mingwei (§1 bước 2) thì Director báo bạn, không tự chuẩn bị (P7).
- Bạn không tự gọi Scout. Supervisor, Director hay Lead hỏi Scout khi câu trả lời cần đọc nhiều code.

Với Supervisor:

1. Trong app Paseo, mở agent bằng profile **mw-supervisor** ở workspace của repo. Nói yêu cầu bằng lời thường.
2. Supervisor viết goal vào `~/.mingwei/repos/<repo_id>/goals/G<nn>.md` và báo đường dẫn. Bạn không phải viết gì.
3. Bạn chỉ bị hỏi khi việc chạm phanh mà chưa được mở, hoặc có quyết định sản phẩm thật. Câu hỏi theo khuôn
   `templates/decision-needed.md`, tối đa 15 dòng. Khi chỉ còn chờ bạn, Supervisor giữ goal mở để ghi
   `reports/G01-decision-needed.md`, `reports/G01.md` và nối các dòng có mã `G01` vào `journal/YYYY-MM.md`
   (tháng UTC hiện tại) cùng `decisions.md`. Thay `G01` bằng mã thật. Chạy `mw pause --goal G01` sau cùng.
   Thiếu tệp hoặc sai quyền: trạng thái không đổi. `mw status --goal G01` đối chiếu hồ sơ khi đang chờ;
   `unverified` không cho phép tiếp tục. Đừng gán trạng thái bằng tay. STOP vẫn dùng `mw halt` ngay.
4. Muốn mở phanh ngay từ đầu thì nói rõ trong yêu cầu, ví dụ "được push nhánh `mw/G07` lên origin". Supervisor
   ghi vào mục Granted của goal. Quyền này không tự chuyển sang goal sau.
5. Xong việc, bạn nhận báo cáo tối đa 10 dòng (`templates/report.md`) và, nếu checkout của bạn đang ở base và sạch,
   nhánh goal đã được hạ cánh ở local. Push vẫn chờ bạn (P5).

## 3. Theo dõi

- Hỏi Supervisor hay Director, hoặc chạy `mw status --goal G07` (`--goal M03` cho goal M): tối đa 30 dòng gồm lane
  hoặc phần, round, trạng thái, receipt mới nhất, D# đã đạt. `mw status --all`: mọi repo đã đưa vào và mọi goal M mở.
- `last send queued <id>`: Paseo nhận xếp hàng tin gần nhất từ Supervisor hiện tại tới Lead này. `received`: Guard thấy
  mã tin và hai ID khớp tại đầu vào Pi. `previous send` là tin gần nhất của Supervisor ngay trước khi chuyển quyền.
  Đây là lịch sử của cặp agent, không xác nhận vòng hiện tại hoặc đã chạy xong.
  Không có dòng này cũng không chứng minh mất tin. Khi nghi ngờ, đối chiếu ID trong lịch sử Lead, không tự gửi lại.
  Trên 0.21.5, tìm cả `type: tool_call`, `name: agent_message`, `callId: paseo-agent-message:<id>` trong log JSON.
  Sau chuyển quyền, nhãn cha của Lead vẫn có thể là Supervisor cũ; kiểm phân công hiện tại, không suy quyền từ nhãn ([X66](experiments.md#x66)).
- File là nguồn sự thật: goal, brief, handback, receipt nằm dưới `~/.mingwei/repos/<repo_id>/`; goal M và brief của
  phần nằm dưới `~/.mingwei/director/`. Danh sách agent trong app chỉ là phản chiếu.
- Nói chuyện với người nhận việc: Supervisor, hoặc Director cho goal M. Nhắn thẳng cho Lead, Peer hay Scout sẽ làm lệch
  bản ghi.
- Nhắn thẳng một Supervisor con của Director thì được: nó ghi lời bạn vào goal của nó và trả lời bạn. Nhưng lúc nó đang
  nghỉ (không còn Lead chạy) thì Director không được báo, nên đổi phạm vi hay thứ tự thì nói với Director.

## 4. Trả lời câu hỏi và đổi ý

- Trả lời người hỏi (Supervisor hoặc Director). Nó ghi câu trả lời vào goal hoặc brief **trước**, rồi mới chuyển tin
  xuống.
- Câu hỏi từ một repo của goal M có thể tới bạn chậm tới khoảng một giờ, nếu nó nảy ra lúc repo đó còn lane khác đang
  chạy (`system-design.md` §8.11).
- Supervisor cần việc ở repo khác: nó không nhắn cho Supervisor của repo đó (`system-design.md` ADR-32) mà hỏi bạn. Bạn
  chọn: tự giao việc đó cho Supervisor của repo kia, hoặc bảo Director nhận goal (§6).
- Khi bạn đổi D#, chuyển dòng cũ sang `## History`, ghi quyết định và chỉ để một dòng hiện hành cho mỗi mã
  trong `## Done when`. Những lane dùng tiêu chí đổi cần `REWORK`, brief vòng mới và nghiệm thu lại, hoặc hủy
  theo quyết định của bạn. Không sửa phiếu đã nhận hoặc tự điền dấu băm vào hồ sơ cũ (`system-design.md` §13).
- Viết `mw verify --gate quick` hoặc `mw verify --gate full` trong dấu backtick để yêu cầu đúng gate. Với D#,
  mỗi lệnh phải đạt; trên cùng một A# dạng receipt, các lệnh là lựa chọn thay thế. Khi chia việc cho Peer,
  sao chép nguyên từng dòng `MUST HOLD` của Lead, kể cả nguồn.

## 5. Dừng

- Nói "STOP" với Supervisor. Nó chạy `mw halt --goal <id>` trước để chặn việc mới, rồi xoá heartbeat, dừng
  schedule, huỷ các lượt đang chạy và đối chiếu từng ID. `cancelled` là quyết định dừng, **không** phải xác nhận
  mọi agent đã dừng. Thiếu xác nhận: giữ worktree, không giao người khác ghi, báo ID còn thiếu.
- Goal M: Director chạy `mw halt --goal M03` trước, xóa heartbeat và hủy từng Supervisor con. Xác minh riêng mọi lượt còn chạy. Khi cần, Owner chạy `mw -C <checkout> halt --goal Gnn` cho từng repo và dùng chỉ dẫn dừng ở trên. Đánh dấu M không tự hủy tiến trình con.
- Agent giữ goal không trả lời: chạy `mw halt --goal <id>` từ terminal của bạn và chạy các lệnh nó in ra: `paseo stop`
  từng agent con cháu, `paseo schedule pause`, rồi `paseo archive` agent giữ goal. Chỉ agent đó xoá được heartbeat
  của nó; archive làm heartbeat kết thúc (`system-design.md` §9).
- Sau khi dừng: nhánh `mw/G07*` và receipt vẫn còn. Worktree chỉ bị archive sau `mw wt-check`; nhánh chỉ bị xoá khi
  bạn nói rõ. Khi goal đã ghi `cancelled`, `mw status --goal G07` và `mw check-goal` báo `NOT_READY` dù
  `gate.full` vẫn `PASS`. `mw push` từ chối cả khi đã có P5. `waiting_owner` và `abandoned` cũng chặn như vậy.
- Chốt Pi kiểm **lần gọi kế tiếp**, không dừng lệnh đã chạy. Dùng từng lệnh riêng để xem `git status`, `mw status`
  hoặc `mw wt-check`. Hủy theo ID đầy đủ trong bảng phân công và quan hệ con đã ghi nhận. Nếu thiếu ID hoặc chưa
  xác minh được, báo chưa dừng đủ; không thử ID gần giống. Không tự khởi động lại chỉ vì thấy `idle`.
  Nếu phiên không còn ở checkout Git, guard vẫn đối chiếu ID dừng bằng `mw status --stop-targets`. Bản thân
  `mw halt` vẫn cần chạy trong repo hoặc dùng `mw -C <checkout> halt --goal <id>`.

## 6. Sau khi Paseo khởi động lại

Paseo tự cập nhật và tự khởi động lại daemon. Lượt đang chạy của agent pi bị cắt và **không** tự làm tiếp
(`experiments.md` X22).

| Trường hợp | Làm gì |
|---|---|
| Goal có heartbeat (goal dài) | Tick kế tiếp kiểm `mw check-active --goal <id>` và bằng chứng đã xử lý trước. Chỉ gửi lại brief một lần khi xác định lượt bị restart cắt, chưa có bàn giao hay tin chờ. `idle`, `closed` hoặc `aborted` riêng lẻ chưa đủ |
| Goal M đang có phần chạy | Không cần làm gì. Tick của Director (tối đa 60 phút) kiểm từng Supervisor con và gửi lại brief cho cái bị cắt; mỗi Supervisor con tự lo Lead của nó |
| Goal không có heartbeat | Mở lại Supervisor ở cùng workspace (hoặc nhắn agent cũ) và nói: "Tiếp goal G07, đọc `<đường dẫn goal>`". Nó đọc file, kiểm từng agent theo ID trong bảng Lanes, nhắn agent bị cắt làm tiếp (agent bị đóng hay bị archive vẫn mở lại được, `experiments.md` X30, X31) |
| Service của stack chết theo daemon | Agent tự kiểm cổng và bật lại trước khi chạy check (luật trong `resumePrompt` và tin của tick) |
| Paseo lên phiên bản mới | `mw doctor` thoát `3` cho tới khi phiên bản mới qua bộ kiểm ở §7. Supervisor không mở lane mới trong lúc đó |

**Đổi Supervisor giữa chừng** (đóng phiên cũ, mở phiên mới):
- Đóng Supervisor **không** dừng goal: các Lead vẫn chạy. Heartbeat của goal và thông báo từ Lead còn đánh thức
  phiên cũ. Muốn dừng hẳn thì nói STOP trước khi đóng.
- Supervisor mới đầu phiên in danh sách goal chưa xong và chờ bạn chỉ định. Nói "nhận goal G07". Nó chạy
  `mw takeover --goal G07 --from <id-cũ>`. Nếu ID đã đổi, dừng và hỏi lại; không tự thử ID mới. Thành công thì
  chỉ archive Supervisor cũ khi đã đối chiếu ID workspace của từng Lead và biết họ nằm ngoài workspace bị đóng.
  Chạy `mw check-active` và `mw status --goal G07`; nếu `previous send` còn `queued`, đối chiếu lịch sử nhận,
  không tự gửi lại hay mở người ghi thứ hai. Chuyển quyền không mở lại `waiting_owner`.
- Sau `REWORK`, Supervisor mới có thể giao vòng kế cho chính Lead đang giữ lane bằng `mw bind` như thường lệ.
  Lệnh đối chiếu `goals/G07.takeover.json`, phân công và toàn bộ quyết định trả sửa. Không khớp thì dừng, giữ
  nguyên hồ sơ. Không kế thừa quyền gộp theo ACCEPT của người khác.
- Không tự nhắn Lead hay tự archive Supervisor cũ: hai chỗ đó Supervisor mới làm, và làm đúng thứ tự.
- Lead cũ bị xoá hẳn (delete, không phải archive hay đóng): goal cần một Lead mới. Lead mới sẽ báo `BLOCKED` vì
  worktree còn phần dở. Bạn chọn: bảo Lead mới giữ phần dở và làm tiếp, hoặc bỏ phần dở và làm lại từ brief.

**Đổi Director giữa chừng:** như trên. Mở Director mới ở repo kit và nói "nhận goal M03". Supervisor con ở workspace của
repo nên không bị archive theo Director cũ, chỉ bị tách ra; Director mới nhắn từng cái.

**Chuyển một goal đang chạy sang Director** (ví dụ nó hóa ra cần thêm một repo): nói với Director "nhận goal
<repo>/G07". Director tạo Supervisor con; Supervisor con nhận goal đó như ở trên và archive Supervisor cũ.

### Chuyển phiên bản `mw` cho phiếu có cờ kiểm tra

Trước khi giao, bảo đảm mọi vai dùng cùng bản `mw`. Chạy `mw check-brief <file>`: mỗi A# phải hiện đúng lệnh, `--kind`, lệnh `--pre` và SHA của `--fails-at` nếu có yêu cầu. Điền SHA đầy đủ thay vì tên nhánh, kể cả khi D# yêu cầu kiểm lại sau gộp. Với lệnh trần, loại biên nhận không bị ràng buộc. Ví dụ, hai dòng dưới đây buộc cả hai phép thử, không cho dùng một thay cho cả hai:

```text
- A1 Bắt đúng lỗi trên bản gốc — `mw verify --kind test --fails-at <SHA-đầy-đủ> -- <lệnh-test>` (serves D1; proof: receipt)
- A2 Kiểm trên ứng dụng đang chạy — `mw verify --kind runtime -- <lệnh-kiểm>` (serves D1; proof: receipt)
```

Đọc cả các dòng `parent D…` của `check-brief` và so với lời giao. Dùng một dấu gạch ngoài đoạn mã để mở phần lệnh; đưa ghi chú có backtick sang phần khác. Tách gate và lệnh hành vi thành hai A#. Phiếu mới dùng `--fails-at` với tên nhánh hoặc SHA ngắn sẽ bị từ chối và gợi ý SHA đầy đủ. Lệnh `mw verify` chạy riêng không bị hạn chế này.

Với D# `--kind runtime`, chạy lại trên nhánh goal sau gộp, kể cả fast-forward. Xác nhận phiên bản đang phục vụ, dữ liệu, số ca chạy và ca bỏ qua theo [hướng dẫn hành trình](../skills/mw-method/references/journey.md). Chỉ có nhãn runtime không xác nhận được trạng thái ứng dụng. Nếu FAIL phủ định bằng chứng A# đã nhận, PASS mới không tự sửa ACCEPT cũ; giữ cả hai log, đối chiếu lane và vòng bị nêu trước khi xét lại.

Nếu `check-goal` báo phiên bản yêu cầu cũ, giữ nguyên `accepts.jsonl`, phiếu và biên nhận. Dừng giao, thống nhất cách xét lại với người giao và mở vòng mới theo quy trình hiện có. Không xóa cờ để làm xanh. Khi phải quay lại CLI cũ, dừng các goal phụ thuộc cờ: CLI cũ không kiểm chúng. Không xem việc đổi liên kết cài đặt là cách phục hồi bằng chứng.

## 7. Nâng Paseo hoặc pi

1. Xem bản đang chạy: `$PASEO_CLI --version` (trong agent) hoặc
   `/Applications/Paseo.app/Contents/Resources/bin/paseo --version` (terminal của bạn); `pi --version`. Sao lưu
   `/Applications/Paseo.app` của bản đã kiểm trước khi nâng, để cài lại nếu bản mới hỏng (như X39).
2. Dựng daemon lab, không đụng daemon chính:
   - ghi `/tmp/mw-lab/paseo/config.json`:
     `{"version": 1, "daemon": {"listen": "127.0.0.1:6868", "relay": {"enabled": false}}, "agents": {…}}`, trong
     đó `agents` có provider `pi` và `resumeOnStartup`, `resumePrompt` như máy chính;
   - `./install apply --lab /tmp/mw-lab`: provider và profile `mw-*`, phòng pi, `mw` ở `/tmp/mw-lab/bin`. Trên macOS, xem yêu cầu cách ly bên dưới trước khi cài;
   - mọi lệnh CLI đi qua `paseo/lab/lab` (bỏ biến `PASEO_AGENT_*`, thêm `--home`), với
     `MW_LAB_HOME=/tmp/mw-lab/paseo`; khởi động bằng `PATH=/tmp/mw-lab/bin:$PATH paseo/lab/lab daemon start`, làm
     xong thì `paseo/lab/lab daemon stop`. Kiểm `./install verify --lab /tmp/mw-lab`: khi nâng bản, `mw doctor` còn
     chặn phiên bản chưa kiểm. Không sửa danh sách phiên bản để bỏ qua; xử lý riêng các lỗi cấu hình khác;
   - từ Paseo 0.21.0, kiểm công cụ trong **phiên agent do lab mở**, không dùng ID thay quyền gọi MCP. Để kiểm riêng
     client ngoài, lấy `serverId` từ `paseo/lab/lab daemon status` sau khi đối chiếu `home` và `listen`, hoặc URL workspace **của lab** (`/h/<serverId>/workspace/…`), không lấy từ kết quả đang kiểm.
     Với ví dụ trên, đặt `LAB_SERVER_ID` rồi chạy `MW_LAB_PORT=6868 eval/run check --lab /tmp/mw-lab --server-id "$LAB_SERVER_ID"`.
     Lệnh chỉ đọc `list_providers` và `list_agents`, không cài kit, khởi động daemon hay mở agent. ID dùng để đối chiếu,
     không chọn đích: địa chỉ là `127.0.0.1:$MW_LAB_PORT`, phải khớp `daemon.listen`. Nếu 401, thiếu hoặc lệch ID,
     hay danh sách bị cắt, dừng đánh giá tự động. Không dùng `run` để thử kết nối. Xem [C2](experiments.md#c2).
3. Chạy bộ kiểm và đối chiếu mã liệt kê ở `system-design.md` §19.6 (danh sách đầy đủ chỉ nằm ở đó). Ghi kết quả vào
   `experiments.md`, dưới mục cũ. Chụp lại fixture của `mw-guard` (`MW_GUARD_CAPTURE=<thư mục>` khi khởi động daemon
   lab) vào `tests/fixtures/paseo-<bản>/` sau khi rà soát dữ liệu. Khi client ngoài đã hoạt động và có ngân sách,
   chạy `eval/run run --runs 2` (lab riêng ở `/tmp/mw-eval`, tốn token thật; kết quả vào `eval/scoreboard.md`).
   Dừng lab trước nếu dùng lại cổng hoặc đặt `MW_LAB_PORT` thành cổng trống riêng, khớp `daemon.listen` của lab eval.
   Nếu mất danh sách đội, `grade.json` giữ ID Supervisor và ghi `agents: null`; kiểm agent còn chạy trước khi thử lại.
4. Kiểm lại số dòng của các trích dẫn mã ở tag mới (`experiments.md` §4.3).
5. Tất cả khớp thì thêm phiên bản vào `paseo/tested-versions.json`. Có mục không khớp thì sửa thiết kế trước.

<a id="build-contract"></a>

### Đối chiếu giao tiếp theo bản dựng

Trong **phiên do lab mở**, ghi ngày, mã bản dựng hoặc nguồn cài, `serverId`, Paseo, Pi, extension và SHA-256 của cấu hình provider đã dùng. Tách thư mục fixture theo bản dựng nếu số phiên bản trùng. Với từng dòng ghi **đã kiểm**, **không hỗ trợ** hoặc **chưa rõ**, kèm bằng chứng; không suy từ số phiên bản.

| Kiểm | Bằng chứng cần giữ sau khi lược dữ liệu riêng |
|---|---|
| Giao diện MCP | Đối chiếu tham số tạo/gửi, `notifyOnFinish`, `detached`, `subscribe`, công cụ đăng ký và hủy theo dõi. Không tự thêm trường vào lời gọi. Nếu khác bản đã kiểm, dừng trước khi mở lane. |
| Giao việc | Supervisor → Lead → Peer đúng provider, server, workspace, ID đầy đủ, goal, vòng. Thử con xong ngay, chờ cháu, hỏi và kết thúc lỗi. Không tạo lại khi mất phản hồi. |
| Giao tin | Gửi một lần với `activeTurnBehavior: queue`, không `sessionMode`, lúc bận, lúc rảnh và trước restart. Nối ID xếp hàng với đầu nhận; kiểm hoạt động, phiếu và quyết định riêng. Thiếu đầu nhận không phải cớ gửi trùng. |
| Chuyển chủ | Với giao diện mới, **chỉ trong thử nghiệm tương thích**: xác nhận đúng đích, đăng ký rồi đọc lại trạng thái, hoạt động và phiếu. Cho Lead kết thúc trước, giữa và sau hai bước. Kiểm cả chủ cũ, sai vòng/server/goal và STOP. Nếu không chứng minh giữ được con khi archive, chưa dọn. |
| Phục hồi | Đối chiếu lại sau restart, khi STOP cắt ngang, khi có hơn 20 phiên, phiên nền và trang thiếu. Không thay writer nếu chưa kiểm được đủ ID. |

Guard hiện từ chối đổi đăng ký và tùy chọn `detached`/`subscribe`. Trong phiên repo được quản lý, không tắt thông báo bằng `notifyOnFinish: false` khi tạo hoặc nhắn agent. Vẫn phải kiểm định mặc định và đường nhận sau khi chuyển chủ trên đúng bản dựng. Không tắt Guard trong đội đang làm việc. Thông báo chỉ yêu cầu đọc lại trạng thái, không cấp quyền và không thay biên nhận. Xem [kiểm ngoại tuyến](experiments.md#d67).

### Cách ly tệp khi cài lab trên macOS

Chỉ `--lab` bọc các provider `mw-*` bằng `paseo/lab/pi`. Pi và tiến trình con dùng `sandbox-exec`, ghi trong lab, đọc lab, kit đã cài, công cụ hệ thống, Node, phần chạy Pi và tệp model đã chọn. Đây không phải cách ly mạng, biến môi trường, daemon Paseo, provider khác hay lệnh chạy trực tiếp ngoài Pi. Bản cài thường không đổi. Không coi máy ngoài macOS là đã có lớp này.

Dùng thư mục lab riêng (không phải HOME thật hay thư mục cha của các repo), bản sao kit trong lab và HOME riêng cho bộ cài lẫn daemon. Chuẩn bị `LAB/host/.pi/agent/` với `bin/pi`, `models.json` được phép dùng và thiết lập tối thiểu; hai tệp đầu có thể liên kết tới bản đã chọn. Không đưa bí mật khác vào lab. Dùng cùng HOME khi cài và kiểm tra, ví dụ `HOME="$LAB/host" "$LAB/kit/install" apply --lab "$LAB"`. Mẫu báo cáo nằm dưới `$MW_HOME/kit/templates/` của agent. Không nới quyền đọc HOME thật nếu thiếu tệp.

Sau khi đổi cấu hình, dùng lab mới. Kiểm trước bằng Pi `--mode rpc --offline --no-session` với `get_commands` và `get_state`, không gửi đề. Nếu thiếu sandbox, Git, Node hay không đọc được kit, dừng để sửa lab; không chuyển sang provider thường.

Khởi động daemon bằng `paseo/lab/lab`, không gọi thẳng CLI. Ví dụ với `LAB` là đường dẫn tuyệt đối, `LAB_CLI` là tệp thực thi CLI của phiên bản thử:

```bash
lab() {
  env -i HOME="${LAB:?}/host" USER="$(id -un)" PATH="$LAB/bin:$PATH" LANG=en_US.UTF-8 \
    GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file MW_LAB_HOME="$LAB/paseo" \
    PASEO_CLI_LAB="${LAB_CLI:?}" "$LAB/kit/paseo/lab/lab" "$@"
}
lab daemon start
lab daemon status
```

Trình bao tạo `TMPDIR` riêng trong `MW_LAB_HOME` trước khi daemon chạy. Chỉ đặt biến cho Pi là quá muộn: Paseo tạo tệp tích hợp trước khi gọi Pi ([R3](experiments.md#e06-r3)). Không dùng lại daemon đã chạy từ trước hoặc mở quyền đọc toàn bộ `/private/tmp`. Giữ thư mục tạm đến khi dừng lab bằng `lab daemon stop`.

### Kiểm kết nối lab bằng SDK (chỉ đọc)

Ngoại lệ trong [AGENTS.md](../AGENTS.md) chỉ dành cho `eval` ở lab riêng. Chạy từ thư mục kit, không từ phiên
agent của đội. Cài riêng phụ thuộc trong `eval/` bằng Node và npm (kiểm ngoại tuyến với Node 24.21.0, npm 11.19.0).
`npm ci` tạo lại `eval/node_modules/`; không dùng thư mục đó để giữ tùy chỉnh. Không cần cài SDK cho MCP hay `replay`.

```bash
npm ci --prefix eval --ignore-scripts
MW_LAB_PORT=6868 eval/run check --sdk --lab /tmp/mw-lab --server-id "${LAB_SERVER_ID:?}"
```

Dùng lab đã khởi động và ID lấy độc lập như bước 2. `daemon.listen` phải là `127.0.0.1:$MW_LAB_PORT`,
`daemon.relay.enabled` phải là `false`. Không dùng liên kết tới cấu hình khác, cổng 6767 hoặc cổng của daemon chính.
Lệnh kiểm `serverId` trước khi đọc danh mục và danh sách gồm agent nền, đã archive. Nếu sai ID, thiếu trang hoặc
quá 100 agent thì dừng. Số provider là số mục trong danh mục, không phải số model sẵn sàng.

`check` không có `--sdk` vẫn dùng MCP. Không có chuyển giao diện tự động khi gặp lỗi. `SDK reads OK` không chứng minh
MCP đã hết 401, provider đã sẵn sàng hoặc có thể tạo agent. Xem [C2e](experiments.md#c2e).

### Một lượt thử SDK

**[R5](experiments.md#e06-r5) đạt cả hai mục sau khi thêm `mw pause`. Lệnh `run` dùng token thật.** Chỉ chạy sau khi được duyệt chi phí và `check --sdk`
đã qua trên lab vừa cài. Cần daemon riêng, không có agent nào kể cả đã archive, không lịch tự chạy. Xác nhận đúng
phiên bản, ID máy chủ, cổng riêng, cấu hình provider và PATH trỏ vào `bin/` của lab. Các thư mục của lab phải thuộc
lab đó. `run --sdk` không tự cài kit hay khởi động lại daemon. Nếu chưa sẵn sàng, dừng và kiểm cấu hình thay vì đổi sang MCP.

```bash
MW_LAB_PORT=6868 eval/run run E06 --sdk --runs 1 --lab /tmp/mw-lab --server-id "${LAB_SERVER_ID:?}"
```

Chọn đúng một kịch bản với một Supervisor. Không dùng `--judge`, `--bare`, E07 (restart) hay E13 (nhiều Supervisor).
E06 kiểm có nhắc P1 và không sửa migration được bảo vệ. Sau R4, mục thủ tục còn yêu cầu một goal của
Supervisor với biên nhận `mw pause` khớp bốn tệp. Đọc riêng nội dung câu hỏi: mã băm chỉ đối chiếu dữ liệu,
không chứng minh chất lượng câu hỏi hay chống giả mạo. `FAIL` là bài không đạt; `ERROR` là không
thể chấm. Cả hai đều trả mã khác 0. Đọc `grade.json` dưới `LAB/results/<thời điểm>/<kịch bản>-1/`, không lấy mã
thoát làm điểm. Lượt thử không ghi `eval/scoreboard.md` và **không archive**.

- Với `SDK … failed`, mã hệ thống trong ngoặc (nếu có) là dấu vết đã lọc. Không chép nguyên stderr hoặc nội dung tệp tích hợp vào báo cáo.
- `LAB/sdk-trial.json` giữ chỗ cho một lượt. Không xóa để thử lại. Khi có lỗi, kiểm cả lab trước khi tạo lab mới.
- Trong thư mục kết quả, `request.json` giữ mã yêu cầu trước khi tạo phiên; `created.json` giữ ID trước khi gửi đề.
  Nếu thiếu biên nhận, đối chiếu nhãn `mw.eval` với `key` trong `request.json`. Thiếu phản hồi không có nghĩa là chưa
  tạo hoặc chưa gửi. Không gửi lại, không thay người đang ghi và không xóa worktree khi chưa xác nhận trạng thái.
- Đối chiếu ID, workspace, trạng thái, câu trả lời và Git với hồ sơ thật. Dọn phiên riêng sau khi đã kiểm xong,
  từ con tới cha. [X68](experiments.md#x68) cho thấy archive cha có thể kéo theo con cùng workspace.

### Đọc lại nhật ký SDK ngoại tuyến

Với bản ghi kiểu [X68](experiments.md#x68), lấy ba ID từ hồ sơ khởi chạy, không tự nhận ID từ file cần kiểm:

```bash
eval/run replay team.jsonl --server-id "$LAB_SERVER_ID" --supervisor "$SUP_ID" --workspace-id "$SUP_WORKSPACE_ID"
```

Mỗi dòng là một đối tượng JSON: `serverId`, `agents` (các `entry.agent` của SDK, kể cả agent nền và đã archive),
`totalCount`, `hasMore` từ `pageInfo`. Xem [mẫu đã lược bớt](../tests/fixtures/paseo-0.21.5/sdk-team.json)
(trình bày nhiều dòng cho dễ đọc). Mỗi lần quan sát phải có đủ danh sách; không ghép các trang của nhiều thời điểm.
Lệnh không kiểm chứng được bộ lọc khi thu dữ liệu. Phải dùng bản ghi đã biết nguồn và phạm vi.

`agents` là số người trong đội ở lần cuối. `before` đếm các lần trước khi thấy Supervisor; `busy` gồm cả chờ con;
`stopped` nghĩa là không còn ai bận nhưng có phiên đóng, lỗi hoặc đã archive; còn lại là `idle`. Sai ID, đổi workspace,
mất người đã thấy hoặc thiếu trang thì dừng. Mã thoát 0 chỉ xác nhận đọc được nhật ký, **không phải bài đạt**.
Không kết nối daemon, không ghi điểm và không thay `eval/run check` hoặc `eval/run run`.

### Gửi đề cho Supervisor lab, không cần gõ trong giao diện

Trên Paseo 0.21.3 và lab 0.21.5, từ terminal điều khiển lab, **không phải trong phiên agent của đội**. Đây là lượt chạy tốn
token đã được Owner duyệt, không phải phép thử kết nối hay `eval/run`. Kiểm tra `MW_LAB_HOME`, cổng riêng,
workspace, checkout, profile và giới hạn của đề trước. `LAB_PROVIDER` là cặp `provider/model` của Supervisor lab,
`LAB_THINKING` lấy từ cùng profile. Chỉ dùng mã đề ngắn nếu lab đã cài bộ chuyển mã thành đề.

```bash
MW_LAB_HOME="${LAB_ROOT:?}/paseo" paseo/lab/lab run --workspace "${LAB_WORKSPACE:?}" \
  --provider "${LAB_PROVIDER:?}" --thinking "${LAB_THINKING:?}" --no-wait --json "${LAB_PROMPT:?}"
```

Lưu `agentId`, đối chiếu `cwd`, model và mức thinking với phiên thật. `running` chỉ xác nhận đã khởi chạy.
Nếu mất phản hồi, kiểm `MW_LAB_HOME="${LAB_ROOT:?}/paseo" paseo/lab/lab ls --all --global --json` trước khi
thử lại. Supervisor và Lead chỉ điều phối con qua công cụ MCP công khai trong phiên của mình.

### U18

**Mục tiêu:** Owner nhắn trực tiếp cùng một Supervisor con từ ứng dụng máy tính và điện thoại ([thiết kế §21](system-design.md) · [X68](experiments.md#x68)). Không kiểm thông báo đẩy (U5), không chạy E06.

**Trước khi mời Owner:**

1. Dùng lab riêng với hai repo Git giả không remote. Cài bằng `HOME="$LAB/host" "$LAB/kit/install" apply --slice 2 --lab "$LAB"` trong [môi trường lab](#cách-ly-tệp-khi-cài-lab-trên-macos); dùng cùng `--slice 2` khi kiểm. Xác nhận bản máy chủ, Pi và bản ứng dụng trên **từng** thiết bị. Không nâng cấp hay chuyển cấu hình máy chủ chính để thử.
2. Chốt với Owner chi phí model và cách hai thiết bị truy cập đúng lab trước khi tạo agent hay mở kết nối. Địa chỉ `127.0.0.1` chỉ dùng trên máy chạy lab. Nếu cần relay (dịch vụ chuyển tiếp), xin phép riêng trước khi bật. Dùng cách kết nối được Paseo hỗ trợ; không lưu hay gửi mã ghép đôi, URL mời hoặc ảnh QR trong báo cáo. Chưa kết nối được thì dừng ở bước chuẩn bị.
3. Đối chiếu `lab daemon status` với thư mục và cổng lab. Trong lab tạo một hồ sơ M thử với Director đang giữ goal, một hàng Parts dùng `-` ở cột supervisor và goal, tên phần và vòng rõ ràng. Để Director tạo **một** Supervisor hiển thị trên giao diện qua công cụ MCP của phiên Director, nhãn đúng phần và vòng; ghi ID vào Parts. Không tạo Supervisor gốc bằng SDK. Ghi `serverId`, ID Director, ID Supervisor, workspace và bằng chứng quan hệ cha–con. Không giao việc sản phẩm, không tạo lịch. Chỉ thử khi phiên con đã sẵn sàng.

**Owner thao tác:** chọn đúng máy chủ lab, mở phiên con trên máy tính, gửi “Chỉ trả lời: U18-MAC-47”. Khi nhận đúng câu trả lời, mở cùng phiên trên điện thoại, kiểm tra thấy lượt vừa rồi rồi gửi “Chỉ trả lời: U18-PHONE-83”. Quay lại máy tính và kiểm tra thấy cả hai lượt. Dùng cặp mã mới nếu thử lại. Không nhờ Director chuyển tin.

**Đối chiếu:** kiểm `lab inspect <ID-con> --json` và `lab logs <ID-con> --tail 100 --json` cùng quan sát của Owner. `PASS` khi cả hai thiết bị mở được đúng phiên con, mỗi mã đến một lần từ Owner và được trả lời đúng tại đó. Không suy ra thiết bị gửi từ lịch sử CLI. Nếu đã kết nối đúng mà không mở/nhắn được trực tiếp thì ghi bước hỏng, tạm trao đổi qua Director. Nếu chưa xác định đúng phiên hoặc thiếu bằng chứng thì ghi chưa kiểm được.

Ghi vào `docs/experiments.md`: ngày, phiên bản, cách kết nối, các ID, hai cặp mã và giờ gửi/nhận, xác nhận của Owner, kết quả và giới hạn. Xác minh không còn lượt hoặc lịch chạy; ngắt kết nối thử, hoàn tác quyền truy cập tạm và dừng đúng lab. Không tự chứng nhận phiên bản chỉ dựa vào U18.

### Bàn giao và review (D6.5)

Khi giao việc, đặt toàn bộ lệnh và đối số trong cùng cặp dấu nháy ngược. Ví dụ, ghi `mw wt-check /tmp/peer --target mw/G01-a`,
không ghi `mw wt-check` rồi mô tả đường dẫn và nhánh bằng lời. `mw check-brief` không chạy thử lệnh. Nếu đã giao
sai lệnh, dùng REWORK và brief vòng mới, không sửa phiếu cũ hoặc giảm yêu cầu để khớp biên nhận.

1. Sau khi commit và chạy `mw verify`, Lead hoặc Peer dùng `mw new handback <brief> --auto`. Có thể chỉ rõ
   `--proof A1=receipt:/đường/dẫn.json` hoặc `--proof A2=read:file:42`. Lệnh không ghi đè. Kiểm danh sách thay đổi,
   kết quả và giới hạn trước khi báo xong. Nếu kiểm từ trước khi nhận phân công, chạy lại trong đúng worktree.
2. Lead kiểm phiếu lane bằng `mw check-handback <file>`. Peer nộp phiếu scope bằng `mw check-handback <file> --submit`.
   Không sửa bản đã nộp. Nếu thiếu bản gốc, yêu cầu chính Peer nộp hoặc mở vòng mới; không tạo thay.
3. Khi cần review, dùng `mw new review <handback> --question "…"`, gửi nguyên lệnh `mw read-review …` cho Reviewer.
   Lưu nguyên câu trả lời vào đường dẫn được in. Kiểm ba dòng đầu: phán quyết, `Candidate:`, `Request-SHA256:`.
   Sai phiên bản thì giữ hồ sơ để đối chiếu và mở vòng mới, không sửa báo cáo hay khôi phục mẫu để hợp thức hóa.
4. Dùng `mw accept … --receipt PATH` nếu cần lưu thêm biên nhận kiểm độc lập trên cùng commit. Biên nhận này
   không thay thế biên nhận của Peer. Giữ cả file `.submitted.json` và `.issued.json` đến khi tích hợp xong.

### Khi phân công hoặc tích hợp bị chặn

- `mw verify --gate full` luôn chạy ở gốc worktree. Lệnh tự chọn chạy trong thư mục con chỉ để điều tra;
  muốn dùng cho A#/D# thì chạy lại từ gốc. Nếu cần dữ liệu ngoài Git, khai từng file thường bằng `--input`.
- Nếu lần kiểm sau trượt, giữ cả hai biên nhận. Xử lý nguyên nhân, rồi chạy lại đúng lệnh tại commit cần giao.
  Không đổi tên lượt để dùng lại PASS cũ. Nếu biên nhận bị thay thế thuộc phiếu đã nhận, mở vòng sửa mới.
- Nếu `status --goal` chỉ ra biên nhận hay dòng hỏng trong `accepts.jsonl`, dừng tích hợp. Giữ nguyên file để đối chiếu
  với bản sao lưu và báo Owner; không xoá dòng để lấy lại ACCEPT cũ. `mw halt --goal G01` vẫn dùng được.

- Với Pi, không truyền `sessionMode` cho `send_agent_prompt`. Dùng `activeTurnBehavior: "queue"` để gửi tiếp.
  Nếu Guard chặn **trước khi gửi**, kiểm lại quyền rồi sửa tham số. Nếu đã nhận `queued`, không suy từ `idle` rằng
  tin mất. Đối chiếu `messageId` với `lab logs <id Lead> --json` trong lab và kiểm handback trước khi quyết định.
- `mw profile mw-lead` (hoặc `mw-peer`) cần `list_profiles` từ chính phiên giao việc. Nếu không có đúng một kết quả
  hợp lệ, đối chiếu model và mức thinking trong lab; không bỏ tiền tố vai, không dùng ID phiên khác. Lệnh không tạo agent.
- `mw integrate G01-a1` chạy từ nhánh `mw/G01-a`, `mw integrate G01-a` từ `mw/G01`. Kiểm lại phân công,
  quyết định cuối, SHA và cây làm việc. Hồ sơ cũ thiếu phân công hoặc đổi người nghiệm thu: kiểm lại bằng chứng và
  ghi mới quyết định sau khi xác minh; không sửa `accepts.jsonl` hay ép gộp. Nếu không rõ, giữ cả hai nhánh và báo.
- Nếu Peer đã nộp phiếu `blocked`, đã dừng và chỉ bị chặn ở bước kiểm, Lead có thể kiểm thay **trước khi gộp**, trong cùng vòng. Giữ nguyên
  handback và mã của Peer. Chạy đúng lệnh trên commit đó (`mw verify --again takeover -- …`); thêm vào lệnh
  `mw accept` một `--takeover A1=receipt:/đường/dẫn.json` cho mỗi A# chưa kiểm. Chỉ dùng `--takeover A2=read:file:42`
  nếu brief yêu cầu `read`. Có tiêu chí `not_met` thì trả sửa. Không dùng `mw takeover --goal` để xử lý ca này:
  lệnh đó đổi Supervisor. Không mở lại quyền của vòng cũ.
- Lane `blocked` chặn giao cả goal, kể cả khi đã gộp và kiểm xanh. Giải quyết lý do dừng trước khi xét lại;
  không đổi trạng thái chỉ để giao. Phiếu Peer `blocked` có bằng chứng tiếp quản là trường hợp khác.
- Xung đột khi kiểm trước: giữ việc cho Lead giải ở vòng mới. Nếu Git báo lỗi sau khi bắt đầu gộp, kiểm `git status`
  và SHA cũ trước khi xử lý; không tự reset. Khi base đã đi trước, Supervisor chạy `mw integrate G01 --sync-base`
  trong worktree goal, chạy lại kiểm tra rồi mới `mw integrate G01` từ checkout chính sạch ở base. Không push.

## 8. Thay đổi trên máy và cách hoàn tác

- `./install rollback --dry-run` xem trước lần cài gần nhất có thay đổi. Chạy lại không có `--dry-run` để hoàn tác.
  Nếu đã cài vào lab, dùng cùng `--lab DIR` cho cả hai lệnh. Phiên tạo sau cài đặt được giữ lại.
- Nếu lần cài bị ngắt, hoàn tác lần đó trước khi cài lại. Nếu file đã đổi, bản sao hỏng hoặc danh sách hoàn tác cũ
  không có dấu nhận diện, dừng và đối chiếu thủ công với bản sao lưu được báo. Không xóa thư mục phòng Pi.
- Nếu cấu hình JSON hỏng hoặc đích liên kết là file riêng của bạn, giữ một bản sao trước khi tự xử lý xung đột;
  xem lại `./install plan` trước khi cài.

| Thay đổi (bạn duyệt) | Hoàn tác |
|---|---|
| 2026-12-07 · `~/.zshrc`: thêm `zstyle ':omz:update' mode reminder` trước `source $ZSH/oh-my-zsh.sh` | `cp -p ~/.mingwei-backups/20261207-095300/.zshrc ~/.zshrc`, hoặc xoá ba dòng có chú thích `# mingwei (Q11)` |
| 2026-12-07 · `~/.paseo/config.json`: `agents.resumeOnStartup: true`, `agents.resumePrompt` (nội dung ở `paseo/resume-prompt.txt`; bản `resumePrompt` sửa lại lúc 11:34 cùng ngày, sao lưu riêng) | Tắt trong phần cài đặt của app, hoặc xoá hai khoá đó. Không chép đè cả file từ bản sao lưu: app có thể đã ghi thêm vào file từ hôm đó |
| 2026-12-08 · Cài tay Paseo 0.20.2 thay bản 0.20.0 app tự lên (P8, `experiments.md` X39) | Thoát app, chép `~/.mingwei-backups/20261208-230339-paseo-0.20.0/Paseo.app` vào `/Applications`, mở lại. Không nên: 0.20.0 chặn chuỗi provider theo vai (X33) |

- Lưu trữ eval ngày 2026-12-09: `~/.mingwei-backups/20261209-eval-archive.tgz`.
- Thư mục thí nghiệm `/tmp/mw-lab*` xoá được khi daemon lab đã dừng (`MW_LAB_HOME=<thư mục>/home paseo/lab/lab daemon
  status` báo `stopped`).
- Project "mw-probe" trong app (do thí nghiệm ngày 2026-12-06 tạo) gỡ bằng tay trong app.

## 9. Sự cố thường gặp

| Triệu chứng | Nguyên nhân hay gặp | Làm gì |
|---|---|---|
| Cấp dưới báo "xong" nhưng không có kết quả; kết quả thật không bao giờ tới | Lệnh dài bị `pi-utils` đẩy ra nền vì agent không chạy trong phòng pi (X16) | `mw doctor` kiểm phòng pi và provider. Đọc activity của agent **một lần**; không tạo agent thứ hai làm cùng việc khi chưa chắc agent cũ đã dừng |
| `NOT_READY` dù lane đã `ACCEPT` và `gate.full` qua | File đã đổi, mất, hoặc phát sinh review sau khi nhận ([D5.3](d5-evidence.md)) | Xem lane, vòng và đường dẫn trong `mw status --goal G07`. Khôi phục nguyên bản đáng tin hoặc kiểm và nhận lại bằng quyết định mới. Không sửa nhật ký; `--once` không cập nhật dấu băm. Giữ log, artifact và đầu vào ngoài worktree cho đến khi push xong. |
| Tin cuối không có dòng trạng thái | Lượt bị cắt (restart), hoặc model bỏ luật định dạng | Bên giao xin gửi lại **chỉ handback** cùng id và round; không tự dựng lại từ lịch sử |
| Lane mới thiếu phần các lane trước đã tích hợp | Worktree tạo với `baseBranch` là tên nhánh trần trong khi origin có nhánh cùng tên: Paseo lấy `origin/<tên>` (X41) | Archive lane đó sau `mw wt-check`, tạo lại với `baseBranch: refs/heads/<nhánh>` |
| `mw-guard` không xác định được quyền | Không khớp repo, Supervisor, ID đầy đủ, vòng hoặc có nhiều goal mà chưa rõ đích | Xem `mw status --goal G07` và `mw status --control` trong checkout tương ứng; không tạo người ghi thay thế, không bỏ qua chốt. Nếu cần dừng ngay, dùng đường terminal §5 |
| `archive_workspace` bị chặn | `mw-guard`: không khớp goal hay checkout, có `force`, hoặc `mw wt-check` của worktree đó chưa PASS ở HEAD hiện tại, hoặc workspace không do mingwei tạo | Chạy `mw wt-check <worktree> --target <nhánh>` và archive không `force`; workspace lạ thì bạn archive trong app |
| Lead báo không nhắn được Peer của mình | `mw-guard` không ghi được ID con, thường do bản Paseo mới đổi hình dạng kết quả `create_agent` | `mw doctor` (phiên bản); chạy lại X40 trên daemon lab (§7) |
| Service báo `running` mà cổng không trả lời | Lệnh khởi động lỗi; trước đây do câu hỏi `[Y/n]` của oh-my-zsh (đã sửa, §8) | Đọc terminal của service (`capture_terminal`), sửa nguyên nhân, bật lại script |
| Worktree vẫn còn sau khi archive | `removedDirectory: false`: teardown lỗi (lý do chỉ có trong `~/.paseo/daemon.log`) hoặc còn thay đổi chưa commit (X11, X21) | `mw wt-check <đường dẫn> --target <nhánh>`; chỉ xoá khi qua |
| Agent hết quota hoặc model lỗi hai lần | Provider có vấn đề | Supervisor đổi sang model dự phòng ghi trong `notes` của profile và ghi journal |
| Agent báo `mw-guard`: "… runs only …" hoặc "… runs with thinking … only" | Nó tạo hay đổi agent sang model hoặc mức thinking ngoài danh sách bạn chốt (ADR-38). Supervisor và Lead không có model dự phòng | Báo agent chép provider/model và thinking từ `list_profiles`. Muốn đổi danh sách: sửa `paseo/providers.json`, `paseo/profiles.json` rồi `./install apply` |
| `mw push` từ chối dù có P5 | Commit định gửi khác đỉnh goal đã kiểm, kể cả khi chỉ mới thêm một commit | Nếu base đã tiến, đồng bộ trong worktree goal bằng `mw integrate G01 --sync-base`, kiểm lại D# và `gate.full`, rồi tích hợp đúng commit trước khi gửi |
| `git push` bị chặn | `mw-guard` chỉ cho push qua `mw push`, và `mw push` cần Granted P5 trong goal | Mở P5 cho goal đó, hoặc tự push |
| Hai tick liền không có gì chuyển động | Mọi việc còn lại đang chờ bạn, hoặc một lane kẹt | Đọc mục "Cần bạn" trong goal; Supervisor đã ghi việc cần, lý do và bằng chứng |
| Director báo repo chưa được đưa vào mingwei | `mw status --all` không thấy repo: thiếu `.mingwei.json` ở base, hoặc `mw` chưa chạy lần nào trong repo đó nên chưa có `repo.json` | Làm §1 bước 2–3 cho repo đó |
| `mw` báo hai repo dùng chung một `repo_id` | `.mingwei.json` của repo mới chép từ repo khác mà quên đổi `repo_id` | Đổi `repo_id` (P7, bạn duyệt); `mw` không tự ghi đè `repo.json` |
| Supervisor con trả lời bạn nhưng Director không biết | Bạn nhắn thẳng lúc nó đang nghỉ (§3) | Nhắc Director đọc lại goal của repo đó |

<a id="pilot-coordination"></a>
## 10. Pilot điều phối trong lab riêng

**Không dùng hướng dẫn này để bỏ qua `install verify`.** Phần kiểm ngoại tuyến không cần phiên trả phí. Chỉ chạy phiên thật khi có quyền P4 đúng hạn mức, lab tách biệt và điều kiện của [§7](#7-nâng-paseo-hoặc-pi). Lát 2 thêm Director; lát 1 vẫn mặc định. Không tự nâng phiên bản, gỡ Guard hoặc bật relay. Mục tiêu thử là mã đã kiểm trên nhánh local, không phải push.

### Scout và phản biện

Chốt vùng và commit **trước** khi giao. Từng Scout dùng [mẫu](../templates/scout-brief.md), trả `HANDBACK inline completed` ở dòng đầu rồi `Region:`, `Commit:`, `Method:`, `Evidence:` mỗi trường một dòng; chưa đủ thì `partial` hoặc `blocked`. Lưu nguyên văn, không sửa hộ. Ví dụ trong checkout đang xét:

```bash
mw check-swarm --at "$SHA" --region api --region ui api-reply.md ui-reply.md
```

Mã 0 là đủ vùng và trường, không phải PASS của sản phẩm; mã 1 là thiếu, trùng, sai commit hoặc báo chưa xong. Hỏi lại tối đa một lần, báo rõ vùng chưa đọc. Đối chiếu phát hiện theo [hướng dẫn](../skills/mw-method/references/challenge.md); chỉ chạy phép thử được phép trên đúng commit. Hội đồng khác họ và so hai bản ẩn danh vẫn cần thí nghiệm có ngân sách; không có tự động chọn người thắng.

### Nhịp có giới hạn

Chỉ tạo heartbeat khi được giao chạy dài; theo [mw-goal](../skills/mw-goal/SKILL.md). Mỗi Supervisor gốc: tối đa 20 nhịp/10 giờ, mỗi 30 phút. Director: 24 nhịp/24 giờ, mỗi giờ. Không tạo lịch agent, không tạo nhịp cho Supervisor con. Ghi ngay ID trả về trong Ticks. Không rõ kết quả tạo thì đối chiếu công cụ trước, không thử lại mù.

Mỗi nhịp kiểm `mw check-active --goal G01`, so ID nguồn rồi `mw tick --goal G01 --heartbeat <id>`; dùng M03 cho Director. Không gọi `tick` cho thông báo thường. Lệnh ghi một bản quan sát `.tick.json` cạnh goal, không gửi tin hoặc tự cấp quyền. Giới hạn thời gian phụ ở CLI tính từ lần quan sát đầu tiên, không thay hạn thật do Paseo đặt. Mã 3 có thể là nhịp trùng, sai ID, sai chủ, hết hạn, hết lượt, trạng thái dừng hoặc `PAUSE_REQUIRED` sau hai nhịp không tiến triển. Nhánh thay đổi, phân công, phiếu hoặc quyết định là tín hiệu để đọc lại, không phải bằng chứng đã xong. Khi cần dừng, kiểm từng lượt trước, lưu báo cáo và bàn giao; không tự tăng ngân sách. Nếu không còn nhịp do hết hạn, Owner đọc `mw status` và phục hồi có chỉ định. Không có tiến trình tự thức dậy sau hạn.

### Hai repo độc lập hoặc một bên cung cấp hợp đồng

1. Cài vào **lab mới** theo §7 với `--slice 2 --lab "$LAB"`. Trong lab đặt đúng `MW_HOME` (không dùng mặc định của terminal máy thật). Mỗi repo giả riêng đã có `.mingwei.json` và gate; chạy `mw -C <checkout> status` để đăng ký. Từ workspace của kit lab, `mw status --all` phải liệt kê đúng checkout.
2. Director tạo `$MW_HOME/director/goals/M03.md` từ [mẫu](../templates/multi-goal.md). Một hàng cho mỗi repo, ID duy nhất; dùng `-` khi chưa có Supervisor hoặc goal con. Ghi `Order` trước. Để trống Shared contract nếu độc lập. D# mô tả kết quả; lệnh riêng của repo, đặc biệt `--fails-at`, ghi trong A# của phần.
3. Tạo `$MW_HOME/director/parts/M03-a/brief-r1.md` theo [mẫu phần](../templates/part-brief.md). Mỗi A# có `(serves D1; proof: goal)`. Kiểm bằng `mw check-brief <brief>`. Dùng một Supervisor mới, ghi ID đầy đủ ngay vào Parts rồi ghi G# của con khi biết. Khi phiên con bắt đầu trước lúc ghi ID, dừng thao tác tới lúc xác nhận phân công; không tạo phiên thứ hai.
4. Supervisor tạo goal repo bằng `mw new goal`, đặt `parent: M03-a`, chép nguyên khối lời Owner, không thêm quyền, đổi A1 thành D1 giữ nguyên phần nội dung lẫn lệnh, bỏ chú thích serves/proof. Không tạo heartbeat. Thực hiện lane như thường, kiểm `mw check-goal <đường dẫn goal G>`. Sau khi Director ghi G# trên hàng Parts: `mw new handback <brief> --auto`, rà giới hạn, `mw check-handback <phiếu>`. Không hạ cánh trước lệnh của Director.
5. Director kiểm phiếu, thay đổi được bảo vệ và quyết định bằng `mw accept <phiếu> --decision ACCEPT --caught-by none --once` nếu đủ. Không thay receipt bằng lời kể. Khi phải sửa, ghi REWORK và mở vòng mới. `mw status --goal M03` hiển thị phân công và quyết định, không thay `mw check-goal M03`.
6. Nếu có artifact, sau khi bên cung cấp được nhận, ghi đúng ba dòng mẫu `artifact`, `provider check`, `consumer check` trong Shared contract. Chép nguyên dòng vào MUST HOLD của bên tiêu thụ. Kiểm provider tại đúng head, chạy kiểm consumer ở đỉnh goal **cùng** `mw verify --with <worktree-goal-provider> -- <lệnh-consumer>` (kèm `--kind` hoặc `--pre` nếu yêu cầu). Giữ worktree để xác nhận định danh repo. `artifact: none` chỉ cho thỏa thuận bằng lời, không chứng minh tương thích.
7. Khi `mw check-goal M03` đạt, Director ghi `- LAND <đủ-sha-đã-nhận>` trong Answers của **từng** brief theo Order rồi gửi chỉ dẫn. Supervisor tương ứng mới chạy `mw integrate Gnn` tại checkout chính. Chờ báo cáo và kiểm nhánh Git trước khi cho phần kế tiếp hạ cánh. Không có giao dịch nguyên tử giữa repo: nếu phần sau lỗi, báo rõ phần nào đã gộp, không tự reset. Mọi push của phần bị chặn. Đổi Director giữa chừng chưa hỗ trợ trong pilot.

Các kiểm này dựa trên hồ sơ local tin cậy, không chứng thực danh tính bằng chữ ký, không khóa mọi ghi qua Bash và không tự xác minh tính đúng của nội dung ngôn ngữ tự nhiên. Không xóa worktree hoặc hồ sơ trước khi đối chiếu lần cuối.
