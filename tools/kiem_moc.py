#!/usr/bin/env python3
"""So bản tải từ Drive với mốc chuẩn trong repo.

  kiem_moc.py kiem THU_MUC            so, thoát 1 nếu có khác biệt
  kiem_moc.py ghi  THU_MUC --luc GIO  lập lại moc/moc.json (chỉ dùng trên nhánh, rồi mở PR)

THU_MUC chứa ba tệp đã tải: locked_decisions.md, audit_issues_master.csv, canonical_manifest.json.
Repo chỉ lưu dấu kiểm. Tên quyết định cũng được thay bằng dấu, tên thật đọc từ bản tải về khi so.
"""
import argparse, csv, hashlib, io, json, re, sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
MOC = GOC / "moc" / "moc.json"
TEP = ("locked_decisions.md", "audit_issues_master.csv", "canonical_manifest.json")


def bam(du_lieu):
    if isinstance(du_lieu, str):
        du_lieu = du_lieu.encode("utf-8")
    return hashlib.sha256(du_lieu).hexdigest()


def dau_ten(the):
    return "QD-" + bam(the)[:12]


def them(phan, ten, noi_dung):
    if ten in phan:
        raise ValueError(f"trùng mục: {ten}")
    phan[ten] = bam(noi_dung)


def tach(ten, du_lieu):
    """Trả về ({mục: dấu kiểm}, {mục: tên thật}). Mỗi quyết định, mỗi mã là một mục."""
    chu = du_lieu.decode("utf-8-sig")
    phan, ten_that = {}, {}
    if ten.endswith(".md"):
        khoi = re.split(r"(?m)^(?=## )", chu)
        them(phan, "(mở đầu)", khoi[0])
        for k in khoi[1:]:
            the = re.match(r"## \[([^\]]+)\]", k)
            if not the:
                raise ValueError("có mục cấp 2 không mang thẻ [TAG]")
            them(phan, dau_ten(the.group(1)), k)
            ten_that[dau_ten(the.group(1))] = the.group(1)
    elif ten.endswith(".csv"):
        hang = list(csv.reader(io.StringIO(chu, newline="")))
        them(phan, "(tiêu đề cột)", json.dumps(hang[0], ensure_ascii=False))
        for h in hang[1:]:
            them(phan, h[0], json.dumps(h, ensure_ascii=False))
    return phan, ten_that


def chup(thu_muc):
    kq, ten_that = {}, {}
    for ten in TEP:
        dl = (Path(thu_muc) / ten).read_bytes()
        muc, tt = tach(ten, dl)
        kq[ten] = {"sha256": bam(dl), "muc": muc}
        ten_that.update(tt)
    return kq, ten_that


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
        loi.append(f"{ten}: " + ("; ".join(chi_tiet) or "đổi ngoài phạm vi từng mục"))
    return loi


def main():
    p = argparse.ArgumentParser()
    p.add_argument("viec", choices=["kiem", "ghi"])
    p.add_argument("thu_muc")
    p.add_argument("--luc", help="giờ tải từ Drive, ví dụ 2026-12-27T15:30+07:00")
    a = p.parse_args()
    try:
        nay, ten_that = chup(a.thu_muc)
    except (OSError, ValueError, IndexError) as e:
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
