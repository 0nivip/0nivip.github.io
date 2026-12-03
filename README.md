# 0nivip.github.io

The site of all my apps: <https://0nivip.github.io>. Plain HTML and CSS, built by `build.py` (Python,
standard library only) and published by GitHub Actions. No cookies, no analytics, no trackers.

## Add an app

1. Add one entry to [`data/apps.json`](data/apps.json) (copy the one of Forma). Fields:

   | Field | Meaning |
   |---|---|
   | `id` | address of the page: `/<id>/` and `/ru/<id>/` |
   | `name`, `repo`, `asset` | name, GitHub repository, file name of the download in its releases |
   | `accent` | the app's colours: `color`, `dark` (gradient end), `text_dark` and `text_light` (readable as text in the dark and the light theme) |
   | `platforms` | where it runs, shown as is: `["Windows"]`, `["Web"]`, `["Android", "iOS"]` … |
   | `tags` | short facts on the card, e.g. `offline`, `online`, `free`, `free-personal`, `paid`, `no-account`, `open-source`, `source-available`; their words in both languages are in `data/site.json` → `tags` (add new ones there) |
   | `version`, `sha256`, `size_mb`, `released` | used only if GitHub cannot be reached at build time |
   | `icon`, `og_image`, `hero`, `video`, `screenshots` | pictures, see below |
   | `text.en`, `text.ru` | tagline, summary, features, formats, questions |

   Promises that are true for one app only (for example "offline" or "no uploads") belong into its
   own texts and tags, never into `data/site.json`: the start page speaks for all apps.
2. Put its pictures into `static/apps/<id>/`: `icon.png` (512 × 512), `og.png` (1280 × 640),
   screenshots, and optionally a demo video (`.webm` and `.mp4` with a poster picture).
3. Push. The page appears at `/<id>/` and `/ru/<id>/`, with sitemap, Open Graph and JSON-LD, and its
   card on the start page in its colour.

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
