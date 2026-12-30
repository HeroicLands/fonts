// This file is part of HeroicLands.
// Copyright (c) 2026-2027 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org>
// SPDX-License-Identifier: OFL-1.1

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import { fontCodes } from "@heroiclands/package-build/engine/encoding-notes";
import {
    compileEncoding,
    encodeText,
    decodeText,
} from "@heroiclands/package-build/engine/encoding";

import { findings, packedPaths } from "./package_check.mjs";

const css = readFileSync(new URL("../fonts.css", import.meta.url), "utf8");
const manifest = JSON.parse(readFileSync(new URL("../fonts.json", import.meta.url), "utf8"));

const check = (text) =>
    findings({ packed: [], files: [], css: text, fontFiles: [], manifest, exports: {} }).filter(
        (message) => message.includes("font-synthesis") || message.includes("rule for"),
    );

test("a published invisible sound code supports an exact encoding", () => {
    const codes = fontCodes({ manifest }, "qalezu-hand");
    const data = {
        language: "demo",
        font: "qalezu-hand",
        mappings: { ai: "SOUND_AI" },
        rules: { normalization: "NFC", matching: "longest-first", roundTrip: "exact" },
    };
    const options = { codes, sounds: ["ai"] };
    const encoding = compileEncoding(data, options);
    assert.equal(decodeText(encoding, encodeText(encoding, "ai")), "ai");
    const missing = { ...codes };
    delete missing.SOUND_AI;
    assert.throws(() => compileEncoding(data, { ...options, codes: missing }), /SOUND_AI/);
});

test("every family's class turns font synthesis off", () => {
    assert.deepEqual(check(css), []);
});

test("a family that loses font-synthesis: none is a finding", () => {
    const altered = css.replace("    font-synthesis: none;\n", "");
    assert.equal(check(altered).length, 1);
});

test("a family without a class rule is a finding", () => {
    const altered = css.replace(/\.hl-qalezu-hand \{[^}]*\}/, "");
    assert.equal(check(altered).length, 1);
});

test("the Merazan class keeps its declared line height", () => {
    const validate = (stylesheet) =>
        findings({
            packed: [],
            files: [],
            css: stylesheet,
            fontFiles: [],
            manifest,
            exports: {},
        }).filter((message) => message.includes("declared line height"));
    assert.deepEqual(validate(css), []);
    assert.equal(validate(css.replace("line-height: 1.725;", "line-height: 1.6;")).length, 1);
});

test("a packed file that is not a font, a chart or the manifest is a finding", () => {
    const messages = findings({
        packed: ["tools/pirzath/guard.py"],
        files: [],
        css,
        fontFiles: [],
        manifest,
        exports: {},
    });
    assert.ok(messages.some((message) => message.includes("outside the font package")));
});

test("an array report yields its packed paths", () => {
    assert.deepEqual(packedPaths([{ files: [{ path: "LICENSE" }, { path: "README.md" }] }]), [
        "LICENSE",
        "README.md",
    ]);
});

test("a report keyed by package name yields its packed paths", () => {
    assert.deepEqual(packedPaths({ "@heroiclands/fonts": { files: [{ path: "LICENSE" }] } }), [
        "LICENSE",
    ]);
});

test("an empty report yields no paths instead of throwing", () => {
    for (const report of [[], {}, null, undefined, "x", [{}], { a: {} }]) {
        assert.equal(packedPaths(report), undefined);
    }
});

test("a text face's fonts and licence are packed beside the script faces", () => {
    const andika = manifest.textFaces.find((face) => face.family === "Andika");
    const files = [andika.licence, ...andika.styles.flatMap((style) => Object.values(style.files))];
    const messages = findings({
        packed: files,
        files: [],
        css,
        fontFiles: andika.styles.flatMap((style) =>
            Object.values(style.files).map((file) => file.slice("fonts/".length)),
        ),
        manifest: { families: [], textFaces: [andika] },
        exports: {},
    });
    assert.deepEqual(
        messages.filter((message) => !message.startsWith("fonts.css: names")),
        [],
    );
});

test("a text face's licence that is not packed is a finding", () => {
    const andika = manifest.textFaces.find((face) => face.family === "Andika");
    const messages = findings({
        packed: andika.styles.flatMap((style) => Object.values(style.files)),
        files: [],
        css: undefined,
        fontFiles: [],
        manifest: { families: [], textFaces: [andika] },
        exports: {},
    });
    assert.deepEqual(messages, [
        `fonts.json: Andika names "${andika.licence}", which is not packed`,
    ]);
});

test("a text face's font with no @font-face rule is a finding", () => {
    const altered = css.replace(/@font-face \{[^}]*Andika-Bold\.woff2[^}]*\}/, "");
    const messages = findings({
        packed: [],
        files: [],
        css: altered,
        fontFiles: ["andika/Andika-Bold.woff2"],
        manifest: { families: [] },
        exports: {},
    });
    assert.ok(
        messages.includes(
            "fonts/andika/Andika-Bold.woff2: no @font-face rule in fonts.css names it",
        ),
    );
});
