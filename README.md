# M/S City Traders — website and dedicated QR route

## Permanent intended addresses
- Shop homepage: https://ct.isubroto.com.bd/
- Digital business card (QR destination): https://ct.isubroto.com.bd/card/

Both routes ship together. Keep printed QR codes pointed at `/card/`.

## Build and preview

Use Python 3.12 or newer. The build runs offline with the standard library.

```sh
python -m unittest discover -s tools/website -p test_build.py -v
python tools/website/build.py
python tools/website/build.py --serve
```

Preview http://127.0.0.1:8000/ and http://127.0.0.1:8000/card/.
The preview command rebuilds before starting. Restart it after editing source files.
Each build replaces `target/site/`. Keep all source files outside that directory.

## Deploy on GitHub Pages
1. In repository **Settings > Pages**, select **GitHub Actions** as the publishing source.
2. Every push to `main`, including a merged pull request, triggers tests, build and deployment of `target/site/` regardless of which files changed.
3. For a manual deployment, run **Publish shop website** from the Actions tab on `main`.
4. Verify the domain in your GitHub account. Set **Settings > Pages > Custom domain** to `ct.isubroto.com.bd`. GitHub Actions ignores the repository's CNAME file.
5. At the DNS provider for isubroto.com.bd, add the CNAME record for the intended subdomain:

   Type: CNAME
   Host/Name: ct
   Value/Target: YOUR-GITHUB-USERNAME.github.io
   (Use your actual GitHub user or organization name. Never add /card/ or a repository path to the DNS target.)

   Do not alter the occupied city or api records, or unrelated records. If ct already has a conflicting record, resolve it before connecting.
6. Wait for DNS and GitHub Pages verification, enable Enforce HTTPS when available, and test `/`, `/card/` and `/card/city-traders.vcf` on Wi-Fi and mobile data.
7. Scan a proof and confirm it opens https://ct.isubroto.com.bd/card/ before printing.

## Structure
- index.html — local redirect, excluded from deployment
- `website/site.json` holds public details shared by both pages and the vCard. The first phone receives homepage calls.
- `website/home/` contains the homepage template, styles and roofing illustration.
- `website/card/` contains HTML and vCard templates, CSS, images, fonts and licenses.
- `CNAME` supplies the hostname for both canonical links.
- `tools/website/build.py` renders the templates and copies approved assets.
- `target/site/index.html` is the generated homepage.
- `target/site/card/` contains the generated card and downloadable contact.

No backend, secrets, API keys or external JavaScript are required. The page uses relative asset paths and works in a GitHub project preview as well as the custom domain.

Previously printed QR codes encode a different ChatGPT Sites URL. They cannot be changed by this package. The new QR destination is the intended custom HTTPS address, which must be connected before printing. Keep the URL path /card/ when changing hosting providers in future.

Official documentation:
https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages

GitHub Pages is intended for static project sites and has restrictions concerning hosting an online business, e-commerce, commercial transactions, and commercial SaaS. The site provides shop and contact information with no transactions or checkout. Review GitHub's usage terms, or choose a commercial-friendly static host if needed:
https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits

A domain you own and keep renewed lets you use the same QR URL when you move hosting.
