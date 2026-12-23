# M/S City Traders — website and dedicated QR route

## Permanent intended addresses
- Future full website: https://ct.isubroto.com.bd/
- Digital business card (QR destination): https://ct.isubroto.com.bd/card/

The workflow publishes only `card/`. The domain root stays unpublished until the full website launches.

## Build and preview

Use Python 3.12 or newer. The build runs offline with the standard library.

```sh
python -m unittest discover -s tools/website -p test_build.py -v
python tools/website/build.py
python tools/website/build.py --serve
```

Open http://127.0.0.1:8000/card/ to preview. The root returns 404.
The preview command rebuilds before starting. Restart it after editing source files.
Each build replaces `target/site/`. Keep all source files outside that directory.

## Deploy on GitHub Pages
1. In repository **Settings > Pages**, select **GitHub Actions** as the publishing source.
2. Push the project to `main`. Changes to `website/`, `tools/website/`, `CNAME` or the workflow trigger tests, build and deployment of `target/site/`.
3. For a manual deployment, run **Publish business card** from the Actions tab on `main`.
4. Verify the domain in your GitHub account. Set **Settings > Pages > Custom domain** to `ct.isubroto.com.bd`. GitHub Actions ignores the repository's CNAME file.
5. At the DNS provider for isubroto.com.bd, add the CNAME record for the intended subdomain:

   Type: CNAME
   Host/Name: ct
   Value/Target: YOUR-GITHUB-USERNAME.github.io
   (Use your actual GitHub user or organization name. Never add /card/ or a repository path to the DNS target.)

   Do not alter the occupied city or api records, or unrelated records. If ct already has a conflicting record, resolve it before connecting.
6. Wait for DNS and GitHub Pages verification, enable Enforce HTTPS when available, and test https://ct.isubroto.com.bd/card/ on your phone.
7. Only after that address opens successfully, print the new QR code.

## Structure
- index.html — local redirect, excluded from deployment
- `website/site.json` holds the business name, phone numbers and Maps link shared by the card and vCard.
- `website/card/` contains HTML and vCard templates, CSS, images, fonts and licenses.
- `CNAME` supplies the hostname for the canonical link.
- `tools/website/build.py` renders the templates and copies approved assets.
- `target/site/card/` contains the generated card and downloadable contact.

No backend, secrets, API keys or external JavaScript are required. The page uses relative asset paths and works in a GitHub project preview as well as the custom domain.

Previously printed QR codes encode a different ChatGPT Sites URL. They cannot be changed by this package. The new QR destination is the intended custom HTTPS address, which must be connected before printing. Keep the URL path /card/ when changing hosting providers in future.

Official documentation:
https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages

GitHub Pages is intended for static project sites and has restrictions concerning hosting an online business, e-commerce, commercial transactions, and commercial SaaS. The supplied page is an informational contact card with no transactions or checkout. Review GitHub's usage terms, or choose a commercial-friendly static host if needed:
https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits

A domain you own and keep renewed lets you use the same QR URL when you move hosting.
