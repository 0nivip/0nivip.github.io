# 0nivip.github.io

The site of my apps: <https://0nivip.github.io>. Plain HTML and CSS, built by `build.py` (Python,
standard library only) and published by GitHub Actions. No cookies, no analytics, no trackers.

## Add an app

1. Add one entry to [`data/apps.json`](data/apps.json) (copy the one of Forma).
2. Put its pictures into `static/apps/<id>/`: `icon.png` (512 × 512), `og.png` (1280 × 640),
   screenshots, and optionally `demo.gif`.
3. Push. The page appears at `/<id>/` and `/ru/<id>/`, with sitemap, Open Graph and JSON-LD.

The version, size and SHA-256 come from the newest GitHub release when the site is built (on every
push, every new release and once a day). The values in `apps.json` are used only if GitHub cannot be
reached.

## Try it locally

```powershell
py build.py --offline
py -m http.server 8000 --directory _site
```

Then open <http://localhost:8000>.

## Own domain later

1. Buy a domain and add these DNS records:
   - for `example.com`: `A` records to `185.199.108.153`, `185.199.109.153`, `185.199.110.153`,
     `185.199.111.153` (and `AAAA` to `2606:50c0:8000::153` … `2606:50c0:8003::153`);
   - for `www.example.com`: a `CNAME` record to `0nivip.github.io`.
2. Create `static/CNAME` containing only `example.com`, and set `"url"` in `data/site.json` to
   `https://example.com`.
3. In *Settings → Pages* of this repository enter the domain, wait for the check, then enable
   *Enforce HTTPS*. Verifying the domain in your account settings (*Settings → Pages → Add a domain*)
   protects it from being taken over.
4. Change the homepage of every app repository to the new address.
