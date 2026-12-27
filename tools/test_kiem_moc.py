import json, re, sys, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kiem_moc as k

MD = "# Đầu\n\n## [A] Một\nnội dung a\n\n## [B] Hai\nnội dung b\n\n## [C] Ba\nnội dung c\n"
CSV = 'Mã,Ý\r\nQT01,"một, hai"\r\nQT02,ba\r\nQT03,bốn\r\n'
JS = '{"v": 1, "canonical_live_files": [{"path": "x/a.md", "s": 1}, {"path": "x/b.md", "s": 2}]}'


def so(md=MD, c=CSV, js=JS):
    def ban(*tep):
        kq, tt = {}, {}
        for ten, chu in zip(k.TEP, tep):
            muc, t = k.tach(ten, chu.encode())
            kq[ten] = {"sha256": k.bam(chu), "muc": muc}
            tt.update(t)
        return kq, tt
    nay, tt = ban(md, c, js)
    return k.so(ban(MD, CSV, JS)[0], nay, tt)


class Thu(unittest.TestCase):
    def la(self, kq, tep, *y):
        self.assertEqual(kq, [f"{tep}: " + "; ".join(y)])

    def test_giong_thi_khop(self):
        self.assertEqual(so(), [])

    def test_quyet_dinh(self):
        t = "locked_decisions.md"
        self.la(so(md=MD.replace("dung b", "dung x")), t, "đổi B")
        self.la(so(md=MD.replace("## [B] Hai\nnội dung b\n\n", "")), t, "mất " + k.dau_ten("QD", "B"))
        self.la(so(md=MD + "\n## [D] Bốn\nd\n"), t, "thêm D")

    def test_doi_cho_neu_dung_muc(self):
        cat = MD.replace("## [A] Một\nnội dung a\n\n", "")
        self.la(so(md=cat + "\n## [A] Một\nnội dung a\n"), "locked_decisions.md", "chuyển vị trí A")
        self.la(so(c=CSV.replace("QT03,bốn\r\n", "").replace("QT01", "QT03,bốn\r\nQT01")),
                "audit_issues_master.csv", "chuyển vị trí QT03")

    def test_chi_khac_trinh_bay_van_dung(self):
        y = "chỉ khác khoảng trắng, xuống dòng hoặc cách trình bày"
        self.la(so(md=MD + "\n"), "locked_decisions.md", y)
        self.la(so(md=MD.replace("\n", "\r\n")), "locked_decisions.md", y)
        self.la(so(c=CSV.replace("\r\n", "\n")), "audit_issues_master.csv", y)
        self.la(so(c=CSV + "\r\n"), "audit_issues_master.csv", y)
        self.la(so(js=JS + " "), "canonical_manifest.json", y)

    def test_ma(self):
        self.la(so(c=CSV.replace("ba", "bà")), "audit_issues_master.csv", "đổi QT02")
        self.la(so(c=CSV.replace("QT02", "QT09")), "audit_issues_master.csv", "mất QT02", "thêm QT09")

    def test_danh_sach_tep_neu_dung_muc(self):
        self.la(so(js=JS.replace('"s": 2', '"s": 3')), "canonical_manifest.json", "đổi x/b.md")
        self.la(so(js=JS.replace('"v": 1', '"v": 2')), "canonical_manifest.json", "đổi v")

    def test_khoi_ma_khong_bi_cat(self):
        self.la(so(md=MD.replace("dung b", "dung b\n```\n## vi du\n```")), "locked_decisions.md", "đổi B")

    def test_loi_doc_neu_ro_dong(self):
        with self.assertRaisesRegex(ValueError, "dòng 12"):
            k.tach("x.md", (MD + "\n## khong the\n").encode())
        with self.assertRaisesRegex(ValueError, "QT01"):
            k.tach("x.csv", (CSV + "QT01,lai\r\n").encode())

    def test_tep_mau_doc_duoc(self):
        kq, _ = k.chup(k.GOC / "tools" / "mau")
        self.assertEqual([len(kq[t]["muc"]) for t in k.TEP], [16, 21, 10])

    def test_moc_chi_co_dau_kiem(self):
        self.assertEqual([p.name for p in k.MOC.parent.iterdir()], ["moc.json"])
        moc = json.loads(k.MOC.read_text(encoding="utf-8"))
        self.assertEqual(set(moc), {"tai_tu_drive_luc", "tep"})
        self.assertEqual(set(moc["tep"]), set(k.TEP))
        dau = re.compile(r"[0-9a-f]{64}")
        ten_muc = {"locked_decisions.md": r"QD-[0-9a-f]{12}|\(mở đầu\)",
                   "audit_issues_master.csv": r"[A-Z]{2}\d{2}[A-Z]?|\(tiêu đề cột\)",
                   "canonical_manifest.json": r"(TEP|MUC)-[0-9a-f]{12}"}
        for ten, t in moc["tep"].items():
            self.assertEqual(set(t), {"sha256", "muc"})
            self.assertTrue(dau.fullmatch(t["sha256"]))
            for m, v in t["muc"].items():
                self.assertRegex(m, rf"^({ten_muc[ten]})$")
                self.assertTrue(dau.fullmatch(v))

    def test_repo_khong_lo_ma_drive_email_so_dai(self):
        for p in k.GOC.rglob("*"):
            if not p.is_file() or {".git", "__pycache__"} & set(p.parts):
                continue
            chu = re.sub(r"\b[0-9a-f]{64}\b|\b(QD|TEP|MUC)-[0-9a-f]{12}\b", "", p.read_text(encoding="utf-8"))
            for x in re.findall(r"[A-Za-z0-9_-]{25,}", chu):
                lo = re.search(r"\d", x) and re.search(r"[a-z]", x) and re.search(r"[A-Z]", x)
                self.assertFalse(lo, f"{p.name}: giống mã tệp hoặc key")
            self.assertNotRegex(chu, r"[\w.+-]+@[\w-]+\.[a-z]{2,}|drive\.google\.com/|docs\.google\.com/", p.name)
            self.assertNotRegex(chu, r"(?<![\d-])\d{9,}(?!\d)", p.name)


if __name__ == "__main__":
    unittest.main()
