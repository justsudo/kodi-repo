# Kodi Add-on Repository (justsudo/kodi-repo)

This repository hosts Kodi add-ons (zips or folders) and provides a generated `addons.xml` and `addons.xml.md5` so this repo can be added to Kodi as a repository URL.

Structure
- `addons/` - development add-on folders. Each add-on should have its `addon.xml` (e.g. `addons/plugin.video.jellyfin/addon.xml`).
- `packages/` - final distributable ZIPs. Place release zips under `packages/<addonid>/`, e.g. `packages/plugin.video.jellyfin/plugin.video.jellyfin-1.2.3.zip`.
- `scripts/generate_addons.py` - generator script that scans `addons/` and `packages/`, builds `addons.xml`, and writes `addons.xml.md5`.
- `.github/workflows/build-addons.yml` - GitHub Action that runs the generator and commits the built files.

How to add your forked Jellyfin Kodi add-on
1. Option A (recommended for releases):
   - Create a zip of your add-on (e.g. `plugin.video.jellyfin-1.2.3.zip`) containing the `addon.xml` at the root of the zip.
   - Push the zip to `packages/plugin.video.jellyfin/` in this repo.
2. Option B (recommended for development):
   - Put the add-on folder with `addon.xml` under `addons/plugin.video.jellyfin/`.
3. Run the generator locally:
   - `python3 scripts/generate_addons.py`
   - This will create `addons.xml` and `addons.xml.md5`.
4. Or let the GitHub Action run automatically on push; it will run the generator and commit the generated files.

Adding this repo to Kodi
- In Kodi, add a new file source using the raw Git URL of this repo (for GitHub, use the `raw.githubusercontent.com/...` URL or a GitHub Pages URL if you host the repo via Pages).
- Install from zip (or install from repository once Kodi refreshes the repo).

If you'd like, I can:
- Push these scaffold files into `justsudo/kodi-repo` for you now.
- Or generate the `addons.xml` for you if you upload the addon zip or provide your fork repo's addon.xml contents here.
