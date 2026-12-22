# Claude tài khoản điều phối, API công ty làm việc

Bạn vẫn chat với Claude Code trong Antigravity bằng tài khoản Claude như thường. Khi có việc nặng, Claude tự giao cho worker chạy bằng API công ty rồi kiểm lại. Không phải chuyển qua lại giữa hai nguồn.

## Cần có
- Linux (viết cho Linux Mint, Ubuntu), Antigravity, extension Claude Code đã đăng nhập tài khoản Claude.
- Key API công ty của riêng bạn và địa chỉ API. Máy đã điền sẵn thì khỏi tìm lại; chưa có thì hỏi người cấp key.
- Đang ở mạng công ty hoặc bật VPN.

## Cách nhanh: để Claude cài
Mở Claude Code trong Antigravity (đã đăng nhập tài khoản Claude), dán nguyên đoạn này:

```text
Cài giúp mình bộ https://github.com/wintatwork1204-debug/claude-dung-api-cong-ty
1. git clone vào ~/claude-dung-api-cong-ty (có rồi thì git pull), đọc README.md, cai.sh, dien_key.py, kiem_may.py trước khi chạy.
2. Chạy python3 kiem_may.py và nói ngắn gọn máy mình còn thiếu gì.
3. Chạy bash cai.sh --dung-san. Máy mình có sẵn key và địa chỉ API công ty thì cho phép dùng luôn. Có nhiều key thì hỏi mình chọn số mấy.
4. Nếu máy chưa có key: bảo mình tự mở terminal chạy bash ~/claude-dung-api-cong-ty/cai.sh để dán key, rồi chờ mình báo xong.
5. Chạy python3 kiem_may.py --thu-that. Mục nào THIẾU thì sửa theo gợi ý; cần sudo, đăng nhập, hoặc gỡ dòng ANTHROPIC_ ở chỗ cũ thì hỏi mình trước.
Không mở, không in key hay file trong ~/.claude/secrets, và không bảo mình dán key vào khung chat.
Xong thì báo ĐỦ hay chưa, và nhắc mình mở phiên Claude mới.
```

## Tự cài bằng tay
Mở terminal, chạy:

```bash
git clone https://github.com/wintatwork1204-debug/claude-dung-api-cong-ty.git ~/claude-dung-api-cong-ty
cd ~/claude-dung-api-cong-ty
python3 kiem_may.py   # xem máy còn thiếu gì, chỉ đọc
bash cai.sh           # cài script và luật cho Claude
```

Máy chưa có git thì chạy `sudo apt install git curl` trước.

Sau đó:
1. Phần key, `cai.sh` lo ngay trong terminal, key không hiện ra màn hình:
   - Máy đã có sẵn key và địa chỉ công ty (trong `.bashrc`, `settings.json` của Claude, cài đặt Antigravity…): nó tự tìm ra và hỏi có dùng luôn không, bấm Enter là xong. Sau đó gỡ các dòng đó ở chỗ cũ, để phiên chính chạy bằng tài khoản Claude.
   - Key nằm ở file khác: dán đường dẫn file đó.
   - Máy chưa có: dán địa chỉ, rồi dán key.
   - Đổi key về sau: sửa `~/.claude/secrets/claude-cong-ty.env` (mẫu: `claude-cong-ty.env.example`). Đừng dán key vào khung chat.
2. Kiểm lại, có giao thử một việc nhỏ: `python3 kiem_may.py --thu-that`
3. Báo ĐỦ thì mở phiên Claude mới trong Antigravity và làm việc bình thường.

Cập nhật bản mới: `cd ~/claude-dung-api-cong-ty && git pull && bash cai.sh`

Dòng nào báo THIẾU đều có cách sửa ở ngay bên dưới. Kết quả kiểm không chứa key hay email, nên chụp gửi người hỗ trợ được.

## Nên biết
- Phiên chính vẫn tốn hạn mức tài khoản, chỉ ít hơn. Hết hạn mức thì phiên chính dừng, dù API công ty vẫn chạy.
- Đừng đặt `ANTHROPIC_API_KEY` trong `.bashrc` hay `settings.json`: cả phiên chính sẽ chuyển sang API. Công cụ kiểm có báo lỗi này.
- Bỏ cài: xóa đoạn giữa hai dòng `api-cong-ty` trong `~/.claude/CLAUDE.md`, xóa `claude-worker.sh` và `kiem_may.py` trong `~/.claude/bin`, và file key.
