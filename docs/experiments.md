# mingwei: thí nghiệm và đối chiếu nguồn

File này là chỗ ghi bằng chứng cho các dấu ✅ trong `system-design.md`. Một dấu ✅ chỉ có giá trị với người
không ngồi ở máy đã chạy khi có đủ: máy, phiên bản, lệnh, kết quả.

## 1. Cách ghi một mục

```markdown
### X<nn> · <điều được khẳng định>
- Ngày, máy: 2026-12-07, <tên máy>
- Phiên bản: Paseo <x.y.z> (tag hoặc commit), pi <x.y.z>
- Lệnh hoặc bước: <đủ để người khác chạy lại>
- Kết quả: <output rút gọn, nguyên văn>
- Kết luận: khớp | không khớp | chưa rõ
- Dùng ở: <§ trong system-design.md>
```

Khi nâng Paseo hoặc pi, chạy lại các mục mà thiết kế dựa vào và ghi thêm kết quả mới bên dưới mục cũ.

## 2. Thí nghiệm ngày 2026-12-06 trên máy gốc: chưa có log

Các mục dưới đây được đánh ✅ trong `system-design.md` nhưng không ghi lệnh hay output. Cần chạy lại ở pha 1
và điền theo mẫu ở §1.

| # | Điều được khẳng định | Dùng ở | Cách chạy lại |
|---|---|---|---|
| X1 | Agent con nhận được system prompt truyền qua `settings.systemPrompt` | §3, D02 (dự phòng) | Tạo agent con kèm một câu lạ trong `systemPrompt`, hỏi lại câu đó |
| X2 | Lồng 3 tầng: thông báo của cháu về đúng cha trực tiếp | §3, D03 | A tạo B, B tạo C; xem ai nhận thông báo khi C xong |
| X3 | Khi con còn chờ cháu, thông báo ghi "still has agents it is waiting on" | §3, §8.11 | Như X2, cho B kết thúc lượt trước khi C xong |
| X4 | `create_workspace` kiểu worktree chạy được với base là nhánh local | §3, D06 | Tạo worktree với `baseBranch` là một nhánh chưa push |
| X5 | `AGENTS.md` của repo được nạp trong worktree | §3, §15.1 | Trong worktree, hỏi agent một câu chỉ có trong `AGENTS.md` |
| X6 | Skill dự án không được nạp trong worktree | §3, D15 | Đặt một skill trong `.agents/skills` của repo, hỏi agent trong worktree có thấy không |
| X7 | Skill cấp user được nạp | §3, D15 | Như X6 với skill ở `~/.agents/skills` |
| X8 | Tree của worktree sạch khi giao | §3, §8.4 | `git status --porcelain` ngay sau khi agent được tạo trong worktree |
| X10 | Công cụ Paseo trong pi được nạp trễ, tìm qua codemode theo tên | §3 | Trong agent pi do Paseo mở, tìm `create_agent` qua codemode |
| X11 | Archive: con khác workspace bị tách khỏi cha; `archive_workspace` giữ worktree còn thay đổi chưa commit | §3, D13 | Archive cha khi con ở workspace khác; archive workspace có file chưa commit |
| X12 | Service bị lỗi khởi động vẫn báo `lifecycle: running`; nguyên nhân là câu hỏi cập nhật của oh-my-zsh | §20, D17 | Chạy một service trong `paseo.json` khi oh-my-zsh đang chờ cập nhật; đọc terminal và kiểm cổng |
| X14 | ID model ở §19.1 tồn tại | §19.1 | `list_models` cho từng provider |

Hai mục đã quan sát lại trên máy review (Paseo 0.19.2, pi 1.8.0, ngày 2026-12-06):

### X9 · Biến môi trường của agent
- Lệnh: `env | rg '^PASEO'` trong một agent pi do Paseo mở.
- Kết quả: có `PASEO_HOME`, `PASEO_WORKSPACE_ID`, `PASEO_AGENT_CWD`, `PASEO_AGENT_ID`, `PASEO_CLI`. Không có
  `PASEO_PORT`.
- Kết luận: khớp. Dùng ở §3, §8.4, D17.

### X13 · Extension cấp user có mặt trong phiên pi do Paseo mở
- Quan sát: công cụ của package `@sting8k/pi-utils` (khai trong `~/.pi/agent/settings.json`) dùng được trong
  phiên.
- Kết luận: khớp với package. Chưa thử một file đặt trong `~/.pi/agent/extensions/`, là chỗ `mw-guard` sẽ nằm.
  Dùng ở §6.6.

## 3. Đối chiếu nguồn công khai (2026-12-06)

### 3.1 Commit ghim của 10 repo tham khảo
- Lệnh: `git ls-remote https://github.com/<owner>/<repo> HEAD` (litter qua SSH).
- Kết quả: cả 10 commit ở `analysis.md` phụ lục A trùng HEAD của remote.
- License: khớp bảng ký hiệu nguồn. epistex, alliance-work và codex-room-setup không có file license.

### 3.2 Paseo: commit ghim so với bản phát hành
- Lệnh: `git merge-base --is-ancestor v0.19.2 1704ba4`; `git rev-list --count v0.19.2..1704ba4`.
- Kết quả: tag `v0.19.2` là `47f784a` và không phải tổ tiên của `1704ba4`. `1704ba4` có 157 commit mà tag không
  có; tag có 15 commit riêng. Cả hai đều ghi version 0.19.2 trong `package.json`.
- Kết luận: `1704ba4` là nhánh `main`. Trích dẫn mã phải tính theo tag.

### 3.3 Trích dẫn mã Paseo, kiểm ở tag `v0.19.2`

| Khẳng định | Vị trí ở `v0.19.2` | Kết quả |
|---|---|---|
| `command` của provider thay lệnh `pi`, sau đó mới thêm tham số chế độ | `providers/pi/runtime.ts:90-97` | Khớp |
| `env` của provider vào tiến trình pi | `providers/pi/runtime.ts:102-107`, `cli-runtime.ts:60-69` | Khớp |
| `systemPrompt` được nối ở mỗi lượt, kể cả khi resume | `providers/pi/agent.ts:746-748`, `:2883` | Khớp |
| `create_agent` không có tham số `profile` | `tools/paseo-tools.ts:3391-3399` | Khớp; số dòng cũ (3545-3553) là của `main` |
| 23 ID công cụ trong danh sách tắt | `tools/tool-metadata.ts:57-99` | Đều tồn tại |
| `paseoTools` không kế thừa qua `extends` | `public-docs/mcp.md:72` | Khớp |
| Con khác workspace bị tách khi cha bị archive | `agent-manager.ts:1066-1075`, `:3601-3657` | Khớp; số dòng cũ là của `main` |
| `update_agent` chỉ cho mình hoặc con cháu | Không có ở tag | **Chỉ có trên `main`** (PR #11862) |
| `list_profiles` kèm mức dùng quota | Không có ở tag | **Chỉ có trên `main`** |
| `create_schedule` có tham số `provider` | `tools/paseo-tools.ts:2907` | Khớp; trả lời U11 ở mức khai báo |
| `notifyOnFinish` mặc định bật cho cả tin follow-up | `docs/agent-lifecycle.md:153` | Khớp; trả lời U9 ở mức tài liệu |
| Hàng đợi tin được lưu và gửi lại sau restart | `docs/agent-lifecycle.md:181-200` | Tài liệu nói có; trái với số đo của tropero trên 0.19.1 (U13) |
| Thông báo hoàn thành cắt tin cuối ở 4.000 ký tự đầu | `finish-subscriptions/internal/notification.ts:31`, `:82-84` | Khớp; dẫn tới đổi D07 |
| Bỏ thông báo `finished` khi con đã nhắn cha trong lượt | `docs/agent-lifecycle.md:239` | Khớp; dẫn tới luật ở §8.11 |
| `paseo.json` đọc từ commit của nhánh base | `public-docs/worktrees/index.md:110` | Khớp |
| Thiếu `daemon.tools` thì đọc `daemon.mcp.injectIntoAgents` | `public-docs/mcp.md:27` | Khớp; thêm vào `mw doctor` |

### 3.4 Rủi ro ở bản Paseo kế tiếp (suy luận từ mã trên `main`, chưa chạy)
- PR #11862 thêm `agent-caller-policy.ts`. Khi người gọi không ở chế độ unattended và bỏ trống mode,
  `create_agent` sang một provider khác bị từ chối; lỗi ghi "providers without modes require the user or an
  unattended caller". pi không có mode (`public-docs/supported-providers/pi.md`).
- Hệ quả có thể có: chuỗi `mw-supervisor` → `mw-lead` → `mw-peer`, và `create_schedule` từ agent pi, bị từ chối.
- Trên tag `v0.19.2` thì đi qua: provider đích không có mode nên không cần mode (`create-agent-mode.ts:75-77`).
- Theo dõi ở `system-design.md` §21, U12.

### 3.5 Trích dẫn trong ghi chú research
- Đối chiếu khoảng 35 trích dẫn chịu tải nhất trên 9 repo ở đúng commit ghim: dòng, số từ, license và phiên bản
  ghim đều khớp.
- Hai chỗ ghi nguồn lệch, đã sửa trong `system-design.md`:
  - P7: chuyện "agent sửa 3 script kiểm" nằm ở tropero `docs/design-background.md:63` và là lời thuật lại từ bộ
    khác, không phải D74.
  - §6.4: điều kiện 1 của paseo-team-orchestration là "phạm vi nhỏ: một file, một bước"; mingwei thay bằng danh
    sách phanh.
- Chưa đối chiếu: các `path:line` còn lại trong `docs/research/`.

## 4. Chưa kiểm được từ bên ngoài

- Trạng thái máy gốc (`analysis.md` phụ lục B, `system-design.md` §20).
- 12 journal, archive piggery, ba file orchion, và mọi số đếm rút từ chúng (`analysis.md` §2, §13).
