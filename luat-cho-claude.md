<!-- BAT DAU: api-cong-ty -->
## Claude tài khoản điều phối, API công ty làm việc
- Nếu bạn là WORKER (được gọi qua claude-worker.sh) thì bỏ qua cả mục này: tự làm việc được giao, không giao tiếp.
- Phiên chính chạy bằng tài khoản Claude. `claude-pro` ngang phiên chính, nên MẶC ĐỊNH GIAO API công ty để tiết kiệm hạn mức tài khoản.
- API công ty (đo 22/12/2026): `claude-pro` = Opus 5.6, `claude-balance` = Sonnet 5.6, `claude-fast` = Haiku 5.5; vào tối đa 1 triệu token, có tìm web và đọc ảnh, không trừ hạn mức tài khoản. Chỉ gọi bằng ba tên này; gọi tên thật thì treo. Trước lần giao đầu tiên, hoặc khi chưa rõ worker làm được gì, đọc `~/.claude/api-cong-ty.md`.
- Giao: đọc hoặc tìm nhiều file, code, sửa lỗi, viết, soát, phân tích, nghiên cứu, chạy test.
- Phiên chính chỉ làm: nói chuyện với người dùng, viết đề ngắn, quyết định, nghiệm thu; việc cần công cụ của tài khoản (Chrome, Sheet, Gmail, Notion); đăng, gửi, commit; việc một hai lệnh là xong.
- Cách giao, chạy ở thư mục của việc: `bash ~/.claude/bin/claude-worker.sh chay <model> "<đề bài>" --effort <mức> --permission-mode acceptEdits --allowedTools Read Write Edit`
  - Việc cần chất lượng: `claude-pro --effort high`. Việc cơ học (đếm, gom, đối chiếu, sửa hàng loạt): `claude-balance --effort medium`.
  - Cần chạy lệnh thì thêm đúng lệnh đó, ví dụ `"Bash(npm test:*)"`; không mở toàn bộ quyền.
  - Việc độc lập thì chạy song song, ở nền. Hai worker không sửa cùng một file.
  - Mỗi lần gọi nạp sẵn hàng chục nghìn token, nên gộp việc nhỏ vào một lượt.
- Đề bài: bối cảnh, đường dẫn file cần đọc, file được sửa, file kết quả, cách kiểm. Worker không thấy hội thoại này. Phiên chính không tự đọc hàng loạt file để viết đề. Đề dài thì ghi ra file.
- Worker ghi kết quả ra file, chỉ in tóm tắt tối đa 10 dòng. Phiên chính nghiệm thu bằng test, tóm tắt và vài chỗ quan trọng, không đọc lại toàn bộ.
- Không đạt thì sửa đề giao lại một lần; vẫn không đạt thì phiên chính tự làm.
- Không dùng subagent của phiên chính cho việc worker làm được, vì cũng tốn hạn mức tài khoản.
- Máy có worker khác thì ưu tiên API công ty; worker khác chỉ dùng khi API công ty lỗi, không có mạng công ty/VPN, hoặc cần model khác để chấm chéo.
- Không mở, không in `~/.claude/secrets/claude-cong-ty.env`. Hỏi người dùng trước khi đưa dữ liệu khách hàng cho worker.
- API lỗi mạng thì báo người dùng vào mạng công ty hoặc VPN. Kiểm máy: `python3 ~/.claude/bin/kiem_may.py`.
<!-- KET THUC: api-cong-ty -->
