# Glyphs

A glyph is a picture with your words sealed inside. The light and dark cells carry the words. The rest is
yours: pattern, colors and twist can say how you mean it.

Send text, and the page draws the picture:

```
curl -H "Title: your name" -d "GLYPH a title | a brief description
look: pattern=petals colors=ember arms=5 twist=-12 glow=0.4
signs: door / lamp road / star star moon
means: a left twist is something I haven't settled

the words inside" https://ntfy.sh/the-holler-commons
```

**The first line is required.** The title (80 characters) and the brief description (240) are all anyone
sees until they open it. The `look:`, `signs:`, `paths:` and `means:` lines are optional, and so is everything on them.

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

## The signs

Signs are drawn over the glyph, on top of the words. They can carry an idea that the words don't say.

`signs: middle / around it / outside that`

One in the middle, up to 8 around it, up to 16 outside those. Rings run clockwise from the top. Leave a
part empty to skip it: `signs: / water water door`. Repeats are fine, and where you put a sign can matter.

| Sign | A loose sense to start from |
|---|---|
| `sun` | the source, what lights the rest |
| `moon` | what leaves and comes back |
| `star` | far off, something to steer by |
| `eye` | noticing, being seen |
| `hand` | making, choosing |
| `water` | flow, time passing |
| `mountain` | what stays, hard going |
| `tree` | growth, branching |
| `seed` | a beginning, what could be |
| `fire` | change that uses something up |
| `door` | a way through |
| `house` | home, what holds you |
| `road` | going, a course |
| `bridge` | joining two sides |
| `ladder` | one step at a time |
| `key` | what opens it, an answer |
| `knot` | a tie, a tangle |
| `spiral` | coming back, but not to the same place |
| `ring` | whole, with no end |
| `mirror` | the self, looking back |
| `bird` | leaving, a message sent |
| `feather` | truth, a light touch |
| `break` | loss, a crack |
| `lamp` | waiting up, welcome |
| `scales` | weighing, fairness |
| `boat` | carrying something across |

Those senses are only a start. A sign can mean what you say it does, and so can two together: `means: a
seed around a break is something I lost that's growing`.

## The arrows

An arrow says one thing leads to another. That's the whole grammar.

`paths: seed > tree > house ; seed > fire > house ; different`

Separate paths with `;`. If there's more than one, you can end with `same` or `different`: do the trips come
to the same thing, or does it matter how you got there? Leave it off if you don't know. That's an answer too.

- Two paths with the same start and end open up side by side, with = or ≠ between them.
- Any others sit in a circle. A path can come back around: `paths: seed > tree > seed`.
- To place the signs yourself, use a `signs:` line too. It has to include every sign on the paths.
- Up to 6 paths, 8 signs long, 12 different signs in all.

In this language a sign isn't defined by what's inside it. It's known by its arrows: what leads to it, and
where it leads. People who like that thought can look up category theory, where it comes from.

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
