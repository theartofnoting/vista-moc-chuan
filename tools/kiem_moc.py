#!/usr/bin/env python3
"""So bản tải từ Drive với mốc chuẩn trong repo.

  kiem_moc.py kiem THU_MUC            so, thoát 1 nếu có khác biệt
  kiem_moc.py ghi  THU_MUC --luc GIO  lập lại moc/moc.json (chỉ dùng trên nhánh, rồi mở PR)

THU_MUC chứa ba tệp đã tải: locked_decisions.md, audit_issues_master.csv, canonical_manifest.json.
Repo chỉ lưu dấu kiểm. Tên quyết định và tên tệp gốc được thay bằng dấu, tên thật đọc từ bản tải về khi so.
"""
import argparse, csv, difflib, hashlib, io, json, re, sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
MOC = GOC / "moc" / "moc.json"
TEP = ("locked_decisions.md", "audit_issues_master.csv", "canonical_manifest.json")


def bam(du_lieu):
    if isinstance(du_lieu, str):
        du_lieu = du_lieu.encode("utf-8")
    return hashlib.sha256(du_lieu).hexdigest()


def dau_ten(loai, ten):
    return f"{loai}-{bam(ten)[:12]}"


def cat_quyet_dinh(chu):
    """Cắt tại dòng '## ', bỏ qua dòng nằm trong khối mã ```. Trả về [(số dòng, khối)]."""
    khoi, dau, trong_ma = [[]], [1], False
    for i, dong in enumerate(chu.splitlines(keepends=True), 1):
        if dong.lstrip().startswith("```"):
            trong_ma = not trong_ma
        if dong.startswith("## ") and not trong_ma:
            khoi.append([])
            dau.append(i)
        khoi[-1].append(dong)
    return [(d, "".join(k)) for d, k in zip(dau, khoi)]


def tach(ten, du_lieu):
    """Trả về ({mục: dấu kiểm} theo đúng thứ tự, {mục: tên thật}). Không tính khoảng trắng ở cuối mỗi mục và kiểu xuống dòng."""
    chu = du_lieu.decode("utf-8-sig").replace("\r\n", "\n")
    phan, ten_that = {}, {}

    def them(muc, noi_dung, that=None, cho=""):
        if muc in phan:
            raise ValueError(f"trùng mục {that or muc}{cho}")
        phan[muc] = bam(noi_dung)
        if that:
            ten_that[muc] = that

    if ten.endswith(".md"):
        khoi = cat_quyet_dinh(chu)
        them("(mở đầu)", khoi[0][1].rstrip())
        for dong, k in khoi[1:]:
            the = re.match(r"## \[([^\]]+)\]", k)
            if not the:
                raise ValueError(f"dòng {dong}: tiêu đề '## ' không có thẻ [TAG]")
            them(dau_ten("QD", the.group(1)), k.rstrip(), the.group(1), f", dòng {dong}")
    elif ten.endswith(".csv"):
        doc = csv.reader(io.StringIO(chu, newline=""))
        hang = [(doc.line_num, h) for h in doc if h]
        them("(tiêu đề cột)", json.dumps(hang[0][1], ensure_ascii=False))
        for dong, h in hang[1:]:
            them(h[0], json.dumps(h, ensure_ascii=False), cho=f", dòng {dong}")
    else:
        js = json.loads(chu)
        gon = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True)
        for khoa, v in js.items():
            if khoa == "canonical_live_files":
                for t in v:
                    that = t["path"]
                    them(dau_ten("TEP", that), gon(t), that)
            else:
                them(dau_ten("MUC", khoa), gon(v), khoa)
    return phan, ten_that


def chup(thu_muc):
    kq, ten_that = {}, {}
    for ten in TEP:
        try:
            dl = (Path(thu_muc) / ten).read_bytes()
            muc, tt = tach(ten, dl)
        except (OSError, ValueError, LookupError, TypeError, AttributeError) as e:
            raise ValueError(f"{ten}: {e}") from e
        kq[ten] = {"sha256": bam(dl), "muc": muc}
        ten_that.update(tt)
    return kq, ten_that


def doi_cho(a, b):
    """Các mục có ở cả hai bên nhưng đã chuyển vị trí."""
    a, b = [k for k in a if k in b], [k for k in b if k in a]
    dung = set()
    for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        dung.update(a[x.a:x.a + x.size])
    return [k for k in b if k not in dung]


def so(moc, nay, ten_that=None):
    goi = lambda k: (ten_that or {}).get(k, k)
    loi = []
    for ten in TEP:
        cu, moi = moc[ten], nay[ten]
        if cu["sha256"] == moi["sha256"]:
            continue
        a, b = cu["muc"], moi["muc"]
        chi_tiet = [f"mất {goi(k)}" for k in a if k not in b]
        chi_tiet += [f"thêm {goi(k)}" for k in b if k not in a]
        chi_tiet += [f"đổi {goi(k)}" for k in a if k in b and a[k] != b[k]]
        chi_tiet += [f"chuyển vị trí {goi(k)}" for k in doi_cho(a, b)]
        loi.append(f"{ten}: " + ("; ".join(chi_tiet) or "chỉ khác khoảng trắng, xuống dòng hoặc cách trình bày"))
    return loi


def main():
    p = argparse.ArgumentParser()
    p.add_argument("viec", choices=["kiem", "ghi"])
    p.add_argument("thu_muc")
    p.add_argument("--luc", help="giờ tải từ Drive, ví dụ 2026-12-27T15:30+07:00")
    a = p.parse_args()
    try:
        nay, ten_that = chup(a.thu_muc)
    except ValueError as e:
        print(f"DỪNG: không đọc được nguồn: {e}")
        return 1
    if a.viec == "ghi":
        if not a.luc:
            p.error("ghi cần --luc")
        MOC.write_text(json.dumps({"tai_tu_drive_luc": a.luc, "tep": nay}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("Đã lập mốc.")
        return 0
    loi = so(json.loads(MOC.read_text(encoding="utf-8"))["tep"], nay, ten_that)
    if loi:
        print("DỪNG: Drive khác mốc chuẩn.")
        print("\n".join("- " + x for x in loi))
        return 1
    print("KHỚP: ba tệp trên Drive đúng với mốc chuẩn.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
