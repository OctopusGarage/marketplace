/** Mesh Talk's publication floor. Keep this self-contained so the release
 * checker can run the same function inside both browser engines. */
export async function verifyAvatarDelivery({
  url,
  fit,
  maxSide,
  maxPixels,
}: {
  url: string;
  maxSide: number;
  maxPixels: number;
  fit: "cover" | "contain";
}): Promise<number> {
  const image = new Image();
  image.src = url;
  try {
    await image.decode();
    if (!image.naturalWidth || !image.naturalHeight ||
        image.naturalWidth > maxSide || image.naturalHeight > maxSide ||
        image.naturalWidth * image.naturalHeight > maxPixels) {
      throw new Error("Pack image dimensions exceed the safety limit");
    }
    const side = 256;
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = side;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("Avatar canvas unavailable");
    const scale = (fit === "contain" ? Math.min : Math.max)(
      side / image.naturalWidth,
      side / image.naturalHeight,
    );
    const w = image.naturalWidth * scale;
    const h = image.naturalHeight * scale;
    ctx.fillStyle = "#f1f3f5";
    ctx.fillRect(0, 0, side, side);
    ctx.drawImage(image, (side - w) / 2, (side - h) / 2, w, h);
    for (const quality of [0.85, 0.78, 0.7, 0.6]) {
      const encoded = canvas.toDataURL("image/jpeg", quality);
      if (encoded.startsWith("data:image/jpeg;base64,") && encoded.length <= 48 * 1024) {
        image.src = encoded;
        await image.decode();
        if (image.naturalWidth === side && image.naturalHeight === side) return encoded.length;
      }
    }
    throw new Error("Simplify fine detail so the 256 px avatar fits the 48 KiB delivery limit.");
  } finally {
    image.src = "";
  }
}
