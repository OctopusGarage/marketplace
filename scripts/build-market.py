#!/usr/bin/env python3
"""Build the static GitHub Pages customization catalog from marketplace assets."""
import hashlib
import io
import json
import re
import unicodedata
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
OUT = ROOT / "site"
PACKS = OUT / "packs"
PACKS.mkdir(parents=True, exist_ok=True)
PALETTES = json.loads((ASSETS / "theme-colors.json").read_text())
RIGHTS = json.loads((ASSETS / "rights-status.json").read_text())
PREVIEW_COVERS = json.loads((ASSETS / "preview-covers.json").read_text())
CATALOG = []
APP_ICON_PACKS = []
APP_ICON_THEME_PACKS = []


def label(path):
    name = re.sub(r"^\d+-", "", path.stem)
    return name if " " in name else name.replace("-", " ").title()


def add_image(files, path, destination=None):
    destination = destination or f"images/{hashlib.sha256(str(path.relative_to(ASSETS)).encode()).hexdigest()[:16]}{path.suffix.lower()}"
    if path.suffix.lower() == ".svg":
        destination = str(Path(destination).with_suffix(".png"))
        files[destination] = (ASSETS / "rendered" / f"{Path(destination).stem}.png").read_bytes()
    else:
        content = path.read_bytes()
        if content.startswith(b"RIFF") and content[8:12] == b"WEBP":
            destination = str(Path(destination).with_suffix(".webp"))
        files[destination] = content
    return destination


def publish(manifest, files, description):
    archive = PACKS / manifest["id"] / manifest["version"] / "pack.zip"
    archive.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as output:
        for name, content in sorted({"manifest.json": json.dumps(manifest, ensure_ascii=False, separators=(",", ":")).encode(), **files}.items()):
            info = zipfile.ZipInfo(name, date_time=(2024, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            output.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    final_archive = archive.with_name(f"{digest}.zip")
    archive.rename(final_archive)
    cover_path = PREVIEW_COVERS.get(manifest["id"])
    if cover_path:
        cover_file = {}
        cover_name = add_image(cover_file, ASSETS / cover_path)
        cover_bytes = cover_file[cover_name]
        preview_source = next(
            (name for name, content in files.items()
             if name.startswith("images/") and content == cover_bytes), None
        )
        if not preview_source:
            raise ValueError(f"Cover is not in pack: {manifest['id']} ({cover_path})")
    else:
        preview_source = next((name for name in files if name.startswith("images/")), None)
    if not preview_source:
        raise ValueError(f"Pack has no preview image: {manifest['id']}")
    preview = OUT / "previews" / f"{manifest['id']}{Path(preview_source).suffix}"
    preview.parent.mkdir(parents=True, exist_ok=True)
    preview.write_bytes(files[preview_source])
    entries = CATALOG
    if manifest["kind"] == "app-icon":
        has_surfaces = any(
            any(field in icon for field in ("desktop", "tray", "brand", "window"))
            for icon in manifest["icons"]
        )
        entries = APP_ICON_THEME_PACKS if has_surfaces else APP_ICON_PACKS
    entries.append({
        "id": manifest["id"], "name": manifest["name"], "version": manifest["version"],
        "kind": manifest["kind"],
        "format": 1, "apps": ["mesh-talk"], "rightsStatus": RIGHTS[manifest["id"]],
        **({"category": manifest["category"]} if manifest["kind"] == "avatar" else {}),
        "description": description, "file": str(final_archive.relative_to(OUT)), "bytes": final_archive.stat().st_size,
        "preview": str(preview.relative_to(OUT)),
        "previewSha256": hashlib.sha256(preview.read_bytes()).hexdigest(),
        "sha256": digest,
    })


AVATARS = [
    ("brave-traitors", "Brave Traitors", "personal", "cover", "Fourteen footballers who chose their own path, in retro cel-animation portraits with old and new club colors"),
    ("players", "Football stars", "personal", "cover", "Football player portraits"),
    ("nba-players", "NBA stars", "personal", "cover", "Basketball player portraits"),
    ("sports", "Sports stars", "personal", "cover", "Athletes from different sports"),
    ("famous", "Famous people", "personal", "cover", "Portraits of notable people"),
    ("cat-acrylic-avatars", "Cat Acrylic", "personal", "cover", "Fifty acrylic cat portraits"),
    ("dragon-ball-ink-avatars", "Dragon Ball Ink", "personal", "cover", "Ink-wash portraits of heroes, rivals, and villains across Dragon Ball"),
    ("cities", "City paintings", "group", "contain", "Painted city landmarks"),
    ("clubs", "Football clubs", "group", "contain", "Football club emblems"),
    ("nba-teams", "NBA teams", "group", "contain", "Basketball team emblems"),
]
AVATAR_VERSIONS = {
    "famous": "1.0.1",
    "dragon-ball-ink-avatars": "1.0.1",
}
for pack_id, name, category, fit, description in AVATARS:
    source = ASSETS / "avatars" / pack_id
    files = {}
    entries = []
    for path in sorted(source.iterdir()):
        if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
            continue
        entries.append({"label": label(path), "file": add_image(files, path)})
    credits = source / "credits.json"
    if credits.is_file():
        files["credits.json"] = credits.read_bytes()
    publish({"format": 1, "id": pack_id, "version": AVATAR_VERSIONS.get(pack_id, "1.0.0"), "name": name,
             "kind": "avatar", "category": category, "fit": fit, "avatars": entries}, files, description)


def palette(name):
    return PALETTES[name]


THEMES = [
    ("argentina", "Argentina", "light", "Sky blue and white with a stadium wallpaper"),
    ("barcelona", "Barcelona", "dark", "Deep blue and garnet with a stadium wallpaper"),
    ("messi", "Messi", "light", "Bright blue palette with a football wallpaper"),
    ("nature", "Nature", "light", "Forest green palette and fifty landscape wallpapers"),
    ("cat-acrylic", "Cat Acrylic", "light", "Warm paper and blue ink with forty-five cat paintings"),
    ("dragon-ball-ink", "Dragon Ball Ink", "light", "Nine Dragon Ball ink-wash desktop wallpapers with space for the contact list"),
]
THEME_VERSIONS = {"dragon-ball-ink": "1.0.1"}
for pack_id, name, base, description in THEMES:
    files = {}
    manifest = {"format": 1, "id": pack_id, "version": THEME_VERSIONS.get(pack_id, "1.0.0"), "name": name,
                "kind": "theme", "base": base, "colors": palette(pack_id)}
    if pack_id in {"nature", "cat-acrylic", "dragon-ball-ink"}:
        manifest["wallpapers"] = [
            {"id": path.stem, "title": label(path).replace(" Wallpaper", "").replace("Giant S", "Giant's"),
             "file": add_image(files, path)}
            for path in sorted((ASSETS / "themes" / pack_id).glob("*.webp"))
        ]
    else:
        background = next((ASSETS / "themes").glob(f"{pack_id}-bg.*"))
        manifest["wallpaper"] = add_image(files, background)
        crest = next((ASSETS / "themes").glob(f"{pack_id}-crest.*"))
        manifest["crest"] = add_image(files, crest)
    publish(manifest, files, description)

STICKER_SOURCE = ASSETS / "stickers/noto"
STICKER_LABELS = {
    "1f44d": "Thumbs up", "1f602": "Joy", "1f60d": "Heart eyes",
    "1f622": "Crying", "1f64f": "Thank you", "1f680": "Rocket",
    "1f389": "Celebration", "2764_fe0f": "Heart",
}
sticker_files = {}
sticker_entries = []
for source in sorted(STICKER_SOURCE.glob("*.webp")):
    sticker_id = source.stem
    fallback = "".join(chr(int(codepoint, 16)) for codepoint in sticker_id.split("_"))
    sticker_label = STICKER_LABELS.get(sticker_id, unicodedata.name(fallback[0]).title())
    destination = f"images/{sticker_id}.webp"
    sticker_files[destination] = source.read_bytes()
    sticker_entries.append({
        "id": sticker_id,
        "label": sticker_label,
        "fallback": fallback,
        "file": destination,
    })
if len(sticker_entries) != 40:
    raise ValueError(f"Expected 40 Google Noto stickers, found {len(sticker_entries)}")
publish({"format": 1, "id": "google-noto", "version": "1.0.0",
         "name": "Google Noto", "kind": "sticker", "stickers": sticker_entries},
        sticker_files, "Forty animated emoji stickers from Google Noto")

CAT_STICKER_SOURCE = ASSETS / "stickers/cats"
cat_metadata = json.loads((CAT_STICKER_SOURCE / "metadata.json").read_text())
cat_files = sorted(CAT_STICKER_SOURCE.glob("*.webp"))
if {item["id"] for item in cat_metadata} != {path.stem for path in cat_files}:
    raise ValueError("Cat sticker metadata does not match the artwork")
cat_sticker_files = {}
cat_sticker_entries = []
for item in cat_metadata:
    source = CAT_STICKER_SOURCE / f"{item['id']}.webp"
    destination = add_image(cat_sticker_files, source, f"images/{item['id']}.webp")
    cat_sticker_entries.append({**item, "file": destination})
publish({"format": 1, "id": "cats", "version": "1.0.0",
         "name": "Cat Stickers", "kind": "sticker", "stickers": cat_sticker_entries},
        cat_sticker_files, "Forty-five expressive cat stickers")

for source in sorted((ASSETS / "app-icons").iterdir()):
    manifest = json.loads((source / "manifest.json").read_text())
    if manifest["id"] in {"football-app-icons", "football-icon-themes"}:
        # Retain the published ZIP and artwork record for the retired pack.
        continue
    files = {"credits.json": (source / "credits.json").read_bytes()}
    for item in manifest["icons"]:
        for field in ("file", "desktop", "tray", "brand", "window"):
            if field in item:
                files[item[field]] = (source / item[field]).read_bytes()
    if manifest["id"] == "reference-head-icon-themes":
        description = "Eleven illustrated heads with matching menu bar and system tray icons"
    else:
        description = (
            "Football icons for the Dock, desktop shortcut, tray, window and in-app logo"
            if any("tray" in icon for icon in manifest["icons"])
            else "Six original football motifs for the Mesh Talk Dock icon or Windows desktop shortcut"
        )
    publish(manifest, files, description)

(OUT / "catalog.json").write_text(json.dumps({"schemaVersion": 1, "packs": CATALOG, "appIconPacks": APP_ICON_PACKS, "appIconThemePacks": APP_ICON_THEME_PACKS}, ensure_ascii=False, indent=2) + "\n")
print(f"Built {len(CATALOG)} packs in {OUT}")
