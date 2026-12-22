#!/usr/bin/env bash
# Cài phần giao việc cho API công ty. Chạy lại nhiều lần được. Không đụng settings.json, không đụng đăng nhập.
set -euo pipefail
D="$(cd "$(dirname "$0")" && pwd)"; C="$HOME/.claude"; F="$C/secrets/claude-cong-ty.env"; L="$C/CLAUDE.md"
mkdir -p "$C/bin" "$C/secrets"; chmod 700 "$C/secrets"
for f in claude-worker.sh kiem_may.py; do
  if [ -f "$C/bin/$f" ] && ! cmp -s "$D/$f" "$C/bin/$f"; then cp "$C/bin/$f" "$C/bin/$f.cu-$(date +%y%m%d%H%M%S)"; fi
  install -m 755 "$D/$f" "$C/bin/$f"
done
if [ ! -e "$F" ]; then
  (umask 077; printf '# Tự điền, không gửi file này cho ai\nANTHROPIC_API_KEY=\nANTHROPIC_BASE_URL=\n' > "$F")
  echo "Đã tạo mẫu key: $F"
fi
if [ -f "$L" ] && grep -q "claude-worker.sh" "$L"; then echo "CLAUDE.md đã có luật dùng API công ty, giữ nguyên."
else
  if [ -f "$L" ]; then cp "$L" "$L.cu-$(date +%y%m%d%H%M%S)"; printf '\n' >> "$L"; fi
  cat "$D/luat-cho-claude.md" >> "$L"; echo "Đã thêm luật vào $L"
fi
echo "Cài xong. Còn hai việc tự làm: điền key vào $F, rồi chạy: python3 $C/bin/kiem_may.py --thu-that"
