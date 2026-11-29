# Marketplace repository instructions

## Keep release changes scoped

- Commit the requested product changes and the source assets, generated ZIPs, catalog entries, covers, and tests needed to ship and verify them. Inspect the staged diff before committing.
- Keep research notes, prompt experiments, review images, and drafts outside the repository unless the user asks to commit them. Leave iteration logs and draft release history out of repository documentation. Put required artwork attribution and rights information in the existing rights records.
- Build only the final version of an unpublished pack into the release tree. Preserve the version and bytes of every ZIP already published.

## Check image size before packaging

- For new or replaced avatars, wallpapers, and covers, check dimensions and actual file sizes against the consuming app's display sizes and pack limits.
- When lighter exports are plausible, compare at least one smaller or more compressed candidate against the original at typical display size. Check circular avatar crops, wallpaper framing, and visible details such as edges and paper texture. Choose the smallest export that preserves the intended appearance and report measured savings when relevant.
- Regenerate the catalog and check the ZIP and its preview after changing exported images. If a published pack needs new image bytes, release them under a new version.
