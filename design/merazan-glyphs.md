# Merazan glyph study

The sheet `specimens/merazan/glyphs.png` presents the left-to-right glyphs. The consonant forms use the existing Qalezu Hand outlines. The distinct `v` adds the Qalezu voicing dab to `f`, following the relationship between other voiced and unvoiced signs. The catch and doubling forms retain the inherited shapes.

The pointing uses the three shapes from the stroke study. The sound assignments are:

| Sound | Pointing                    |
| ----- | --------------------------- |
| a     | Circumflex above            |
| e     | Macron above                |
| i     | Acute above                 |
| o     | Acute below                 |
| u     | Circumflex below            |
| ai    | Two circumflexes below      |
| au    | Circumflex and macron above |
| oi    | Macron and acute above      |

A short, silent vertical carrier holds an initial vowel. The sheet illustrates it in Taruzeli ilammu and Valtari olimu. The below circumflex for u is visibly distinct from the inherited horizontal doubling bar. The examples use inherited sign advances without added spacing.

The illustrations place points outside the full consonant form, including voicing dabs, catch marks and doubling bars. Paired marks stack. The sheet shows these combinations and four existing Taruzeli words, with pointing applied according to these assignments. The text-size comparison gives a view of the fine acute and of the spacing needed around marked signs.

The font positions points around extended forms and shapes catch-before forms. `design/merazan.md` and `tools/merazan/encoding.json` describe the character assignments. Language-and-script encoding notes own the sound mappings.

## Generating the sheet

```sh
.venv/bin/python tools/merazan/glyphs_sheet.py
```
