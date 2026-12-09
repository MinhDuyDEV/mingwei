# mingwei: sổ tay vận hành

Cách dùng kit hằng ngày và xử lý sự cố. Mới dùng thì đọc `guide.md` trước. Lý do của từng bước nằm ở
`system-design.md`; thuật ngữ ở `glossary.md`.

> **Trạng thái ngày 2026-12-09.** Code lát 1 đã có trong repo: `tools/mw`, `install`, `mw-guard`, skill `mw-goal`,
> `mw-recover`, `mw-adopt-repo`, `templates/repo/`, `eval/`; **đã cài lên máy chính** (`install verify` qua, sao lưu
> config ở `~/.mingwei/backups/`). Chưa repo nào được đưa vào: commit adopt của pilot `vector-hub-web` (`9a20833`) đã gỡ
> theo yêu cầu của Owner sau khi các thư mục repo đổi tên (`~/vector/web` → `~/vector/vector-hub-web`). Kit dựng theo hai lát
> (`system-design.md` §19.3): lát 1 cho việc một repo, lát 2 thêm Director (chưa dựng). Phần nào chỉ có từ lát 2
> thì ghi rõ.

## 1. Cài lần đầu

1. Chạy installer từ terminal của bạn: `install plan` để xem sẽ đổi gì, rồi `install apply`, rồi `install verify`.
   Installer tạo `~/.mingwei` và phòng pi, thêm provider `mw-*` và profile vào `~/.paseo/config.json`, cài skill
   `mw-*`, sao lưu mọi file trước khi sửa. `install rollback` trả lại như cũ (`system-design.md` §19.2).
2. Chuẩn bị mỗi repo đích (skill `mw-adopt-repo` soạn nháp từ `templates/repo/`). Ba file sau được commit ở nhánh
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
   `templates/decision-needed.md`, tối đa 15 dòng.
4. Muốn mở phanh ngay từ đầu thì nói rõ trong yêu cầu, ví dụ "được push nhánh `mw/G07` lên origin". Supervisor
   ghi vào mục Granted của goal. Quyền này không tự chuyển sang goal sau.
5. Xong việc, bạn nhận báo cáo tối đa 10 dòng (`templates/report.md`) và, nếu checkout của bạn đang ở base và sạch,
   nhánh goal đã được hạ cánh ở local. Push vẫn chờ bạn (P5).

## 3. Theo dõi

- Hỏi Supervisor hay Director, hoặc chạy `mw status --goal G07` (`--goal M03` cho goal M): tối đa 30 dòng gồm lane
  hoặc phần, round, trạng thái, receipt mới nhất, D# đã đạt. `mw status --all`: mọi repo đã đưa vào và mọi goal M mở.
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
- Đổi tiêu chí D# giữa chừng: nói với người nhận việc. Nó giữ dòng cũ, ghi dòng mới, và hỏi bạn lane nào giữ, sửa hay
  huỷ (`system-design.md` §13).

## 5. Dừng

- Nói "STOP" với Supervisor. Nó xoá heartbeat, dừng schedule, huỷ agent con cháu, giữ nguyên bằng chứng, rồi báo
  phần chưa rõ.
- Goal M: nói "STOP" với Director. Nó xoá heartbeat của goal M, huỷ lượt của từng Supervisor con rồi bảo từng cái dừng;
  mỗi Supervisor con tự dừng phần của mình như trên.
- Agent giữ goal không trả lời: chạy `mw halt --goal <id>` từ terminal của bạn và chạy các lệnh nó in ra: `paseo stop`
  từng agent con cháu, `paseo schedule pause`, rồi `paseo archive` agent giữ goal. Chỉ agent đó xoá được heartbeat
  của nó; archive làm heartbeat kết thúc (`system-design.md` §9).
- Sau khi dừng: nhánh `mw/G07*` và receipt vẫn còn. Worktree chỉ bị archive sau `mw wt-check`; nhánh chỉ bị xoá khi
  bạn nói rõ.

## 6. Sau khi Paseo khởi động lại

Paseo tự cập nhật và tự khởi động lại daemon. Lượt đang chạy của agent pi bị cắt và **không** tự làm tiếp
(`experiments.md` X22).

| Trường hợp | Làm gì |
|---|---|
| Goal có heartbeat (goal dài) | Không cần làm gì. Tick kế tiếp (tối đa 30 phút) thấy agent bị cắt và gửi lại brief (X23) |
| Goal M đang có phần chạy | Không cần làm gì. Tick của Director (tối đa 60 phút) kiểm từng Supervisor con và gửi lại brief cho cái bị cắt; mỗi Supervisor con tự lo Lead của nó |
| Goal không có heartbeat | Mở lại Supervisor ở cùng workspace (hoặc nhắn agent cũ) và nói: "Tiếp goal G07, đọc `<đường dẫn goal>`". Nó đọc file, kiểm từng agent theo ID trong bảng Lanes, nhắn agent bị cắt làm tiếp (agent bị đóng hay bị archive vẫn mở lại được, `experiments.md` X30, X31) |
| Service của stack chết theo daemon | Agent tự kiểm cổng và bật lại trước khi chạy check (luật trong `resumePrompt` và tin của tick) |
| Paseo lên phiên bản mới | `mw doctor` thoát `3` cho tới khi phiên bản mới qua bộ kiểm ở §7. Supervisor không mở lane mới trong lúc đó |

**Đổi Supervisor giữa chừng** (đóng phiên cũ, mở phiên mới):
- Đóng Supervisor **không** dừng goal: các Lead vẫn chạy. Heartbeat của goal và thông báo từ Lead còn đánh thức
  phiên cũ. Muốn dừng hẳn thì nói STOP trước khi đóng.
- Supervisor mới đầu phiên in danh sách goal chưa xong và chờ bạn chỉ định. Nói "nhận goal G07". Nó tự ghi ID của
  mình vào goal, archive Supervisor cũ (Lead ở worktree riêng không bị ảnh hưởng), tạo heartbeat mới và nhắn từng
  Lead (X32).
- Không tự nhắn Lead hay tự archive Supervisor cũ: hai chỗ đó Supervisor mới làm, và làm đúng thứ tự.
- Lead cũ bị xoá hẳn (delete, không phải archive hay đóng): goal cần một Lead mới. Lead mới sẽ báo `BLOCKED` vì
  worktree còn phần dở. Bạn chọn: bảo Lead mới giữ phần dở và làm tiếp, hoặc bỏ phần dở và làm lại từ brief.

**Đổi Director giữa chừng:** như trên. Mở Director mới ở repo kit và nói "nhận goal M03". Supervisor con ở workspace của
repo nên không bị archive theo Director cũ, chỉ bị tách ra; Director mới nhắn từng cái.

**Chuyển một goal đang chạy sang Director** (ví dụ nó hóa ra cần thêm một repo): nói với Director "nhận goal
<repo>/G07". Director tạo Supervisor con; Supervisor con nhận goal đó như ở trên và archive Supervisor cũ.

## 7. Nâng Paseo hoặc pi

1. Xem bản đang chạy: `$PASEO_CLI --version` (trong agent) hoặc
   `/Applications/Paseo.app/Contents/Resources/bin/paseo --version` (terminal của bạn); `pi --version`. Sao lưu
   `/Applications/Paseo.app` của bản đã kiểm trước khi nâng, để cài lại nếu bản mới hỏng (như X39).
2. Dựng daemon lab, không đụng daemon chính:
   - ghi `/tmp/mw-lab/paseo/config.json`:
     `{"version": 1, "daemon": {"listen": "127.0.0.1:6868", "relay": {"enabled": false}}, "agents": {…}}`, trong
     đó `agents` có provider `pi` và `resumeOnStartup`, `resumePrompt` như máy chính;
   - `./install apply --lab /tmp/mw-lab`: provider và profile `mw-*`, phòng pi, `mw` ở `/tmp/mw-lab/bin`;
   - mọi lệnh CLI đi qua `paseo/lab/lab` (bỏ biến `PASEO_AGENT_*`, thêm `--home`), với
     `MW_LAB_HOME=/tmp/mw-lab/paseo`; khởi động bằng `PATH=/tmp/mw-lab/bin:$PATH paseo/lab/lab daemon start`, làm
     xong thì `paseo/lab/lab daemon stop`; `./install verify --lab /tmp/mw-lab` phải qua;
   - gọi công cụ MCP với tư cách một agent bằng `paseo/lab/mcp.py <ID agent|-> <công cụ> '<JSON>'`.
3. Chạy bộ kiểm và đối chiếu mã liệt kê ở `system-design.md` §19.6 (danh sách đầy đủ chỉ nằm ở đó). Ghi kết quả vào
   `experiments.md`, dưới mục cũ. Chụp lại fixture của `mw-guard` (`MW_GUARD_CAPTURE=<thư mục>` khi khởi động daemon
   lab) vào `tests/fixtures/paseo-<bản>/`, rồi chạy eval: `eval/run run --runs 2` (lab riêng ở `/tmp/mw-eval`,
   tốn token thật; kết quả vào `eval/scoreboard.md`).
4. Kiểm lại số dòng của các trích dẫn mã ở tag mới (`experiments.md` §4.3).
5. Tất cả khớp thì thêm phiên bản vào `paseo/tested-versions.json`. Có mục không khớp thì sửa thiết kế trước.

## 8. Thay đổi trên máy và cách hoàn tác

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
| Tin cuối không có dòng trạng thái | Lượt bị cắt (restart), hoặc model bỏ luật định dạng | Bên giao xin gửi lại **chỉ handback** cùng id và round; không tự dựng lại từ lịch sử |
| Lane mới thiếu phần các lane trước đã tích hợp | Worktree tạo với `baseBranch` là tên nhánh trần trong khi origin có nhánh cùng tên: Paseo lấy `origin/<tên>` (X41) | Archive lane đó sau `mw wt-check`, tạo lại với `baseBranch: refs/heads/<nhánh>` |
| `archive_workspace` bị chặn | `mw-guard`: có `force`, hoặc `mw wt-check` của worktree đó chưa PASS ở HEAD hiện tại, hoặc workspace không do mingwei tạo | Chạy `mw wt-check <worktree> --target <nhánh>` và archive không `force`; workspace lạ thì bạn archive trong app |
| Lead báo không nhắn được Peer của mình | `mw-guard` không ghi được ID con, thường do bản Paseo mới đổi hình dạng kết quả `create_agent` | `mw doctor` (phiên bản); chạy lại X40 trên daemon lab (§7) |
| Service báo `running` mà cổng không trả lời | Lệnh khởi động lỗi; trước đây do câu hỏi `[Y/n]` của oh-my-zsh (đã sửa, §8) | Đọc terminal của service (`capture_terminal`), sửa nguyên nhân, bật lại script |
| Worktree vẫn còn sau khi archive | `removedDirectory: false`: teardown lỗi (lý do chỉ có trong `~/.paseo/daemon.log`) hoặc còn thay đổi chưa commit (X11, X21) | `mw wt-check <đường dẫn> --target <nhánh>`; chỉ xoá khi qua |
| Agent hết quota hoặc model lỗi hai lần | Provider có vấn đề | Supervisor đổi sang model dự phòng ghi trong `notes` của profile và ghi journal |
| Agent báo `mw-guard`: "… runs only …" hoặc "… runs with thinking … only" | Nó tạo hay đổi agent sang model hoặc mức thinking ngoài danh sách bạn chốt (ADR-38). Supervisor và Lead không có model dự phòng | Báo agent chép provider/model và thinking từ `list_profiles`. Muốn đổi danh sách: sửa `paseo/providers.json`, `paseo/profiles.json` rồi `./install apply` |
| `git push` bị chặn | `mw-guard` chỉ cho push qua `mw push`, và `mw push` cần Granted P5 trong goal | Mở P5 cho goal đó, hoặc tự push |
| Hai tick liền không có gì chuyển động | Mọi việc còn lại đang chờ bạn, hoặc một lane kẹt | Đọc mục "Cần bạn" trong goal; Supervisor đã ghi việc cần, lý do và bằng chứng |
| Director báo repo chưa được đưa vào mingwei | `mw status --all` không thấy repo: thiếu `.mingwei.json` ở base, hoặc `mw` chưa chạy lần nào trong repo đó nên chưa có `repo.json` | Làm §1 bước 2–3 cho repo đó |
| `mw` báo hai repo dùng chung một `repo_id` | `.mingwei.json` của repo mới chép từ repo khác mà quên đổi `repo_id` | Đổi `repo_id` (P7, bạn duyệt); `mw` không tự ghi đè `repo.json` |
| Supervisor con trả lời bạn nhưng Director không biết | Bạn nhắn thẳng lúc nó đang nghỉ (§3) | Nhắc Director đọc lại goal của repo đó |
