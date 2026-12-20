# The candidate D essay: sources and what each sentence rests on

The post: `of-seven-stars-flagged-as-possible-alien-megastructures-one-is-left`, an essay naming the
explanation `quiet-maturity`. Drafted 2026-12-20 from the publication `rodriguez-2026`, logged by the
weekly reading of 2026-12-19 (`data/readings/2026-12-19.toml`). Every source below was opened on
2026-12-20 through arXiv's record of its abstract; the full texts were not read, so nothing in the post
rests on them.

## Sources

- Rodríguez, arXiv:2612.25796, submitted 2026-12-16; comment "5 pages, 4 figures, to appear in Revista
  Mexicana de Astronomia y Astrofisica". Abstract: seven partial Dyson sphere candidates from five million
  sources (Gaia, 2MASS, WISE); for A, B and G slightly offset background sources (most probably
  dust-obscured galaxies) produce the mid-infrared emission; "mid-IR offset background sources have been
  found for Candidates C and D"; a radio source near the mid-infrared offset source of candidate D,
  "consistent with a background radio galaxy"; "At this point only Candidate F remains as a viable Dyson
  sphere." The post's opening sentence, its last section's count and the claim about candidate C rest on
  this abstract, and the post attributes the count of C to the author.
- Suazo and colleagues, arXiv:2405.02927 (2024, accepted by MNRAS): five million objects from Gaia DR3,
  2MASS and WISE; 7 candidates; "All of these objects are M-dwarfs, for which astrophysical phenomena cannot
  easily account for the observed infrared excess emission."
- Ren, Garrett and Siemion, arXiv:2405.14921 (submitted 2024-05-23, 18 days after Suazo's of 2024-05-05,
  hence "a few weeks after"): A, B and G cross-matched with radio sources offset by about 4.9, 0.4 and 5.0
  arcseconds; dust-obscured galaxies near the line of sight; "misidentified"; hot DOGs "can probably account
  for the contamination of all 7".
- Zackrisson and colleagues, arXiv:2607.09460 (submitted 2026-07-10): Webb (MIRI) imaging and spectroscopy
  of candidates D and E; the excess comes from background galaxies within about 1 arcsecond, "thereby
  confusing previous mid-infrared photometry obtained with the WISE telescope"; not from megastructures or
  anything close to the stars.
- Korn and colleagues, arXiv:2607.25701 (submitted 2026-07-28): the seven plus three additional objects;
  stellar parameters show no irregularities; "we still find no clear explanation for the infrared excess".

## Links opened, 2026-12-20

- https://en.wikipedia.org/wiki/Dyson_sphere: answered; "a hypothetical megastructure that encompasses a star
  and captures a large percentage of its power output". The sentence that captured power is given off again
  as heat is the explanation record's, sourced there to Wright and others, 2014.
- https://en.wikipedia.org/wiki/Gaia_(spacecraft): answered; an ESA space observatory measuring the
  positions, distances and motions of stars.
- https://en.wikipedia.org/wiki/Wide-field_Infrared_Survey_Explorer: answered; a NASA infrared space
  telescope.
- https://en.wikipedia.org/wiki/Red_dwarf: answered; the smallest, least luminous stars on the main
  sequence (M dwarfs).
- https://en.wikipedia.org/wiki/Radio_galaxy: answered; a galaxy with giant regions of radio emission.
- https://science.nasa.gov/mission/webb/: answered (200).
- https://thequietgalaxy.com/explanations/quiet-maturity/: answered (200). What the post says the page holds
  (the Project Hephaistos discussion, background galaxies able to explain all seven, and the evidence that
  would strengthen it) is from `data/explanations/quiet-maturity.toml`, fields `body` and `would_strengthen`.

## Left out

- The telescope that found the radio source near candidate D, and how the source near candidate C was
  found: not in the abstract.
- Anything on candidate F itself: none of the abstracts describes it.

## The site's validator

`python3 scripts/export.py --check` on 2026-12-20: "0 claim(s) to verify", 0 flagged items waiting.
