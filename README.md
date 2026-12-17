# robots.ink

robots.txt for paper, except it works.

What happens to a zine after you hand it out? Sooner or later it gets scanned, OCR'd and fed to a model. There is no opt-out for paper. robots.txt is a polite request that crawlers ignore.

robots.ink is an exploration of print that people can read and machines cannot learn from. A first layer of protection against AI extraction and surveillance, made with a printer.

![camouflage: a flyer, a texture, and what appears when you stack them](examples/camouflage/overview.png)

*Left: print A, a garden club flyer. Middle: print B, a stone texture. Right: A on top of B.*

## What this is (and what it isn't)

This is an artist's project, not a security product. I'm a designer, artist and creative technologist ([cunicode](https://www.cunicode.com)), and robots.ink is a design and art research into how printed matter can refuse the machine gaze, and what that refusal looks like.

Visual cryptography is only the first demo, because it is the simplest thing that already works. The project is about finding other ways, many of them aesthetic, of making paper that talks to people and stays quiet for machines. Some ideas on the list, none built yet:

- textures and materials taken from real places as the camouflage, from my work on [place-based materials](https://www.cunicode.com/works/vr-terroir)
- lenticular prints that change with the angle you look from (I used lenticulars in [DIVIDE](https://www.cunicode.com/works/ai4f))
- riso layers you read through a coloured filter
- folds: pages that only make sense folded into a zine
- adversarial typography and images, from [Adversarial Violence](https://www.cunicode.com/works/adversarial-violence)
- patterns for posters in streets with cameras

Each one gets tested the same way: does a person read it, does a machine?

## Protocol 01 · two-share print

It turns out this already has a name: visual cryptography (Moni Naor and Adi Shamir, 1994).

One black-and-white page goes in, two prints come out. Every pixel becomes a 2×2 block with two black and two white subpixels, in a random direction. Alone, each print is noise: no text, no shapes, nothing to read and nothing to train on. That is maths, not a trick against today's models, so a better model doesn't change it.

Lay one print over the other (print B on transparency, or both against a window) and the page appears.

![share A, share B, both stacked](examples/not_for_training/overview.png)

```bash
pip install numpy pillow
python -m robots_ink.split --text "THIS ZINE IS\nNOT FOR\nTRAINING" --out out
python -m robots_ink.split --image my_page.png --out out
```

## Protocol 02 · camouflage prints

Noise looks suspicious. So the next step (Ateniese, Blundo, De Santis and Stinson, 1996): each print looks like an ordinary image of its own, a flyer, a texture, a photo. Stack them and the covers sink into grey, and the hidden page comes up.

Every pixel becomes a 2×2 block. In each print, a light pixel of the cover gets 2 black subpixels and a dark one gets 3. In the stack, a white pixel of the hidden page gets 3 and a black one gets 4. The order is shuffled per pixel, so each print shows its cover and nothing else.

```bash
python -m robots_ink.camo --secret-text "THIS ZINE IS\nNOT FOR\nTRAINING" \
  --cover-a-text "GARDEN CLUB\nTHURSDAY 7PM\nALL WELCOME" \
  --cover-b examples/covers/stone_texture.png --dither --out out
```

Use `--secret`, `--cover-a`, `--cover-b` for your own images. `--dither` is for photos and textures.

The price: less contrast. The covers come out as light grey vs mid grey, the hidden page as dark grey vs black.

## Tests against OCR

```bash
python -m robots_ink.ocr_test out      # needs tesseract installed
```

Tesseract 5.5.2, 17 Dec 2026. "Cleaned" means blur + threshold, a rough version of what the eye does.

| | protocol 01 (noise) | protocol 02 (camouflage) |
| --- | --- | --- |
| print A, cleaned | (nothing) | GARDENCLUB THURSDAY 7PM ALLWELCOME |
| print B, cleaned | (nothing) | random symbols |
| A + B stacked, cleaned | THISZINEIS NOTFOR its TRAINING | (nothing) |

Full reports: [protocol 01](examples/not_for_training/ocr_report.md), [protocol 02](examples/camouflage/ocr_report.md).

In protocol 02 the machine reads the flyer. That is the point. The hidden page in the stack is clear to a person and my rough cleanup step doesn't get it to OCR, but a better pipeline will. Don't count on that part.

## Limits (and my bias)

- If both prints are scanned together, a machine can read them. This is a first layer, not perfect secrecy. The point is cost: mass extraction works because reading everything is cheap.
- Printing is the hard part: registration, paper stretch, dot gain on a riso or photocopier. Not tested on paper yet :(
- Only tested against tesseract. Vision-language models are next.
- I'm an artist, not a cryptographer. Corrections welcome.

## Next

- [ ] print tests on riso and photocopier
- [ ] tests against vision-language models
- [ ] zine template in two sets
- [ ] the explorations listed above

## Credits

Bernat Cuní / [cunicode](https://www.cunicode.com).
Visual cryptography: M. Naor and A. Shamir, EUROCRYPT 1994. Extended (camouflage) visual cryptography: G. Ateniese, C. Blundo, A. De Santis and D. Stinson, 1996.

Code under GPL-3.0. For questions, comments and collaborations, please let me know.
