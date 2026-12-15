# Four carry-through van der Waerden bounds (15 Dec 2026)

J.B. Horton, with Claude (Anthropic). Each stacks one or two published blocks on S. Bendkule's December colourings
(W(4,10) >= 1,189,640,580 and W(3,11) >= 210,813,869), via Kim's Corollary 2.2 (arXiv:2610.32000).

| bound | board before | block(s) on top |
|---|---|---|
| W(6,10) >= 132,050,104,270 | 132,050,104,159 | 3p block q = 111 (Horton 2026) on W(4,10): 4 colours -> 6 |
| W(4,11) >= 12,859,645,949 | 12,859,645,888 | quartic classes mod 61 on W(3,11): 3 -> 4 |
| W(5,11) >= 229,154,674,517 | 229,154,673,430 | cubic classes mod 1087 on W(3,11): 3 -> 5 |
| W(6,11) >= 13,978,435,145,477 | 13,978,435,079,170 | quartic mod 61, then cubic mod 1087: 3 -> 4 -> 6 |

Proof (`check_layers.py`, log in `check_log.txt`): at every level, (a) each final colour's residues mod q hold no
k-term progression mod q (exhaustive), so progressions with q not dividing d are broken; (b) each column maps the
colours below one-to-one, so progressions with q | d reduce to the level below; the bottom 2-colour base equals the
leaps-in-bounds verified W(2,10) / W(2,11) certificate. Controls at length k-1 fail at every level. Prefixes of each
generator's actual output also pass the leaps-in-bounds checker by modulus. Output SHA-256 in `shas.txt` (W(6,11)'s
14-trillion-digit output was not hashed).
