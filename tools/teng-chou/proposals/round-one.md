<!-- Copyright (c) 2026 Tom Rodriguez ("Toasty") — <toasty@heroiclands.org> -->
<!-- SPDX-License-Identifier: OFL-1.1 -->

# Teng Chou round one: the formula sheet

The first round draws 67 characters: the 48 most-used Tantsou content roots that have no character, and all 19 grammar words. This sheet proposes a formula, a sound component and a code point for each. Nothing is drawn until the sheet is approved. The machine-readable form of the same rows is `round-one.json` in this folder, and `tools/teng_chou_round_one_test.py` validates it.

A row is written in the pattern of `characters.py`: a meaning component `{id}` and a sound component `‹reading›`, joined by an Ideographic Description Character. Every name is the lexicon form, and every sound component is cited by the name it carries once the characters take the lexicon romanization (`‹zhwen›`, `‹nye›`, `‹chyau›`, `‹dau›`, `‹hwo›`, `‹rau›`, `‹shwi›`, `‹tau›`). The 52 renames the sheet assumes are listed under `renames` in the JSON file.

A sound match is **clear** when the sound component's vowel agrees with the root's, with a final n and ng treated alike, and its initial falls in the same place. It is **loose** when only the rhyme or only the initial agrees, or when the meaning component is a figurative fit. The mark is **clear** when the meaning component fits the sense and the sound component rhymes, **loose** when either is loose, and **needs a new component** when no approved meaning component fits the sense.

## Code points

The round takes **U+F10DA through U+F111C**, in sheet order, one code point per row, with no gaps:

| Block                                  | Rows | Code points             |
| -------------------------------------- | ---- | ----------------------- |
| Content roots, by use, most used first | 48   | U+F10DA through U+F1109 |
| Grammar words, by use, most used first | 19   | U+F110A through U+F111C |

The content roots come first because the first-tier ranking is the sheet's spine and the ranking is by use; the grammar words are one block with one radical, so a contiguous run is the simplest range to state for the encoding. No rule of the script depends on the order, and each code point is fixed once the characters are drawn.

## The sheet

| #   | Code point | Root  | Class | Gloss       | Meaning component | Sound component (reading) | Formula              | Sound match | Mark                  |
| --- | ---------- | ----- | ----- | ----------- | ----------------- | ------------------------- | -------------------- | ----------- | --------------------- |
| 1   | U+F10DA    | yen   | n     | occasion    | sun               | ‹wen›                     | `⿰{sun}‹wen›`       | loose       | loose                 |
| 2   | U+F10DB    | jwo   | n     | thing       | wealth            | ‹zho›                     | `⿰{wealth}‹zho›`    | clear       | loose                 |
| 3   | U+F10DC    | yau   | n     | shape       | hair              | ‹you›                     | `⿰‹you›{hair}`      | loose       | loose                 |
| 4   | U+F10DD    | long  | n     | time        | sun               | ‹rong›                    | `⿰{sun}‹rong›`      | clear       | loose                 |
| 5   | U+F10DE    | men   | n     | inside      | enclosure         | ‹len›                     | `⿴{enclosure}‹len›` | loose       | loose                 |
| 6   | U+F10DF    | ren   | n     | part        | blade             | ‹len›                     | `⿰‹len›{blade}`     | clear       | loose                 |
| 7   | U+F10E0    | ning  | n     | rear        | step              | ‹jing›                    | `⿰{step}‹jing›`     | loose       | loose                 |
| 8   | U+F10E1    | lai   | adj   | good        | heart             | ‹dai›                     | `⿰{heart}‹dai›`     | clear       | loose                 |
| 9   | U+F10E2    | zhye  | n     | work        | strength          | ‹zhei›                    | `⿰‹zhei›{strength}` | loose       | loose                 |
| 10  | U+F10E3    | nai   | n     | upper part  | sky               | ‹dai›                     | `⿱{sky}‹dai›`       | clear       | loose                 |
| 11  | U+F10E4    | heng  | adj   | true        | speech            | ‹teng›                    | `⿰{speech}‹teng›`   | loose       | loose                 |
| 12  | U+F10E5    | lin   | n     | association | person            | ‹rin›                     | `⿰{person}‹rin›`    | clear       | clear                 |
| 13  | U+F10E6    | so    | adj   | whole       | earth + one       | none                      | `⿱{one}{earth}`     | none        | needs a new component |
| 14  | U+F10E7    | gi    | v     | to keep     | hand              | ‹tsi›                     | `⿰{hand}‹tsi›`      | loose       | loose                 |
| 15  | U+F10E8    | yui   | n     | ability     | strength          | ‹you›                     | `⿱‹you›{strength}`  | loose       | loose                 |
| 16  | U+F10E9    | han   | n     | pain        | sickness          | ‹ha›                      | `⿸{sickness}‹ha›`   | loose       | loose                 |
| 17  | U+F10EA    | lau   | adj   | bad         | death             | ‹rau›                     | `⿰{death}‹rau›`     | clear       | loose                 |
| 18  | U+F10EB    | neng  | n     | front       | eye               | ‹leng›                    | `⿰{eye}‹leng›`      | clear       | loose                 |
| 19  | U+F10EC    | reng  | n     | limit       | field             | ‹teng›                    | `⿰{field}‹teng›`    | clear       | loose                 |
| 20  | U+F10ED    | ring  | n     | side        | motion + one      | none                      | `⿺{motion}{one}`    | none        | needs a new component |
| 21  | U+F10EE    | yeng  | n     | thought     | heart             | ‹leng›                    | `⿱‹leng›{heart}`    | loose       | loose                 |
| 22  | U+F10EF    | sheng | adj   | other       | person            | ‹zhen›                    | `⿰{person}‹zhen›`   | clear       | loose                 |
| 23  | U+F10F0    | bwen  | v     | to remain   | earth             | ‹len›                     | `⿰{earth}‹len›`     | loose       | loose                 |
| 24  | U+F10F1    | jwen  | n     | cause       | speech            | ‹zhwen›                   | `⿰{speech}‹zhwen›`  | clear       | loose                 |
| 25  | U+F10F2    | jyau  | n     | intention   | heart             | ‹chyau›                   | `⿱‹chyau›{heart}`   | clear       | clear                 |
| 26  | U+F10F3    | sha   | n     | sun         | sun               | none                      | `{sun}`              | none        | clear                 |
| 27  | U+F10F4    | swi   | adj   | more        | count             | ‹shwi›                    | `⿰{count}‹shwi›`    | clear       | loose                 |
| 28  | U+F10F5    | hi    | n     | sensation   | skin              | ‹hin›                     | `⿰‹hin›{skin}`      | loose       | loose                 |
| 29  | U+F10F6    | hye   | n     | possibility | one + spirit      | none                      | `⿱{spirit}{one}`    | none        | needs a new component |
| 30  | U+F10F7    | ben   | v     | to need     | food              | ‹len›                     | `⿰{food}‹len›`      | loose       | loose                 |
| 31  | U+F10F8    | ging  | n     | value       | jade              | ‹jing›                    | `⿰{jade}‹jing›`     | loose       | loose                 |
| 32  | U+F10F9    | kau   | adj   | long        | thread            | ‹dau›                     | `⿰{thread}‹dau›`    | loose       | loose                 |
| 33  | U+F10FA    | kou   | adj   | short       | small             | ‹mou›                     | `⿱{small}‹mou›`     | loose       | loose                 |
| 34  | U+F10FB    | kye   | v     | to separate | blade             | ‹nye›                     | `⿰‹nye›{blade}`     | loose       | loose                 |
| 35  | U+F10FC    | ming  | n     | extent      | count + foot      | none                      | `⿰{count}{foot}`    | none        | needs a new component |
| 36  | U+F10FD    | nan   | n     | lower part  | foot              | ‹tan›                     | `⿱‹tan›{foot}`      | clear       | loose                 |
| 37  | U+F10FE    | ryau  | n     | name        | speech            | ‹rau›                     | `⿰{speech}‹rau›`    | clear       | clear                 |
| 38  | U+F10FF    | shyau | adj   | same        | one               | ‹chyau›                   | `⿱{one}‹chyau›`     | clear       | loose                 |
| 39  | U+F1100    | bing  | v     | to stop     | foot              | ‹ching›                   | `⿰{foot}‹ching›`    | loose       | loose                 |
| 40  | U+F1101    | bwo   | adj   | false       | speech            | ‹hwo›                     | `⿰{speech}‹hwo›`    | loose       | loose                 |
| 41  | U+F1102    | dwen  | n     | concern     | heart             | ‹zhwen›                   | `⿰{heart}‹zhwen›`   | loose       | loose                 |
| 42  | U+F1103    | gwen  | adj   | soft        | thread            | ‹wen›                     | `⿰{thread}‹wen›`    | loose       | loose                 |
| 43  | U+F1104    | meng  | n     | outside     | door              | ‹mong›                    | `⿵{door}‹mong›`     | loose       | loose                 |
| 44  | U+F1105    | shwen | n     | plant       | plant             | ‹zhwen›                   | `⿱{plant}‹zhwen›`   | clear       | clear                 |
| 45  | U+F1106    | sye   | n     | fiber       | thread            | ‹nye›                     | `⿰{thread}‹nye›`    | loose       | loose                 |
| 46  | U+F1107    | tin   | v     | to strike   | strike            | ‹rin›                     | `⿰‹rin›{strike}`    | clear       | clear                 |
| 47  | U+F1108    | zhyau | n     | permission  | speech            | ‹chyau›                   | `⿰{speech}‹chyau›`  | clear       | clear                 |
| 48  | U+F1109    | chin  | n     | fear        | heart             | ‹ching›                   | `⿰{heart}‹ching›`   | clear       | clear                 |
| 49  | U+F110A    | san   | part  | at          | mouth             | ‹tan›                     | `⿰{mouth}‹tan›`     | loose       | loose                 |
| 50  | U+F110B    | shei  | dem   | that        | mouth             | ‹zhei›                    | `⿰{mouth}‹zhei›`    | clear       | clear                 |
| 51  | U+F110C    | tsin  | pron  | what        | mouth             | ‹rin›                     | `⿰{mouth}‹rin›`     | loose       | loose                 |
| 52  | U+F110D    | wye   | dem   | this        | mouth             | ‹wen›                     | `⿰{mouth}‹wen›`     | loose       | loose                 |
| 53  | U+F110E    | tswo  | part  | to          | mouth             | ‹hwo›                     | `⿰{mouth}‹hwo›`     | loose       | loose                 |
| 54  | U+F110F    | tswi  | part  | than        | mouth             | ‹tsi›                     | `⿰{mouth}‹tsi›`     | clear       | clear                 |
| 55  | U+F1110    | tseng | pron  | I           | mouth             | ‹tsen›                    | `⿰{mouth}‹tsen›`    | clear       | clear                 |
| 56  | U+F1111    | wau   | num   | some        | mouth             | ‹rau›                     | `⿰{mouth}‹rau›`     | loose       | loose                 |
| 57  | U+F1112    | swen  | part  | from        | mouth             | ‹sen›                     | `⿰{mouth}‹sen›`     | clear       | clear                 |
| 58  | U+F1113    | tsa   | conj  | or          | mouth             | ‹ja›                      | `⿱‹ja›{mouth}`      | clear       | clear                 |
| 59  | U+F1114    | wi    | conj  | and         | mouth             | ‹mi›                      | `⿰{mouth}‹mi›`      | loose       | loose                 |
| 60  | U+F1115    | shye  | pron  | you         | mouth             | ‹zhen›                    | `⿰{mouth}‹zhen›`    | loose       | loose                 |
| 61  | U+F1116    | tsau  | conj  | but         | mouth             | ‹chyau›                   | `⿰{mouth}‹chyau›`   | clear       | clear                 |
| 62  | U+F1117    | wing  | part  | for         | mouth             | ‹ching›                   | `⿰{mouth}‹ching›`   | loose       | loose                 |
| 63  | U+F1118    | wui   | part  | whether     | mouth             | ‹wai›                     | `⿰{mouth}‹wai›`     | loose       | loose                 |
| 64  | U+F1119    | syau  | conj  | if          | mouth             | ‹dau›                     | `⿰{mouth}‹dau›`     | loose       | loose                 |
| 65  | U+F111A    | win   | part  | with        | mouth             | ‹hin›                     | `⿰{mouth}‹hin›`     | loose       | loose                 |
| 66  | U+F111B    | bau   | call  | yes         | mouth             | ‹tau›                     | `⿰{mouth}‹tau›`     | loose       | loose                 |
| 67  | U+F111C    | tso   | conj  | because     | mouth             | ‹zho›                     | `⿰{mouth}‹zho›`     | clear       | clear                 |

Marks: 15 clear, 48 loose, 4 needs a new component. The four marked rows show the recommended two-component compound; their alternatives are under the new-component roots below.

`sha` is a pictograph of the `sun` component, so it has no sound component. Drawing it gives the sun component a character of its own.

## Checks

**Duplicate formulas.** No proposed formula equals the formula of any existing character, and no two proposed rows share a formula. Every proposed name is unique, and none equals the name of an existing character once the 52 renames are applied. The new `gwen` (soft) becomes available because the existing `gwen` (to hold) is renamed `gwin`.

**The same meaning and sound pair.** One proposed row reuses the meaning component and sound component of an existing row:

| Proposed | Formula         | Existing    | Formula         | Layout difference                                                            |
| -------- | --------------- | ----------- | --------------- | ---------------------------------------------------------------------------- |
| tsa (or) | `⿱‹ja›{mouth}` | ya (to say) | `⿰{mouth}‹ja›` | tsa stacks the sound component over the mouth, ya sets the mouth on the left |

The left layout for mouth plus ‹ja› belongs to ya, and ‹zha› is taken by wa, so tsa takes the bottom form of the mouth. The character-distinctness guard must be run against the pair once both are drawn. Rendered similarity of the other rows is not checked, because the guard works on drawn glyphs.

**Positions.** Every meaning component is used in a position it has a drawing for, or in the second slot of a split, where the standalone drawing is used as in `⿰{sun}{moon}`.

## Grammar words

All 19 use the mouth radical. The sound component of each, with the quality of the match:

| Root  | Gloss   | Sound component | Sound match |
| ----- | ------- | --------------- | ----------- |
| san   | at      | ‹tan›           | loose       |
| shei  | that    | ‹zhei›          | clear       |
| tsin  | what    | ‹rin›           | loose       |
| wye   | this    | ‹wen›           | loose       |
| tswo  | to      | ‹hwo›           | loose       |
| tswi  | than    | ‹tsi›           | clear       |
| tseng | I       | ‹tsen›          | clear       |
| wau   | some    | ‹rau›           | loose       |
| swen  | from    | ‹sen›           | clear       |
| tsa   | or      | ‹ja›            | clear       |
| wi    | and     | ‹mi›            | loose       |
| shye  | you     | ‹zhen›          | loose       |
| tsau  | but     | ‹chyau›         | clear       |
| wing  | for     | ‹ching›         | loose       |
| wui   | whether | ‹wai›           | loose       |
| syau  | if      | ‹dau›           | loose       |
| win   | with    | ‹hin›           | loose       |
| bau   | yes     | ‹tau›           | loose       |
| tso   | because | ‹zho›           | clear       |

The mouth characters that exist take these sound components: ya ‹ja›, wa ‹zha›, tsie ‹ha› (tsye after the rename), dei ‹dai›, lie ‹nye› (lye after the rename), yong ‹nong› and ma ‹mai›. Eighteen of the 19 grammar words use none of those seven. The nineteenth, tsa, uses ‹ja›, the sound component of ya, and is told apart by the layout difference recorded above. No grammar word shares a name with ya, wa, tsie, dei, lie, yong or ma.

## Roots marked "needs a new component"

Four roots have no approved meaning component that fits the sense: so (whole), ring (side), hye (possibility) and ming (extent). All 67 rows were rechecked, and no other root lacks a fitting component. Each of the four has two candidates: **A**, a two-component meaning compound in the pattern of dao (`⿱{one}{person}`) and shui (`⿱{small}{mark}`), which adds nothing to the inventory and drops the sound component; and **B**, a new meaning component drawn from the approved strokes, which keeps the sound component of the first draft. The recommendation is A for all four, because a compound reads from components a reader already knows, and a new component is an inventory and a drawing task for each of the four.

The strokes of each B component are written in the notation of `inventory.py` and are shown here for the owner to judge; the component is added to the inventory only if B is chosen.

### so (whole)

- **A, recommended.** `⿱{one}{earth}`: one over earth: the one whole ground, everything there is.
- **B.** A new component `whole` for position T, with `⿱{whole}‹zho›`. Strokes in a box of 1000 by 440:
  - `horizontal 140 350 l=720 rise=3`
  - `vertical 250 340 l=260`
  - `vertical 750 340 l=260`
  - `horizontal 200 70 l=600 rise=3`
  - `barb-dot 480 220 l=80`

### ring (side)

- **A, recommended.** `⿺{motion}{one}`: motion along a single line: a direction taken.
- **B.** A new component `side` for position L, with `⿰{side}‹sing›`. Strokes in a box of 420 by 1000:
  - `vertical-spur 150 900 l=780 spur=75`
  - `dot-left 290 700 l=90`
  - `rise 60 260 l=200 a=34`

### hye (possibility)

- **A, recommended.** `⿱{spirit}{one}`: spirit over a single stroke: the one opening that chance offers.
- **B.** A new component `chance` for position T, with `⿱{chance}‹nye›`. Strokes in a box of 1000 by 440:
  - `barb-dot 450 380 l=90`
  - `sweep 300 330 l=230 a=-125 curl=0.1`
  - `sweep-short 640 330 l=200 a=-145`
  - `horizontal 130 90 l=740 rise=3`

### ming (extent)

- **A, recommended.** `⿰{count}{foot}`: counting rods beside a foot: distance counted in paces.
- **B.** A new component `measure` for position L, with `⿰{measure}‹mi›`. Strokes in a box of 420 by 1000:
  - `rods 30 900 l=280`
  - `horizontal 60 560 l=290`
  - `tally 60 380 l=140`
  - `vertical 210 880 l=760`

## Roots left for a later round

The other 47 content roots wait. They are listed by use, most used first, with their class and gloss.

| Root  | Class | Gloss      | Uses |
| ----- | ----- | ---------- | ---- |
| fan   | v     | to grow    | 4    |
| fin   | n     | grain      | 4    |
| fo    | n     | conviction | 4    |
| geng  | n     | command    | 4    |
| song  | n     | animal     | 4    |
| tyau  | v     | to change  | 4    |
| deng  | n     | shame      | 3    |
| din   | n     | hatred     | 3    |
| fi    | adj   | cold       | 3    |
| jai   | n     | duty       | 3    |
| kyau  | n     | strength   | 3    |
| mye   | adj   | full       | 3    |
| bai   | n     | salt       | 2    |
| cha   | v     | to send    | 2    |
| dye   | n     | sadness    | 2    |
| fau   | adj   | hot        | 2    |
| fwi   | adj   | healthy    | 2    |
| fwo   | adj   | sick       | 2    |
| gau   | n     | stone      | 2    |
| hyau  | n     | evidence   | 2    |
| kan   | adj   | wide       | 2    |
| myau  | n     | weight     | 2    |
| rye   | adj   | less       | 2    |
| shong | adj   | different  | 2    |
| swo   | n     | fatigue    | 2    |
| byau  | v     | to help    | 1    |
| bye   | n     | seed       | 1    |
| cho   | v     | to join    | 1    |
| chye  | v     | to feel    | 1    |
| dan   | n     | anger      | 1    |
| fing  | v     | to leave   | 1    |
| fwen  | v     | to happen  | 1    |
| fyau  | v     | to trade   | 1    |
| fye   | v     | to injure  | 1    |
| gin   | adj   | natural    | 1    |
| hei   | n     | joy        | 1    |
| king  | adj   | narrow     | 1    |
| mau   | n     | body       | 1    |
| mwi   | adj   | empty      | 1    |
| nwen  | n     | point      | 1    |
| bong  | v     | to wait    | 0    |
| gei   | v     | to seek    | 0    |
| gong  | adj   | hard       | 0    |
| gwan  | n     | a human    | 0    |
| gyau  | adj   | quick      | 0    |
| kei   | adj   | slow       | 0    |
| shing | n     | fish       | 0    |

Rank 48 (`chin`) is tied at four uses with `fan`, `fin`, `fo` and `geng`; ties are broken in lexicon order, and `fo` or `geng` swap in if the Tantsou guide poem needs them as validation words.

## Decisions for the owner

Each decision is one question.

1. Approve the sheet as a whole: 67 rows, code points U+F10DA through U+F111C, content roots first and the grammar words after, each formula as listed with the recommended candidate A for the four marked rows.
2. For `so` (whole): A, `⿱{one}{earth}` (recommended), or B, a new `whole` component with `⿱{whole}‹zho›`.
3. For `ring` (side): A, `⿺{motion}{one}` (recommended), or B, a new `side` component with `⿰{side}‹sing›`.
4. For `hye` (possibility): A, `⿱{spirit}{one}` (recommended), or B, a new `chance` component with `⿱{chance}‹nye›`.
5. For `ming` (extent): A, `⿰{count}{foot}` (recommended), or B, a new `measure` component with `⿰{measure}‹mi›`.
