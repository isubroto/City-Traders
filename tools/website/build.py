"""Generate the static City Traders website without network access."""
import argparse
import hashlib
import html
import json
import re
import shutil
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "website"
CARD = WEB / "card"
HOME = WEB / "home"
OUT = ROOT / "target/site"
ASSETS = (
    "anwar.png", "ky.png", "logo.png", "eagle.png", "theme.css",
    "hind-siliguri-bold.ttf", "hind-siliguri-regular.ttf", "tiro-bangla.ttf",
    "licenses/Hind-Siliguri-OFL.txt", "licenses/Tiro-Bangla-OFL.txt",
)


def template(filename, directory=CARD):
    return Template((directory / filename).read_text(encoding="utf-8"))


def fold_vcard_line(line):
    """Keep vCard lines within 75 bytes without splitting UTF-8 characters."""
    parts = []
    current = ""
    for char in line:
        if len((current + char).encode("utf-8")) > 75:
            parts.append(current)
            current = " "
        current += char
    return "\n".join([*parts, current])


def build(output=OUT):
    data = json.loads((WEB / "site.json").read_text(encoding="utf-8"))
    domain = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
    phones = data["phones"]
    if not phones or any(not re.fullmatch(r"\+8801[0-9]{9}", p) for p in phones):
        raise ValueError("Expected Bangladesh mobile numbers in international format")

    row = template("phone.html")
    digits = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
    rows = []
    for phone in phones:
        label = f"{phone[3:8]}-{phone[8:]}".translate(digits)
        rows.append(row.substitute(phone=phone, label=label))
    base = f"https://{domain}/"
    street, city, region, country = data["address_bn"]
    shared = dict(
        **{key: html.escape(data[key]) for key in ("name_bn", "owner", "founder", "maps")},
        address=html.escape(street) + ",<br>" + html.escape(", ".join([city, region, country])),
        phone_rows="".join(rows).rstrip(),
    )
    marks = template("brands.html")
    page = template("index.html").substitute(
        card_css_version=hashlib.sha256((CARD / "styles.css").read_bytes()).hexdigest()[:12],
        canonical=base + "card/", brand_marks=marks.substitute(prefix="").rstrip(), **shared,
    )
    business = {
        "@context": "https://schema.org", "@type": "LocalBusiness",
        "name": data["name_bn"], "alternateName": data["name"],
        "url": base, "telephone": phones[0], "hasMap": data["maps"],
        "image": base + "share.jpg", "logo": base + "card/assets/logo.png",
        "address": {"@type": "PostalAddress", "streetAddress": street,
                    "addressLocality": city, "addressRegion": region, "addressCountry": "BD"},
        "geo": {"@type": "GeoCoordinates", "latitude": data["geo"][0], "longitude": data["geo"][1]},
    }
    home = template("index.html", HOME).substitute(
        ky_composition=html.escape(data["ky_composition_bn"]),
        canonical=base, primary=phones[0], brand_marks=marks.substitute(prefix="card/").rstrip(), **shared,
        business=json.dumps(business, ensure_ascii=False).replace("<", r"\u003c"),
    )
    contact = template("city-traders.vcf").substitute(
        name=data["name_bn"], maps=data["maps"],
        address=";".join([street, city, region, "", country]),
        geo=";".join(map(str, data["geo"])),
        phone_rows="\n".join(f"TEL;TYPE=WORK,VOICE:{p}" for p in phones),
    )

    # Rebuild the generated directory so old routes cannot reach Pages.
    if output.exists():
        if output.resolve() != OUT or OUT.resolve() != OUT:
            raise ValueError(f"Refusing to clean {output}")
        shutil.rmtree(output)
    dest = output / "card"
    dest.mkdir(parents=True)
    (output / "index.html").write_text(home, encoding="utf-8", newline="\n")
    for filename in (
        "styles.css", "roof.svg", "cement.webp", "ridge.webp", "share.jpg",
        "ky-supreme.jpg", "ky-color.png", "ky-lume.png",
        "eagle-nof.jpg", "eagle-galvalume.jpg", "eagle-ridging.jpg",
    ):
        shutil.copyfile(HOME / filename, output / filename)
    (dest / "index.html").write_text(page, encoding="utf-8", newline="\n")
    folded = "\n".join(map(fold_vcard_line, contact.splitlines())) + "\n"
    (dest / "city-traders.vcf").write_text(folded, encoding="utf-8", newline="\r\n")
    shutil.copyfile(CARD / "styles.css", dest / "styles.css")
    for asset in ASSETS:
        path = dest / "assets" / asset
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(CARD / "assets" / asset, path)


class Preview(SimpleHTTPRequestHandler):
    def list_directory(self, path):
        self.send_error(404)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--serve", action="store_true", help="Preview on localhost")
    args = parser.parse_args()
    build()
    print(f"Built {OUT}")
    if args.serve:
        from functools import partial

        with ThreadingHTTPServer(("127.0.0.1", 8000), partial(Preview, directory=OUT)) as server:
            print("Preview http://127.0.0.1:8000/ and /card/")
            server.serve_forever()
