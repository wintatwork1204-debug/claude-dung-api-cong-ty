#!/usr/bin/env bash
# Cài phần giao việc cho API công ty: bash cai.sh [--dung-san [số]]. Chạy lại nhiều lần được. Không đụng settings.json, không đụng đăng nhập.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; C="$HOME/.claude"; F="$C/secrets/claude-cong-ty.env"; L="$C/CLAUDE.md"
mkdir -p "$C/bin" "$C/secrets"; chmod 700 "$C/secrets"
for f in claude-worker.sh kiem_may.py; do
  if [ -f "$C/bin/$f" ] && ! cmp -s "$D/$f" "$C/bin/$f"; then cp "$C/bin/$f" "$C/bin/$f.cu-$(date +%y%m%d%H%M%S)"; fi
  install -m 755 "$D/$f" "$C/bin/$f"
done
if [ ! -e "$F" ]; then (umask 077; cp "$D/claude-cong-ty.env.example" "$F"); echo "Đã tạo file key từ mẫu: $F"; fi
chmod 600 "$F"
co() { grep -qE "^$1=.+" "$F"; }
du() { co ANTHROPIC_BASE_URL && { co ANTHROPIC_API_KEY || co ANTHROPIC_AUTH_TOKEN; }; }
if ! du; then
  if [ "${1:-}" = "--dung-san" ]; then python3 -I "$D/dien_key.py" "$F" "${2:-}"  # lấy key có sẵn trên máy, không hỏi
  elif [ -t 0 ]; then python3 -I "$D/dien_key.py" "$F"; fi
fi
if [ -f "$L" ] && grep -q "claude-worker.sh" "$L"; then echo "CLAUDE.md đã có luật dùng API công ty, giữ nguyên."
else
  if [ -f "$L" ]; then cp "$L" "$L.cu-$(date +%y%m%d%H%M%S)"; printf '\n' >> "$L"; fi
  cat "$D/luat-cho-claude.md" >> "$L"; echo "Đã thêm luật vào $L"
fi
if du; then echo "Cài xong. Kiểm lại: python3 $C/bin/kiem_may.py --thu-that"
else echo "Cài xong, còn thiếu key hoặc địa chỉ. Điền vào $F (hoặc chạy lại bash cai.sh), rồi kiểm: python3 $C/bin/kiem_may.py --thu-that"; fi
