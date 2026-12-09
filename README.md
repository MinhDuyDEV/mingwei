# mingwei

Kit quy trình đa agent chạy thuần trên Paseo với pi — một Owner, nhiều repo: Supervisor (một repo) hoặc
Director (việc nhiều repo) → Lead → Peer/Reviewer/Scout. Bạn nhắn Supervisor hay Director tuỳ việc. Phiên bản Paseo
và pi dùng được: `paseo/tested-versions.json`.

- `docs/guide.md` — hướng dẫn sử dụng: đưa repo vào, giao việc, phanh, sự cố. Bắt đầu từ đây.
- `docs/system-design.md` — thiết kế hệ thống v4.3 (bản để dựng, theo hai lát: §19.3).
- `docs/runbook.md` — cách dùng hằng ngày và xử lý sự cố; `docs/glossary.md` — thuật ngữ.
- `docs/analysis.md` — phân tích các repo tham khảo và các quyết định.
- `docs/research/` — ghi chú đọc sâu kèm `path:line`.
- `docs/experiments.md` — thí nghiệm và đối chiếu nguồn: máy, phiên bản, lệnh, kết quả.

Trạng thái (2026-12-09): code lát 1 (việc một repo) đã cài lên máy chính; eval lát 1 ở `docs/experiments.md` X47.
Director ở lát 2, chưa dựng.

- `tools/mw` — CLI: receipt, các check quanh brief/handback/goal, `accept`, `push`, `status`, `doctor`.
- `install` — `plan | apply | verify | rollback`, kể cả `--lab DIR` để cài vào một daemon lab.
- `extensions/mw-guard.ts` — extension của pi chặn lệnh và công cụ Paseo theo vai.
- `skills/mw-*` — `mw-goal`, `mw-recover`, `mw-adopt-repo`; `templates/repo/` — file cho repo đích.
- `eval/` — 15 kịch bản §17.2 chạy trên daemon lab (`eval/run list`).
- `AGENTS.md` — luật cho người sửa kit; `DECISIONS.md` — các ADR.

Kiểm trước khi commit: `python3 -m unittest discover -s tests` và `node --test tests/guard.test.mjs`.
