#!/usr/bin/env python3
"""Thử bộ cài: python3 thu/thu_cai.py [-v]. Chỉ dùng HOME giả, key giả (đều có chữ BIMAT), lệnh giả; không gọi mạng, không tốn tiền."""
import fcntl, os, pty, re, select, shutil, signal, stat, subprocess, sys, tempfile, termios, time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K, T, U = "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"
KEYF = ".claude/secrets/claude-cong-ty.env"
u = "http://cty:8080"
NHA, KQ = tempfile.mkdtemp(prefix="thu-cai-"), []


def bao(ten, ok, chi_tiet=""):
    KQ.append(bool(ok)); print("ĐẠT " if ok else "HỎNG", ten, flush=True)
    if not ok or "-v" in sys.argv: print(chi_tiet)


def nha(files):
    h = tempfile.mkdtemp(dir=NHA)
    for f, t in files.items(): viet(h, f, t)
    return h


def viet(h, f, t, quyen=0o600):
    p = os.path.join(h, f); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as x: x.write(t if isinstance(t, bytes) else t.encode())
    os.chmod(p, quyen)


def doc(h, f):
    try:
        with open(os.path.join(h, f), "rb") as x: return x.read().decode()
    except OSError: return ""


def key(h): return dict(re.findall(r"(?m)^(ANTHROPIC_\w+)=(.*)$", doc(h, KEYF)))
def moi_truong(h, env={}, path="/usr/bin:/bin"): return {"HOME": h, "PATH": path, "LANG": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", **env}


def chay(h, lenh, env={}, path="/usr/bin:/bin", vao=None, cwd=None):
    """Chạy không có terminal. Trả mã thoát, stdout, stderr."""
    kw = {"input": vao} if vao is not None else {"stdin": subprocess.DEVNULL}
    p = subprocess.run(lenh, capture_output=True, text=True, env=moi_truong(h, env, path), cwd=cwd or h, timeout=60, start_new_session=True, **kw)
    return p.returncode, p.stdout, p.stderr


def cai(h, *co, **kw):
    ma, o, e = chay(h, ["bash", R + "/cai.sh", *co], **kw)
    return ma, o + e


def thu(ten, files, nhap, env={}, mong=None, co=(), ma=None):
    """Chạy cai.sh trong terminal giả, gõ lần lượt các dòng trong nhap."""
    h = nha(files); goc = {f: doc(h, f) for f in files if f != KEYF or not co}
    m, s = pty.openpty()
    p = subprocess.Popen(["bash", R + "/cai.sh", *co], stdin=s, stdout=s, stderr=s, env=moi_truong(h, env), start_new_session=True,
                         preexec_fn=lambda: fcntl.ioctl(0, termios.TIOCSCTTY, 0)); os.close(s)
    o, t0, q, last = b"", time.time(), list(nhap), time.time()
    while time.time() - t0 < 20:
        if select.select([m], [], [], .1)[0]:
            try: b = os.read(m, 4096)
            except OSError: break
            if not b: break
            o += b; last = time.time()
        elif q and time.time() - last > .4: os.write(m, (q.pop(0).replace("~~", h) + "\n").encode()); last = time.time()
    p.wait(5); os.close(m); o = o.decode(); d = key(h)
    ok = d == mong and stat.S_IMODE(os.stat(os.path.join(h, KEYF)).st_mode) == 0o600 and "BIMAT" not in o
    ok = ok and all(doc(h, f) == t for f, t in goc.items()) and not q and ma in (None, p.returncode)
    bao(ten, ok, f"{o}\n{d} còn {q} mã {p.returncode}")


def json_key(k, ten=T): return '{"env":{"%s":"%s","%s":"%s"}}' % (ten, k, U, u)
def shell_key(k): return f"export {K}={k}\nexport {U}={u}\n"
def file_key(k): return f"{K}={k}\n{U}={u}\n"


# ---- 13 ca cũ: hỏi trong terminal
k = r"BIMAT&e\y/$1"; tr = {K: "", U: ""}; sj = json_key("BIMAT1")
thu("có trong .bashrc, Enter", {".bashrc": f"export {K}='{k}'\nexport {U}={u} # x\n"}, [""], mong={K: k, U: u})
thu("có trong settings.json (token)", {".claude/settings.json": sj}, [""], mong={K: "", U: u, T: "BIMAT1"})
thu("Antigravity settings", {".config/Antigravity/User/settings.json": '{ // c\n"claudeCode.environmentVariables":[{"name":"%s","value":"BIMAT2"},\n{"name":"%s","value":"%s"}]}' % (K, U, u)}, [""], mong={K: "BIMAT2", U: u})
thu("biến môi trường", {}, [""], env={K: "BIMAT3", U: u}, mong={K: "BIMAT3", U: u})
thu("hai key khác nhau, chọn 2", {".claude/settings.json": sj, ".bashrc": shell_key("BIMAT4")}, ["2"], mong={K: "BIMAT4", U: u})
thu("có sẵn nhưng từ chối, tự dán", {".claude/settings.json": sj}, ["k", u, k], mong={K: k, U: u})
thu("key cá nhân không kèm địa chỉ: không đề nghị", {".bashrc": f"export {K}=BIMAT5\n"}, ["", ""], mong=tr)
thu("trỏ thẳng Anthropic: không đề nghị", {".bashrc": f"export {K}=BIMAT5\nexport {U}=https://api.anthropic.com\n"}, ["", ""], mong=tr)
thu("dòng đã chú thích: bỏ qua", {".bashrc": f"# export {K}=BIMAT5\n# export {U}={u}\n"}, ["", ""], mong=tr)
thu("dán cả dòng export", {}, [f'export {U}="{u}"', f'export {K}="BIMAT6"'], mong={K: "BIMAT6", U: u})
thu("dán đường dẫn file", {"du-an/.env": file_key("BIMAT7")}, ["~~/du-an/.env"], mong={K: "BIMAT7", U: u})
thu("địa chỉ sai dạng", {}, ["cty:8080", "BIMAT8"], mong={K: "BIMAT8", U: ""})
thu("đã đủ thì không hỏi", {KEYF: file_key("BIMAT9")}, [], mong={K: "BIMAT9", U: u})

# ---- lấy key có sẵn, không có terminal
h = nha({".claude/settings_key.json": sj, ".claude/settings_account.json": "{}"}); ma, o = cai(h, "--dung-san")
bao("key chỉ ở settings_key.json, --dung-san", ma == 0 and key(h) == {K: "", U: u, T: "BIMAT1"} and "BIMAT" not in o and "Nên gỡ" not in o and "Bấm nút" not in o, o)

h = nha({".claude/settings_key.json": sj, ".claude/settings.json": sj, ".claude/settings_account.json": "{}"}); ma, o = cai(h, "--dung-san")
bao("hai file trùng key: gộp, nhắc bấm nút", ma == 0 and key(h).get(T) == "BIMAT1" and "Claude: Tài khoản" in o and "Nên gỡ" not in o and "(sửa" not in o, o)

h = nha({".claude/settings.json": sj, ".claude/settings_cu.json": sj}); ma, o = cai(h, "--dung-san")
bao("không có nút chuyển: vẫn nhắc gỡ settings.json, không nhắc file khác", ma == 0 and "Nên gỡ" in o and "settings.json" in o and "settings_cu.json" not in o, o)

h = nha({".claude/settings_key.json": sj, ".claude/settings_cu.json": json_key("BIMATcu")}); os.utime(h + "/.claude/settings_cu.json", (1.75e9, 1.75e9))
ma, o = cai(h, "--dung-san"); ngay = time.strftime("%d/%m/%Y", time.localtime(1.75e9))
bao("hai file khác key: đòi số, có ngày sửa", ma == 3 and key(h) == tr and "--dung-san <số>" in o and f"settings_cu.json (sửa {ngay}" in o and "BIMAT" not in o, o)
ma, o = cai(h, "--dung-san", "2")
bao("hai file khác key: chọn số 2", ma == 0 and key(h).get(T) == "BIMATcu" and "BIMAT" not in o, o)

for co in ((), ("--dung-san",)):
    h = nha({}); ma, o = cai(h, *co)
    bao("không có key: mã 3 và lời rõ " + " ".join(co), ma == 3 and "CHƯA XONG: thiếu key" in o and "settings_key.json" in o and ".bashrc" in o
        and "Key ở file khác thì chạy bash cai.sh rồi dán đường dẫn file đó" in o and os.access(h + "/.claude/bin/claude-worker.sh", os.X_OK) and "BAT DAU" in doc(h, ".claude/CLAUDE.md"), o)
h = nha({KEYF: f"{K}=BIMAT\n{U}=\n"}); ma, o = cai(h)
bao("có key, thiếu địa chỉ: mã 3", ma == 3 and "CHƯA XONG: thiếu địa chỉ" in o and "BIMAT" not in o, o)
h = nha({}); ma, o = cai(h, "--la")
bao("cờ lạ: mã 2, chưa cài gì", ma == 2 and not os.path.exists(h + "/.claude"), o)

# ---- đổi key
cu = {K: "BIMATcu", U: "http://cu:1"}; fcu = f"# ghi chú\n{K}=BIMATcu\n{U}=http://cu:1\n"
h = nha({KEYF: fcu + f"{K}=BIMATlap\n", ".claude/settings_key.json": sj}); ma, o = cai(h, "--doi-key")
sot = [p for p, _, fs in os.walk(h) for f in fs if re.search("BIMATcu|BIMATlap", doc(p, f))]
bao("--doi-key: thay key, không sót key cũ ở đâu", ma == 0 and key(h) == {K: "", U: u, T: "BIMAT1"} and not sot and "# ghi chú" in doc(h, KEYF) and "BIMAT" not in o, f"{o}{sot}")
h = nha({KEYF: fcu}); ma, o = cai(h, "--doi-key")
bao("--doi-key không có key mới: giữ key cũ, mã 4", ma == 4 and doc(h, KEYF) == fcu and "vẫn giữ key cũ" in o, o)
h = nha({KEYF: fcu, ".claude/settings_key.json": sj, ".bashrc": shell_key("BIMAT4")}); ma, o = cai(h, "--doi-key"); giu = doc(h, KEYF) == fcu
ma2, o2 = cai(h, "--doi-key", "2")
bao("--doi-key nhiều key: đòi số, rồi chọn 2", ma == 4 and giu and "--doi-key <số>" in o and ma2 == 0 and key(h) == {K: "BIMAT4", U: u}, o + o2)
thu("--doi-key trong terminal: dán key mới", {KEYF: fcu}, [u, "BIMATmoi"], co=("--doi-key",), ma=0, mong={K: "BIMATmoi", U: u})
thu("--doi-key trong terminal: chỉ đổi key, giữ địa chỉ", {KEYF: fcu}, ["", "BIMATmoi"], co=("--doi-key",), ma=0, mong={K: "BIMATmoi", U: "http://cu:1"})
thu("--doi-key trong terminal: Enter hết thì giữ key cũ", {KEYF: fcu}, ["", ""], co=("--doi-key",), ma=4, mong=cu)
thu("--doi-key trong terminal: có địa chỉ mới, không có key thì giữ cả hai", {KEYF: fcu}, [u, ""], co=("--doi-key",), ma=4, mong=cu)

# ---- cập nhật luật
CM = ".claude/CLAUDE.md"; L22 = doc(R, "luat-cu/2212.md"); LM = doc(R, "luat-cho-claude.md"); KET = "<!-- KET THUC: api-cong-ty -->\n"; MUC = "## Phần tự thêm cho API công ty\n"
def ban_sao(h): return [f for f in os.listdir(h + "/.claude") if f.startswith("CLAUDE.md.cu-")]


def luat(ten, truoc, mong, trong=(), sao=1):
    """Chạy hai lần: lần đầu ra đúng mong, lần sau không đổi gì."""
    h = nha({KEYF: file_key("BIMAT"), CM: truoc}); ma, o = cai(h); r1, s1 = doc(h, CM), ban_sao(h); ma2, o2 = cai(h)
    goc = truoc if isinstance(truoc, str) else truoc.decode()
    bao(ten, ma == ma2 == 0 and r1 == mong and doc(h, CM) == r1 and len(s1) == sao and ban_sao(h) == s1 and all(doc(h + "/.claude", f) == goc for f in s1) and all(x in o for x in trong), f"{o}{o2}{r1}")


d1, d2 = "- Dòng tôi thêm: *A* \\1  \n", "  - Dòng tôi thêm thứ hai\n"
luat("luật 2212, không có dòng tự thêm", "# Của tôi\n  x \n\n" + L22 + "\n## Sau\ny", "# Của tôi\n  x \n\n" + LM + "\n## Sau\ny", ("Đã cập nhật luật",))
ds = L22.splitlines(True); them = "".join(ds[:4] + [d1] + ds[4:8] + [d2] + ds[8:])
luat("luật 2212, có dòng tự thêm", "# Của tôi\n" + them + "\n## Sau\ny\n", "# Của tôi\n" + LM + "\n" + MUC + d1 + d2 + "\n## Sau\ny\n", ("2 dòng", "Phần tự thêm"))
luat("dòng tự thêm, đã có mục từ lần trước: không lặp tiêu đề", them + "\n" + MUC + "- cũ\n", LM + "\n" + MUC + d1 + d2 + "- cũ\n", ("2 dòng",))
luat("dòng tự thêm, hết file không xuống dòng", them.rstrip("\n"), LM + "\n" + MUC + d1 + d2)
luat("dòng tự thêm, file xuống dòng kiểu Windows", ("a\n" + them + "b\n").replace("\n", "\r\n").encode(), ("a\n" + LM + "\n" + MUC + d1 + d2 + "\nb\n").replace("\n", "\r\n"))
luat("CLAUDE.md chưa có luật: thêm vào cuối", "# Của tôi\n", "# Của tôi\n\n" + LM, ("Đã thêm luật",))
luat("đã là bản mới: không đổi, không tạo bản sao", "a\n" + LM + "b\n", "a\n" + LM + "b\n", sao=0)
tv = "# Luật tôi viết\n- dùng bash ~/.claude/bin/claude-worker.sh\n"
luat("luật tự viết, không có dấu: giữ nguyên, cảnh báo", tv, tv, ("CẢNH BÁO", "tự viết"), sao=0)
for ten, t in (("thiếu dấu KET THUC", L22.replace(KET, "")), ("lặp dấu", L22 + L22), ("dấu ngược", KET + "x\n" + L22.replace(KET, ""))):
    h = nha({KEYF: file_key("BIMAT"), CM: t}); ma, o = cai(h)
    bao(f"dấu hỏng ({ten}): không sửa, báo lỗi", ma == 5 and doc(h, CM) == t and not ban_sao(h) and "LỖI" in o, o)

# ---- lệnh giả trong PATH: ghi lại dòng lệnh (và stdin của curl), claude giả làm theo biến GIA_*
GIA = nha({}); P = GIA + ":/usr/bin:/bin"
for ten in ("env", "timeout", "python3"):
    viet(GIA, ten, f'#!/bin/bash\nprintf "%s\\n" "{ten} $*" >> "$HOME/argv"\nexec /usr/bin/{ten} "$@"\n', 0o755)
viet(GIA, "curl", '''#!/bin/bash
printf "%s\\n" "curl $*" >> "$HOME/argv"; cat >> "$HOME/curl-stdin"
case "$*" in *v1/models*) echo '{"data":[{"id":"claude-pro"}]}';; *) echo '{"model":"that","content":[{"text":"chào"}]}';; esac
''', 0o755)
viet(GIA, "claude", '''#!/bin/bash
printf "%s\\n" "claude $*" >> "$HOME/argv"; printf "%s\\0" "$@" > "$HOME/claude-argv"; /usr/bin/env > "$HOME/claude-env"
echo RA; for i in $(seq 1 30); do echo "loi-$i" >&2; done
[ -z "$GIA_DOC" ] || cat
[ -z "$GIA_LAM" ] || { sed -n 2p <<< "$2" > kt.py; /usr/bin/python3 kt.py; }
[ -z "$GIA_NGU" ] || { echo $$ > "$HOME/pid"; exec sleep "$GIA_NGU"; }
exit "${GIA_MA:-0}"
''', 0o755)
W = R + "/claude-worker.sh"
def worker(h, *a, env={}, **kw): return chay(h, ["bash", W, *a], env=env, path=P, **kw)
def tham_so(h): return doc(h, "claude-argv").split("\0")[:-1]
def nha_key(**them): return nha({KEYF: file_key("BIMAT"), **them})
def logs(h): return [os.path.join(h, ".claude/logs/claude-worker", f) for f in sorted(os.listdir(h + "/.claude/logs/claude-worker")) if f.endswith(".log")]


h = nha_key(); ma, o, e = worker(h, "chay", "claude-pro", "đề bài", "--effort", "low", "--allowedTools", "Read", "Bash(npm test:*)")
a, env = tham_so(h), doc(h, "claude-env"); cau = a[a.index("--append-system-prompt") + 1] if "--append-system-prompt" in a else ""
bao("worker: có câu worker, có biến, giữ cờ, stderr im khi mã 0", ma == 0 and o == "RA\n" and e == "" and cau.startswith("Bạn là WORKER chạy bằng API công ty.") and "không gọi claude-worker.sh" in cau
    and a[:4] == ["-p", "đề bài", "--model", "claude-pro"] and a[-5:] == ["--effort", "low", "--allowedTools", "Read", "Bash(npm test:*)"]
    and "CLAUDE_CONG_TY_WORKER=1\n" in env and f"{T}=BIMAT\n" in env and f"{U}={u}\n" in env and f"{K}=" not in env, f"{ma}{o}{e}{a}")
bao("worker: key không nằm trên dòng lệnh nào", "BIMAT" not in doc(h, "argv") and "timeout" in doc(h, "argv") and "30m" in doc(h, "argv"), doc(h, "argv"))
lg = logs(h); q = lambda p: stat.S_IMODE(os.stat(p).st_mode)
bao("worker: log 600 trong thư mục 700", len(lg) == 1 and q(lg[0]) == 0o600 and q(os.path.dirname(lg[0])) == 0o700 and "loi-30" in doc("", lg[0]), lg)

cu8 = os.path.dirname(lg[0]) + "/cu.log"; viet("/", cu8, "x"); os.utime(cu8, (time.time() - 8 * 86400,) * 2)
cu6 = os.path.dirname(lg[0]) + "/gan.log"; viet("/", cu6, "x"); os.utime(cu6, (time.time() - 6 * 86400,) * 2)
viet(h, "cau.txt", "CÂU TỪ FILE"); ma, o, e = worker(h, "chay", "m", "đề", "--append-system-prompt", "CÂU TÔI", "--append-system-prompt=CÂU HAI", "--append-system-prompt-file", h + "/cau.txt", "--verbose")
a = tham_so(h); cau = a[a.index("--append-system-prompt") + 1]
bao("worker: gộp câu người gọi truyền", ma == 0 and sum(x.startswith("--append-system") for x in a) == 1 and all(x in cau for x in ("Bạn là WORKER", "CÂU TÔI", "CÂU HAI", "CÂU TỪ FILE")) and a[-1] == "--verbose", a)
bao("worker: xóa log cũ hơn 7 ngày", not os.path.exists(cu8) and os.path.exists(cu6), logs(h))

NK = ".claude/logs/claude-worker/nhat-ky.tsv"
h = nha_key(); worker(h, "chay", "claude-pro", "đề kín", "--effort", "high"); a = tham_so(h); worker(h, "chay", "m", "đề", "--effort=low", env={"GIA_MA": "7"})
dong = [x.split("\t") for x in doc(h, NK).splitlines()]
bao("worker: mặc định không nạp MCP, giữ mức nghĩ", a.count("--strict-mcp-config") == 1 and a[-2:] == ["--effort", "high"], a)
bao("nhật ký: mỗi lượt một dòng, quyền 600, không có đề bài hay key", [[x[1], x[2], x[4]] for x in dong] == [["claude-pro", "high", "0"], ["m", "low", "7"]] and all(x[3].isdigit() for x in dong)
    and q(h + "/" + NK) == 0o600 and "đề" not in doc(h, NK) and "BIMAT" not in doc(h, NK), doc(h, NK))
h = nha_key(); worker(h, "chay", "m", "đề", env={"CLAUDE_CONG_TY_MCP": "1"}); a = tham_so(h)
bao("worker: CLAUDE_CONG_TY_MCP=1 thì nạp MCP", "--strict-mcp-config" not in a, a)
h = nha_key(); worker(h, "chay", "m", "đề", "--mcp-config", "x.json", "--strict-mcp-config"); a = tham_so(h)
bao("worker: người gọi tự chọn MCP thì giữ nguyên", a[-3:] == ["--mcp-config", "x.json", "--strict-mcp-config"] and a.count("--strict-mcp-config") == 1, a)

h = nha_key(**{".claude/api-cong-ty.md": "bản cũ"}); ma, o = cai(h); ma2, _ = cai(h)
sao = [f for f in os.listdir(h + "/.claude") if f.startswith("api-cong-ty.md.cu-")]
bao("cai.sh: chép api-cong-ty.md, lưu bản cũ đúng một lần", ma == ma2 == 0 and doc(h, ".claude/api-cong-ty.md") == doc(R, "API-CONG-TY.md") and len(sao) == 1 and doc(h, ".claude/" + sao[0]) == "bản cũ", o)

h = nha_key(); ma, o, e = worker(h, "chay", "m", "đề", env={"CLAUDE_CONG_TY_WORKER": "1"})
bao("worker gọi worker: mã 13, không gọi gì", ma == 13 and o == "" and e and not os.path.exists(h + "/argv"), f"{ma}{o}{e}")
h = nha_key(); ma, o, e = worker(h, "chay", "m")
bao("thiếu đề bài: vẫn mã 12", ma == 12 and "Dùng:" in e, e)
h = nha_key(); ma, o, e = worker(h, "chay", "m", "đề", env={"GIA_MA": "7"})
bao("lỗi: giữ mã, in 20 dòng cuối và đường dẫn log", ma == 7 and o == "RA\n" and re.findall(r"loi-(\d+)\n", e) == [str(i) for i in range(11, 31)] and logs(h)[0] in e, f"{ma}{o}{e}")
h = nha_key(); t0 = time.time(); ma, o, e = worker(h, "chay", "m", "đề", env={"GIA_NGU": "30", "CLAUDE_CONG_TY_PHUT": "0.02"})
bao("hết giờ: mã 124, lời rõ", ma == 124 and time.time() - t0 < 10 and "HẾT GIỜ" in e and o == "RA\n", f"{ma}{o}{e}")
h = nha_key(); ma, o, e = worker(h, "chay", "m", "đề", env={"GIA_NGU": "2", "CLAUDE_CONG_TY_PHUT": "0"})
bao("CLAUDE_CONG_TY_PHUT=0: không giới hạn", ma == 0 and "0m" in doc(h, "argv"), f"{ma}{e}")
h = nha_key(); ma, o, e = worker(h, "chay", "m", "đề", env={"CLAUDE_CONG_TY_PHUT": "1h"})
bao("CLAUDE_CONG_TY_PHUT sai: báo, không chạy", ma == 12 and "số phút" in e and not os.path.exists(h + "/claude-argv"), f"{ma}{e}")
h = nha_key(); ma, o, e = worker(h, "chay", "m", "đề", env={"GIA_DOC": "1"}, vao="dữ liệu đưa vào\n")
bao("stdin vẫn tới được claude", ma == 0 and o == "RA\ndữ liệu đưa vào\n", f"{ma}{o}{e}")

h = nha_key(); p = subprocess.Popen(["bash", W, "chay", "m", "đề"], env=moi_truong(h, {"GIA_NGU": "30"}, P), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
t0 = time.time()
while not doc(h, "pid").strip() and time.time() - t0 < 10: time.sleep(.05)
pid = int(doc(h, "pid") or 0); p.send_signal(signal.SIGTERM); ma = p.wait(15)
bao("dừng script từ ngoài thì claude cũng dừng", pid and ma != 0 and not os.path.exists(f"/proc/{pid}"), f"mã {ma} pid {pid}")

for ten, t, dau in (("key", file_key("BIMAT"), "x-api-key: BIMAT\n"), ("token", f"{T}=BIMAT\n{U}={u}\n", "authorization: Bearer BIMAT\n")):
    h = nha({KEYF: t}); ma, o, e = worker(h, "kiem")
    bao(f"kiem ({ten}): key qua stdin, không trên dòng lệnh", ma == 0 and "claude-pro → OK" in o and doc(h, "curl-stdin").count(dau) == 2 and "BIMAT" not in doc(h, "argv") + o + e and doc(h, "argv").count("curl ") == 2, o + e + doc(h, "argv"))

# ---- kiem_may.py (không có địa chỉ API trong HOME giả nên không gọi mạng)
def kiem(h, env={}, *co): ma, o, e = chay(h, ["/usr/bin/python3", R + "/kiem_may.py", *co], env=env, path=P); return o + e


def muc(o, ten):
    """Một mục báo cùng dòng gợi ý của nó."""
    m = re.search(r"(?m)^\[[^\]]+\] %s.*(?:\n +→.*)?" % re.escape(ten), o); return m[0] if m else ""


nut = {".claude/settings.json": sj, ".claude/settings_key.json": sj, ".claude/settings_account.json": "{}"}
h = nha(nut); o = kiem(h, {T: "BIMAT1", U: u}); d = muc(o, "Phiên chính")
bao("kiem_may, chế độ API key có nút: bấm nút, không bảo gỡ", "THIẾU" in d and "Claude: Tài khoản" in d and "Reload Window" in d and "gỡ" not in d and "biến môi trường" not in d and "BIMAT" not in o, o)
h = nha({**nut, ".bashrc": shell_key("BIMAT4")}); d = muc(kiem(h), "Phiên chính")
bao("kiem_may, có nút và .bashrc: nút cho settings.json, gỡ .bashrc", "Claude: Tài khoản" in d and re.search(r"gỡ dòng [^;]*\.bashrc", d), d)
h = nha({".claude/settings.json": sj}); d = muc(kiem(h), "Phiên chính")
bao("kiem_may, không có nút: vẫn bảo gỡ", "gỡ dòng" in d and "Claude: Tài khoản" not in d, d)

h = nha({KEYF: f"{K}=BIMAT\n", ".claude/settings_key.json": sj, ".bashrc": shell_key("BIMAT4"), ".profile": f'export {K}="$KHAC"\n# {K}=\n', ".claude/settings_account.json": "{}"})
o1 = kiem(h)
for f in (KEYF, ".claude/settings_key.json", ".bashrc", ".profile", ".claude/settings_account.json"): os.chmod(os.path.join(h, f), 0o664)
o = kiem(h); d = muc(o, "Quyền file")
bao("kiem_may, file 664 có key: CẦN XEM kèm chmod 600", "Quyền file" not in o1 and "CẦN XEM" in d and "chmod 600" in d and all(d.count(h + "/" + f) == 2 for f in (KEYF, ".claude/settings_key.json", ".bashrc"))
    and ".profile" not in d and "account" not in d and "BIMAT" not in o and stat.S_IMODE(os.stat(h + "/.bashrc").st_mode) == 0o664, o)

for ten, t, mong in (("cũ", L22, "CẦN XEM"), ("mới", LM, "ĐẠT"), ("tự viết", tv, "ĐẠT"), ("thiếu dấu", L22.replace(KET, ""), "CẦN XEM"), ("chưa có", "x\n", "THIẾU")):
    d = muc(kiem(nha({CM: t})), "Luật cho Claude"); bao(f"kiem_may, luật {ten}: {mong}", mong in d and (mong == "ĐẠT" or "cai.sh" in d), d)
h = nha({CM: L22}); shutil.copy(R + "/kiem_may.py", h + "/kiem_may.py"); ma, o, e = chay(h, ["/usr/bin/python3", h + "/kiem_may.py"], path=P)
bao("kiem_may bản đã cài: không có luật mới bên cạnh thì không so, chỉ về thư mục bộ cài", "ĐẠT" in muc(o, "Luật cho Claude") and "trong thư mục bộ cài" in muc(o, "Script giao việc"), o)


def ham(h, ma_py, env={}):
    """Gọi thẳng hàm trong kiem_may.py, thay phần gọi mạng bằng trả lời giả."""
    ma, o, e = chay(h, ["/usr/bin/python3", "-c", f"import sys; sys.path.insert(0, {R!r}); import kiem_may as m\n{ma_py}"], env=env, path=P); return o + e


for so in (401, 403):
    o = ham(nha({}), f"m.goi = lambda *a: ({so}, ''); m.api(('x', 'y', ''))")
    bao(f"kiem_may, mã {so}: gợi ý --doi-key kèm đường dẫn", "bash cai.sh --doi-key" in o and R in o, o)
h = nha_key(); cai(h); goi = f"m.thu_that({GIA + '/claude'!r}, 'claude-pro'); m.chan_long()"
o = ham(h, goi, {"GIA_LAM": "1"}); a = tham_so(h)
bao("kiem_may --thu-that: worker viết file, chạy lệnh, chặn gọi lồng", o.count("ĐẠT") == 2 and "THIẾU" not in o and a[-3:] == ["--allowedTools", "Write", "Bash(python3 kt.py)"], o)
o = ham(h, goi)
bao("kiem_may --thu-that: worker không làm thì báo THIẾU", "THIẾU" in muc(o, "Giao việc thật claude-pro"), o)
viet(h, ".claude/bin/claude-worker.sh", "touch ~/da-goi\n"); o = ham(h, "m.chan_long()")
bao("kiem_may --thu-that: script bản cũ thì báo, không gọi thử", "THIẾU" in o and not os.path.exists(h + "/da-goi"), o)

shutil.rmtree(NHA, ignore_errors=True)
print(f"\nĐạt {sum(KQ)}/{len(KQ)}, hỏng {len(KQ) - sum(KQ)}")
sys.exit(0 if all(KQ) else 1)
