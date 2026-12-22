#!/usr/bin/env bash
# Cài phần giao việc cho API công ty. Chạy lại nhiều lần được. Không đụng settings.json, không đụng đăng nhập.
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
dien() {  # $1 tên biến, $2 giá trị: ghi qua python để ký tự lạ trong key không làm hỏng file
  V="$2" python3 -I - "$1" "$F" <<'PY'
import os, re, sys
ten, f = sys.argv[1:]; s = open(f, encoding="utf-8").read(); d = ten + "=" + os.environ["V"].strip()
s = re.sub(rf"(?m)^{ten}=.*$", lambda m: d, s, count=1) if re.search(rf"(?m)^{ten}=", s) else s.rstrip("\n") + "\n" + d + "\n"
open(f, "w", encoding="utf-8").write(s)
PY
}
if [ -t 0 ] && ! co ANTHROPIC_BASE_URL; then read -rp "Địa chỉ API công ty (Enter để bỏ qua): " v; [ -z "$v" ] || dien ANTHROPIC_BASE_URL "$v"; fi
if [ -t 0 ] && ! co ANTHROPIC_API_KEY && ! co ANTHROPIC_AUTH_TOKEN; then read -rsp "Key công ty (gõ hoặc dán, màn hình không hiện; Enter để bỏ qua): " v; echo; [ -z "$v" ] || dien ANTHROPIC_API_KEY "$v"; fi
unset v
if [ -f "$L" ] && grep -q "claude-worker.sh" "$L"; then echo "CLAUDE.md đã có luật dùng API công ty, giữ nguyên."
else
  if [ -f "$L" ]; then cp "$L" "$L.cu-$(date +%y%m%d%H%M%S)"; printf '\n' >> "$L"; fi
  cat "$D/luat-cho-claude.md" >> "$L"; echo "Đã thêm luật vào $L"
fi
if co ANTHROPIC_BASE_URL && { co ANTHROPIC_API_KEY || co ANTHROPIC_AUTH_TOKEN; }; then echo "Cài xong. Kiểm lại: python3 $C/bin/kiem_may.py --thu-that"
else echo "Cài xong, còn thiếu key hoặc địa chỉ. Điền vào $F (hoặc chạy lại bash cai.sh), rồi kiểm: python3 $C/bin/kiem_may.py --thu-that"; fi
