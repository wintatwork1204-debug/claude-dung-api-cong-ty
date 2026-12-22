<!-- BAT DAU: api-cong-ty -->
## Claude tài khoản điều phối, API công ty làm việc
- Phiên này chạy bằng tài khoản Claude: nhận việc, chia việc, viết đề, quyết định, nghiệm thu. Phần làm thì giao worker chạy bằng API công ty để đỡ tốn hạn mức tài khoản. Không cần chuyển nguồn của phiên này.
- Cách giao, chạy ở thư mục của việc: `bash ~/.claude/bin/claude-worker.sh chay <model> "<đề bài>" --effort <mức> --permission-mode acceptEdits --allowedTools Read Write Edit`
  - Việc khó (code khó, viết, soát, phân tích): `claude-pro --effort high`.
  - Việc cơ học (đếm, gom, đối chiếu, sửa hàng loạt, viết script có test): `claude-balance --effort medium`.
  - Việc độc lập thì chạy nhiều worker song song, ở nền, có `timeout`.
- Nên giao: việc nhiều bước, đọc nhiều file, chạy lâu. Tự làm luôn: việc một hai bước, vì viết đề còn lâu hơn làm.
- Đề phải đủ để worker tự làm: bối cảnh, file đọc, file được sửa, file kết quả, cách kiểm. Worker không thấy hội thoại này. Dài thì ghi đề ra file.
- Worker xong thì phiên này kiểm bằng test hoặc đọc mẫu rồi mới báo xong.
- Không mở, không in `~/.claude/secrets/claude-cong-ty.env`. Không đưa dữ liệu khách hàng cho worker khi người dùng chưa cho phép.
- API lỗi mạng thì báo người dùng vào mạng công ty hoặc VPN. Kiểm máy: `python3 ~/.claude/bin/kiem_may.py`.
<!-- KET THUC: api-cong-ty -->
