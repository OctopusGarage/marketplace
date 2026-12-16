import { verifyAvatarDelivery } from "./avatarDelivery";
import {
  MAX_IMAGE_PIXELS,
  MAX_IMAGE_SIDE,
  type CustomizationPack,
  type AppIconPack,
} from "./pack";

export async function verifyPackImages(pack: CustomizationPack | AppIconPack): Promise<void> {
  if (pack.kind === "avatar") {
    for (const [index, { url }] of pack.avatars.entries()) {
      try {
        await verifyAvatarDelivery({ url, fit: pack.fit, maxSide: MAX_IMAGE_SIDE, maxPixels: MAX_IMAGE_PIXELS });
      } catch (error) {
        const reason = error instanceof Error ? error.message : "A pack image cannot be decoded";
        throw new Error(`Avatar #${index + 1} cannot be decoded or prepared. ${reason}`);
      }
    }
    return;
  }
  const urls =
    pack.kind === "sticker"
      ? pack.stickers.map((item) => item.url)
      : pack.kind === "app-icon"
        ? pack.icons.flatMap(({ url, desktop, tray, brand, window }) => [url, desktop, tray, brand, window].filter((item): item is string => Boolean(item)))
        : [
          pack.wallpaper,
          pack.crest,
          ...(pack.wallpapers ?? []).map((item) => item.url),
        ].filter((url): url is string => !!url);
  for (const url of new Set(urls)) {
    const image = new Image();
    image.src = url;
    try {
      await image.decode();
      if (
        !image.naturalWidth ||
        !image.naturalHeight ||
        image.naturalWidth > MAX_IMAGE_SIDE ||
        image.naturalHeight > MAX_IMAGE_SIDE ||
        image.naturalWidth * image.naturalHeight > MAX_IMAGE_PIXELS
      ) {
        throw new Error("Pack image dimensions exceed the safety limit");
      }
    } catch (error) {
      if (error instanceof Error && error.message.includes("safety limit"))
        throw error;
      throw new Error("A pack image cannot be decoded");
    } finally {
      image.src = "";
    }
  }
}
