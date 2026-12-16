# Ghi chú đọc sâu: cách tái lập và kiểm lại

Năm tài liệu nền dưới đây ghi 133 mục từ 11 repo tham khảo, kèm `path:line` ở đúng commit ghim.
`system-design.md` dẫn chúng bằng ký hiệu [T], [P], [E], [A], [S], [L], [K]… (bảng ký hiệu ở đầu file đó).

| File | Nguồn | Số mục |
|---|---|---|
| `tropero-pteam.md` | tropero [T], paseo-team-orchestration [P] | #1–#32 |
| `epistex-alliance.md` | epistex [E], alliance-work [A] | #1–#35 |
| `poteto.md` | poteto-kit [K] | #1–#20 |
| `pstack.md` | pstack (cursor/plugins, bản gốc của [K]) | #1–#17 |
| `slp-piggery-litter-paseo.md` | paseo-slp-plugin, piggery, litter, paseo-supervision, codex-room-setup | T1–T29 |

Ghi chú bổ sung cho [SLP vNext](../slp-vnext.md): [cách làm của Lauren Tan](lauren-tan.md),
[bản đồ pstack](pstack-slp.md) và [khả năng phối hợp giữa Paseo và Pi](paseo-pi-slp.md).

## Commit ghim

Cùng bảng với `analysis.md` phụ lục A. Đã đối chiếu với HEAD của remote ngày 2026-12-06 (`experiments.md` §4.1).

| Repo | Commit |
|---|---|
| sting8k/piggery | `2f8941e` |
| MinhDuyDEV/litter | `33dee19` (ghi chú ở đây); `system-design.md` v4.1–v4.3 trích thêm ở `3f71037` |
| sting9k/tropero | `472854d` |
| linhlban150612/epistex | `fa16ff4` |
| haohao3k/alliance-work | `f9fc871` |
| duongvm57/paseo-slp-plugin | `2a7a869` |
| Minnyat/paseo-team-orchestration | `862f01f` |
| hoangnb24/paseo-supervision | `0ea5d7f` |
| hoangnb24/codex-room-setup | `8025d15` |
| epistex-dev/poteto-kit | `7d0e290` |
| cursor/plugins (`pstack/`) | `e8c120c` (2026-12-09, pstack v0.15.51) |
| getpaseo/paseo | tag `v0.19.3` (commit `18371323b`); trước đó `v0.19.2` (`47f784a`) |

### Bổ sung cho [SLP vNext 0B.1](paseo-pi-slp.md) · 15/12/2026

- `getpaseo/paseo`: `v0.20.2` (`6d9c2f71d92937a95bd2309d6f8e924eb20ef4e6`) và `v0.21.3` (`78ce8ef31e010c3aaa8045b946b644d2a57e6db1`).
- `cursor/plugins`: `0a7e681e52d45436846fd182ca728e7d5b5f7435`, cây `pstack/` `defc4895e1ba72b7192d051a9560ee9d0c6ad363` như [bản đồ nguồn](pstack-slp.md).
- Pi: đọc bản phân phối `@earendil-works/pi-coding-agent@1.10.0` trong `~/.pi/agent/install/releases/1.10.0/node_modules/` (không dùng Git checkout). SHA-256 của `package.json`: `ab92bd8e2927d7e19cae49ab1193430cf8482f924b08aa6f2b670f9d79bfdd7f`.

## Tái lập

```bash
mkdir -p /tmp/wf-research && cd /tmp/wf-research
while read -r repo sha; do
  dir=${repo/\//_}
  git clone -q "git@github.com:$repo.git" "$dir" && git -C "$dir" checkout -q "$sha"
done <<'EOF'
sting8k/piggery 2f8941e
MinhDuyDEV/litter 33dee19
sting9k/tropero 472854d
linhlban150612/epistex fa16ff4
haohao3k/alliance-work f9fc871
duongvm57/paseo-slp-plugin 2a7a869
Minnyat/paseo-team-orchestration 862f01f
hoangnb24/paseo-supervision 0ea5d7f
hoangnb24/codex-room-setup 8025d15
epistex-dev/poteto-kit 7d0e290
cursor/plugins e8c120c
EOF
git clone -q https://github.com/getpaseo/paseo.git paseo   # trích dẫn mã đọc bằng: git show v0.19.3:<path>
```

Xem một trích dẫn: `sed -n '<a>,<b>p' <dir>/<path>`. Với Paseo, luôn đọc ở tag (`git show v0.19.3:<path>`),
không đọc ở `main`: hai nhánh khác nhau hàng trăm commit (`experiments.md` §4.2).

## Lần kiểm gần nhất

- 2026-12-07: kiểm **mọi** mục ở bốn file với các bản clone trên; số từ khớp `wc -w`. Kết quả và các chỗ đã sửa ở
  `experiments.md` §4.5.
- Khi sửa một mục, ghi lại `path:line` theo commit ghim. Đổi commit ghim thì kiểm lại toàn bộ trích dẫn của repo đó.
