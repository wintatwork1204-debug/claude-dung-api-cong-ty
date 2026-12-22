#!/usr/bin/env bash
# Worker Claude chạy bằng API key công ty cấp (tách khỏi đăng nhập thuê bao của các phiên chính).
# Key người dùng tự đặt trong ~/.claude/secrets/claude-cong-ty.env (quyền 600), dạng:
#     ANTHROPIC_API_KEY=...
#     ANTHROPIC_BASE_URL=https://...     (chỉ cần nếu công ty cấp địa chỉ riêng)
# Key được đưa cho claude CLI qua biến ANTHROPIC_AUTH_TOKEN, không bao giờ nằm trên dòng lệnh.
# Script không bao giờ in key. Agent không mở file key.
# Dùng:
#   bash ~/.claude/bin/claude-worker.sh kiem
#        liệt kê model key gọi được và thử mỗi model một câu ngắn
#   bash ~/.claude/bin/claude-worker.sh chay <model> "<đề bài>" [cờ thêm của claude…]
#        chạy `claude -p` ở thư mục hiện tại bằng key công ty; kết quả in ra stdout
#        tối đa 30 phút, đổi bằng CLAUDE_CONG_TY_PHUT=<số phút> (0 là không giới hạn); hết giờ thì mã 124
#        lỗi của claude ghi ở ~/.claude/logs/claude-worker (giữ 7 ngày), chỉ hiện khi mã thoát khác 0
#        mỗi lượt thêm một dòng vào nhat-ky.tsv ở đó: giờ, model, mức nghĩ, số giây, mã thoát (không ghi đề bài)
#        không nạp MCP cài trên máy, để worker không tự gửi gì ra ngoài; cần MCP thì đặt CLAUDE_CONG_TY_MCP=1
set +x
if [ "$1" = chay ] && [ -n "$CLAUDE_CONG_TY_WORKER" ]; then
  echo "Đang ở trong worker API công ty nên không gọi thêm worker. Tự làm việc được giao." >&2; exit 13
fi
F="$HOME/.claude/secrets/claude-cong-ty.env"
if [ ! -f "$F" ]; then
  echo "CHƯA CÓ KEY: tạo file $F (chmod 600) với dòng ANTHROPIC_API_KEY=…" >&2; exit 10
fi
doc() { grep -E "^$1=" "$F" | tail -1 | cut -d= -f2- | tr -d '\r' | sed -e 's/^["'\'']//' -e 's/["'\'']$//'; }
KEY="$(doc ANTHROPIC_API_KEY)"; TOKEN="$(doc ANTHROPIC_AUTH_TOKEN)"; BASE="$(doc ANTHROPIC_BASE_URL)"
if [ -z "$KEY" ] && [ -z "$TOKEN" ]; then echo "File key không có ANTHROPIC_API_KEY hay ANTHROPIC_AUTH_TOKEN" >&2; exit 11; fi
BASE="${BASE:-https://api.anthropic.com}"; BASE="${BASE%/}"; BASE="${BASE%/v1}"   # claude CLI và script tự thêm /v1
CAU="Bạn là WORKER chạy bằng API công ty. Tự làm hết việc được giao, không gọi claude-worker.sh, không giao cho agent khác. Bỏ qua các luật điều phối, giao việc trong CLAUDE.md."

goi() {  # $1 số giây, $2 đường dẫn, còn lại: cờ curl. Key đi qua stdin (curl ≥ 7.55)
  local han="$1" duong="$2"; shift 2
  { [ -z "$KEY" ] || printf 'x-api-key: %s\n' "$KEY"; [ -z "$TOKEN" ] || printf 'authorization: Bearer %s\n' "$TOKEN"
    printf 'anthropic-version: 2023-06-01\n'; } | curl -s -m "$han" -H @- "$BASE$duong" "$@"
}

tao_log() {  # đặt LOG; không tạo được thì để trống, stderr hiện thẳng như thường
  local d="$HOME/.claude/logs/claude-worker"
  LOG="$d/$(date +%Y%m%d-%H%M%S)-$$.log"
  { mkdir -p "$d" && chmod 700 "$d" && (umask 077; : > "$LOG"); } 2>/dev/null || { LOG=""; return; }
  find "$d" -type f -name '*.log' -mmin +10080 -delete 2>/dev/null
}

chay_claude() {  # $1 model, $2 đề bài, còn lại: cờ thêm
  local m="$1" de="$2" phut="${CLAUDE_CONG_TY_PHUT:-30}" p ma cau="$CAU" co=() mcp=(--strict-mcp-config) muc=- giay; shift 2
  [ "$CLAUDE_CONG_TY_MCP" = 1 ] && mcp=()
  [[ "$phut" =~ ^[0-9]+([.][0-9]+)?$ ]] || { echo "CLAUDE_CONG_TY_PHUT phải là số phút, ví dụ 60 (0 là không giới hạn)" >&2; return 12; }
  while [ $# -gt 0 ]; do  # claude chỉ nhận một câu nối thêm, nên gộp câu người gọi truyền với câu worker
    case "$1" in
      --append-system-prompt|--append-system-prompt-file)
        [ $# -ge 2 ] || { echo "$1 thiếu giá trị" >&2; return 12; }
        if [ "$1" = --append-system-prompt ]; then cau+=$'\n\n'"$2"
        else [ -r "$2" ] || { echo "Không đọc được file $2" >&2; return 12; }; cau+=$'\n\n'"$(cat -- "$2")"; fi
        shift 2 ;;
      --append-system-prompt=*) cau+=$'\n\n'"${1#*=}"; shift ;;
      --append-system-prompt-file=*) set -- --append-system-prompt-file "${1#*=}" "${@:2}" ;;
      --mcp-config|--mcp-config=*|--strict-mcp-config) mcp=(); co+=("$1"); shift ;;  # người gọi tự chọn MCP
      --effort) muc="${2:--}"; co+=("$1"); shift ;;
      --effort=*) muc="${1#*=}"; co+=("$1"); shift ;;
      *) co+=("$1"); shift ;;
    esac
  done
  tao_log; SECONDS=0
  ( [ -z "$LOG" ] || exec 2>>"$LOG"
    unset ANTHROPIC_API_KEY
    export ANTHROPIC_AUTH_TOKEN="${TOKEN:-$KEY}" ANTHROPIC_BASE_URL="$BASE" CLAUDE_CONG_TY_WORKER=1
    exec timeout -k 10 "${phut}m" claude -p "$de" --model "$m" --append-system-prompt "$cau" "${mcp[@]}" "${co[@]}" ) <&0 &
  p=$!  # chạy nền rồi chờ, để Ctrl-C hay lệnh dừng từ ngoài vẫn tới được claude (timeout tách nhóm tiến trình)
  trap 'kill -TERM "$p" 2>/dev/null' INT TERM HUP
  wait "$p"; ma=$?
  while kill -0 "$p" 2>/dev/null; do wait "$p"; ma=$?; done
  trap - INT TERM HUP; giay=$SECONDS
  # claude không chịu dừng thì timeout phải ép, khi đó mã là 137
  if [ $ma = 137 ] && awk -v s=$giay -v p="$phut" 'BEGIN { exit !(p > 0 && s >= p * 60) }'; then ma=124; fi
  if [ -n "$LOG" ]; then (umask 077; printf '%s\t%s\t%s\t%s\t%s\n' "$(date '+%F %T')" "$m" "$muc" "$giay" "$ma" >> "${LOG%/*}/nhat-ky.tsv") 2>/dev/null; fi
  [ $ma = 0 ] && return 0
  if [ $ma = 124 ]; then echo "HẾT GIỜ: worker chạy quá $phut phút nên bị dừng. Cần lâu hơn thì đặt CLAUDE_CONG_TY_PHUT=<số phút>, 0 là không giới hạn." >&2; fi
  if [ -n "$LOG" ]; then tail -n 20 "$LOG" >&2; echo "Worker thoát mã $ma. Log: $LOG" >&2; fi
  return $ma
}
case "$1" in
  kiem)
    echo "Địa chỉ API: $BASE"
    ds=$(goi 20 "/v1/models?limit=100" \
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
      kq=$(goi 60 "/v1/messages" -H "content-type: application/json" \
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
  *) sed -n '2,16p' "$0" ;;
esac
