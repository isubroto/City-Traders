import json
import re
import tempfile
import unittest
from pathlib import Path

from build import WEB, build


class WebsiteTests(unittest.TestCase):
    brand_labels = (
        '<span lang="en">KYCR Coil<br>Industries Limited</span>',
        '<span lang="en"><strong>Anwar Cement</strong><br>Sheet Limited</span>',
    )

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.site = Path(tmp.name) / "site"
        build(self.site)
        self.card = self.site / "card"
        self.page = (self.card / "index.html").read_text(encoding="utf-8")

        self.home = (self.site / "index.html").read_text(encoding="utf-8")
        self.config = json.loads((WEB / "site.json").read_text(encoding="utf-8"))

    def test_publish_allowlist(self):
        expected = {
            "index.html", "styles.css", "roof.svg", "cement.webp", "ridge.webp", "share.jpg",
            "ky-supreme.jpg", "ky-color.png", "ky-lume.png",
            "eagle-nof.jpg", "eagle-galvalume.jpg", "eagle-ridging.jpg",
            "card/index.html", "card/styles.css", "card/city-traders.vcf",
            "card/assets/eagle.png", "card/assets/theme.css",
            "card/assets/logo.png", "card/assets/anwar.png", "card/assets/ky.png",
            "card/assets/hind-siliguri-bold.ttf", "card/assets/hind-siliguri-regular.ttf",
            "card/assets/tiro-bangla.ttf", "card/assets/licenses/Hind-Siliguri-OFL.txt",
            "card/assets/licenses/Tiro-Bangla-OFL.txt",
        }
        self.assertEqual(
            {p.relative_to(self.site).as_posix() for p in self.site.rglob("*") if p.is_file()},
            expected,
        )

    def test_canonical_and_business(self):
        base = "https://ct.isubroto.com.bd/"
        for page, url in [(self.home, base), (self.page, base + "card/")]:
            self.assertEqual(re.findall(r'rel="canonical" href="([^"]+)"', page), [url])
            self.assertIn(self.config["name_bn"], page)
            self.assertIn(self.config["address_bn"][0], page)
            self.assertIn(f'href="{self.config["maps"]}"', page)
        business = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', self.home)[1])
        self.assertEqual(business["url"], base)
        self.assertEqual(business["image"], base + "share.jpg")
        self.assertIn(f'property="og:image" content="{base}share.jpg"', self.home)
        self.assertEqual(business["telephone"], self.config["phones"][0])
        self.assertEqual(business["hasMap"], self.config["maps"])
        self.assertIn('href="card/"', self.home)

    def test_shop_people(self):
        self.assertEqual(re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", self.home.split('id="shop"')[1]), [
            ("প্রতিষ্ঠাতা", self.config["founder"]),
            ("স্বত্বাধিকারী", self.config["owner"]),
        ])

    def test_eagle_and_shared_branding(self):
        eagle = self.home.split('id="eagle-title"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(re.findall(r"<h3>(.*?)</h3>", eagle), [
            "এনওএফ সিআই শিট", "গ্যালভালুম সিআই শিট", "গ্যালভালুম রিজিং",
        ])
        for page in (self.page, self.home):
            self.assertIn("assets/theme.css", page)
            footer = page.split("<footer>", 1)[1]
            for logo in ("ky", "anwar"):
                self.assertIn(f"assets/{logo}.png", footer)
            self.assertNotIn("assets/eagle.png", footer)
            for label in self.brand_labels:
                self.assertIn(label, footer)
        self.assertIn("assets/eagle.png", self.home)
        self.assertEqual(eagle.count('class="eagle-photo"'), 3)
        self.assertNotIn("assets/eagle.png", self.page)
        theme = (self.card / "assets/theme.css").read_text(encoding="utf-8")
        self.assertNotRegex(theme, r"@import|https?:|//")
        for path in re.findall(r"url\(([^)]+)\)", theme):
            self.assertTrue((self.card / "assets" / path).read_bytes())

    def test_product_priority(self):
        ky, rest = self.home.split('id="anwar-title"', 1)
        self.assertEqual(re.findall(r"<h3>(.*?)</h3>", ky), [
            "কেওয়াই লুম", "এনওএফ সুপ্রিম", "কেওয়াইসিআর কালার শিল্ড",
        ])
        self.assertEqual(re.findall(r'src="(ky-[^"]+)"', ky),
                         ["ky-lume.png", "ky-supreme.jpg", "ky-color.png"])
        self.assertIn('id="eagle-title"', rest)
        self.assertNotIn("<details", self.home)
        self.assertIn('src="card/assets/anwar.png"', ky.split('class="anwar-heading"')[1])
        self.assertNotIn("ঈগল", ky)

    def test_ky_composition(self):
        ky = self.home.split('class="ky-range"', 1)[1].split("</section>", 1)[0]
        cards = re.findall(r"<article[^>]*>(.*?)</article>", ky, re.S)
        self.assertEqual(len(cards), 3)
        self.assertEqual(self.home.count('class="ky-composition"'), 3)
        for card in cards:
            match = re.search(r'<p>.*?<span\s+class="ky-composition">(.*?)</span></p>', card, re.S)
            self.assertIsNotNone(match, f"Missing KY composition in card: {card}")
            text = match.group(1)
            self.assertIn("সর্বোচ্চ", text)
            for limit in ("কার্বন ০.০৬০%", "সিলিকন ০.০৪০%", "ম্যাঙ্গানিজ ০.৪০০%",
                          "ফসফরাস ০.০৩০%", "সালফার ০.০৩০%"):
                self.assertIn(limit, text)

    def test_brand_mentions(self):
        for name in ("কেওয়াই স্টিল", "ঈগল ব্র্যান্ড", "কেওয়াই লুম", "এনওএফ সুপ্রিম",
                     "কেওয়াইসিআর কালার শিল্ড", "আনোয়ার সিমেন্ট শিট"):
            self.assertIn(name, self.home)
        anwar = self.home.split('id="anwar-title"', 1)[1].split("</section>", 1)[0]
        self.assertEqual(re.findall(r"<h3>(.*?)</h3>", anwar), [
            "৪ মিমি সিমেন্ট শিট", "৫ মিমি আনোয়ার রিজ প্যানেল (টুয়া )",
        ])
        self.assertNotRegex(self.home, r"<video|<iframe|৬ মিমি")
        self.assertNotRegex(self.home, r"(?i)\b(?:cow|chamon)\b|কাউ ব্র্যান্ড|চ্যামন|চামন")

    def test_promotional_homepage(self):
        self.assertNotRegex(self.home, r"কেনার আগে|কিনতে|পিস|ফুট|মজুত|অর্ডার|কার্ট|চেকআউট|৳")
        self.assertIn('href="#shop"', self.home)
        self.assertIn('href="#products"', self.home)

    def test_bangla_copy(self):
        for page in (self.home, self.page):
            self.assertIn('<html lang="bn">', page)
            markup = re.sub(r"<script .*?</script>", "", page, flags=re.S)
            for label in self.brand_labels:
                markup = markup.replace(label, "", 1)
            self.assertNotRegex(re.sub(r"<[^>]+>", "", markup), r"[A-Za-z0-9]")
            for label in re.findall(r'(?:alt|aria-label)="([^"]+)"', markup):
                self.assertNotRegex(label, r"[A-Za-z0-9]")

    def test_local_files(self):
        for root, page in [(self.site, self.home), (self.card, self.page)]:
            css = (root / "styles.css").read_text(encoding="utf-8")
            paths = re.findall(r'(?:src|href)="([^":]+)"', page)
            paths.extend(re.findall(r'url\(([^)]+)\)', css))
            if root == self.card:
                self.assertRegex(page, r'href="styles\.css\?v=[0-9a-f]{12}"')
            paths = [path.partition("?")[0] for path in paths]
            self.assertIn("styles.css", paths)
            self.assertIn(("card/" if root == self.site else "") + "city-traders.vcf", paths)
            for path in paths:
                if path.startswith("#"):
                    self.assertIn(f'id="{path[1:]}"', page)
                    continue
                file = root / path
                if path.endswith("/"):
                    file /= "index.html"
                self.assertTrue(file.resolve().is_relative_to(self.site.resolve()))
                self.assertTrue(file.read_bytes(), path)

    def test_no_external_dependencies(self):
        for root, page in [(self.site, self.home), (self.card, self.page)]:
            css = (root / "styles.css").read_text(encoding="utf-8")
            self.assertNotRegex(css, r"@import|https?:|//")
            self.assertNotRegex(page, r'<script(?! type="application/ld\+json">)|<iframe|<form')
            self.assertNotRegex(page, r'(?:src|href)="//')
            self.assertNotRegex(page, r'https?://(?:city|api)\.isubroto\.com\.bd')
            for url in re.findall(r'(?:src|href)="(https?://[^"]+)"', page):
                self.assertIn(url, [self.config["maps"], "https://ct.isubroto.com.bd/",
                                    "https://ct.isubroto.com.bd/card/"])

    def test_contact(self):
        config = self.config
        self.assertEqual(re.findall(r'href="tel:([^"]+)"', self.home),
                         [config["phones"][0], *config["phones"]])
        vcf = (self.card / "city-traders.vcf").read_bytes().decode()
        self.assertTrue(vcf.endswith("END:VCARD\r\n"))
        self.assertTrue(all(len(line.encode()) <= 75 for line in vcf.splitlines()))
        vcf = vcf.replace("\r\n ", "")
        self.assertIn("FN:" + config["name_bn"], vcf)
        for part in config["address_bn"]:
            self.assertIn(part, vcf)
        self.assertEqual(re.findall(r"TEL;TYPE=WORK,VOICE:(\+\d+)", vcf), config["phones"])
        self.assertEqual(re.findall(r'href="tel:([^"]+)"', self.page), config["phones"])
        labels = re.findall(r'class="number">([^<]+)', self.page)
        self.assertEqual(
            [int(label.replace("-", "")) for label in labels],
            [int(phone.removeprefix("+88")) for phone in config["phones"]],
        )
