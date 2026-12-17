# robots.ink

robots.txt for paper, except it works.

What happens to a zine after you hand it out? Sooner or later it gets scanned, OCR'd and fed to a model. There is no opt-out for paper. robots.txt is a polite request that crawlers ignore.

robots.ink is a set of open print protocols for paper that people can read and machines cannot learn from. A first layer of protection against AI extraction and surveillance, made with a printer.

![share A, share B, both stacked](examples/not_for_training/overview.png)

*Left: share A. Middle: share B. Right: A on top of B.*

## Protocol 01 · two-share print

It turns out this already has a name: visual cryptography (Moni Naor and Adi Shamir, 1994).

One black-and-white page goes in, two prints come out. Every pixel becomes a 2×2 block with two black and two white subpixels, in a random direction. Alone, each print is noise: no text, no shapes, nothing to read and nothing to train on. That is maths, not a trick against today's models, so a better model doesn't change it.

Lay one print over the other (share B on transparency, or both against a window) and the page appears:

```
white pixel -> same block in both shares        -> stack is half black (grey)
black pixel -> complementary blocks in A and B  -> stack is fully black
```

The two halves can travel apart: different days, different hands, different places. A zine in two sets. A poster on a wall whose other half is handed out.

### Use it

```bash
pip install numpy pillow
python -m robots_ink.split --text "THIS ZINE IS\nNOT FOR\nTRAINING" --out out
python -m robots_ink.split --image my_page.png --out out
```

You get `share_a.png`, `share_b.png`, `stacked.png` (preview) and `print_A_and_B.pdf` with registration crosses, to line the two prints up by hand.

### Test against OCR

```bash
python -m robots_ink.ocr_test out      # needs tesseract installed
```

First result, tesseract 5.5.2, 17 Dec 2026 ([report](examples/not_for_training/ocr_report.md)):

| file | OCR as is | OCR after blur + threshold |
| --- | --- | --- |
| page | THIS ZINE IS NOT FOR TRAINING | THIS ZINE IS NOT FOR TRAINING |
| share A | random symbols | (nothing) |
| share B | random symbols | (nothing) |
| A + B stacked | random symbols | THISZINEIS NOTFOR its TRAINING |

Each share alone gives nothing. The stack is readable, by people and, with a little help, by OCR. That is the point: the protection is in keeping the halves apart.

## Limits (and my bias)

- If both halves are scanned together, a machine reads them. This is a first layer, not perfect secrecy. The point is cost: mass extraction works because reading everything is cheap.
- Pure noise looks suspicious. Next step: shares that look like ordinary images (extended visual cryptography).
- Printing is the hard part: registration, paper stretch, dot gain on a riso or photocopier. Not tested on paper yet :(
- Only tested against tesseract so far. Vision-language models are next.
- I'm an artist, not a cryptographer. Corrections welcome.

## Next

- [ ] print tests on riso and photocopier
- [ ] camouflage shares: each half looks like a normal image
- [ ] tests against vision-language models
- [ ] zine template in two sets
- [ ] more protocols, from my adversarial image work ([Adversarial Violence](https://www.cunicode.com/works/adversarial-violence))

## Credits

Bernat Cuní / [cunicode](https://www.cunicode.com). Visual cryptography: Naor & Shamir, "Visual Cryptography", EUROCRYPT 1994.

Code under GPL-3.0. For questions, comments and collaborations, please let me know.
