---
title: "Three radio searches for other civilisations, reported in November and December 2026, found nothing, and why that was the likely result"
date: 2026-12-11
kind: essay
summary: "Between November 11th and December 1st, 2026, three teams of astronomers reported radio searches for signals from other civilisations, one of them covering about two million million stars, and none found a transmitter. My model of the Drake equation already puts the chance that nobody else in our galaxy could be detected at 58 percent, and the nearest of the three searches could rule out only a few percent of the galaxies it allows."
records: [detectable, not-looked-long-enough]
sources:
  - label: Steve Croft, "A Wideband Technosignature Search of 210,191 Nearby Main-sequence Stars with the VLA Sky Survey", submitted November 24th, 2026
    url: https://arxiv.org/abs/2611.31943
  - label: Sofia Sheikh and colleagues, "A Large-Scale Technosignature Survey of the Anti-Solar Point with the Allen Telescope Array", The Astronomical Journal, 2026
    url: https://arxiv.org/abs/2611.17376
  - label: Yuri Uno and colleagues, "The First Large-scale Search for Technosignatures in Galaxy Clusters with MeerKAT", submitted December 1st, 2026
    url: https://arxiv.org/abs/2612.01554
  - label: The numbers as they stand
    url: https://thequietgalaxy.com/data/headline.json
  - label: Wikipedia, the Milky Way, for the number of its stars
    url: https://en.wikipedia.org/wiki/Milky_Way
---

In three weeks, three teams of astronomers reported looking for radio signals from other civilisations, and none of them found one. The largest of the three covered about two million million stars in other galaxies ([Uno and colleagues](https://arxiv.org/abs/2612.01554)). A result like that can read as bad news for anyone hoping we have company. To me it is closer to what I expect, and this piece says why, with a number on it.

## What the three searches did

The first search watched one small patch of sky. Seen from that patch, Earth passes directly between the Sun and the observer, so anyone living there could learn that Earth exists by watching it cross the Sun. [Sofia Sheikh](https://arxiv.org/abs/2611.17376) and colleagues used the [Allen Telescope Array](https://en.wikipedia.org/wiki/Allen_Telescope_Array) in California to listen there for narrow radio signals between 1 and 2.4 gigahertz, and the first three nights of the search found none that came from the sky rather than from Earth ([the paper](https://arxiv.org/abs/2611.17376)).

The second search, by [Steve Croft](https://arxiv.org/abs/2611.31943), looked at 210,191 ordinary stars within about 330 light-years of us, in every pass of the [Very Large Array](https://en.wikipedia.org/wiki/Very_Large_Array)'s survey of the sky from 2017 to 2026. Most searches listen for a signal squeezed into a very narrow band, which is what a deliberate beacon would probably look like. This one looked instead for steady radio noise spread over a wide band, the kind of signal the narrow searches miss. Of the 51 matches between a radio source and a star, all but one were things already known to give off radio naturally, and the one left over was not at its star ([the paper](https://arxiv.org/abs/2611.31943)).

The third search, by [Yuri Uno](https://arxiv.org/abs/2612.01554) and colleagues, pointed the [MeerKAT](https://en.wikipedia.org/wiki/MeerKAT) telescope in South Africa at 18 clusters of galaxies and found no transmitter among their roughly two million million stars. Only an enormously powerful transmitter could be heard that far away, so the search rules out very little about ordinary civilisations ([the paper](https://arxiv.org/abs/2612.01554)).

## How much the silence should surprise anyone

My model of the [Drake equation](https://en.wikipedia.org/wiki/Drake_equation) gives each of its seven quantities the range that published estimates support, picks a value from each range at random, multiplies the picks together, and does that two hundred thousand times ([how the numbers are worked out](/about/#method)). Each run is one galaxy that the published estimates allow. In 58 percent of those galaxies there is nobody else who could be detected right now, and the middle run has about one fiftieth of a civilisation ([the numbers as they stand](/data/headline.json)). So the model already says that silence is the more likely result of any search, before anyone points a telescope.

Croft's search is the one of the three that can be set against the model, because it puts a limit on how many stars in our own neighbourhood could have a transmitter. It finds that fewer than 2.3 in 100,000 stars, outside the kinds that give off radio naturally, have a steady broadband transmitter stronger than about 11 billion watts in each hertz of band ([the paper](https://arxiv.org/abs/2611.31943)). The Milky Way has between 100 and 400 billion stars ([Wikipedia](https://en.wikipedia.org/wiki/Milky_Way)). If civilisations were spread evenly among them, that limit would rule out a galaxy holding more than about 2.3 to 9.2 million civilisations, all of them running such a transmitter all the time ([the paper](https://arxiv.org/abs/2611.31943)).

I ran the model again to see how many of its galaxies hold that many. Between 2.5 and 4.3 percent of the two hundred thousand runs do, depending on how many stars the Milky Way has ([the calculation, with the code that reran the model](https://github.com/jfredson/quiet-galaxy/blob/main/docs/news/2026-12-11-radio-searches-checks.md)). Those are the only galaxies the search could rule out, and only if every civilisation in them kept a transmitter of that kind running. So the search tells against the most crowded few percent of the galaxies the model allows, and says nothing about the rest.

## What it does not change

No range on the site moves. The quantity these searches bear on is the share of civilisations that make themselves detectable, and that range moves only when a published argument puts a number on how often civilisations stay quiet ([the share that are detectable](/factors/detectable/)). A survey limit like these sets a ceiling on all seven quantities multiplied together, not on that one, so it cannot move the range by itself.

They do bear on one of the explanations for the silence: that we have not looked long enough ([that explanation](/explanations/not-looked-long-enough/)). Each search adds a little to how much of the sky and the radio band has been covered. Sheikh and colleagues found that the patch of sky they chose had hardly been watched before at the right moment ([the paper](https://arxiv.org/abs/2611.17376)), which is a reminder of how much is still unsearched.

What would change the picture is either a signal, or a limit that reaches down into the galaxies that most of the model's runs produce. A galaxy with one or two civilisations in it is not something any search so far could rule out. The silence these searches report is the silence my model says is most likely ([the numbers as they stand](/data/headline.json)).
