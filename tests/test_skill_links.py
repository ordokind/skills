"""Hosted skill pages resolve relative document links against the catalog URL."""
import re
import unittest
from pathlib import Path
from urllib.parse import urlsplit


class SkillLinks(unittest.TestCase):
    def test_document_links(self):
        root = Path(__file__).resolve().parents[1] / "skills"
        for doc in root.rglob("*.md"):
            skill = doc.relative_to(root).parts[0]
            prefix = f"https://github.com/ordokind/skills/blob/main/skills/{skill}/"
            for href in re.findall(r"\]\(([^)]+)\)", doc.read_text(encoding="utf-8")):
                with self.subTest(doc=doc, href=href):
                    if href.startswith("#"):
                        continue
                    self.assertEqual(urlsplit(href).scheme, "https")
                    if href.startswith(prefix):
                        target = (root / skill / urlsplit(href[len(prefix):]).path).resolve()
                        self.assertTrue(target.is_relative_to(root / skill))
                        self.assertTrue(target.is_file())
