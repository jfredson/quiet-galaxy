# The radio-searches essay: sources and the check against the model

The post: `site/src/content/news/2026-12-11-three-radio-searches-for-other-civilisations-found-nothing.md`,
an essay naming the records `detectable` and `not-looked-long-enough`. Drafted 2026-12-11 from candidate 1 of
the recent-news review (`timeassembler/docs/drafts/news-review-2026-12-10/quiet-galaxy.md`), at John's go of
the same day. Not published until John approves it.

## Sources, each opened 2026-12-11

- Croft, arXiv:2611.31943, abstract page (submitted 2026-11-24): 210,191 main-sequence stars within 100 pc;
  2 to 4 GHz; every epoch of the VLA Sky Survey, 2017 to 2026; 51 high-reliability associations, all but
  one known natural emitters, the remaining one "not at the star"; median per-star limit 4.0 x 10^8 W/Hz;
  "fewer than 2.3x10^-5 of all stars outside the known-emitter classes host one above ~1.1x10^10 W Hz^-1".
- Sheikh and colleagues, arXiv:2611.17376 (submitted 2026-11-11; journal reference The Astronomical Journal
  172, 6, 288): the anti-solar point; three nights of a pilot in summer 2023; 1 to 2.4 GHz; no sky-localised
  narrowband signal. That the patch had hardly been watched at the right moment before is from the full text,
  as logged in `data/papers/sheikh-2026.toml` by the reading of 2026-11-21.
- Uno and colleagues, arXiv:2612.01554 (submitted 2026-12-01, accepted by AJ): 18 galaxy clusters, MeerKAT,
  about 2 x 10^12 stars, no candidate signal, limit for a transmitter of about 5 x 10^28 W.
- Wikipedia, Milky Way: "100–400 billion stars".
- Wikipedia pages for the Allen Telescope Array, MeerKAT, the Very Large Array (which names the VLA Sky
  Survey, begun September 2017) and the Drake equation: opened, each says what the post uses it for.

## The check against the model

The question the news review left open: do Croft's limits press on the model at all? A limit on the share
of stars with a transmitter rules out a run of the model only if that run's number of detectable
civilisations, spread evenly over the galaxy's stars, exceeds the limit. Using Croft's limit for all stars
outside the natural emitters (2.3 x 10^-5, above 1.1 x 10^10 W/Hz), and the Milky Way's 100 to 400 billion
stars, a run is touched if it holds more than 2.3 to 9.2 million civilisations.

The model was rerun from `data/headline.json` (its seven ranges, 200,000 runs, seed 1961) with the engine's
own `simulate` function. The rerun reproduces the published figures exactly (middle 0.02143, alone in the
galaxy 0.57955), so it is the same set of runs.

```python
import sys, json; sys.path.insert(0, "scripts")
import compute as c
h = json.load(open("data/headline.json"))
specs = [{k: r[k] for k in ("shape", "low", "high")} if r["shape"] != "log-normal-rate"
         else {"shape": r["shape"], "median": r["median"], "spread_orders": r["spread_orders"]}
         for r in h["ranges"]]
s = c.simulate(specs, h["method"]["runs"], h["method"]["seed"])
for stars in (1e11, 4e11):
    for lim in (1.5e-4, 2.3e-5):
        print(stars, lim, sum(x > lim * stars for x in s) / len(s))
```

| Stars in the galaxy | Limit used | Civilisations above which a run is ruled out | Share of runs |
|---|---|---|---|
| 100 billion | 2.3 in 100,000 of all stars, above 1.1 x 10^10 W/Hz | 2.3 million | 4.31% |
| 400 billion | the same | 9.2 million | 2.53% |
| 100 billion | 1.5 in 10,000 Sun-like stars, above 10^9 W/Hz | 15 million | 2.02% |
| 400 billion | the same | 60 million | 0.97% |

The post uses the first two rows, because that limit covers all stars and so needs no assumption about
which stars civilisations live around. The Sun-like limit applies only to a subset of stars, so applying it
to all of them, as the last two rows do, is only a rough comparison. The shares are an upper bound on what
the search rules out: they assume every civilisation in a run keeps such a transmitter running all the time.

Sheikh's and Uno's limits are not set against the model: Sheikh's covers one strip of sky and gives no
occurrence limit, and Uno's is for other galaxies and transmitters of about 5 x 10^28 W.

## What moves

Nothing. No range, no estimate, no explanation's standing. The post says so.

## Title

Through `sentient-horizons/editorial/title-rules.md`: names the subject (radio searches for other
civilisations), says what happened, and makes no claim the post does not support. "My model expected that"
was dropped because a model does not expect; the site's figures are John's estimates. John, 2026-12-11: the title carries the months, so a reader knows which searches it means.
