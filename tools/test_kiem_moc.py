import json, re, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kiem_moc as k

MD = "# Đầu\n\n## [A] Một\nnội dung a\n\n## [B] Hai\nnội dung b\n".encode()
CSV = 'Mã,Ý\nQT01,"một, hai"\nQT02,ba\n'.encode()


def ban(md=MD, c=CSV, js=b"{}"):
    ds = {"locked_decisions.md": md, "audit_issues_master.csv": c, "canonical_manifest.json": js}
    return {t: {"sha256": k.bam(d), "muc": k.tach(t, d)[0]} for t, d in ds.items()}


class Thu(unittest.TestCase):
    def test_giong_thi_khop(self):
        self.assertEqual(k.so(ban(), ban()), [])

    def test_doi_mot_quyet_dinh_chi_neu_quyet_dinh_do(self):
        self.assertEqual(k.so(ban(), ban(md=MD.replace(b"dung b", b"dung c"))), ["locked_decisions.md: đổi " + k.dau_ten("B")])

    def test_hien_ten_that_tu_ban_tai_ve(self):
        self.assertEqual(k.so(ban(), ban(md=MD.replace(b"dung b", b"dung c")), k.tach("x.md", MD)[1]),
                         ["locked_decisions.md: đổi B"])

    def test_mat_mot_quyet_dinh(self):
        self.assertEqual(k.so(ban(), ban(md=MD.split(b"## [B]")[0])), ["locked_decisions.md: mất " + k.dau_ten("B")])

    def test_mat_va_them_ma(self):
        self.assertEqual(k.so(ban(), ban(c=CSV.replace(b"QT02", b"QT03"))),
                         ["audit_issues_master.csv: mất QT02; thêm QT03"])

    def test_doi_danh_sach_tep(self):
        self.assertEqual(len(k.so(ban(), ban(js=b"{ }"))), 1)

    def test_doi_xuong_dong_van_bi_bat(self):
        self.assertEqual(len(k.so(ban(), ban(c=CSV.replace(b"\n", b"\r\n")))), 1)

    def test_trung_ma_thi_bao_loi(self):
        with self.assertRaises(ValueError):
            k.tach("x.csv", CSV + b"QT01,lai\n")

    def test_moc_trong_repo_chi_co_dau_kiem(self):
        moc = json.loads(k.MOC.read_text(encoding="utf-8"))["tep"]
        self.assertEqual(set(moc), set(k.TEP))
        dau = re.compile(r"[0-9a-f]{64}")
        for t in moc.values():
            self.assertEqual(set(t), {"sha256", "muc"})
            self.assertTrue(dau.fullmatch(t["sha256"]) and all(dau.fullmatch(v) for v in t["muc"].values()))
        for ten in moc["locked_decisions.md"]["muc"]:
            self.assertRegex(ten, r"^(QD-[0-9a-f]{12}|\(mở đầu\))$")


if __name__ == "__main__":
    unittest.main()
