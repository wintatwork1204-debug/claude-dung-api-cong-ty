#!/usr/bin/env python3
"""cai.sh gọi file này khi file key còn trống: tìm key công ty đã có sẵn trên máy, hỏi có dùng không; chưa có thì hỏi để điền.
Không in key. Chỉ ghi vào file key được chỉ định, không sửa chỗ cũ. Không gửi gì ra mạng."""
import getpass, glob, json, os, re, shlex, sys
from urllib.parse import urlsplit

H = os.path.expanduser("~")
KEY, TOK, URL = "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL"
BIEN = (KEY, TOK, URL)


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


def tim():
    nguon = [("biến môi trường của terminal này", {b: os.environ.get(b, "") for b in BIEN})]
    for f in (".claude/settings.json", ".claude/settings.local.json", ".config/Antigravity*/User/settings.json"):
        nguon += [(p, tu_json(doc(p))) for p in glob.glob(os.path.join(H, f))]
    for f in (".bashrc", ".profile", ".bash_profile", ".zshrc", ".pam_environment", ".config/environment.d/*.conf"):
        nguon += [(p, tu_shell(doc(p))) for p in glob.glob(os.path.join(H, f))]
    ra = []
    for cho, d in nguon:
        d = du(d)
        if not d: continue
        cu = next((x for x in ra if x[1] == d), None)
        if cu: cu[0].append(cho)
        else: ra.append(([cho], d))
    return ra


def ghi(f, d):
    s = doc(f)
    for ten, v in d.items():
        dong = ten + "=" + v
        if re.search(r"(?m)^%s=" % ten, s): s = re.sub(r"(?m)^%s=.*$" % ten, lambda m: dong, s, count=1)
        else: s = s.rstrip("\n") + "\n" + dong + "\n"
    with open(f, "w", encoding="utf-8") as h: h.write(s)


def sach(v):
    """Dán cả dòng export ANTHROPIC_API_KEY="..." cũng nhận."""
    return re.sub(r"^(?:export\s+)?ANTHROPIC_\w+=", "", v.strip()).strip().strip("\"'")


def chon(ra):
    if not ra: return None
    print("\nMáy này đã có sẵn key công ty (key không hiện ra):")
    for i, (cho, d) in enumerate(ra, 1): print(f"  {i}. máy chủ {may(d[URL])}, đang đặt ở: " + "; ".join(cho))
    hoi = "Dùng luôn key này? Enter là có, k là không: " if len(ra) == 1 else f"Dùng key số mấy (1-{len(ra)})? Enter là số 1, k là không: "
    while True:
        a = input(hoi).strip().lower()
        if a in ("k", "n", "không", "khong", "no"): return None
        if a in ("", "c", "y", "có", "co", "yes"): return ra[0]
        if a.isdigit() and 1 <= int(a) <= len(ra): return ra[int(a) - 1]


def chon_san(ra, so):
    """Chạy không có bàn phím (Claude cài giúp): một key thì lấy luôn, nhiều key thì đòi nói rõ số mấy."""
    if not ra: print("Máy này chưa có sẵn key công ty. Người dùng tự chạy bash cai.sh trong terminal để dán key."); return None
    if so.isdigit() and 1 <= int(so) <= len(ra): return ra[int(so) - 1]
    if len(ra) == 1 and not so: return ra[0]
    print("Chọn một key rồi chạy lại: bash cai.sh --dung-san <số>")
    for i, (cho, d) in enumerate(ra, 1): print(f"  {i}. máy chủ {may(d[URL])}, đang đặt ở: " + "; ".join(cho))
    return None


def main(f, san=None):
    co = {k: v for k, v in tu_shell(doc(f)).items() if v}
    c = chon(tim()) if san is None else chon_san(tim(), san)
    if c:
        cho, d = c
        ghi(f, {**{b: "" for b in (KEY, TOK) if b in co}, **d})
        print("Đã chép vào file key.")
        cho = [x for x in cho if x.startswith("/")]
        if cho: print("Nên gỡ các dòng ANTHROPIC_… ở " + "; ".join(cho) + ". Còn để đó thì phiên chính chạy bằng API, không bằng tài khoản Claude.")
        return
    if san is not None: return
    print("\nĐiền key công ty (Enter để bỏ qua, điền sau cũng được).")
    if not co.get(URL):
        v = sach(input("Dán địa chỉ API, hoặc đường dẫn tới file đang có sẵn key và địa chỉ: "))
        p = os.path.expanduser(v)
        if v and os.path.isfile(p):
            t = doc(p); d = du(tu_shell(t)) or du(tu_json(t))
            if d: ghi(f, d); print("Đã chép vào file key."); return
            print("File đó không có đủ key và địa chỉ."); v = sach(input("Dán địa chỉ API: "))
        if v and not may(v): print("Địa chỉ phải bắt đầu bằng http:// hoặc https://, nên chưa ghi.")
        elif v: ghi(f, {URL: v})
    if not (co.get(KEY) or co.get(TOK)):
        v = sach(getpass.getpass("Dán key (màn hình không hiện gì là đúng): "))
        if v: ghi(f, {KEY: v})


if __name__ == "__main__":
    try: main(*sys.argv[1:3])
    except (EOFError, KeyboardInterrupt): print("\nBỏ qua phần điền key.")
