# mingwei: hướng dẫn sử dụng

Bắt đầu từ đây nếu bạn chỉ muốn **dùng** kit. Sự cố hiếm gặp và nâng phiên bản ở `runbook.md`; lý do của từng luật ở
`system-design.md`; thuật ngữ ở `glossary.md`.

> Kit hỗ trợ **việc trong một repo**. Chuẩn bị repo theo §2 trước khi giao việc.
> Director nhiều repo mới ở mức [thử trong lab](runbook.md#pilot-coordination), chưa dùng mặc định. Xem [roadmap](slp-roadmap.md) để biết phạm vi đã thử.

## 0. Hình dung trong một phút

Bạn là chủ nhà, mingwei là một đội thợ có quản đốc:
- Bạn chỉ nói chuyện với **Supervisor** (quản đốc của một repo). Nó không viết code.
- Supervisor chia việc thành **lane**. Mỗi lane có một **Lead** làm trong một bản checkout riêng (worktree), để các thợ
  không giẫm lên nhau. Lead tự làm, hoặc chia cho **Peer** (thợ viết code).
- Mỗi lời "xong" phải kèm **receipt**: file do `mw verify` ghi sau khi chạy lệnh kiểm, gắn đúng commit đã chạy. Không có
  receipt thì không được nghiệm thu.
- Xong cả goal, Supervisor gộp nhánh vào base **ở máy bạn** và báo tối đa 10 dòng. **Chỉ push khi bạn cấp quyền rõ ràng (§5).**

```text
Bạn ──yêu cầu──▶ Supervisor ──brief──▶ Lead (worktree mw/G07-a) ──brief──▶ Peer (mw/G07-a1)
 ▲                  │ nghiệm thu bằng receipt   ◀──handback──           ◀──handback──
 └──báo cáo ≤10 dòng┘ gộp vào base ở local; push chờ bạn
```

## 1. Cài và kiểm tra máy

Trong thư mục kit, chạy `./install plan` để xem các thay đổi. Nếu đồng ý, chạy `./install apply`,
rồi `./install verify` (dòng cuối phải là `verify: ok`). Nếu đã cài, bắt đầu bằng `./install verify`.

`verify` báo lỗi nếu thấy skill điều phối `paseo`, `paseo-advisor`, `paseo-committee` hoặc `paseo-handoff` tại thư mục skill đích. Kiểm tra trong cài đặt Paseo; bộ cài không gỡ hay sửa skill đó. Đây là kiểm tra file, không chứng minh phiên đã nạp skill.

Bộ cài sao lưu vào `~/.mingwei/backups/`. `./install rollback` hoàn tác **lần cài gần nhất**.

| Thứ | Ở đâu | Ghi chú |
|---|---|---|
| CLI `mw` | `~/.local/bin/mw` | symlink tới `tools/mw` |
| `mw-guard` (chặn lệnh theo vai) | `~/.pi/agent/extensions/mw-guard.ts` | symlink; chỉ tác động agent có `MW_ROLE`, phiên pi thường của bạn không bị đụng |
| Skill `mw-adopt-repo`, `mw-goal`, `mw-recover`, `mw-method`, `mw-verify`, `mw-formal-verify` | `~/.agents/skills/` | symlink; skill mới cần chạy lại bộ cài |
| Provider `mw-<vai>` và profile `mw-*` | `~/.paseo/config.json` | profile là thứ bạn chọn khi tạo agent |
| Prompt của từng vai | `~/workspace/mingwei/build/<vai>.md` | dựng từ `contract/` + `roles/` lúc `install apply` |
| Dữ liệu: goal, brief, receipt… | `~/.mingwei/repos/<repo_id>/` | nằm ngoài repo nên còn nguyên khi worktree bị dọn |

**Cập nhật kit** (sau `git pull` trong `~/workspace/mingwei`, hoặc khi bạn tự sửa):
- Các file đã liên kết trong `tools/mw`, `extensions/`, `skills/` trỏ thẳng vào kit. Skill mới cần chạy lại bộ cài.
- Đổi `roles/`, `contract/`, `paseo/providers.json` hay `paseo/profiles.json`: chạy `./install apply` rồi
  `./install verify` (`./install plan` cho biết có gì cần dựng lại). Agent đang chạy dùng prompt cũ cho tới khi tiến
  trình của nó khởi động lại.

## 2. Đưa một repo vào mingwei (mỗi repo một lần)

**Có, mỗi repo cần chuẩn bị một lần.** `mw verify-plan` kiểm kê commit trước khi đăng ký; `mw method` chỉ đọc kit. Mở repo không tạo file, chạy test hay cài công cụ. Xem [thời điểm dùng và cách bảo trì hai skill kiểm chứng](methods.md). Chưa chuẩn bị thì các lệnh cần `repo_id` từ chối chạy:

```text
mw: ~/vector/vector-hub-web: no repo_id in .mingwei.json at HEAD; commit one first (skill mw-adopt-repo).
```

Repo cần ba file, **commit trên nhánh base** (nhánh goal bắt đầu từ đó và hạ cánh vào đó, ví dụ `develop`):

| File | Để làm gì | Trường chính |
|---|---|---|
| `.mingwei.json` | Định nghĩa "xanh" và vùng nhạy cảm của repo | `repo_id` (duy nhất trên máy), `base`, `gate.quick` (chạy mỗi lần trả việc, vài giây tới vài phút), `gate.full` (cả bộ test, mỗi đợt gộp), `max_stacks` (số stack chạy song song, mặc định 3), `protected` (đường dẫn → phanh) |
| `paseo.json` | Paseo dựng worktree mới thế nào | `setup` (cài dependency), `teardown` (dọn, kết thúc bằng `\|\| true`), dải cổng `servicePorts`, script `service` đọc `$PASEO_PORT` |
| Khối `## mingwei` trong `AGENTS.md` | Luật riêng của repo cho mọi agent: gate, phanh theo đường dẫn, mẫu cấm, thứ chưa có check bắt, cách bật stack | ≤300 từ, nối thêm, không ghi đè |

Mẫu: `templates/repo/`. Bạn không cần tự viết; skill `mw-adopt-repo` soạn giúp.

### Các bước

1. **Chuẩn bị.** Trong checkout chính, đứng ở nhánh base, tree sạch, base đã `git pull` mới nhất, và lệnh test/lint của
   repo đang qua. Repo đã là project trong app Paseo (`paseo project ls`).
2. **Mở một agent thường** trong repo: trong app, tạo agent với provider pi mặc định, **không** chọn profile `mw-*`
   (Supervisor bị cấm ghi file của repo). Nói:
   > Dùng skill mw-adopt-repo để đưa repo này vào mingwei.
3. Agent **chỉ đọc** bằng `mw verify-plan` để tìm đầu mối rồi đối chiếu các tệp thực tế. Chưa chạy không có nghĩa đã qua. Agent soạn nháp ba file, đề xuất riêng hướng dẫn kiểm chứng nếu cần và hỏi bạn **một lần**, kèm diff. Cần xem kỹ:
   - `gate.quick` và `gate.full` phải là lệnh có thật và **đang qua** trên base; không hẹp hơn CI;
   - `protected`: đường dẫn migration/schema (P1), auth (P2), API công khai (P3);
   - dải cổng trong `paseo.json` không trùng app khác.
4. Bạn đồng ý → agent commit ba file lên base, chạy `mw doctor` và `mw verify --gate quick`, ghi
   `trust level: 0` vào `~/.mingwei/repos/<repo_id>/grants.md`.
5. **Tự kiểm:** trong repo chạy `mw doctor`. Phải thoát `0`, và không còn hai dòng `warn .mingwei.json…`,
   `warn paseo.json…`.

Tuỳ chọn, **hook pre-push** chặn agent push bằng đường khác `mw push`:

```bash
cp ~/workspace/mingwei/templates/repo/pre-push.example "$(git rev-parse --git-common-dir)/hooks/pre-push"
chmod +x "$(git rev-parse --git-common-dir)/hooks/pre-push"
```

Repo dùng husky (`git config core.hooksPath` có giá trị, như `vector-hub-web`) thì git bỏ qua `.git/hooks`; phải thêm
vào `.husky/pre-push`, mà file đó được commit, nên đó là thay đổi P7 cả team thấy.

### Repo dùng chung với team

- Ba file phải là commit thật: `mw` đọc `.mingwei.json` từ commit, Paseo đọc `paseo.json` từ commit của nhánh base.
  Chưa có cách khai báo chỉ ở máy.
- Chưa push thì commit adopt chỉ nằm trên `develop` ở máy bạn: `git pull` bình thường vẫn giữ nó, nhưng
  `git reset --hard origin/develop` sẽ xoá nó.
- Push nó lên (P5, bạn quyết) thì cả team thấy khối `## mingwei` trong `AGENTS.md`, và ai dùng Paseo cũng nhận `setup`
  của `paseo.json` khi tạo worktree.
- Sửa ba file này về sau là phanh P7: agent phải hỏi bạn.

## 3. Giao việc

1. Trong app Paseo, mở project của repo, tạo agent với profile **mw Supervisor**.
2. Nói yêu cầu bằng lời thường. Nên có ba thứ: việc gì, **xong khi nào** (kiểm được), và phanh muốn mở sẵn nếu có.
   > Trang /deals bị trắng khi API trả danh sách rỗng. Sửa để hiện "Chưa có giao dịch". Xong khi: có test tái hiện lỗi
   > trên develop và qua sau khi sửa; `npm run test` xanh.

   > Thêm bộ lọc theo ngành cho trang tìm đối tác. Được push nhánh `mw/G03` lên origin.
3. Supervisor viết goal vào `~/.mingwei/repos/<repo_id>/goals/G<nn>.md` và báo đường dẫn. Bạn không phải viết file nào.

Sau đó Supervisor tự làm:
- tạo nhánh goal `mw/G03` và các lane `mw/G03-a`, `mw/G03-b` (worktree nằm ở `~/.paseo/worktrees/`);
- chạy song song khi vùng sửa tách nhau và máy còn stack (`max_stacks`);
- chỉ hỏi bạn khi việc chạm phanh mà chưa được mở (§5) hoặc khi cần một quyết định sản phẩm.

Cần biết:
- **Goal bắt đầu từ base ở máy bạn**, không phải từ origin. `develop` local cũ thì goal làm trên code cũ, nên `git pull`
  trước khi giao.
- Muốn Supervisor tự hạ cánh thì để checkout chính **đang ở base và sạch**. Nếu không, nó chỉ báo "sẵn sàng hạ cánh"
  kèm lệnh để bạn chạy.
- Một goal là một kết quả. Hai việc không liên quan thì giao hai goal.
- **Việc trải nhiều repo** (khi chưa có Director): mở một Supervisor cho mỗi repo, giao mỗi bên phần của nó, và chép
  **y hệt từng chữ** contract chung (API, event) vào cả hai yêu cầu. Supervisor các repo không nhắn cho nhau; cần gì ở
  repo kia thì nó hỏi bạn.

## 4. Theo dõi, trả lời, đổi ý

- Hỏi thẳng Supervisor, hoặc trong repo chạy `mw status` (mọi goal chưa xong) và `mw status --goal G03` (≤30 dòng: lane,
  round, trạng thái, receipt mới nhất, D# đã đạt).
- **File là nguồn sự thật:** `~/.mingwei/repos/<repo_id>/` gồm `goals/`, `lanes/<lane>/brief-r1.md`,
  `handback-r1.md`, `receipts/`, `journal/`. Danh sách agent trong app chỉ là phản chiếu.
- **Chỉ nói chuyện với Supervisor.** Nhắn thẳng Lead hay Peer làm lệch bản ghi.
- Câu hỏi gửi bạn theo khuôn `decision-needed`, tối đa 15 dòng, có lựa chọn và đề xuất. Bạn trả lời Supervisor; nó ghi
  câu trả lời vào goal trước rồi mới chuyển xuống. Phần việc không bị câu hỏi chặn vẫn chạy tiếp.
- Đổi tiêu chí giữa chừng: nói với Supervisor. Dòng cũ chuyển sang `History`; chỉ giữ một dòng hiện hành cho mỗi mã. Phần việc bị ảnh hưởng cần đánh giá lại trong vòng mới hoặc hủy theo quyết định của bạn.
- Goal dài có **tick**: Supervisor tự thức dậy 30 phút một lần để kiểm, nghiệm thu và mở việc kế. Nó báo bạn khi hai tick
  liền không có gì chuyển động.

## 5. Phanh và quyền

Phanh là loại việc agent **phải hỏi bạn trước**. Ngoài phanh thì nó tự quyết và ghi lại vào `decisions.md`.

| Mã | Phanh | Ví dụ |
|---|---|---|
| P1 | Dữ liệu thật, migration, schema | `DROP`, backfill |
| P2 | Auth, bảo mật, secret | đổi luồng login, quyền |
| P3 | Contract công khai | API, event, định dạng file |
| P4 | Tiền, quota trả phí | gọi API tính tiền |
| P5 | Push, merge trên remote, deploy, release, tag | `git push` |
| P6 | Gửi tin ra ngoài nhóm | email, comment PR |
| P7 | Đổi định nghĩa "xanh" | sửa CI, gate, lint config; nới hay xoá test; sửa ba file ở §2 |
| P8 | Cấu hình toàn máy | `brew install`, `~/.zshrc`, `~/.paseo` |

- **Mở phanh cho một goal:** nói rõ phạm vi trong yêu cầu, ví dụ "được push nhánh `mw/G03` lên origin", "được thêm
  migration bảng `deal_tags`". Supervisor chép nguyên văn vào mục Granted. Quyền này **không** tự chuyển sang goal sau.
- **Push:** viết thành câu riêng, ví dụ **Được push nhánh `mw/G03` lên origin.** hoặc `push origin mw/G03`. Supervisor chép nguyên câu trong dấu nháy kép sau `P5:`. Đích và nhánh phải khớp chính xác. Gộp local, “no push”, câu thiếu đích hoặc cách diễn đạt không nhận diện được không mở quyền; khi đó cần xin lại, không tự diễn giải.
- **Quyền thường trực** của một repo: ghi ở `~/.mingwei/repos/<repo_id>/grants.md`, kèm ngày và phạm vi. Với push, chép nguyên dòng `P5:` từ đó. Nếu lời Owner của goal có câu chứa `push` hoặc `đẩy` mà không phải chỉ thị rõ ràng cho đúng đích, `mw` dừng cả khi đã có quyền thường trực.
- **Thêm** một check mới (lint, type, test) mà đang qua thì không cần hỏi; nới hay tắt check thì cần (P7).
- `mw-guard` chặn bằng máy những việc quan trọng nhất: agent không `git push` ngoài `mw push`, Supervisor không ghi code,
  không xoá worktree khi chưa qua `mw wt-check`.
- **Bậc niềm tin** của repo đi từ 0 tới 5 và quyết định mức tự chạy. Repo mới luôn ở bậc 0: Supervisor đọc kỹ mọi
  handback. Goal qua đêm chỉ từ bậc 4. Bảng đầy đủ ở `system-design.md` §15.5.

## 6. Kết thúc một goal

1. Bạn nhận báo cáo ≤10 dòng: đã đạt D# nào, bằng chứng, việc tự quyết, rủi ro.
2. **Hạ cánh:** nhánh `mw/G03` đã được gộp vào base local (hoặc bạn nhận lệnh để tự gộp, xem §3).
3. **Push:** bạn tự `git push`, hoặc mở P5 để Supervisor chạy `mw push --goal G03`. Lệnh này kiểm câu Granted, kiểm
   base không đi sau origin, quét secret, kiểm goal đã xong.
4. **Dọn:** worktree của lane bị archive sau khi `mw wt-check` qua. Nhánh `mw/G03*` và receipt được giữ; muốn xoá nhánh
   thì nói rõ, hoặc tự `git branch -D $(git branch --list 'mw/G03*' --format='%(refname:short)')`.

## 7. Dừng và sự cố

- **Dừng một goal:** nói "STOP" với Supervisor. Nó dừng tick, huỷ agent con cháu, giữ bằng chứng, báo phần còn dở.
- **Supervisor không trả lời:** trong repo chạy `mw halt --goal G03` và làm theo các lệnh nó in ra (`paseo stop` từng
  agent con, `paseo schedule pause`, `paseo archive` Supervisor).
- **Paseo khởi động lại** (tự cập nhật): lượt đang chạy bị cắt, không tự làm tiếp.
  - Goal có tick: không cần làm gì; tick kế tiếp (≤30 phút) gửi lại việc cho agent bị cắt.
  - Goal không có tick: mở lại Supervisor ở cùng repo và nói "Tiếp goal G03, đọc `<đường dẫn goal>`".
- **Đóng Supervisor không dừng goal**: các Lead vẫn chạy. Mở Supervisor mới và nói "nhận goal G03"; nó tự lo phần còn
  lại. Muốn dừng hẳn thì nói STOP trước khi đóng.

Sự cố hay gặp (bảng đầy đủ ở `runbook.md` §9):

| Thấy gì | Làm gì |
|---|---|
| `mw doctor` thoát `3` | Đọc dòng `FAIL`/`BLOCKED`; nó nói cách sửa. Paseo vừa lên bản mới thì chờ kit kiểm bản đó (`runbook.md` §7) |
| `git push` của agent bị chặn | Đúng thiết kế: mở P5 cho goal đó, hoặc tự push |
| Agent báo xong mà không có kết quả | Chạy `mw doctor` (phòng pi, provider). Đừng tạo agent thứ hai làm cùng việc khi chưa chắc agent cũ đã dừng |
| `repo_id … belongs to <đường dẫn khác>` | Repo vừa đổi chỗ (§8 bước 3), hoặc hai repo trùng `repo_id` (đổi `repo_id` trong `.mingwei.json`, P7) |
| Worktree còn lại sau khi archive | `mw wt-check <đường dẫn> --target <nhánh>`; chỉ xoá khi qua |

## 8. Đổi tên hoặc chuyển thư mục repo

Đường dẫn tuyệt đối được ghi ở nhiều nơi. Sau khi đổi, ví dụ `~/vector/web` → `~/vector/vector-hub-web`:

1. **Worktree của git:** `git -C <repo mới> worktree list`. Dòng nào trỏ vào chỗ không còn thì chạy
   `git -C <repo mới> worktree repair <đường dẫn worktree>…`, hoặc xoá worktree không cần nữa.
2. **Paseo:** thêm project ở đường dẫn mới trong app (`paseo project ls` để xem). Agent tạo ở đường dẫn cũ không dùng
   tiếp được; tạo agent mới.
3. **mingwei:** `~/.mingwei/repos/<repo_id>/repo.json` nhớ checkout cũ, và `mw` từ chối khi thấy khác (để hai repo
   không dùng chung dữ liệu). Cùng một repo chỉ đổi chỗ thì sửa trường `"checkout"` trong file đó sang đường dẫn mới.
4. **Docker Compose:** tên project mặc định là tên thư mục. `compose.yaml` không có `name:` thì `docker compose up` ở
   thư mục mới tạo project mới với volume **rỗng**; dữ liệu cũ vẫn ở project cũ. Dùng `docker compose -p <tên cũ> up`,
   hoặc thêm `name:` vào file (thay đổi của repo, cả team thấy).
5. **Script và launchd** có đường dẫn tuyệt đối: tìm bằng
   `rg -l '<đường dẫn cũ>' ~/Library/LaunchAgents ~/vector/.run`.

## 9. Lệnh `mw` bạn có thể dùng

Chạy trong repo (hoặc `mw -C <thư mục> …`). Mã thoát: `0` PASS, `1` FAIL, `2` gọi sai, `3` BLOCKED (môi trường chưa đúng).

| Lệnh | Làm gì |
|---|---|
| `mw doctor` | Máy và repo đã đủ cho mingwei chưa (chỉ đọc) |
| `mw status` / `mw status --goal G03` | Goal chưa xong / chi tiết một goal |
| `mw verify --gate quick` | Chạy gate nhanh và ghi receipt cho commit hiện tại |
| `mw wt-check <dir> --target <nhánh>` | Worktree xoá được chưa mà không mất gì |
| `mw pause --goal G03` | Supervisor kiểm hồ sơ và chuyển sang chờ bạn; không phải STOP |
| `mw halt --goal G03` | Các bước dừng khẩn một goal |
| `mw push --goal G03` | Push có kiểm P5 (agent dùng; bạn tự push thì không cần) |
| `mw stats` | Số đo của repo: rework mỗi handback, quyết định đầu và cuối của lane và scope, lỗi lọt sau nghiệm thu, lane thiếu bản ghi, thời gian check |

Các lệnh còn lại (`check-brief`, `check-handback`, `check-goal`, `accept`, `recheck`, `delta`, `new`) do agent dùng:
`mw <lệnh> -h`.

## 10. Điều kiện đánh giá pilot

Các lượt trong lab không tính vào pilot. Trước khi quyết định mở rộng, cần đo **ít nhất 5 lane thật**
trên một repo ([roadmap, mốc 3](slp-roadmap.md#6-mốc-3--năm-lane-thật-và-quyết-định-mở-rộng)):

1. Adopt một repo (§2), giao vài goal nhỏ tới vừa (§3).
2. Sau ít nhất 5 lane, so với ngưỡng đề xuất (`system-design.md` §17.3). `mw stats` tách `lanes` và `scopes`.
   `first decision ACCEPT` và `latest decision ACCEPT` chia cho mọi ID đã có quyết định, kể cả chưa từng được nhận.
   Quyết định đầu của người giao không cho biết lần chạy `check-handback` đầu của người viết có qua hay không.

| Số đo | Đạt | Cần xem lại | Lấy từ |
|---|---|---|---|
| Phiếu qua `check-handback` lần đầu | ≥ 70% | < 50% | Ghi riêng lần chạy đầu; thiếu dữ liệu thì để chưa biết |
| Rework mỗi handback | ≤ 0,5 | > 1 | `mw stats`, dòng `lanes`: số quyết định REWORK / số cặp (lane, vòng) đã có quyết định |
| Lane "chết im lặng" (không ai biết nó dừng) | 0 | bất kỳ | tự đếm |
| Câu hỏi gửi bạn đúng là phanh | ≥ 80% | < 60% | tự đếm |
| Thủ tục của lane nhỏ so với phần việc | ≤ 2× | > 2× | tự ước |

Ngoài số đo, đếm thêm **số tin bạn phải gửi cho mỗi goal xong**. Cao hơn lúc làm tay nghĩa là kit đang tốn sức bạn hơn.

## 11. Hỏi nhanh

- **Mỗi lần mở repo có phải setup gì không?** Không. Chỉ adopt một lần (§2). Mỗi goal chỉ cần base đã pull và một
  Supervisor.
- **Repo đã adopt có dùng agent thường được không?** Được. Luật mingwei chỉ áp lên agent mở bằng profile `mw-*`.
- **Có phải viết goal hay brief không?** Không. Bạn nói bằng lời thường; Supervisor viết file.
- **Agent có tự push hay deploy không?** Không, trừ khi bạn mở P5 cho đúng goal đó.
- **Model nào, đổi ở đâu?** Cố định theo vai (bạn chốt 2026-12-09):

  | Vai | Model · thinking (model đầu là mặc định) |
  |---|---|
  | Supervisor, Lead | Claude Opus 5.5 · high |
  | Peer | DeepSeek V4.1 Flash · high; Hive DeepSeek V4.1 Flash · high (dự phòng); Claude Sonnet 5.5 · high (`mw-peer-strong`) |
  | Reviewer | GLM 5.4 · max; GLM 5.3 · max (dự phòng) |
  | Scout | Claude Haiku 5.5 · high; DeepSeek V4.1 Flash · low (dự phòng) |

  App chỉ hiện các model này cho provider `mw-*`, và `mw-guard` chặn agent tạo hay đổi sang model hoặc mức
  thinking khác. Muốn đổi: sửa `paseo/providers.json` và `paseo/profiles.json` trong kit rồi chạy
  `./install apply`; đổi trong app không đủ.
- **Gỡ mingwei khỏi một repo?** Xoá ba file ở §2 bằng một commit (P7, bạn làm). Dữ liệu ở `~/.mingwei/repos/<repo_id>/`
  xoá tay nếu không cần.
- **Hoàn tác lần cài gần nhất?** Trong thư mục kit, chạy `./install rollback`.
