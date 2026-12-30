#!/usr/bin/env python3
"""Offline helpers for mainland China website filing. No network access."""

import argparse
import datetime
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ICP_RE = re.compile(r"^([\u4e00-\u9fff]ICP[备证]\d{6,}号)(-\d+[A-Za-z]?)?$")
POLICE_RE = re.compile(r"^[\u4e00-\u9fff]公网安备\d{14}号$")


def norm(text):
    return re.sub(r"\s+", "", text)


def expected_icp(number):
    """Guangdong displays the entity number; other provinces the service number."""
    m = ICP_RE.match(norm(number))
    if not m:
        raise ValueError("ICP 备案号格式不正确，示例：粤ICP备12345678号-1")
    if number.strip().startswith("粤"):
        return m.group(1)
    if not m.group(2):
        raise ValueError("非广东备案请提供带序号的服务备案号，例如 -1")
    return m.group(0)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links, self.current = [], None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current = [dict(attrs).get("href") or "", "", False]
        elif tag == "img" and self.current:
            self.current[2] = True

    def handle_data(self, data):
        if self.current:
            self.current[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            self.links.append((self.current[0], norm(self.current[1]), self.current[2]))
            self.current = None


def on_host(href, host):
    u = urlsplit(href.strip())
    return u.scheme in ("http", "https") and u.hostname == host


def check_html(html, icp, police=None):
    p = Links()
    p.feed(html)
    problems = []
    if not any(on_host(h, "beian.miit.gov.cn") and re.search(re.escape(icp) + r"(?!-\d)", t) for h, t, _ in p.links):
        problems.append(f"未找到链接到 beian.miit.gov.cn 的 {icp}")
    if police:
        hits = [i for h, t, i in p.links if on_host(h, "beian.mps.gov.cn") and police in t]
        if not hits:
            problems.append(f"未找到链接到 beian.mps.gov.cn 的 {police}")
        elif not any(hits):
            problems.append("公安备案链接内没有图标，请人工确认图标位置")
    return problems


def deadlines(approved, opened=None, police_approved=None, today=None):
    d = datetime.timedelta(days=30)
    today = today or datetime.date.today()
    items = {"police_filing_due": (opened or approved) + d, "data_code_expires_approx": approved + d}
    if police_approved:
        items["police_badge_due"] = police_approved + d
    return {k: {"date": v.isoformat(), "days_left": (v - today).days} for k, v in items.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("footer", help="work out the footer number and check saved HTML")
    f.add_argument("--icp", required=True)
    f.add_argument("--police")
    f.add_argument("--html", action="append", default=[], type=Path)
    t = sub.add_parser("deadlines", help="compute 30-day deadlines")
    t.add_argument("--approved", required=True, type=datetime.date.fromisoformat)
    t.add_argument("--opened", type=datetime.date.fromisoformat)
    t.add_argument("--police-approved", type=datetime.date.fromisoformat)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "deadlines":
            out, ok = deadlines(a.approved, a.opened, a.police_approved), True
        else:
            icp = expected_icp(a.icp)
            police = norm(a.police) if a.police else None
            if police and not POLICE_RE.match(police):
                raise ValueError("公安备案号格式不正确，应为省简称+公网安备+14位数字+号")
            pages = {str(h): check_html(h.read_text(encoding="utf-8", errors="replace"), icp, police) for h in a.html}
            ok = not any(pages.values())
            out = {"footer_icp": icp, "link": "https://beian.miit.gov.cn/", "pages": pages}
            if pages:
                out["ok"] = ok
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
