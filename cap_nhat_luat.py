#!/usr/bin/env python3
"""cai.sh gọi file này để thêm hoặc cập nhật đoạn luật trong CLAUDE.md:
  python3 cap_nhat_luat.py <CLAUDE.md> <luat-cho-claude.md> [các bản luật cũ…]
Chỉ thay phần giữa hai dấu, ngoài đó giữ nguyên từng byte. Dòng người dùng tự thêm ở giữa được chuyển ra ngay sau dấu KET THUC.
Khi ra bản luật mới: chép bản đang phát hành vào luat-cu/ trước, không thì dòng cũ bị hiểu nhầm là dòng tự thêm.
Mã thoát: 0 xong hoặc không cần đổi, 5 dấu hỏng nên không sửa."""
import os, shutil, sys, time

BAT, KET = "<!-- BAT DAU: api-cong-ty -->", "<!-- KET THUC: api-cong-ty -->"
MUC = "## Phần tự thêm cho API công ty"


def doc(f):
    with open(f, "rb") as h: return h.read().decode("utf-8", "surrogateescape")


def ghi(f, t):
    if os.path.exists(f):
        cu = goc = f + time.strftime(".cu-%y%m%d%H%M%S"); i = 1
        while os.path.exists(cu): i += 1; cu = f"{goc}-{i}"
        shutil.copy2(f, cu); print("Bản cũ của CLAUDE.md: " + cu)
    with open(f, "wb") as h: h.write(t.encode("utf-8", "surrogateescape"))


def doan(t):
    """Vị trí đầu và cuối của đoạn luật, tính cả hai dấu. Không có dấu nào: None. Dấu thiếu, lặp hoặc ngược: ValueError."""
    b, k = t.count(BAT), t.count(KET)
    if not b and not k: return None
    if b != 1 or k != 1 or t.index(BAT) > t.index(KET): raise ValueError(f"có {b} dấu BAT DAU và {k} dấu KET THUC, cần đúng một cặp theo thứ tự")
    return t.index(BAT), t.index(KET) + len(KET)


def tu_them(giua, biet):
    """Các dòng không có trong bản luật nào; bỏ dòng trống ở hai đầu."""
    ds = [l.rstrip("\r") for l in giua.split("\n") if l.rstrip() not in biet]
    while ds and not ds[0].strip(): ds.pop(0)
    while ds and not ds[-1].strip(): ds.pop()
    return ds


def cap_nhat(t, moi, cu=()):
    """Trả (nội dung mới, các dòng tự thêm đã chuyển ra ngoài)."""
    xd = "\r\n" if "\r\n" in t else "\n"
    a, b = doan(moi); moi_doan = moi[a:b].replace("\r\n", "\n").replace("\n", xd)
    vt = doan(t)
    if not vt: return t + (xd if t else "") + moi_doan + xd, []
    a, b = vt
    if t[a:b] == moi_doan: return t, []
    ds = tu_them(t[a + len(BAT):b - len(KET)], {l.rstrip() for x in (moi, *cu) for l in x.splitlines()})
    dau, sau = t[:a] + moi_doan, t[b:]
    if not ds: return dau + sau, []
    them = xd.join(ds) + xd
    het = sau.find("\n") + 1  # chèn sau hết dòng có dấu KET THUC
    if het: dau, sau = dau + sau[:het], sau[het:]
    else: dau, sau = dau + sau + xd, ""
    co = sau.lstrip("\r\n")
    if co.split("\n", 1)[0].rstrip() == MUC:  # mục đã có từ lần cập nhật trước thì thêm vào đó
        i = len(sau) - len(co) + len(MUC); i = sau.find("\n", i) + 1 or len(sau)
        muc = sau[:i] if sau[:i].endswith("\n") else sau[:i] + xd
        return dau + muc + them + sau[i:], ds
    return dau + xd + MUC + xd + them + (xd if sau and not sau.startswith(("\n", "\r\n")) else "") + sau, ds


def main(f, fmoi, *fcu):
    t = doc(f) if os.path.exists(f) else ""
    if BAT not in t and KET not in t and "claude-worker.sh" in t:
        print("CẢNH BÁO: CLAUDE.md có luật tự viết về claude-worker.sh, không có dấu của bộ cài, nên giữ nguyên và không tự cập nhật. Muốn dùng luật của bộ cài thì xóa đoạn tự viết rồi chạy lại bash cai.sh.")
        return 0
    try: moi, ds = cap_nhat(t, doc(fmoi), [doc(x) for x in fcu])
    except ValueError as e:
        print(f"LỖI: đoạn luật api-cong-ty trong {f} hỏng dấu ({e}). Chưa sửa gì. Sửa lại cho còn đúng một dòng {BAT} và một dòng {KET}, rồi chạy lại bash cai.sh.", file=sys.stderr)
        return 5
    if moi == t: print("Luật trong CLAUDE.md đã là bản mới, giữ nguyên."); return 0
    ghi(f, moi)
    print(("Đã cập nhật luật trong " if BAT in t else "Đã thêm luật vào ") + f)
    if ds: print(f'Có {len(ds)} dòng bạn tự thêm trong đoạn luật, đã chuyển nguyên văn xuống mục "{MUC[3:]}" ngay bên dưới.')
    return 0


if __name__ == "__main__": sys.exit(main(*sys.argv[1:]))
