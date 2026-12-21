---
"@heroiclands/fonts": patch
---

- The repository no longer holds the built fonts, `fonts.css`, `fonts.json` or `charts/`. The runners build them, and the release zip carries them.
- The repository no longer holds the generated specimen sheets under `specimens/`.
- The tools that draw sheets, specimens and charts set their labels and roman text in Andika, and `@betteroffice/fonts` is no longer a dependency.
