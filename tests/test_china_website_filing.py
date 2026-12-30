import datetime
import importlib.util
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location(
    "filing_check", Path(__file__).resolve().parents[1] / "skills/china-website-filing/scripts/filing_check.py")
fc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fc)


def link(text, href="https://beian.miit.gov.cn/"):
    return f'<footer><a href="{href}">{text}</a></footer>'


class FilingCheck(unittest.TestCase):
    def test_expected_number(self):
        self.assertEqual(fc.expected_icp("粤ICP备12345678号-1"), "粤ICP备12345678号")
        self.assertEqual(fc.expected_icp("京ICP备12345678号-2"), "京ICP备12345678号-2")
        for bad in ("京ICP备12345678号", "12345678"):
            with self.assertRaises(ValueError):
                fc.expected_icp(bad)

    def test_footer(self):
        n = "粤ICP备12345678号"
        self.assertEqual(fc.check_html(link(n), n), [])
        self.assertTrue(fc.check_html(link(n + "-1"), n))
        self.assertTrue(fc.check_html(link(n, "https://example.com/"), n))
        p = "京公网安备11010802000100号"
        page = link(n) + link('<img src="b.png">京公网安备 11010802000100号', "https://beian.mps.gov.cn/#/")
        self.assertEqual(fc.check_html(page, n, p), [])

    def test_deadlines(self):
        d = datetime.date(2026, 1, 1)
        out = fc.deadlines(d, police_approved=d, today=d)
        self.assertEqual(out["police_filing_due"], {"date": "2026-01-31", "days_left": 30})
