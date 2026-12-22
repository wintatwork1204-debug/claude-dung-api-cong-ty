# Claude tài khoản điều phối, API công ty làm việc

Bạn vẫn chat với Claude Code trong Antigravity bằng tài khoản Claude như thường. Claude giao phần việc nặng cho worker chạy bằng API công ty rồi kiểm lại. Không phải chuyển qua lại giữa hai nguồn.

## Cần có
- Linux (viết cho Linux Mint, Ubuntu), Antigravity, extension Claude Code đã đăng nhập tài khoản Claude.
- Key API công ty của riêng bạn và địa chỉ API. Máy đã điền sẵn thì khỏi tìm lại; chưa có thì hỏi người cấp key.
- Đang ở mạng công ty hoặc bật VPN.

## API công ty có gì
Cùng họ model với tài khoản Claude, nên giao việc khó cho nó không phải là hạ chất lượng (đo 22/12/2026):

| Tên gọi | Model thật | Dùng cho |
|---|---|---|
| `claude-pro` | Opus 5.6 | code khó, viết, soát, phân tích |
| `claude-balance` | Sonnet 5.6 | việc cơ học, chạy song song |
| `claude-fast` | Haiku 5.5 | việc rất ngắn |

Cả ba đọc tối đa 1 triệu token, tìm được web, đọc được ảnh, không trừ hạn mức tài khoản. Chỉ gọi bằng ba tên này. Worker làm được gì và cách chọn: [API-CONG-TY.md](API-CONG-TY.md); `cai.sh` chép file này vào `~/.claude/api-cong-ty.md` để Claude đọc khi giao việc.

## Cách nhanh: để Claude cài
Mở Claude Code trong Antigravity (đã đăng nhập tài khoản Claude), dán nguyên đoạn này:

```text
Cài giúp mình bộ https://github.com/wintatwork1204-debug/claude-dung-api-cong-ty
1. git clone vào ~/claude-dung-api-cong-ty (có rồi thì git pull), đọc README.md, API-CONG-TY.md, cai.sh, dien_key.py, cap_nhat_luat.py, claude-worker.sh, kiem_may.py trước khi chạy.
2. Chạy python3 kiem_may.py và nói ngắn gọn máy mình còn thiếu gì. Máy đã cài bản cũ thì vẫn làm tiếp các bước dưới để cập nhật.
3. Chạy bash cai.sh --dung-san. Máy mình có sẵn key và địa chỉ API công ty thì cho phép dùng luôn. Có nhiều key thì hỏi mình chọn số mấy.
4. Mã thoát 3 nghĩa là thiếu key hoặc địa chỉ, phần còn lại đã cài xong. Khi đó bảo mình tự mở terminal chạy bash ~/claude-dung-api-cong-ty/cai.sh để dán key hoặc đường dẫn file có key, rồi chờ mình báo xong.
5. Chạy python3 kiem_may.py --thu-that. Mục nào THIẾU thì sửa theo gợi ý; cần sudo, đăng nhập, đổi quyền file, hoặc gỡ dòng ANTHROPIC_ ở chỗ cũ thì hỏi mình trước.
6. Máy có nút chuyển "Claude: Tài khoản" thì không tự gỡ key trong settings.json, chỉ nhắc mình bấm nút đó. Máy không có nút này thì bỏ qua, không cần cài nút.
Không mở, không in key hay file trong ~/.claude/secrets, và không bảo mình dán key vào khung chat.
Xong thì báo ĐỦ hay chưa, nói ngắn gọn API công ty có những model nào và từ giờ bạn sẽ giao việc gì cho nó, rồi nhắc mình mở phiên Claude mới.
```

## Tự cài bằng tay
Máy chưa có git thì chạy `sudo apt install git curl` trước. Mở terminal, chạy:

```bash
git clone https://github.com/wintatwork1204-debug/claude-dung-api-cong-ty.git ~/claude-dung-api-cong-ty
cd ~/claude-dung-api-cong-ty
python3 kiem_may.py              # xem máy còn thiếu gì, chỉ đọc
bash cai.sh                      # cài script, key và luật cho Claude
python3 kiem_may.py --thu-that   # kiểm lại, giao thử mỗi model một việc nhỏ
```

`cai.sh` lo phần key ngay trong terminal, key không hiện ra màn hình:
- Máy đã có sẵn key và địa chỉ công ty (cài đặt của Claude, của Antigravity, `.bashrc`…): nó tự tìm ra, bấm Enter là dùng luôn.
- Key nằm ở file khác: dán đường dẫn file đó.
- Chưa có ở đâu: dán địa chỉ, rồi dán key.

Kiểm báo ĐỦ thì mở phiên Claude mới và làm việc bình thường. Dòng nào báo THIẾU hay CẦN XEM đều có cách sửa ngay bên dưới. Kết quả kiểm không chứa key hay email, nên chụp gửi người hỗ trợ được.

## Cập nhật
```bash
cd ~/claude-dung-api-cong-ty && git pull && bash cai.sh
```

Lệnh này thay script và đoạn luật nằm giữa hai dấu `BAT DAU: api-cong-ty` và `KET THUC: api-cong-ty` trong `~/.claude/CLAUDE.md`, có lưu bản cũ bên cạnh. Phần ngoài hai dấu giữ nguyên. Dòng bạn tự thêm ở giữa được chuyển xuống mục "Phần tự thêm cho API công ty" ngay bên dưới. Luật bạn tự viết, không có hai dấu, thì không bị đụng tới.

## Đổi key
```bash
cd ~/claude-dung-api-cong-ty && bash cai.sh --doi-key
```

Không lấy được key mới thì key cũ vẫn giữ nguyên. Đừng dán key vào khung chat.

## Mã thoát của cai.sh
| Mã | Nghĩa |
|---|---|
| 0 | Xong |
| 2 | Gõ sai cờ, chưa làm gì |
| 3 | Thiếu key hoặc địa chỉ; script đã cài |
| 4 | Chưa đổi được key, vẫn dùng key cũ |
| 5 | Dấu trong `CLAUDE.md` bị thiếu hoặc lặp, nên chưa cập nhật luật |

## Nên biết
- Luật chỉ có hiệu lực ở phiên mới hoặc sau khi Reload Window.
- Chrome, Sheet, Gmail, Notion do phiên chính làm; worker không có các công cụ này.
- Phiên chính chỉ điều phối, nên có thể chạy Sonnet cho đỡ tốn; việc khó đã có `claude-pro`.
- Phiên chính vẫn tốn hạn mức tài khoản, chỉ ít hơn. Hết hạn mức thì phiên chính dừng, dù API công ty vẫn chạy. Máy có nút chuyển chế độ thì lúc đó tạm chuyển phiên sang API key được.
- Muốn thêm luật riêng thì viết ngoài hai dấu `api-cong-ty`.
- Mỗi worker chạy tối đa 30 phút. Đổi bằng `CLAUDE_CONG_TY_PHUT=60` đặt trước lệnh, 0 là không giới hạn. Hết giờ thì mã thoát là 124.
- Worker lỗi thì xem log ở `~/.claude/logs/claude-worker/`, tự xóa sau 7 ngày. File `nhat-ky.tsv` ở đó ghi mỗi lượt giao: giờ, model, mức nghĩ, số giây, mã thoát.
- Worker không nạp MCP cài trên máy, để không tự gửi gì ra ngoài. Cần MCP thì đặt `CLAUDE_CONG_TY_MCP=1` trước lệnh.
- Đừng đặt `ANTHROPIC_API_KEY` trong `.bashrc`: cả phiên chính sẽ chuyển sang API. Máy có nút chuyển chế độ thì bấm về "Claude: Tài khoản", đừng gỡ key bằng tay.
- Máy không có nút chuyển chế độ thì không cần cài nút. Cách làm này luôn để phiên chính ở tài khoản, nên không phải chuyển.
- Bỏ cài: xóa đoạn giữa hai dấu `api-cong-ty` trong `~/.claude/CLAUDE.md`, xóa `claude-worker.sh` và `kiem_may.py` trong `~/.claude/bin`, file `~/.claude/api-cong-ty.md`, và file `~/.claude/secrets/claude-cong-ty.env`.
