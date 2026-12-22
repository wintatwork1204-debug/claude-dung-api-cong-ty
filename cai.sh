#!/usr/bin/env bash
# Cài phần giao việc cho API công ty. Chạy lại nhiều lần được. Không đụng settings.json, không đụng đăng nhập.
#   bash cai.sh                    cài hoặc cập nhật; thiếu key thì hỏi trong terminal
#   bash cai.sh --dung-san [số]    thiếu key thì lấy key có sẵn trên máy, không hỏi
#   bash cai.sh --doi-key [số]     lấy lại key dù đã có; không lấy được thì giữ key cũ
# Mã thoát: 0 xong; 2 cờ sai; 3 thiếu key hoặc địa chỉ; 4 chưa đổi được key; 5 dấu trong CLAUDE.md hỏng nên chưa cập nhật luật
set -euo pipefail
case "${1:-}" in ""|--dung-san|--doi-key) ;; *) echo "Không có cờ $1. Dùng: bash cai.sh [--dung-san [số] | --doi-key [số]]" >&2; exit 2;; esac
D="$(cd "$(dirname "$0")" && pwd)"; C="$HOME/.claude"; F="$C/secrets/claude-cong-ty.env"; L="$C/CLAUDE.md"
mkdir -p "$C/bin" "$C/secrets"; chmod 700 "$C/secrets"
for f in claude-worker.sh kiem_may.py; do
  if [ -f "$C/bin/$f" ] && ! cmp -s "$D/$f" "$C/bin/$f"; then cp "$C/bin/$f" "$C/bin/$f.cu-$(date +%y%m%d%H%M%S)"; fi
  install -m 755 "$D/$f" "$C/bin/$f"
done
G="$C/api-cong-ty.md"  # bảng model và cách chọn, luật trong CLAUDE.md trỏ tới file này
if [ -f "$G" ] && ! cmp -s "$D/API-CONG-TY.md" "$G"; then cp "$G" "$G.cu-$(date +%y%m%d%H%M%S)"; fi
install -m 644 "$D/API-CONG-TY.md" "$G"
if [ ! -e "$F" ]; then (umask 077; cp "$D/claude-cong-ty.env.example" "$F"); echo "Đã tạo file key từ mẫu: $F"; fi
chmod 600 "$F"
co() { grep -qE "^$1=.+" "$F"; }
co_key() { co ANTHROPIC_API_KEY || co ANTHROPIC_AUTH_TOKEN; }
du() { co ANTHROPIC_BASE_URL && co_key; }
doi=0; luat=0
if [ "${1:-}" = "--doi-key" ]; then python3 -I "$D/dien_key.py" "$F" "$@" || doi=4
elif ! du && { [ -n "${1:-}" ] || [ -t 0 ]; }; then python3 -I "$D/dien_key.py" "$F" "$@" || true; fi
python3 -I "$D/cap_nhat_luat.py" "$L" "$D/luat-cho-claude.md" "$D"/luat-cu/*.md || luat=$?
khac="Key ở file khác thì chạy bash cai.sh"
if ! du; then
  thieu=""; co_key || thieu="key"; co ANTHROPIC_BASE_URL || thieu="${thieu:+$thieu và }địa chỉ"
  echo; echo "CHƯA XONG: thiếu $thieu. Script đã cài, chỉ còn phần này."
  echo "Đã tìm ở: $(python3 -I "$D/dien_key.py" --cho-tim)"
  echo "$khac rồi dán đường dẫn file đó. Cũng có thể tự điền vào $F"
  exit 3
fi
if [ $doi != 0 ]; then echo; echo "CHƯA ĐỔI KEY: không lấy được key mới, vẫn giữ key cũ. $khac --doi-key rồi dán đường dẫn file đó."; exit $doi; fi
if [ $luat != 0 ]; then echo; echo "CHƯA XONG: key và script đã có, còn luật trong CLAUDE.md chưa cập nhật (xem lỗi ở trên)."; exit $luat; fi
echo "Cài xong. Kiểm lại: python3 $C/bin/kiem_may.py --thu-that"
