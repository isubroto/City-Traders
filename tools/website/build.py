"""Generate the static City Traders card without network access."""
import argparse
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
OUT = ROOT / "target/site"
ASSETS = (
    "anwar.png", "ky.png", "logo.png",
    "hind-siliguri-bold.ttf", "hind-siliguri-regular.ttf", "tiro-bangla.ttf",
    "licenses/Hind-Siliguri-OFL.txt", "licenses/Tiro-Bangla-OFL.txt",
)


def template(filename):
    return Template((CARD / filename).read_text(encoding="utf-8"))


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
    page = template("index.html").substitute(
        canonical=f"https://{domain}/card/",
        name=html.escape(data["name"]),
        maps=html.escape(data["maps"]),
        phone_rows="".join(rows).rstrip(),
    )
    contact = template("city-traders.vcf").substitute(
        name=data["name"], maps=data["maps"],
        phone_rows="\n".join(f"TEL;TYPE=WORK,VOICE:{p}" for p in phones),
    )

    # Rebuild the generated directory so old routes cannot reach Pages.
    if output.exists():
        if output.resolve() != OUT or OUT.resolve() != OUT:
            raise ValueError(f"Refusing to clean {output}")
        shutil.rmtree(output)
    dest = output / "card"
    dest.mkdir(parents=True)
    (dest / "index.html").write_text(page, encoding="utf-8", newline="\n")
    (dest / "city-traders.vcf").write_text(contact, encoding="utf-8", newline="\r\n")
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
    print(f"Built {OUT / 'card'}")
    if args.serve:
        from functools import partial

        with ThreadingHTTPServer(("127.0.0.1", 8000), partial(Preview, directory=OUT)) as server:
            print("Preview http://127.0.0.1:8000/card/")
            server.serve_forever()
