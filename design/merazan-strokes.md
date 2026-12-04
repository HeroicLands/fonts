# Merazan stroke study

The sheet `specimens/merazan/strokes.png` shows a broad reed held at 30 degrees, the tool described in `design/qalezu-hand.md`. Its strokes and skeletons show the tool, with pointing shapes above and below a test skeleton, Qalezu shapes in a left-to-right sequence, and strokes at text size beside Latin.

Merazan uses its own left-to-right face and private-use block U+F0500–U+F05FF. Its character assignments and pointing are described in `design/merazan.md` and `tools/merazan/encoding.json`.

## Generating the sheet

```sh
.venv/bin/python tools/merazan/strokes_sheet.py
```
