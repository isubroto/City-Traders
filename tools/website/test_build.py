import json
import re
import tempfile
import unittest
from pathlib import Path

from build import WEB, build


class WebsiteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name) / "site"
        build(self.site)
        self.card = self.site / "card"
        self.page = (self.card / "index.html").read_text(encoding="utf-8")

    def test_only_card_published(self):
        self.assertEqual(list(self.site.iterdir()), [self.card])
        self.assertEqual(
            {p.name for p in self.card.iterdir()},
            {"index.html", "city-traders.vcf", "styles.css", "assets"},
        )
        self.assertIn('rel="canonical" href="https://ct.isubroto.com.bd/card/"', self.page)

    def test_local_files(self):
        css = (self.card / "styles.css").read_text(encoding="utf-8")
        paths = re.findall(r'(?:src|href)="([^":]+)"', self.page)
        paths.extend(re.findall(r'url\(([^)]+)\)', css))
        self.assertIn("city-traders.vcf", paths)
        self.assertIn("styles.css", paths)
        for path in paths:
            self.assertTrue((self.card / path).read_bytes(), path)

    def test_contact(self):
        config = json.loads((WEB / "site.json").read_text(encoding="utf-8"))
        vcf = (self.card / "city-traders.vcf").read_bytes().decode()
        self.assertTrue(vcf.endswith("END:VCARD\r\n"))
        self.assertEqual(re.findall(r"TEL;TYPE=WORK,VOICE:(\+\d+)", vcf), config["phones"])
        self.assertEqual(re.findall(r'href="tel:([^"]+)"', self.page), config["phones"])
        labels = re.findall(r'class="number">([^<]+)', self.page)
        self.assertEqual(
            [int(label.replace("-", "")) for label in labels],
            [int(phone.removeprefix("+88")) for phone in config["phones"]],
        )
