#!/usr/bin/env python3
"""cai.sh gọi file này khi file key còn trống hoặc khi đổi key: tìm key công ty đã có sẵn trên máy, hỏi có dùng không; chưa có thì hỏi để điền.
  python3 dien_key.py <file key> [--dung-san|--doi-key] [số]     mã 0 là xong, khác 0 là chưa lấy được key mới
  python3 dien_key.py --cho-tim                                  in các chỗ sẽ tìm
Không in key. Chỉ ghi vào file key được chỉ định, không sửa chỗ cũ. Không gửi gì ra mạng."""
import getpass, glob, json, os, re, shlex, sys, time
from urllib.parse import urlsplit

H = os.path.expanduser("~")
KEY, TOK, URL = "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"
BIEN = (KEY, TOK, URL)
# settings_key.json là chỗ extension claude-mode-switch cất key; Claude chỉ nạp settings.json và settings.local.json
JSON_CLAUDE = (".claude/settings_key.json", ".claude/settings.json", ".claude/settings.local.json", ".claude/settings*.json")
JSON_KHAC = (".config/Antigravity*/User/settings.json",)
SHELL = (".bashrc", ".profile", ".bash_profile", ".zshrc", ".pam_environment", ".config/environment.d/*.conf")
MOI_TRUONG = "biến môi trường của terminal này"
CHO_TIM = "; ".join(["~/" + f for f in JSON_CLAUDE] + [MOI_TRUONG] + ["~/" + f for f in JSON_KHAC + SHELL])


def doc(f):
    try:
        with open(f, encoding="utf-8", errors="ignore") as h: return h.read()
    except OSError: return ""


def tu_shell(t):
    """Đọc dòng TÊN=giá trị hoặc export TÊN=giá trị; bỏ dòng chú thích."""
    d = {}
    for l in t.splitlines():
        if not re.match(r"\s*(?:export\s+)?ANTHROPIC_\w+=", l): continue
        try: phan = shlex.split(l, comments=True)
        except ValueError: continue
        for p in phan:
            ten, dau, v = p.partition("=")
            if dau and ten in BIEN: d[ten] = v
    return d


def tu_json(t):
    """settings.json của Claude (mục env) hoặc của Antigravity ({"name": .., "value": ..}); chấp nhận dòng chú thích //."""
    t, d = re.sub(r"(?m)^\s*//.*$", "", t), {}
    for b in BIEN:
        m = re.search(r'"%s"\s*(?::|,\s*"value"\s*:)\s*("(?:[^"\\]|\\.)*")' % b, t)
        if m:
            try: d[b] = json.loads(m[1])
            except ValueError: pass
    return d


def du(d):
    """Cần đủ địa chỉ và key ở CÙNG một chỗ. Key không kèm địa chỉ, hoặc trỏ thẳng Anthropic, có thể là key cá nhân nên bỏ qua."""
    d = {k: v.strip() for k, v in d.items() if v and v.strip()}
    if any(v[0] == "$" or "`" in v or "$(" in v or "\n" in v for v in d.values()): return None
    if not (d.get(URL) and (d.get(KEY) or d.get(TOK))): return None
    return None if not may(d[URL]) or may(d[URL]).endswith("anthropic.com") else d


def may(u):
    try: s = urlsplit(u); return (s.hostname or "") if s.scheme in ("http", "https") else ""
    except ValueError: return ""


def quet(mau, tach):
    return [(p, tach(doc(p))) for f in mau for p in sorted(glob.glob(os.path.join(H, f)))]


def tim():
    nguon = quet(JSON_CLAUDE, tu_json) + [(MOI_TRUONG, {b: os.environ.get(b, "") for b in BIEN})]
    nguon += quet(JSON_KHAC, tu_json) + quet(SHELL, tu_shell)
    ra = []
    for cho, d in nguon:
        d = du(d)
        if not d: continue
        cu = next((x for x in ra if x[1] == d), None)
        if not cu: ra.append(([cho], d))
        elif cho not in cu[0]: cu[0].append(cho)
    return ra


def ghi(f, d):
    """Có key mới thì xóa giá trị cũ của cả hai biến key. Dòng lặp cũng bỏ, vì worker đọc dòng cuối."""
    s = doc(f)
    if d.get(KEY) or d.get(TOK): d = {**{b: "" for b in (KEY, TOK) if re.search(r"(?m)^\s*(?:export\s+)?%s=" % b, s)}, **d}
    ra, con = [], dict(d)
    for l in s.splitlines():
        m = re.match(r"\s*(?:export\s+)?(ANTHROPIC_\w+)=", l)
        if not m or m[1] not in d: ra.append(l)
        elif m[1] in con: ra.append(m[1] + "=" + con.pop(m[1]))
    ra += [ten + "=" + v for ten, v in con.items()]
    with open(f, "w", encoding="utf-8") as h: h.write("\n".join(ra) + "\n")


def sach(v):
    """Dán cả dòng export ANTHROPIC_API_KEY="..." cũng nhận."""
    return re.sub(r"^(?:export\s+)?ANTHROPIC_\w+=", "", v.strip()).strip().strip("\"'")


def ngay(p):
    try: return p + time.strftime(" (sửa %d/%m/%Y %H:%M)", time.localtime(os.path.getmtime(p)))
    except OSError: return p


def ke(ra):
    """Nhiều key khác nhau thì thêm ngày sửa file để biết cái nào mới."""
    for i, (cho, d) in enumerate(ra, 1):
        print(f"  {i}. máy chủ {may(d[URL])}, đang đặt ở: " + "; ".join(map(ngay, cho) if len(ra) > 1 else cho))


def chon(ra):
    if not ra: return None
    print("\nMáy này đã có sẵn key công ty (key không hiện ra):"); ke(ra)
    hoi = "Dùng luôn key này? Enter là có, k là không: " if len(ra) == 1 else f"Dùng key số mấy (1-{len(ra)})? Enter là số 1, k là không: "
    while True:
        a = input(hoi).strip().lower()
        if a in ("k", "n", "không", "khong", "no"): return None
        if a in ("", "c", "y", "có", "co", "yes"): return ra[0]
        if a.isdigit() and 1 <= int(a) <= len(ra): return ra[int(a) - 1]


def chon_san(ra, so, lenh):
    """Chạy không có bàn phím (Claude cài giúp): một key thì lấy luôn, nhiều key thì đòi nói rõ số mấy."""
    if not ra: print("Người dùng tự chạy bash cai.sh trong terminal để dán key."); return None
    if so.isdigit() and 1 <= int(so) <= len(ra): return ra[int(so) - 1]
    if len(ra) == 1 and not so: return ra[0]
    print(f"Chọn một key rồi chạy lại: bash cai.sh {lenh} <số>"); ke(ra)
    return None


def nhac(cho):
    """Chỉ nhắc với chỗ mà Claude hoặc terminal thật sự nạp."""
    c = os.path.join(H, ".claude", ""); chinh = c + "settings.json"
    cho = [x for x in cho if x.startswith("/") and (not x.startswith(c) or x in (chinh, c + "settings.local.json"))]
    if chinh in cho and os.path.exists(c + "settings_account.json"):
        cho.remove(chinh)
        print('Phiên chính đang ở chế độ API key. Bấm nút chuyển về "Claude: Tài khoản" rồi Reload Window, không cần sửa tay settings.json.')
    if cho: print("Nên gỡ các dòng ANTHROPIC_… ở " + "; ".join(cho) + ". Còn để đó thì phiên chính chạy bằng API, không bằng tài khoản Claude.")


def main(f, lenh="", so=""):
    co = {k: v for k, v in tu_shell(doc(f)).items() if v}
    doi = lenh == "--doi-key"
    hoi = not lenh or (doi and not so and sys.stdin.isatty())
    ra = tim()
    if not ra: print("\nMáy này chưa có sẵn key công ty. Đã tìm ở: " + CHO_TIM)
    c = chon(ra) if hoi else chon_san(ra, so, lenh)
    if c:
        cho, d = c
        if co == d: print("Key tìm được trùng key đang dùng, không có gì để đổi.")
        else: ghi(f, d); print("Đã chép vào file key.")
        nhac(cho)
        return 0
    if not hoi: return 1
    print("\nĐiền key công ty (Enter để " + ("giữ như cũ)." if doi else "bỏ qua, điền sau cũng được)."))
    moi = {}
    if doi or not co.get(URL):
        v = sach(input("Dán địa chỉ API, hoặc đường dẫn tới file đang có sẵn key và địa chỉ: "))
        p = os.path.expanduser(v)
        if v and os.path.isfile(p):
            t = doc(p); d = du(tu_shell(t)) or du(tu_json(t))
            if d: ghi(f, d); print("Đã chép vào file key."); return 0
            print("File đó không có đủ key và địa chỉ."); v = sach(input("Dán địa chỉ API: "))
        if v and not may(v):
            print("Địa chỉ phải bắt đầu bằng http:// hoặc https://, nên chưa ghi.")
            if doi: return 1
        elif v:
            moi[URL] = v
            if not doi: ghi(f, moi)
    if doi or not (co.get(KEY) or co.get(TOK)):
        v = sach(getpass.getpass("Dán key (màn hình không hiện gì là đúng): "))
        if v: moi[KEY] = v
        elif doi: return 1  # có địa chỉ mới mà không có key mới thì giữ nguyên cả hai
    if moi: ghi(f, moi)
    return 0


if __name__ == "__main__":
    if sys.argv[1:] == ["--cho-tim"]: print(CHO_TIM); sys.exit(0)
    try: sys.exit(main(*sys.argv[1:4]))
    except (EOFError, KeyboardInterrupt): print("\nBỏ qua phần điền key."); sys.exit(1)
