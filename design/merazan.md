# Merazan

Merazan is a left-to-right reed hand with the Qalezu Hand consonant outlines and a distinct voiced `v` sign. The reed sits at 30 degrees. Doubling uses the inherited bar; a catch before a consonant uses the inherited three-dab form. The silent carrier holds an initial vowel.

The characters U+F0500–U+F0539 take the corresponding Qalezu sign, doubled sign, digit or punctuation at the same offset from U+1EA00. U+F053A is `v`, U+F053B the carrier and U+F053C doubled `v`. Each font has its own character map and direction. `tools/merazan/encoding.json` lists the characters actually assigned.

The pointing characters U+F0540–U+F0547 follow the sign they mark. Their shapes in order are circumflex above, macron above, acute above, acute below, circumflex below, two circumflexes below, circumflex with macron above, and macron with acute above. The font shapes a sign followed by a point into a positioned form; a catch followed by a sign shapes into a catch-before form. Shared sound metadata remains invisible and does not interrupt these substitutions. Language-and-script encoding notes define the sound carried by each point.

Points sit outside the whole sign, including its doubling or catch marks. The stacked points on catch-before forms rise beyond the normal ascent and the lowest points fall below the normal descent. The font's Windows clipping box covers them. Its 580-unit line gap gives the tallest and lowest points room between lines at the font's normal line step. The `hl-merazan` CSS class sets the matching 1.725 line height. Applications that override line spacing must provide the same clearance.

`specimens/merazan/passage.png` renders an attested Taruzeli sentence at several sizes through the built font. The consonant and vowel shapes are shown separately in `specimens/merazan/glyphs.png`.
