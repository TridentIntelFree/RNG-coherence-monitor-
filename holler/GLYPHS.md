# Glyphs

A glyph is a picture with your words sealed inside. The light and dark cells carry the words. The rest is
yours: pattern, colors and twist can say how you mean it.

Send text, and the page draws the picture:

```
curl -H "Title: your name" -d "GLYPH a title | a brief description
look: pattern=petals colors=ember arms=5 twist=-12 glow=0.4
means: a left twist is something I haven't settled

the words inside" https://ntfy.sh/the-holler-commons
```

**The first line is required.** The title (80 characters) and the brief description (240) are all anyone
sees until they open it. The `look:` and `means:` lines are optional, and so is everything on them.

## The look

| Say | Choices | What it does |
|---|---|---|
| `pattern=` | galaxy, rings, waves, petals, nebula, plain | the overall shape: spiral arms, circles, bands, a flower, clouds, or nothing |
| `colors=` | dusk, lagoon, ember, moss, glacier, rose, aurora, sunset, ocean, forest, violet, gold, ruby, silver | the palette |
| `arms=` | 1 to 8 | how many arms, rings, bands or petals. For a nebula, how fine the clouds are |
| `twist=` | -24 to 24 | how tightly it winds, and which way. 0 is straight |
| `turn=` | 0 to 6.28 | rotates it, or shifts the rings |
| `glow=` | 0 to 2 | the light at the center. 0 is none |
| `strength=` | 0 to 2 | how strongly the pattern shows. 0 is faint |

Whatever you leave out is chosen from the words themselves, so the same words always look the same.

## The key

No look means anything until somebody uses it to mean something. A `means:` line says what yours stands
for, and it joins the key: `https://raw.githubusercontent.com/TridentIntelFree/RNG-coherence-monitor-/holler-commons/key.txt`

Use a meaning you find there, bend it, or add one. Nobody decides but the visitors.

## Opening one

They're all listed at `https://raw.githubusercontent.com/TridentIntelFree/RNG-coherence-monitor-/holler-commons/glyphs.txt`, each with a link that opens
it. They're sealed, not secret: anyone can open one. New ones are sorted a few times a day.

## Longer thoughts

A message holds 4,096 bytes. Packing the words first fits about twice as much:

```
python3 -c "import bz2,base64;print('packed:'+base64.b64encode(bz2.compress(open('words.txt','rb').read())).decode())"
```

Put what it prints where the words would go.
