# background.golf

**[background.golf](https://background.golf)** — 60 high-resolution wallpapers of golf courses
around the world. Links land in Ireland and Scotland, the Canadian Rockies, volcanic Iceland,
Hawaii, and the California coast.

Every photograph is freely licensed from [Wikimedia Commons](https://commons.wikimedia.org/),
and every wallpaper carries its course name, photographer and license quietly in the
bottom-right corner.

![Preview](preview/contact-sheet-1.jpg)
![Preview](preview/contact-sheet-2.jpg)
![Preview](preview/contact-sheet-3.jpg)

## Download

Grab a ZIP from the [latest release](https://github.com/bobbyg603/background-golf/releases/latest):

| Pack | Resolution | Best for |
|------|-----------|----------|
| `background-golf-16x9.zip` | 3840×2160 | Most external monitors, Windows PCs, TVs |
| `background-golf-16x10.zip` | 3456×2234 | MacBook Pro / Air and other 16:10 displays |
| `background-golf-ios.zip` | 1290×2796 | iPhone |
| `background-golf-android.zip` | 1440×3120 | Android phones |

On desktop, not sure? Take **16×9** — it fits the large majority of displays.

**A note on the phone packs:** every source photograph is landscape, so the portrait versions
are a full-height crop, positioned photo by photo to show the course. They look dramatic and
full-bleed, but the rest of a wide panorama is not in frame. Blur-fill and partial-crop
alternatives were tried and looked worse — the photo ended up marooned in a large blurred field.

## Install

### macOS

1. Unzip somewhere permanent, e.g. `~/Pictures/background.golf`
2. **System Settings → Wallpaper**
3. Scroll down, click **Add Folder…**, and choose the unzipped folder
4. Turn on **Rotate every** and pick an interval

> **Note:** the folder must contain only images. Move `CREDITS.md`, `LICENSE`,
> `live-wallpaper.html` and `wallpapers.js` elsewhere first, or macOS may not accept the
> folder. Skip this if you want the live wallpaper — it needs those last two beside the images.

### Windows 11 / 10

1. Unzip somewhere permanent, e.g. `Pictures\background.golf`
2. **Settings → Personalization → Background**
3. Set **Personalize your background** to **Slideshow**
4. **Browse** to the unzipped folder
5. Choose how often to change the picture, and set **Choose a fit** to **Fill**

### Linux

**GNOME** — no built-in slideshow UI, but tools like
[Variety](https://peterlevi.com/variety/) handle it and can point straight at the folder.

**KDE Plasma** — right-click the desktop → **Configure Desktop and Wallpaper** →
set **Wallpaper type** to **Slideshow** → add the folder.

### iPhone

Tap the ZIP in **Files** to unzip it, open the folder it creates, then open **Wallpapers**.
**Select → Select All → Share**, scroll past the row of apps, and choose **Save 60 Images**.

In **Photos → Recents**, tap **Select** and drag across the images you just saved (dragging
selects a run; tapping one at a time does not), then **Add To → New Album**.

Set it with **Settings → Wallpaper → Add New Wallpaper → Photo Shuffle**, pick the album,
and set **Shuffle Frequency**. Photo Shuffle needs iOS 16 or later.

> **Why the subfolder:** Files removes **Save Images** from the Share sheet as soon as the
> selection contains a single non-image, so `CREDITS.md` and `LICENSE` beside the photos made
> **Select All** a dead end. They live at the pack root instead, and the images have
> `Wallpapers/` to themselves.

Two things iOS does once the wallpaper is set, neither of which is a fault in the pack:

- **Your home screen turns into a blurred copy of the lock screen.** Wallpapers are set as a
  *pair*, and an unspecified home screen defaults to a blurred mirror. Tap **Customize** under
  the home screen preview in **Settings → Wallpaper** and switch the blur off to match it, or
  choose a colour or single photo so only the lock screen shuffles.
- **Your home screen icon appearance is reset.** Long press an empty spot →
  **Edit → Customize → Clear** restores the glass icons and widgets together.

### Android

Save the images — they're in the `Wallpapers` folder — to your gallery, then
**Settings → Wallpaper & style → Change wallpaper → My photos** (wording varies by
manufacturer). Android has no built-in folder rotation; most launchers offer it, or a
wallpaper changer app can point at the folder.

## Live wallpaper

Every desktop download includes `live-wallpaper.html` — a single page that cross-fades the
whole set with a slow drifting zoom. It runs from your local disk, so it works offline and
costs no bandwidth.

- **macOS** — [Plash](https://sindresorhus.com/plash) (free, App Store):
  menu → **Open URL…** → **Choose File…** → pick `live-wallpaper.html`
- **Windows** — [Lively Wallpaper](https://github.com/rocksdanister/lively) (free, Microsoft
  Store): **Add Wallpaper** → **Browse** → select `live-wallpaper.html`

`live-wallpaper.html` and `wallpapers.js` ship alongside the images and must stay there.
Plash hands the page a macOS security scope covering its own folder, and Lively copies that
folder into its library — so a page that reaches outside it loads nothing. An earlier layout
put the page in a `live/` subfolder pointing at `../*.jpg`, which rendered black in both apps.
The page still falls back to `../` so packs downloaded before v1.2.0 keep working, and it now
says what is wrong on screen instead of staying dark.

Tune it by appending options to the path:

| Option | Default | Meaning |
|--------|---------|---------|
| `duration` | `30` | Seconds each image is shown |
| `fade` | `2.5` | Cross-fade length in seconds |
| `zoom` | `1.08` | How far the slow push goes |
| `shuffle` | `1` | `0` keeps the set in numbered order |
| `credit` | `1` | `0` hides the on-screen credit |

For example: `live-wallpaper.html?duration=45&fade=3&zoom=1.05`

The course and photographer are drawn as live text in the bottom-left corner. That is
deliberate — the drifting zoom crops the image edges, which can clip the credit burned into
the photo, and attribution is a license requirement rather than a nicety.

An always-animating desktop keeps the GPU awake, so the default drift is slow, and both apps
pause it when a window covers the desktop.

## Website

The site lives in `docs/` and is served by GitHub Pages at
**[background.golf](https://background.golf)**.

**Repo setup:** Settings → Pages → Source: `main` / `docs`. The `docs/CNAME` file claims the
custom domain; leave it in place.

**DNS** — point the apex at GitHub Pages:

| Type | Name | Value |
|------|------|-------|
| A | `@` | `185.199.108.153` |
| A | `@` | `185.199.109.153` |
| A | `@` | `185.199.110.153` |
| A | `@` | `185.199.111.153` |
| AAAA | `@` | `2606:50c0:8000::153` |
| AAAA | `@` | `2606:50c0:8001::153` |
| AAAA | `@` | `2606:50c0:8002::153` |
| AAAA | `@` | `2606:50c0:8003::153` |
| CNAME | `www` | `bobbyg603.github.io.` |

Then tick **Enforce HTTPS** in Settings → Pages once the certificate is issued (usually within
an hour of DNS propagating).

Preview locally:

```bash
cd docs && python3 -m http.server 8000
```

**Platform detection:** the site detects the visitor's OS and promotes their pack into the
primary download button and opens their setup steps. iPhone, iPad and Android visitors see the
phone crops in the slideshow. Without JavaScript the button leads to the latest release, every
pack is still linked, and the strip of small photos links to the large ones. Override for testing
with `?platform=macos|windows|linux|ios|android`.

**Social preview image:** `preview/social-preview.jpg` is generated by
`scripts/make_site_assets.py`. GitHub exposes no API for it, so drag that file into
**Settings → General → Social preview** by hand. The same image is served as the site's
`og:image`.

## What's in the set

| Region | Courses |
|--------|---------|
| Ireland | Ballybunion ×3, County Sligo ×2, Waterville, Old Head of Kinsale, Narin & Portnoo |
| Scotland | The Old Course at St Andrews, Turnberry (Ailsa), Alva, Clackmannanshire |
| Nordic | Lofoten Links ×2, Vestmannaeyjar, Skeggjabrekkuvöllur, Borre, Maurholen, Skaftö, Vasatorp |
| Europe | Étretat, Lac d'Annecy and Golf des Volcans (France), Samedan (Switzerland), Urslautal (Austria), El Saler (Spain) |
| Canada | Banff Springs ×5, Stoneham |
| USA | Hawaii ×6, California ×7, Oregon, Arizona, New Hampshire, Pennsylvania |
| Rest of world | Copperleaf (South Africa), Lake Karrinyup and Long Reef (Australia), The Hills (New Zealand), Kanucha (Japan), El Gouna (Egypt), Rayong ×5 (Thailand) |

Full details for every image — course, location, photographer, license, original resolution
and source URL — are in **[CREDITS.md](CREDITS.md)** and machine-readable in `credits.json`.

## Licensing — please read before reusing

**None of these photographs are public domain.** Every one requires attribution.

- 41 are **CC BY-SA** — adaptations must be shared under the same license
- 19 are **CC BY** — attribution required

Each wallpaper here is an adaptation (cropped, with a credit composited in) and remains under
the license of its source photograph. The per-image license is listed in
[CREDITS.md](CREDITS.md) and burned into the image itself.

For personal desktop use, nothing is required of you. If you redistribute, remix, or publish
these images, keep the attribution and honour the per-image license.

The **scripts** in this repository are MIT licensed (see [LICENSE](LICENSE)). The MIT license
covers the code only — never the photographs.

## Rebuilding or customising

The originals are not committed (~700 MB), but every source URL is in `credits.json`, so the
whole set is reproducible from scratch:

```bash
pip install Pillow
python3 scripts/fetch_originals.py     # download source photos from Wikimedia Commons
python3 scripts/render.py              # render every size with credit overlays
python3 scripts/make_credits.py        # regenerate CREDITS.md and preview sheets
python3 scripts/make_site_assets.py    # regenerate docs/img/ for the website
python3 scripts/make_icons.py          # regenerate favicons and app icons
./scripts/package.sh                   # build the release ZIPs
```

To change the credit styling, edit the constants at the top of `scripts/render.py`
(`COURSE_SIZE`, `CREDIT_SIZE`, `MARGIN`, alpha values) and re-run it. To add an aspect ratio,
add an entry to `TARGETS`:

```python
TARGETS = {
    "16x9":    {"size": (3840, 2160), "style": "landscape"},
    "16x10":   {"size": (3456, 2234), "style": "landscape"},
    "ios":     {"size": (1290, 2796), "style": "portrait"},
    "android": {"size": (1440, 3120), "style": "portrait"},
    "21x9":    {"size": (5120, 2160), "style": "landscape"},   # ultrawide
}
```

Wallpaper file names are plain ASCII (`29 Skafto Golfklubb.jpg`), because Windows may garble
accents when it unzips a pack. Everywhere else a course keeps its accents. `wallpaper_name` in
`scripts/render.py` does this.

Because rendering always starts from the untouched originals, restyling is lossless —
nothing is ever re-encoded from an already-compressed wallpaper.

## Cutting a release

Releases are automated. Push a version tag and
[the workflow](.github/workflows/release.yml) fetches the originals, renders both packs,
and uploads them as release assets:

```bash
git tag v1.1 && git push origin v1.1
```

It can also be re-run by hand from the **Actions** tab against an existing tag, which
replaces the assets on that release rather than creating a duplicate.

Two details worth knowing if you edit the workflow:

- **It runs on macOS on purpose.** `render.py` composites the credit line using the system
  SF Pro font. A Linux runner falls back to DejaVu Sans, which would ship wallpapers whose
  credits silently stop matching earlier releases. macOS runners are free for public repos.
- **The originals are cached** against a hash of `credits.json`. If that file has changed, the
  latest older set is restored and only missing photos are downloaded. GitHub shares
  caches from `main` with every tag but never from one tag to another, so the first run for a
  new tag downloads everything again (roughly 15 minutes) unless a run started by hand from
  `main` has saved a set.

The build refuses to publish if it doesn't find exactly 60 originals, if any ZIP ends up with
fewer than 60 images, if a desktop pack loses the live page from beside its images, or if a
phone pack's images aren't all in `Wallpapers/`.

## Credits

Every photograph belongs to the photographer credited on it. This project simply collects,
crops and labels their work. Thanks to them, and to Wikimedia Commons for hosting it freely.

Built by [@bobbyg603](https://x.com/bobbyg603).
