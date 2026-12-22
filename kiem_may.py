#!/usr/bin/env python3
"""Kiểm máy đã đủ để: Claude tài khoản điều phối trong Antigravity, giao việc cho API công ty.
  python3 kiem_may.py            chỉ đọc, không sửa gì, không tốn tiền
  python3 kiem_may.py --thu-that thêm mỗi model một lượt giao việc thật (tốn rất ít)
Không in key, không in email. Chỉ gửi yêu cầu tới địa chỉ API ghi trong file key. Chỉ cần Python 3.8+."""
import glob, hashlib, json, os, re, shlex, shutil, stat, subprocess, sys, tempfile, urllib.error, urllib.request

H = os.path.expanduser("~")
CLAUDE = os.path.join(H, ".claude")
KEYF = os.path.join(CLAUDE, "secrets", "claude-cong-ty.env")
WORKER = os.path.join(CLAUDE, "bin", "claude-worker.sh")
BIEN = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL")
CAN = (2, 1, 354)  # bản Claude Code máy chủ đòi để chọn Opus 5.6 bằng tài khoản (gặp 22/12/2026)
MODEL = (("claude-pro", "việc khó"), ("claude-balance", "việc cơ học"))
SHELL = (".bashrc", ".profile", ".bash_profile", ".zshrc", ".pam_environment", ".config/environment.d/*.conf")
ANTI = ".config/Antigravity*/User/settings.json"
NUT = 'bấm nút chuyển về "Claude: Tài khoản" rồi Reload Window'
BO = os.path.dirname(os.path.realpath(__file__))  # thư mục bộ cài, hoặc ~/.claude/bin nếu là bản đã cài
BAT, KET = "<!-- BAT DAU: api-cong-ty -->", "<!-- KET THUC: api-cong-ty -->"
KQ = []


def ghi(muc, ten, chu, sua=""):
    KQ.append((muc, ten, chu, sua))
    print(f"[{muc:^8}] {ten}: {chu}" + (f"\n           → {sua}" if sua else ""), flush=True)


def dat(t, c): ghi("ĐẠT", t, c)
def thieu(t, c, s): ghi("THIẾU", t, c, s)
def xem(t, c, s=""): ghi("CẦN XEM", t, c, s)


def chay(lenh, han=30, env=None, cwd=None):
    try:
        p = subprocess.run(lenh, capture_output=True, text=True, timeout=han, env=env, cwd=cwd, stdin=subprocess.DEVNULL)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except subprocess.TimeoutExpired: return 124, "", "quá giờ"
    except OSError as e: return 127, "", str(e)


def doc_json(f):
    try:
        with open(f, encoding="utf-8") as h: return json.load(h)
    except FileNotFoundError: return {}
    except (OSError, ValueError): return None


def doc(f):
    try:
        with open(f, encoding="utf-8", errors="ignore") as h: return h.read()
    except OSError: return ""


def tep(*mau): return [p for f in mau for p in sorted(glob.glob(os.path.join(H, f)))]


def cai(co=""):
    if os.path.exists(BO + "/cai.sh"): return f"chạy cd {shlex.quote(BO)} && bash cai.sh{co}"
    return f"chạy bash cai.sh{co} trong thư mục bộ cài"


def so(v):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", v or "")
    return tuple(map(int, m.groups())) if m else (0, 0, 0)


def may():
    ten = ""
    try:
        with open("/etc/os-release", encoding="utf-8") as h: ten = dict(l.rstrip().split("=", 1) for l in h if "=" in l).get("PRETTY_NAME", "").strip('"')
    except OSError: pass
    (dat if sys.platform.startswith("linux") else xem)("Hệ điều hành", ten or sys.platform)
    thieu_goi = [x for x in ("bash", "curl", "git") if not shutil.which(x)]
    if thieu_goi: thieu("Công cụ nền", "chưa có " + ", ".join(thieu_goi), "sudo apt install " + " ".join(thieu_goi))
    else: dat("Công cụ nền", "bash, curl, git, python3")


def antigravity():
    """Trả thư mục extension Claude Code mới nhất trong Antigravity."""
    goc = [d for d in glob.glob(H + "/.antigravity*") if os.path.isdir(os.path.join(d, "extensions"))]
    lenh = [x for x in ("antigravity-ide", "antigravity") if shutil.which(x)]
    if not goc and not lenh:
        thieu("Antigravity", "không thấy trên máy này", "cài Antigravity, mở một lần rồi chạy lại"); return None
    dat("Antigravity", "đã có")
    ext = sorted((e for d in goc for e in glob.glob(d + "/extensions/anthropic.claude-code-*")), key=so)
    if not ext:
        thieu("Extension Claude Code", "chưa cài trong Antigravity", 'mở mục Extensions, tìm "Claude Code" của Anthropic, bấm Install'); return None
    v = so(os.path.basename(ext[-1]))
    if v < CAN: xem("Extension Claude Code", ".".join(map(str, v)), "có thể chưa chọn được Opus 5.6 bằng tài khoản; cập nhật extension rồi tải lại cửa sổ")
    else: dat("Extension Claude Code", ".".join(map(str, v)))
    return ext[-1]


def lenh_claude():
    c = shutil.which("claude")
    if not c and os.access(H + "/.local/bin/claude", os.X_OK):
        xem("Lệnh claude", "có ở ~/.local/bin nhưng không nằm trong PATH", "thêm dòng này vào ~/.bashrc rồi mở lại Antigravity: export PATH=\"$HOME/.local/bin:$PATH\"")
        return H + "/.local/bin/claude"
    if not c:
        thieu("Lệnh claude", "chưa có; extension không tự thêm lệnh này, mà worker cần nó", "cài theo hướng dẫn chính thức của Claude Code, rồi mở terminal mới"); return None
    dat("Lệnh claude", chay([c, "--version"])[1] or "có")
    return c


def tai_khoan(c):
    env = {k: v for k, v in os.environ.items() if k not in BIEN}
    if c:
        _, o, _ = chay([c, "auth", "status"], env=env)
        try: d = json.loads(o)
        except ValueError: d = None
        if isinstance(d, dict) and "loggedIn" in d:
            if not d["loggedIn"]: thieu("Tài khoản Claude", "chưa đăng nhập", "mở Claude Code trong Antigravity, đăng nhập bằng tài khoản Claude"); return
            if d.get("authMethod") == "claude.ai": dat("Tài khoản Claude", "đã đăng nhập, gói " + str(d.get("subscriptionType") or "không rõ"))
            else: xem("Tài khoản Claude", "phiên chính đang dùng nguồn khác: " + str(d.get("authMethod")), "để phiên chính chạy bằng tài khoản thì làm theo mục Phiên chính bên dưới")
            return
    if "claudeAiOauth" in (doc_json(CLAUDE + "/.credentials.json") or {}): dat("Tài khoản Claude", "có đăng nhập đã lưu")
    else: thieu("Tài khoản Claude", "không thấy đăng nhập", "mở Claude Code trong Antigravity, đăng nhập bằng tài khoản Claude")


def xung_dot():
    """Key API đặt chung cho cả máy sẽ kéo phiên chính sang API, mất cách làm này."""
    chinh = CLAUDE + "/settings.json"
    thay, hong, nap = [], [], {}
    for f in (chinh, CLAUDE + "/settings.local.json"):
        d = doc_json(f)
        if d is None: hong.append(f); continue
        env = {b: v for b, v in (d.get("env") or {}).items() if b in BIEN and v}; nap.update(env)
        if d.get("apiKeyHelper") or env: thay.append(f)
    # chạy từ trong Claude thì biến môi trường là do settings.json nạp vào, không phải một chỗ đặt riêng
    if any(os.environ.get(b) and os.environ[b] != nap.get(b) for b in BIEN): thay.append("biến môi trường của terminal này")
    thay += [p for p in tep(*SHELL) if re.search(r"(?m)^\s*(?:export\s+)?(?:%s)\s*=" % "|".join(BIEN), doc(p))]
    thay += [p for p in tep(ANTI) if re.search("|".join(BIEN), doc(p))]
    for f in hong: thieu("File cấu hình", f + " hỏng, không đọc được", "sửa lại cho đúng JSON")
    if thay:
        nut = chinh in thay and os.path.exists(CLAUDE + "/settings_account.json")  # có extension claude-mode-switch
        con = [x for x in thay if not (nut and x == chinh)]
        sua = [NUT] if nut else []
        if con: sua.append("gỡ dòng ANTHROPIC_… (hoặc apiKeyHelper) ở " + ("; ".join(con) if nut else "đó") + "; key công ty chỉ để trong " + KEYF)
        thieu("Phiên chính", "key API đang đặt chung ở: " + "; ".join(thay), ". Ngoài ra ".join(sua))
    elif not hong: dat("Phiên chính", "không có key API đặt chung, nên chạy bằng tài khoản")


def quyen():
    """File có key hoặc token thật mà nhóm hay người khác trên máy đọc được. Chỉ báo, không sửa."""
    ten = "(?:ANTHROPIC_API_KEY|ANTHROPIC_AUTH_TOKEN)"
    sh = r"""(?m)^[^#\n]*\b%s=["']?[^\s"'#$`]""" % ten
    js = r'"%s"\s*(?::|,\s*"value"\s*:)\s*"[^"$]' % ten
    ho = [p for p in ([KEYF] + tep(*SHELL)) if re.search(sh, doc(p))]
    ho += [p for p in tep(".claude/settings*.json", ANTI) if re.search(js, doc(p))]
    ho = [p for p in ho if stat.S_IMODE(os.stat(p).st_mode) & 0o044]
    if ho: xem("Quyền file có key", "người khác trên máy đọc được: " + "; ".join(ho), "chmod 600 " + " ".join(map(shlex.quote, ho)))


def doc_key():
    if not os.path.exists(KEYF):
        thieu("File key công ty", "chưa có", cai() + " để tạo mẫu, rồi tự điền key và địa chỉ được cấp"); return None
    with open(KEYF, encoding="utf-8") as h:
        d = {m[1]: m[2].strip().strip("\"'") for m in re.finditer(r"(?m)^([A-Z_]+)=(.*)$", h.read())}
    key, tok = d.get("ANTHROPIC_API_KEY", ""), d.get("ANTHROPIC_AUTH_TOKEN", "")
    if not (key or tok): thieu("File key công ty", "có file nhưng chưa điền key", "mở " + KEYF + " và điền ANTHROPIC_API_KEY"); return None
    if not d.get("ANTHROPIC_BASE_URL"): thieu("Địa chỉ API công ty", "chưa điền", "điền ANTHROPIC_BASE_URL trong " + KEYF); return None
    dat("File key công ty", "có key và địa chỉ (không in ra)")
    return re.sub(r"/v1/?$", "", d["ANTHROPIC_BASE_URL"].rstrip("/")), key, tok


def goi(base, key, tok, duong, than=None):
    h = {"anthropic-version": "2023-06-01", "content-type": "application/json", "user-agent": "kiem-may"}
    if key: h["x-api-key"] = key
    if tok: h["authorization"] = "Bearer " + tok
    r = urllib.request.Request(base + duong, data=json.dumps(than).encode() if than else None, headers=h)
    try:
        with urllib.request.urlopen(r, timeout=30) as p: return p.status, p.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e: return e.code, e.read().decode("utf-8", "replace")
    except (OSError, ValueError) as e: return 0, type(e).__name__


def api(k):
    ma, t = goi(*k, "/v1/models?limit=100")
    if ma == 0: thieu("Kết nối API công ty", "không tới được", "vào mạng công ty hoặc bật VPN; vẫn lỗi thì kiểm ANTHROPIC_BASE_URL"); return []
    if ma in (401, 403): thieu("Kết nối API công ty", f"tới được nhưng key bị từ chối ({ma})", cai(" --doi-key") + " để lấy key mới; key mới vẫn bị từ chối thì hỏi người cấp"); return []
    try: ds = [x["id"] for x in json.loads(t)["data"]]
    except (ValueError, KeyError, TypeError): xem("Kết nối API công ty", f"trả về lạ (mã {ma})", "kiểm ANTHROPIC_BASE_URL"); return []
    dat("Kết nối API công ty", "tới được, key hợp lệ")
    for m, viec in MODEL:
        if m not in ds: thieu("Model " + m, "key này không có", "hỏi người cấp key; model đang có: " + ", ".join(ds[:8])); continue
        # xin quá giới hạn token: máy chủ từ chối kèm tên model thật, nên không tốn tiền
        _, t = goi(*k, "/v1/messages", {"model": m, "max_tokens": 9999999, "messages": [{"role": "user", "content": "hi"}]})
        that = re.search(r"claude-(?:opus|sonnet|haiku|fable)-[\d-]*\d", t)
        dat("Model " + m, (that[0] if that else "có, chưa rõ tên thật") + f" ({viec})")
    return ds


def worker():
    if not os.path.exists(WORKER): thieu("Script giao việc", "chưa có", cai()); ok = False
    else: dat("Script giao việc", WORKER); ok = True
    t = doc(CLAUDE + "/CLAUDE.md")
    def doan(x): return x[x.index(BAT):x.index(KET)].replace("\r\n", "\n") if BAT in x and KET in x[x.index(BAT):] else ""
    moi = doan(doc(BO + "/luat-cho-claude.md"))  # chỉ so được khi chạy từ thư mục bộ cài
    if (BAT in t or KET in t) and (t.count(BAT) != 1 or t.count(KET) != 1 or not doan(t)):
        xem("Luật cho Claude", "đoạn api-cong-ty trong CLAUDE.md thiếu hoặc lặp dấu", f"sửa lại cho còn đúng một dòng {BAT} và một dòng {KET}, rồi " + cai())
    elif "claude-worker.sh" not in t: thieu("Luật cho Claude", "Claude chưa biết có API công ty để giao việc", cai())
    elif moi and doan(t) and doan(t) != moi: xem("Luật cho Claude", "đoạn luật trong CLAUDE.md khác bản mới", cai() + " để cập nhật; dòng tự thêm được giữ lại")
    else: dat("Luật cho Claude", "CLAUDE.md đã dặn dùng API công ty")
    return ok


def chan_long():
    """Worker gọi thêm worker phải bị chặn bằng mã 13. Bị chặn trước khi gọi API nên không tốn tiền."""
    if "CLAUDE_CONG_TY_WORKER" in doc(WORKER):  # bản cũ không biết biến này, chạy thử sẽ thành gọi thật
        ma = chay(["bash", WORKER, "chay", "claude-balance", "Trả lời: OK"], 60, dict(os.environ, CLAUDE_CONG_TY_WORKER="1"))[0]
        if ma == 13: dat("Chặn worker gọi worker", "đúng mã 13"); return
    thieu("Chặn worker gọi worker", "script giao việc chưa chặn", cai() + " để cập nhật script")


def thu_that(c, m):
    """Worker phải viết được file và chạy được lệnh: kết quả là mã băm của số ngẫu nhiên, không tự nghĩ ra được."""
    so_ = os.urandom(8).hex()
    de = ("Trong thư mục hiện tại, tạo file kt.py có đúng một dòng sau:\n"
          f'import hashlib; open("kq.txt", "w").write(hashlib.sha256(b"{so_}").hexdigest())\n'
          "Rồi chạy đúng lệnh này: python3 kt.py")
    with tempfile.TemporaryDirectory() as d:
        env = dict(os.environ, PATH=os.path.dirname(c) + os.pathsep + os.environ.get("PATH", ""), CLAUDE_CONG_TY_PHUT="4")
        ma, o, e = chay(["bash", WORKER, "chay", m, de, "--effort", "low", "--permission-mode", "acceptEdits",
                         "--allowedTools", "Write", "Bash(python3 kt.py)"], 270, env, d)
        ok = os.path.exists(d + "/kt.py") and doc(d + "/kq.txt").strip() == hashlib.sha256(so_.encode()).hexdigest()
    if ok: dat("Giao việc thật " + m, "worker viết được file và chạy được lệnh bằng API công ty")
    else: thieu("Giao việc thật " + m, "không ra kết quả: " + ((e or o)[-300:] or f"mã {ma}"), "gửi dòng này cho người hỗ trợ")


def main():
    print("Kiểm máy: Claude tài khoản điều phối, API công ty làm việc\n")
    may(); antigravity(); c = lenh_claude(); tai_khoan(c); xung_dot(); quyen()
    k = doc_key(); ds = api(k) if k else []; w = worker()
    if "--thu-that" in sys.argv:
        if w: chan_long()
        for m, _ in MODEL:
            if c and w and m in ds: thu_that(c, m)
            else: xem("Giao việc thật " + m, "bỏ qua vì còn thiếu phần ở trên")
    t = sum(x[0] == "THIẾU" for x in KQ); x_ = sum(x[0] == "CẦN XEM" for x in KQ)
    print("\n" + (f"CHƯA ĐỦ: còn {t} mục thiếu, sửa từ trên xuống rồi chạy lại." if t else "ĐỦ để dùng." + (f" Có {x_} mục nên xem." if x_ else "")
                  + ("" if "--thu-that" in sys.argv else " Chạy thêm --thu-that để thử giao một việc thật.")))
    return 1 if t else 0


if __name__ == "__main__": sys.exit(main())
