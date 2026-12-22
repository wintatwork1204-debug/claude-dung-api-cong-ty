#!/usr/bin/env bash
# Worker Claude chạy bằng API key công ty cấp (tách khỏi đăng nhập thuê bao của các phiên chính).
# Key người dùng tự đặt trong ~/.claude/secrets/claude-cong-ty.env (quyền 600), dạng:
#     ANTHROPIC_API_KEY=...
#     ANTHROPIC_BASE_URL=https://...     (chỉ cần nếu công ty cấp địa chỉ riêng)
# Key được đưa cho claude CLI qua ANTHROPIC_AUTH_TOKEN.
# Script không bao giờ in key. Agent không mở file key.
# Dùng:
#   bash ~/.claude/bin/claude-worker.sh kiem
#        liệt kê model key gọi được và thử mỗi model một câu ngắn
#   bash ~/.claude/bin/claude-worker.sh chay <model> "<đề bài>" [cờ thêm của claude…]
#        chạy `claude -p` ở thư mục hiện tại bằng key công ty; kết quả in ra stdout
set +x
F="$HOME/.claude/secrets/claude-cong-ty.env"
if [ ! -f "$F" ]; then
  echo "CHƯA CÓ KEY: tạo file $F (chmod 600) với dòng ANTHROPIC_API_KEY=…" >&2; exit 10
fi
doc() { grep -E "^$1=" "$F" | tail -1 | cut -d= -f2- | tr -d '\r' | sed -e 's/^["'\'']//' -e 's/["'\'']$//'; }
KEY="$(doc ANTHROPIC_API_KEY)"; TOKEN="$(doc ANTHROPIC_AUTH_TOKEN)"; BASE="$(doc ANTHROPIC_BASE_URL)"
if [ -z "$KEY" ] && [ -z "$TOKEN" ]; then echo "File key không có ANTHROPIC_API_KEY hay ANTHROPIC_AUTH_TOKEN" >&2; exit 11; fi
BASE="${BASE:-https://api.anthropic.com}"; BASE="${BASE%/}"; BASE="${BASE%/v1}"   # claude CLI và script tự thêm /v1
chay_claude() {  # $1 model, $2 đề bài, còn lại: cờ thêm
  local m="$1" de="$2"; shift 2
  env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN -u ANTHROPIC_BASE_URL \
      ANTHROPIC_AUTH_TOKEN="${TOKEN:-$KEY}" ANTHROPIC_BASE_URL="$BASE" \
      claude -p "$de" --model "$m" "$@"
}
case "$1" in
  kiem)
    echo "Địa chỉ API: $BASE"
    ds=$(curl -s -m 20 "$BASE/v1/models?limit=100" ${KEY:+-H "x-api-key: $KEY"} ${TOKEN:+-H "Authorization: Bearer $TOKEN"} -H "anthropic-version: 2023-06-01" \
         | python3 -I -c 'import sys,json
try:
    d=json.load(sys.stdin)
    if "data" in d: print("\n".join(x.get("id","?") for x in d["data"]))
    else: print("LOI " + json.dumps(d.get("error",d),ensure_ascii=False)[:200])
except Exception as e: print("LOI không đọc được trả lời: "+str(e)[:80])')
    echo "Model trả về từ /v1/models:"; echo "$ds" | sed 's/^/  /'
    case "$ds" in LOI*|"") echo "Không lấy được danh sách; thử trực tiếp các tên thường gặp."; ds="claude-fable-5-2 claude-opus-5-5 claude-sonnet-5-5 claude-haiku-5-5";; esac
    for m in $ds; do
      s=$(date +%s)
      kq=$(curl -s -m 60 "$BASE/v1/messages" ${KEY:+-H "x-api-key: $KEY"} ${TOKEN:+-H "Authorization: Bearer $TOKEN"} -H "anthropic-version: 2023-06-01" -H "content-type: application/json" \
           -d "{\"model\":\"$m\",\"max_tokens\":40,\"messages\":[{\"role\":\"user\",\"content\":\"Trả lời đúng một dòng: bạn là model nào (tên đầy đủ)?\"}]}" \
           | python3 -I -c 'import sys,json
try:
    d=json.load(sys.stdin)
    if "content" in d: print("OK | model trả về: "+str(d.get("model"))+" | tự nhận: "+d["content"][0].get("text","")[:80].replace("\n"," "))
    else: print("LỖI | "+json.dumps(d.get("error",d),ensure_ascii=False)[:160])
except Exception as e: print("LỖI | "+str(e)[:80])')
      echo "  $m → $kq ($(( $(date +%s)-s )) giây)"
    done ;;
  chay)
    [ $# -lt 3 ] && { echo "Dùng: claude-worker.sh chay <model> \"<đề bài>\" [cờ thêm]" >&2; exit 12; }
    shift; chay_claude "$@" ;;
  *) sed -n '2,12p' "$0" ;;
esac
