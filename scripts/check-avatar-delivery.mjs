import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { chromium, webkit } from "@playwright/test";
import { parsePack, MAX_IMAGE_SIDE, MAX_IMAGE_PIXELS } from "../src/lib/pack.ts";
import { verifyAvatarDelivery } from "../src/lib/avatarDelivery.ts";

const site = resolve(import.meta.dirname, "../site");
const files = process.argv.slice(2);
if (!files.length) {
  const { packs } = JSON.parse(readFileSync(resolve(site, "catalog.json"), "utf8"));
  for (const entry of packs) {
    if (entry.kind === "avatar" && entry.apps.includes("mesh-talk")) {
      assert.match(entry.file, /^packs\/[a-z0-9._-]+\/\d+\.\d+\.\d+\/[a-f0-9]{64}\.zip$/);
      files.push(resolve(site, entry.file));
    }
  }
}
assert.ok(files.length, "No Mesh Talk avatar packs selected");
for (const engine of [chromium, webkit]) {
  const browser = await engine.launch({ headless: true });
  try {
    const page = await browser.newPage();
    let count = 0;
    let max = 0;
    for (const file of files) {
      const pack = parsePack(new Uint8Array(readFileSync(file)));
      assert.equal(pack.kind, "avatar", file);
      for (const [index, { url }] of pack.avatars.entries()) {
        try {
          const bytes = await page.evaluate(verifyAvatarDelivery, { url, fit: pack.fit, maxSide: MAX_IMAGE_SIDE, maxPixels: MAX_IMAGE_PIXELS });
          max = Math.max(max, bytes);
          count++;
        } catch (cause) {
          throw new Error(`${engine.name()} ${pack.id}@${pack.version} avatar #${index + 1} failed`, { cause });
        }
      }
    }
    assert.ok(count > 0);
    console.log(`${engine.name()} checked ${count} avatars from ${files.length} packs. Largest URL ${max} bytes.`);
  } finally {
    await browser.close();
  }
}
