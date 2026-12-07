// Copyright (c) 2026 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
// SPDX-License-Identifier: OFL-1.1

/**
 * Writes the Latin faces of `@betteroffice/fonts` as plain TrueType files to
 * `build/latin/`, where the Python tools read Liberation Mono and Liberation Sans.
 *
 * The package ships its faces packed, so neither Pillow nor `resvg-py` can open
 * them; its own decoder unpacks each one. Every face of the Latin pack is written,
 * so the directory `resvg-py` searches holds the same faces as the pack. `npm ci`
 * runs this through the `prepare` script.
 *
 *     node tools/latin_fonts.mjs
 */

import { mkdir, rename, rm, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

import { BUNDLED_FONTS, bundledFaceInstalled, loadBundledFontBytes } from "@betteroffice/fonts";

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)));
const LATIN_DIR = join(ROOT, "build", "latin");

/** The installed faces, each with the TrueType file name it is written under. */
async function latinFaces() {
    const faces = [];
    for (const face of BUNDLED_FONTS) {
        if (!face.file.endsWith(".ttf.zst") || !(await bundledFaceInstalled(face))) continue;
        faces.push({ face, name: face.file.slice(0, -".zst".length) });
    }
    return faces;
}

async function main() {
    const faces = await latinFaces();
    if (!faces.some(({ name }) => name === "LiberationSans-Regular.ttf")) {
        console.error(
            "node_modules/@betteroffice/fonts: error: the Latin faces are not installed; run npm ci",
        );
        process.exit(1);
    }
    const staging = `${LATIN_DIR}.partial`;
    await rm(staging, { recursive: true, force: true });
    await mkdir(staging, { recursive: true });
    for (const { face, name } of faces) {
        const bytes = await loadBundledFontBytes(face, undefined, { strict: true, retain: false });
        await writeFile(join(staging, name), new Uint8Array(bytes));
    }
    await rm(LATIN_DIR, { recursive: true, force: true });
    await rename(staging, LATIN_DIR);
}

await main();
