![Fantasy script fonts: every font set in its own script](docs/images/header.png)

# Fantasy script fonts

Open-source fonts for invented writing systems, free to use in your own campaign, game, book or website. They were built for the [HeroicLands Thalorna](https://www.heroiclands.org/thalorna/) setting, and anyone may use them.

## The fonts

### Pirzath Carved

Khazari (dwarven) runic lapidary. Left to right.

![Pirzath Carved](docs/images/hl-pirzath-carved.png)

### Pirzath Hand

Khazari (dwarven) common hand, the modern script. Left to right.

![Pirzath Hand](docs/images/hl-pirzath-hand.png)

### Thuravark Carved

Proto-Pelwar (human) runic lapidary, derived from Pirzath, with the Tharavarkon recension. Left to right.

![Thuravark Carved](docs/images/hl-thuravark-carved.png)

### Semaron Kuriale

Vylarian (human) chancery hand. Left to right.

![Semaron Kuriale](docs/images/hl-semaron-kuriale.png)

### Helonika Book

Helonic (human) book hand, geometric capitals over a round minuscule. Left to right.

![Helonika Book](docs/images/hl-helonika-book.png)

### Vedyakshara Classical

Vedyari (human) temple syllabary, hung from a headline. Left to right.

![Vedyakshara Classical](docs/images/hl-vedyakshara-classical.png)

### Veldikko

Sinale (elvish) joined calligraphic hand. Right to left.

![Veldikko](docs/images/hl-veldikko.png)

### Merazan

Taruzeli mercantile script. Left to right.

![Merazan](docs/images/hl-merazan.png)

### Qalezu Hand

Au'Khelathu merchants' script. Right to left.

![Qalezu Hand](docs/images/hl-qalezu-hand.png)

### Khelathi Zethu Glyphs

Au'Khelathu temple hieroglyphs. Right to left.

![Khelathi Zethu Glyphs](docs/images/hl-khelathi-zethu-glyphs.png)

### Teng Chou

Tantsou (human) logographic script. Vertical, top to bottom.

![Teng Chou](docs/images/hl-teng-chou.png)

### Chalish Pilam Common

Ki'ich'chik everyday logographic hand. Left to right, read two to a row down a column.

![Chalish Pilam Common](docs/images/hl-chalish-pilam-common.png)

### Chalish Pilam Ceremonial

Ki'ich'chik carved logographic hand, glyphs and syllable signs composed into blocks. Left to right, read in paired columns.

![Chalish Pilam Ceremonial](docs/images/hl-chalish-pilam-ceremonial.png)

Each font draws only its own characters, on code points of its own, so ordinary English text typed in one shows empty boxes. You insert characters by code point from the PDF, which lists every character of every font with its code point, its name and its code, a short name such as `PARGH` or `DIGIT_ZERO`.

The sound-script fonts also carry shared invisible characters for sounds, stress,
compound boundaries and tone. These characters preserve encoded text without
adding ink or width, and do not interrupt the script's normal shaping. Each
sound font's `fonts.json` character list includes the shared `SOUND_*` codes;
the PDF's code charts omit them. Stress, the compound boundary and tone come from
the shared encoding registry in `@heroiclands/package-build` and need no font
code. Semaron Kuriale publishes three of these controls as codes, `STRESS`,
`SHORT` and `COMPOUND_BOUNDARY`, and its code chart lists them. The compound boundary
lets an encoding in a consuming package, such as thalorna's, write a hyphen the
script does not draw.

## Download

Every font is a TrueType file (`.ttf`, for documents and desktop apps) and a WOFF2 file (`.woff2`, for websites). Download them from the [latest release](https://github.com/HeroicLands/fonts/releases/latest), which also holds `fonts-<version>.pdf` (the text specimens, then every character of every font with its code point) and `fonts-<version>.zip`, everything programs need in one file; see [For programs](#for-programs).

## Install a font

Install the `.ttf` file. Close and reopen a program that was running, so it sees the new font.

- **macOS.** Double-click the `.ttf`, then choose Install Font in the Font Book window.
- **Windows.** Right-click the `.ttf` and choose Install, or Install for all users.
- **Linux.** Copy the `.ttf` to `~/.local/share/fonts/`, then run `fc-cache -f`.

## Use a font in a document

Choose the font by its name, such as `Pirzath Carved`, in the font box of your word processor.

- **Microsoft Word, LibreOffice Writer and Apple Pages** use an installed font directly. Word, LibreOffice and Pages all shape OpenType text, which the joined scripts need: Veldikko's letters join along the line and its vowel marks stand over them only in an app that shapes text this way.
- **Web apps such as Google Docs cannot use a font installed on your computer.** Use a desktop app, or put the text in a picture.
- **Right-to-left scripts** (Veldikko, Qalezu Hand and Khelathi Zethu Glyphs) run right to left on their own, mixed with English, with no setting to change.
- **Veldikko** has tall risers and long tails. Set its paragraphs to a line height of about 2.4 times the font size so lines do not collide.
- **Thuravark Carved** has an optional form, the OpenType stylistic set `ss01`. Turned on, it binds common pairs of staves onto one stem. In LibreOffice, write the font name as `Thuravark Carved:ss01`.
- **Teng Chou** is written in columns. Set it as ordinary text on a line, or use your app's vertical text direction for columns.
- **Chalish Pilam Common** is written left to right and read two glyphs to a row, down a column two glyphs wide. Set it in a column that wide and the line wraps into rows of two by itself.
- **Chalish Pilam Ceremonial** composes its glyphs into blocks: a main sign with a number or syllable signs set beside it, over it or under it. The font lays out a block from the invisible joiners between its glyphs: `JOINER_BESIDE` (U+F4FF0) sets the glyphs either side of it side by side, and `JOINER_STACK` (U+F4FF1) stacks the first over the second. So `n13`, `JOINER_BESIDE`, `TQAN` sets the number thirteen beside the day sign, and `la1`, `JOINER_STACK`, `SUN` stacks a syllable sign over the sun. Blocks are read in paired columns: across each pair, then down.

## Insert characters

Open the PDF from the latest release, find the character in its code charts (the PDF is searchable by code point, name or code), and insert it by its code point, such as `U+1EA41`:

- **Word on Windows, and LibreOffice:** type the hex digits (`1EA41`) with the cursor after them and press Alt+X. The digits become the character.
- **macOS:** choose Edit, Emoji & Symbols to open the Character Viewer, search for the code point, and double-click the character. The Unicode Hex Input source also types a code point with Option and four hex digits.
- **Linux:** press Ctrl+Shift+U, type the hex digits, and press Enter.

Set the character's font to the matching font, or it shows as an empty box. To type the characters you use most, set up a layout or input method of your own from the PDF.

## For programs

Each release attaches `fonts-<version>.zip` and a `.sha256` file with its checksum. The zip holds the font files, `fonts.css` with one `@font-face` rule per family, the `fonts.json` manifest, the license and this README. The manifest lists each font's characters with their code points, names and codes; sound fonts also list shared invisible sound codes as controls. The release is built from the tag by the release workflow, not from files committed to the repository.

On a web page, host the files from the zip and import the stylesheet, then name a family:

```html
<link rel="stylesheet" href="/fonts/fonts.css" />
```

A family is named by its font-family, such as `font-family: "Pirzath Carved"`, or by the `hl-<font>` class in `fonts.css`, which also turns on any OpenType feature the family needs and sets right-to-left families to run right to left.

To build with [`@heroiclands/package-build`](https://github.com/HeroicLands/package-build), pin the zip in its configuration, `fonts: { url, sha256 }`, and `package-build deps fetch` downloads it into the shared cache. The `@heroiclands/fonts` npm package receives no new versions; 2.1.7 is its last.

For Foundry VTT, Typst and the manifest's contents, see [DEVELOPING.md](DEVELOPING.md).

## Andika

The release also carries [Andika](https://software.sil.org/andika/), SIL Global's Latin face, in its regular, italic, bold and bold italic styles, in `fonts/andika/`. It sets the settings' names and the words of their tongues, written in roman letters, apart from the English around them. Its files are SIL's own release, unchanged, and `fonts.css` declares them under the family `Andika`.

![Andika](docs/images/hl-andika.png)

## Licence

The fonts are licensed under the SIL Open Font License 1.1; see `LICENSE`. Under it they may be used, embedded in web pages, documents and books, and bundled with software, without that work taking on the font's licence.

Andika is copyright SIL Global and licensed under the SIL Open Font License 1.1, with the Reserved Font Names "Andika" and "SIL"; see `fonts/andika/OFL.txt`. A modified copy, a subset included, may not carry either name.

## Developing

To build the fonts, run the checks or add a font, see [DEVELOPING.md](DEVELOPING.md).

## Pull request checks

A pull request whose title starts with `WIP:` runs the light checks. An existing
required check runs a short guard and fails, blocking merges while the expensive
steps stay skipped. Remove the prefix with `earl pr ready`; it starts fresh
required checks before scheduling a merge. Changing the title by hand does not
start those checks. Main, release and manual runs keep their existing checks.

Check the workflow gating locally with `node --test tools/wip-workflows.test.mjs`.
