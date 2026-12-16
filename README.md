# mingwei

Mingwei điều phối một đội agent trên Paseo với Pi. Bạn giao mục tiêu cho Supervisor trong một repo.
Lead thực hiện cùng Peer, Reviewer và Scout. Đội phải đưa ra bằng chứng kiểm thử trước khi nghiệm thu.

**Hiện trạng:** có [luồng Director, kiểm vùng và nhịp giới hạn](docs/runbook.md#pilot-coordination) để thử riêng trong lab. Chưa mở pilot sản phẩm, chưa chứng nhận Paseo 0.21.5 / Pi 1.10.0. `--slice 2` không phải cấu hình mặc định. Xem [roadmap](docs/slp-roadmap.md) và [phiên bản đã kiểm](paseo/tested-versions.json).

- `docs/guide.md` — hướng dẫn sử dụng: đưa repo vào, giao việc, phanh, sự cố. Bắt đầu từ đây.
- [Thiết kế lại Mingwei](docs/mingwei-redesign.md) — phân tích pstack, thay đổi trong kit và điều kiện mở pilot.
- [Chọn phương pháp và kiểm chứng](docs/methods.md) — `mw method`, `mw verify-plan`, kiểm hành vi và mô hình hữu hạn.
- `docs/system-design.md` — thiết kế hệ thống v4.3 (bản để dựng, theo hai lát: §19.3).
- `docs/runbook.md` — cách dùng hằng ngày và xử lý sự cố; `docs/glossary.md` — thuật ngữ.
- `docs/analysis.md` — phân tích các repo tham khảo và các quyết định.
- `docs/research/` — ghi chú đọc sâu kèm `path:line`.
- `docs/experiments.md` — thí nghiệm và đối chiếu nguồn: máy, phiên bản, lệnh, kết quả.

## Thành phần

- `tools/mw` — CLI: receipt, các check quanh brief/handback/goal, `accept`, `push`, `status`, `doctor`.
- `install` — `plan | apply | verify | rollback`, kể cả `--lab DIR` để cài vào một daemon lab.
- `extensions/mw-guard.ts` — extension của pi chặn lệnh và công cụ Paseo theo vai.
- `skills/mw-*` — `mw-goal`, `mw-method`, `mw-verify`, `mw-formal-verify`, `mw-recover`, `mw-adopt-repo`; `templates/repo/` — file cho repo đích.
- `eval/` — 15 kịch bản §17.2 chạy trên daemon lab (`eval/run list`).
- `AGENTS.md` — luật cho người sửa kit; `DECISIONS.md` — các ADR.

[Kiểm trước khi commit](AGENTS.md#checks-before-a-commit): test Python, test Guard và `./install plan`.
