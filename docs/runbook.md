# mingwei: sổ tay vận hành

Cách dùng kit hằng ngày và xử lý sự cố. Lý do của từng bước nằm ở `system-design.md`; thuật ngữ ở `glossary.md`.

> **Trạng thái ngày 2026-12-07.** Đã có: luật, prompt và template trong repo (`contract/`, `roles/`, `templates/`);
> hai thay đổi trên máy (oh-my-zsh, `resumeOnStartup`, xem §8). **Chưa có:** `mw`, installer, `mw-guard`, skill
> `mw-*`, thư mục `~/.mingwei`, provider và profile `mw-*` trên daemon chính. Các bước có nhãn (2a), (2b) chỉ chạy
> được sau pha đó (`system-design.md` §19.3).

## 1. Cài lần đầu (2a, 2b)

1. Chạy installer từ terminal của bạn: `install plan` để xem sẽ đổi gì, rồi `install apply`, rồi `install verify`.
   Installer tạo `~/.mingwei` và phòng pi, thêm provider `mw-*` và profile vào `~/.paseo/config.json`, cài skill
   `mw-*`, sao lưu mọi file trước khi sửa. `install rollback` trả lại như cũ (`system-design.md` §19.2).
2. Chuẩn bị mỗi repo đích. Ba file sau được commit ở nhánh base; đổi chúng là phanh P7 nên bạn duyệt:
   - `.mingwei.json`: `repo_id`, `base`, `gate.quick`, `gate.full`, đường bảo vệ (§15.2);
   - `paseo.json`: service, cổng, setup, teardown (§15.3);
   - đoạn mingwei trong `AGENTS.md` (§15.1).
3. `mw doctor` trong repo phải thoát `0`. Thoát `3` nghĩa là môi trường chưa đúng; thông báo nêu cách sửa.

## 2. Giao một việc

1. Trong app Paseo, mở agent bằng profile **mw-supervisor** ở workspace của repo. Nói yêu cầu bằng lời thường.
2. Supervisor viết goal vào `~/.mingwei/repos/<repo_id>/goals/G<nn>.md` và báo đường dẫn. Bạn không phải viết gì.
3. Bạn chỉ bị hỏi khi việc chạm phanh mà chưa được mở, hoặc có quyết định sản phẩm thật. Câu hỏi theo khuôn
   `templates/decision-needed.md`, tối đa 15 dòng.
4. Muốn mở phanh ngay từ đầu thì nói rõ trong yêu cầu, ví dụ "được push nhánh `mw/G07` lên origin". Supervisor
   ghi vào mục Granted của goal. Quyền này không tự chuyển sang goal sau.
5. Xong việc, bạn nhận báo cáo tối đa 10 dòng (`templates/report.md`) và, nếu checkout của bạn đang ở base và sạch,
   nhánh goal đã được hạ cánh ở local. Push vẫn chờ bạn (P5).

## 3. Theo dõi

- Hỏi Supervisor, hoặc chạy `mw status --goal G07` (2b): tối đa 30 dòng gồm lane, round, trạng thái, receipt mới
  nhất, D# đã đạt.
- File là nguồn sự thật: goal, brief, handback, receipt nằm dưới `~/.mingwei/repos/<repo_id>/`. Danh sách agent
  trong app chỉ là phản chiếu.
- Chỉ nói chuyện với Supervisor. Nhắn thẳng cho Lead hay Peer sẽ làm lệch bản ghi.

## 4. Trả lời câu hỏi và đổi ý

- Trả lời Supervisor. Nó ghi câu trả lời vào goal hoặc brief **trước**, rồi mới chuyển tin xuống.
- Đổi tiêu chí D# giữa chừng: nói với Supervisor. Nó giữ dòng cũ, ghi dòng mới, và hỏi bạn lane nào giữ, sửa hay
  huỷ (`system-design.md` §13).

## 5. Dừng

- Nói "STOP" với Supervisor. Nó xoá heartbeat, dừng schedule, huỷ agent con cháu, giữ nguyên bằng chứng, rồi báo
  phần chưa rõ.
- Supervisor không trả lời: chạy `mw halt --goal G07` (2b) và gọi các lệnh nó in ra.
- Sau khi dừng: nhánh `mw/G07*` và receipt vẫn còn. Worktree chỉ bị archive sau `mw wt-check`; nhánh chỉ bị xoá khi
  bạn nói rõ.

## 6. Sau khi Paseo khởi động lại

Paseo tự cập nhật và tự khởi động lại daemon. Lượt đang chạy của agent pi bị cắt và **không** tự làm tiếp
(`experiments.md` X22).

| Trường hợp | Làm gì |
|---|---|
| Goal có heartbeat (goal dài) | Không cần làm gì. Tick kế tiếp (tối đa 30 phút) thấy agent bị cắt và gửi lại brief (X23) |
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

## 7. Nâng Paseo hoặc pi

1. Xem bản đang chạy: `$PASEO_CLI --version` (trong agent) hoặc
   `/Applications/Paseo.app/Contents/Resources/bin/paseo --version` (terminal của bạn); `pi --version`.
2. Dựng daemon lab, không đụng daemon chính:
   - `mkdir -p /tmp/mw-lab/home` và ghi `/tmp/mw-lab/home/config.json`:
     `{"version": 1, "daemon": {"listen": "127.0.0.1:6868", "relay": {"enabled": false}}, "agents": {…}}`, trong
     đó `agents` chứa provider `mw-*` và `resumeOnStartup`, `resumePrompt` như máy chính;
   - mọi lệnh CLI đi qua script ở `experiments.md` §3.1 (bỏ biến `PASEO_AGENT_*`, thêm `--home /tmp/mw-lab/home`);
   - `daemon start --home /tmp/mw-lab/home`, làm xong thì `daemon stop`.
3. Chạy bộ kiểm ở `system-design.md` §19.6 (X3, X11, X16, X18, X19, X21, X22, X23, X24 và U12). Ghi kết quả vào
   `experiments.md`, dưới mục cũ.
4. Kiểm lại số dòng của các trích dẫn mã ở tag mới (`experiments.md` §4.3).
5. Tất cả khớp thì thêm phiên bản vào `paseo/tested-versions.json`. Có mục không khớp thì sửa thiết kế trước.

## 8. Thay đổi trên máy và cách hoàn tác

| Thay đổi (2026-12-07, bạn duyệt) | Hoàn tác |
|---|---|
| `~/.zshrc`: thêm `zstyle ':omz:update' mode reminder` trước `source $ZSH/oh-my-zsh.sh` | `cp -p ~/.mingwei-backups/20261207-095300/.zshrc ~/.zshrc`, hoặc xoá ba dòng có chú thích `# mingwei (Q11)` |
| `~/.paseo/config.json`: `agents.resumeOnStartup: true`, `agents.resumePrompt` (nội dung ở `paseo/resume-prompt.txt`; bản `resumePrompt` sửa lại lúc 11:34 cùng ngày, sao lưu riêng) | Tắt trong phần cài đặt của app, hoặc xoá hai khoá đó. Không chép đè cả file từ bản sao lưu: app có thể đã ghi thêm vào file từ hôm đó |

- Thư mục thí nghiệm `/tmp/mw-lab` xoá được khi daemon lab đã dừng (`paseo --home /tmp/mw-lab/home daemon status`
  báo `stopped`).
- Project "mw-probe" trong app (do thí nghiệm ngày 2026-12-06 tạo) gỡ bằng tay trong app.

## 9. Sự cố thường gặp

| Triệu chứng | Nguyên nhân hay gặp | Làm gì |
|---|---|---|
| Cấp dưới báo "xong" nhưng không có kết quả; kết quả thật không bao giờ tới | Lệnh dài bị `pi-utils` đẩy ra nền vì agent không chạy trong phòng pi (X16) | `mw doctor` kiểm phòng pi và provider. Đọc activity của agent **một lần**; không tạo agent thứ hai làm cùng việc khi chưa chắc agent cũ đã dừng |
| Tin cuối không có dòng trạng thái | Lượt bị cắt (restart), hoặc model bỏ luật định dạng | Bên giao xin gửi lại **chỉ handback** cùng id và round; không tự dựng lại từ lịch sử |
| Service báo `running` mà cổng không trả lời | Lệnh khởi động lỗi; trước đây do câu hỏi `[Y/n]` của oh-my-zsh (đã sửa, §8) | Đọc terminal của service (`capture_terminal`), sửa nguyên nhân, bật lại script |
| Worktree vẫn còn sau khi archive | `removedDirectory: false`: teardown lỗi (lý do chỉ có trong `~/.paseo/daemon.log`) hoặc còn thay đổi chưa commit (X11, X21) | `mw wt-check <đường dẫn> --target <nhánh>`; chỉ xoá khi qua |
| Agent hết quota hoặc model lỗi hai lần | Provider có vấn đề | Supervisor đổi sang model dự phòng ghi trong `notes` của profile và ghi journal |
| `git push` bị chặn | `mw-guard` chỉ cho push qua `mw push`, và `mw push` cần Granted P5 trong goal | Mở P5 cho goal đó, hoặc tự push |
| Hai tick liền không có gì chuyển động | Mọi việc còn lại đang chờ bạn, hoặc một lane kẹt | Đọc mục "Cần bạn" trong goal; Supervisor đã ghi việc cần, lý do và bằng chứng |
