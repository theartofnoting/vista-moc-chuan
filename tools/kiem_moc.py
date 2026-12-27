#!/usr/bin/env python3
"""So bản tải từ Drive với mốc chuẩn trong repo.

  kiem_moc.py kiem THU_MUC            so, thoát 1 nếu có khác biệt
  kiem_moc.py ghi  THU_MUC --luc GIO  lập lại moc/moc.json (chỉ dùng trên nhánh, rồi mở PR)

THU_MUC chứa ba tệp đã tải: locked_decisions.md, audit_issues_master.csv, canonical_manifest.json.
Repo không lưu nguyên văn hai tệp đầu vì có tên người và số tài khoản. Chỉ lưu dấu kiểm.
"""
import argparse, csv, hashlib, io, json, re, sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
MOC = GOC / "moc" / "moc.json"
DANH_SACH = GOC / "moc" / "canonical_manifest.json"
TEP = {
    "locked_decisions.md": "1-wDzZx4vs_u5o4YeQiax8HjtWwnpBRjh",
    "audit_issues_master.csv": "1EazhAZDXjSnO1Uq2rc7R4ehgG4g_JiIn",
    "canonical_manifest.json": "1KxqaIPbpQ1ssY7kp8fGmU9i7tHEei9gx",
}


def bam(du_lieu):
    if isinstance(du_lieu, str):
        du_lieu = du_lieu.encode("utf-8")
    return hashlib.sha256(du_lieu).hexdigest()


def them(phan, ten, noi_dung):
    if ten in phan:
        raise ValueError(f"trùng mục: {ten}")
    phan[ten] = bam(noi_dung)


def tach(ten, du_lieu):
    """Trả về {mục: dấu kiểm}. Mỗi quyết định, mỗi mã là một mục."""
    chu = du_lieu.decode("utf-8-sig")
    phan = {}
    if ten.endswith(".md"):
        khoi = re.split(r"(?m)^(?=## )", chu)
        them(phan, "(mở đầu)", khoi[0])
        for k in khoi[1:]:
            the = re.match(r"## \[([^\]]+)\]", k)
            if not the:
                raise ValueError("có mục cấp 2 không mang thẻ [TAG]")
            them(phan, the.group(1), k)
    elif ten.endswith(".csv"):
        hang = list(csv.reader(io.StringIO(chu, newline="")))
        them(phan, "(tiêu đề cột)", json.dumps(hang[0], ensure_ascii=False))
        for h in hang[1:]:
            them(phan, h[0], json.dumps(h, ensure_ascii=False))
    return phan


def chup(thu_muc):
    kq = {}
    for ten, ma_drive in TEP.items():
        dl = (Path(thu_muc) / ten).read_bytes()
        kq[ten] = {"drive_id": ma_drive, "sha256": bam(dl), "bytes": len(dl), "muc": tach(ten, dl)}
    return kq


def so(moc, nay):
    loi = []
    for ten in TEP:
        cu, moi = moc[ten], nay[ten]
        if cu["sha256"] == moi["sha256"]:
            continue
        a, b = cu["muc"], moi["muc"]
        chi_tiet = [f"mất {k}" for k in a if k not in b]
        chi_tiet += [f"thêm {k}" for k in b if k not in a]
        chi_tiet += [f"đổi {k}" for k in a if k in b and a[k] != b[k]]
        loi.append(f"{ten}: " + ("; ".join(chi_tiet) or "đổi ngoài phạm vi từng mục"))
    return loi


def main():
    p = argparse.ArgumentParser()
    p.add_argument("viec", choices=["kiem", "ghi"])
    p.add_argument("thu_muc")
    p.add_argument("--luc", help="giờ tải từ Drive, ví dụ 2026-12-27T15:30+07:00")
    a = p.parse_args()
    try:
        nay = chup(a.thu_muc)
    except (OSError, ValueError, IndexError) as e:
        print(f"DỪNG: không đọc được nguồn: {e}")
        return 1
    if a.viec == "ghi":
        if not a.luc:
            p.error("ghi cần --luc")
        MOC.write_text(json.dumps({"tai_tu_drive_luc": a.luc, "tep": nay}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        DANH_SACH.write_bytes((Path(a.thu_muc) / "canonical_manifest.json").read_bytes())
        print("Đã lập mốc.")
        return 0
    loi = so(json.loads(MOC.read_text(encoding="utf-8"))["tep"], nay)
    if loi:
        print("DỪNG: Drive khác mốc chuẩn.")
        print("\n".join("- " + x for x in loi))
        return 1
    print("KHỚP: ba tệp trên Drive đúng với mốc chuẩn.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
