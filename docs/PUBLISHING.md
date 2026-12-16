# Publishing packs

1. Make a source folder using [format 1](PACK_FORMAT.md), and retain the editable artwork source and permission records.
2. Run the local CLI and [Pack Studio](https://octopusgarage.github.io/marketplace/studio/) checks. Preview every image and test it in the consuming app.
3. Open a [pack proposal](https://github.com/OctopusGarage/marketplace/issues/new?template=pack_submission.yml) with ID, version, intended apps, previews, source links, license, permission evidence, and validation output. A proposal does not publish anything.
4. Submit a PR adding source files, attribution, and an entry in the builder. CI checks structure, hashes, catalog consistency, avatar delivery and reproducibility. Maintainers review content and rights before merging.
5. Bump a pack's version when changing its bytes. A published `packs/<id>/<version>/<sha256>.zip` URL is immutable. Consumer apps pin a hash for offline bundles and may update separately.

Keep every previously published ZIP when releasing a new version, even after it leaves the latest catalog. CI verifies the bytes of all ZIPs published on `main`, so existing download links continue to work.

The catalog's `rightsStatus` reports documentation state, not a safety certification. Current migrated artwork is marked `pending` until rights records are complete. A maintainer should not change that field to `documented` without source and reuse evidence in the repository.

The site is static GitHub Pages, and all URLs in the catalog are relative to the marketplace site. No server, account, or user upload service is involved. ZIP submissions are reviewed in GitHub before publication.
Manual Pages deployments run only from `main`; selecting another ref skips the deployment job.

## Check avatar delivery before release

Run `npx playwright install chromium webkit` once, then
`npm run check:avatars -- path/to/pack.zip` for a candidate. Without arguments
the command checks every current Mesh Talk avatar pack. Pack Studio checks
the current browser. Pull requests and the deployment build require both
engines to pass before publication.

The source image limits in [the pack format](PACK_FORMAT.md) protect import
and decoding. They do not predict the size of the JPEG produced by a browser.
Render each image using its declared cover or contain fit on a 256 × 256
light background. The full JPEG data URL must fit 48 KiB at one of the
client quality settings (0.85, 0.78, 0.70, 0.60) and decode at the same size.
The smaller client fallback for older packs does not qualify new artwork.
If a check fails, review the named image at avatar size and simplify detail
before repackaging. Never replace an already published ZIP in place.
