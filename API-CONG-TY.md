# API công ty có gì (đo thật 22/12/2026)

Đây là cùng họ model với tài khoản Claude, chạy qua máy chủ công ty. Dùng nó không trừ hạn mức tài khoản. Chỉ gọi được khi ở mạng công ty hoặc bật VPN.

| Gọi bằng tên | Model thật | Dùng cho | Mức nghĩ nên đặt |
|---|---|---|---|
| `claude-pro` | Opus 5.6 | code khó, viết, soát, phân tích, nghiên cứu | `--effort high` |
| `claude-balance` | Sonnet 5.6 | việc cơ học: đếm, gom, đối chiếu, sửa hàng loạt | `--effort medium` |
| `claude-fast` | Haiku 5.5 | việc rất ngắn, rất dễ | `--effort low` |

- **Chỉ gọi bằng ba tên trên.** Gọi thẳng tên thật như `claude-opus-5-6` thì bị treo. Danh sách model của máy chủ chỉ trả về ba tên này, nên không thấy "Opus" không có nghĩa là không có Opus.
- **Hỏi model "bạn là ai" không đáng tin.** Muốn biết model thật đang chạy: `python3 ~/.claude/bin/kiem_may.py`. Công ty có thể đổi model phía sau tên gọi.
- **Cỡ:** vào tối đa 1 triệu token, ra tối đa 128 nghìn token, giống nhau ở cả ba. Dòng `unrecognized_model` của Claude Code vô hại.
- **`claude-pro` ngang phiên chính** nếu phiên chính cũng chạy Opus 5.6. Giao việc khó cho nó không giảm chất lượng, miễn là đề đủ thông tin.

## Worker làm được gì
| Làm được | Không làm được |
|---|---|
| Đọc, sửa file; chạy lệnh được cho phép | Thấy hội thoại của phiên chính |
| Tìm web, đọc trang web (`--allowedTools WebSearch WebFetch`) | Chrome, Sheet, Gmail, Notion và tiện ích khác của tài khoản |
| Đọc ảnh, PDF trong máy | Hỏi lại người dùng giữa chừng |
| Chạy nhiều worker song song | Dùng MCP cài trên máy, trừ khi đặt `CLAUDE_CONG_TY_MCP=1` |

- Mỗi lần gọi worker nạp sẵn khoảng 45 nghìn token (công cụ, luật, `CLAUDE.md`; đo trên một máy có `CLAUDE.md` dài). Vì vậy gộp việc nhỏ vào một lượt, đừng gọi mỗi việc một worker.
- Một lượt ngắn mất vài giây, cộng thời gian mở. Việc dài có thể mất nhiều phút, nên chạy ở nền.

## Chọn cách làm
1. Một hai lệnh là xong, hoặc cần Chrome, Sheet, Gmail, Notion: phiên chính tự làm.
2. Cần phán đoán, code khó, viết: giao `claude-pro`.
3. Có quy tắc rõ, kiểm được bằng máy: giao `claude-balance`, chia nhiều worker nếu việc tách được.
4. Muốn chấm chéo: hai model này cùng họ với phiên chính, nên dễ sai giống nhau. Cần góc nhìn khác thì dùng model hãng khác.

## Chưa biết, hỏi người cấp key
Hạn mức tiền hoặc số lượt của từng key, và quy định về dữ liệu được phép đưa vào API.
