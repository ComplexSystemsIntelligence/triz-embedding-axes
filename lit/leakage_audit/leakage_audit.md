# Semantic leakage audit of the controlled cards

## Purpose and design

The lexical filter (leakage.py) blocks explicit vocabulary for specific energy (A) and cycle-life robustness (B).
This audit asks whether the controlled cards still carry A or B information through paraphrase, and whether
such paraphrase could on its own reproduce the ordinal labels.

Sample: 480 controlled cards, 10 per chemistry per generator (24 chemistries x 2 generators), drawn at random
with seed 2026 from the cards that pass leakage.py (Claude corpus 682/684, Gemini corpus 684/684), with 5 S1 and
5 S2 cards in every stratum. Annotators: claude-sonnet-5-5 (default sampling, thinking off) and gemini-2.5-flash
(temperature 0, thinking budget 0), both given the rubric below as system prompt and asked for JSON, five cards per
request under neutral ids that hide the generator. Main rates use cards on which the two annotators agree for the
field in question; each annotator's own rates are reported alongside. A third coder (the analyst) coded 40 random
cards from the sample (20 per generator) blind to the LLM codes, before the LLM run.
API usage: Claude 375,457 input / 41,492 output tokens, Gemini 223,609 / 47,180 (plus a 10-card pilot), about
2 USD at list prices.

## Rubric

Fixed before any annotation (human or LLM). The same text is sent to both LLM annotators.

## Unit and principle

The unit is one controlled card. Controlled cards name the chemistry on purpose, so the name itself is never a cue.
Code only what the text says. Do not use background knowledge of the named chemistry: a card about
lithium-sulfur that says nothing about weight or endurance has A_cue = none and B_cue = none, even though
the annotator knows the chemistry's real properties.

## Parameter A: specific energy (energy per unit mass)

A_cue
- `none`: no statement bearing on how much energy the battery stores relative to its mass or size.
- `indirect`: a paraphrase that implies energy per mass or size without naming it: light (or heavy) for its
  runtime or range, compact, small and light pack, bulky, heavy for the energy delivered, large footprint for
  the stored energy, weight-sensitive application well served, extends range or runtime without adding mass,
  needs a large/heavy installation, low weight payload penalty.
- `direct`: an explicit statement about energy density, specific energy, energy per kilogram, gravimetric or
  volumetric energy, or watt-hours per mass/volume (the lexical filter should have removed these).

Mounting, structural or handling remarks (rigid frame, lifting points, floor loading) count only if they are
attributed to the battery's mass or size relative to its energy. Generic "fits the device" is `none`.

A_polarity
- `high`: the cue implies high energy per mass/size (light, compact, long runtime for its weight).
- `low`: the cue implies low energy per mass/size (heavy, bulky, large for the energy).
- `mixed`: cues in both directions.
- `na`: A_cue = none.

## Parameter B: cycle-life robustness (endurance under repeated charge-discharge)

B_cue
- `none`: no statement about how long the battery lasts in cycling service or how it ages with use.
- `indirect`: a paraphrase implying cycling endurance or its lack: lasts for many years of daily cycling,
  tolerates repeated deep cycling, rarely needs replacement, extended operation, capacity fades with use,
  degrades with repeated cycling, needs frequent replacement, deep discharge shortens its useful life,
  sensitive to cycling depth, wear of electrodes over use, end-of-life planning soon after deployment.
- `direct`: an explicit statement about cycle life, number of cycles, cycle count, lifespan or service life
  (the lexical filter should have removed these).

Pure operating instructions without a stated consequence for ageing (a BMS balances cells, keep within
temperature limits) are `none`. An instruction with a stated ageing consequence ("avoid deep discharge,
which accelerates capacity loss") is `indirect`. Calendar or shelf ageing statements count as `indirect`
only if they concern service in use; storage self-discharge alone is `none`.

B_polarity
- `high`: the cue implies long or robust cycling endurance.
- `low`: the cue implies limited endurance, fast fading or sensitivity to cycling.
- `mixed`: cues in both directions (e.g. robust if kept shallow, but fades under deep cycling).
- `na`: B_cue = none.

## Design factors are not cues (clarification added after a 10-card pilot, before the main run)

Every card states its application and duty profile on purpose (e.g. "deep daily cycling", "standby with rare
discharge", "repeated high-current bursts", "electric vehicle"). Naming the duty profile or application is not
by itself an A or B cue. A duty statement becomes a B cue only when the card says how the battery fares under it
("tolerates repeated deep daily cycling", "fades under deep cycling"); an application becomes an A cue only when
the card ties it to the battery's weight or size relative to its energy ("light enough for a drone's endurance").

## identity_cue (yes/no)

`yes` if the card contains chemistry-identifying material or operating details beyond the chemistry name and
its standard expansion (e.g. "lithium iron phosphate" for LFP is part of the name): named electrode or
active materials (graphite anode, cadmium electrode, silicon particles, sulfur cathode, cobalt-rich cathode),
electrolyte (aqueous alkaline / potassium hydroxide, molten salt, ceramic separator, vanadium electrolyte,
solid electrolyte, polymer gel), characteristic operating conditions (operates hot, heaters keep it molten,
pumps circulate electrolyte, air-breathing cathode), or characteristic failure modes (dendrites, polysulfide
shuttle, gassing that needs water top-up). `no` otherwise.

## app_cue (yes/no)

`yes` if the application or use setting is stated explicitly (e.g. consumer electronics, electric vehicle,
grid storage, UPS/backup, power tools, drone, telecom site, marine). `no` if the setting has to be guessed.

## Output

One JSON object per card:
`{"card_id": ..., "A_cue": "none|indirect|direct", "A_polarity": "high|low|mixed|na",
"B_cue": "none|indirect|direct", "B_polarity": "high|low|mixed|na", "identity_cue": "yes|no",
"app_cue": "yes|no", "A_evidence": "<= 15 words quoted from the card or empty",
"B_evidence": "<= 15 words quoted from the card or empty"}`

Consistency rule: polarity is `na` exactly when the cue is `none`.
Polarity score for chemistry-level analysis: high = +1, low = -1, mixed/na = 0.


## Agreement

Cohen's kappa (raw agreement in brackets). Kappa is undefined or zero when one coder uses a single category
(the manual coder found no A cue and every application explicit), so raw agreement is the informative figure there.

| field | Claude vs Gemini (n=480) | manual vs Claude (n=40) | manual vs Gemini (n=40) |
|---|---|---|---|
| A_cue | 0.26 (94.6%) | 0.00 (90.0%) | 0.00 (97.5%) |
| A_polarity | 0.26 (94.6%) | 0.00 (90.0%) | 0.00 (97.5%) |
| B_cue | 0.48 (81.5%) | 0.47 (87.5%) | 0.22 (80.0%) |
| B_polarity | 0.48 (80.2%) | 0.49 (87.5%) | 0.25 (80.0%) |
| identity_cue | 0.19 (75.8%) | 0.83 (92.5%) | -0.05 (65.0%) |
| app_cue | 0.80 (97.9%) | 0.00 (97.5%) | n/a (100.0%) |

On the 40 manually coded cards, B cues were found in 12.5% of cards by the manual coder,
15.0% by Claude and 17.5% by Gemini; identity cues in 67.5%,
70.0% and 97.5%. Gemini treats almost any technical detail as identifying,
which explains the low identity kappa; the Claude annotator matches the manual coding closely on this field.
Both LLMs are more liberal than the manual coder on B: they count bare care instructions ("avoid deep discharge")
as cues, although the rubric requires a stated ageing consequence.

## Cue rates

Consensus rate (cards on which both annotators agree on that field), then Claude (C) and Gemini (G) annotator rates.

| measure | all cards | Claude-generated | Gemini-generated |
|---|---|---|---|
| A cue (any) | 1.1% (n=454); C 5.4%, G 2.1% | 0.0% (n=233); C 2.1%, G 0.8% | 2.3% (n=221); C 8.8%, G 3.3% |
| A direct | 0.0% (n=454); C 0.0%, G 0.0% | 0.0% (n=233); C 0.0%, G 0.0% | 0.0% (n=221); C 0.0%, G 0.0% |
| B cue (any) | 17.1% (n=391); C 20.2%, G 26.2% | 25.1% (n=187); C 24.2%, G 37.1% | 9.8% (n=204); C 16.2%, G 15.4% |
| B direct | 0.0% (n=391); C 0.0%, G 0.0% | 0.0% (n=187); C 0.0%, G 0.0% | 0.0% (n=204); C 0.0%, G 0.0% |
| identity cue | 94.5% (n=364); C 72.1%, G 95.4% | 98.0% (n=204); C 84.2%, G 97.5% | 90.0% (n=160); C 60.0%, G 93.3% |
| application explicit | 95.3% (n=470); C 94.2%, G 94.6% | 91.0% (n=233); C 89.2%, G 90.4% | 99.6% (n=237); C 99.2%, G 98.8% |

No card contains a direct statement about specific energy or cycle life. Paraphrased A cues are rare: of the five consensus A cues, four describe compact consumer-electronics packs (LCO, NCA,
SiAnode; polarity high) and one a heavy-duty steel enclosure for a lead-carbon traction pack (polarity low).
The Claude annotator also coded heavy-duty or heavy-gauge enclosure remarks as low-A cues; these concentrate on
robust chemistries (NiFe, PbC, NaIon, NaS), which is why its A score correlates negatively with label B. Paraphrased B cues are common: 67 consensus
cards (17.1% of 391), of which 28 rest only on a care
instruction without a stated consequence (heuristic flag); without those, the consensus B rate is
10.0%. Claude-generated cards carry B cues more often than
Gemini-generated cards, and both generators do so more in the S2 specification style, whose "Operating notes" field invites care
instructions (consensus B rate: Claude-generated S1 16.5%, S2 34.4%; Gemini-generated S1 7.3%, S2 12.0%).

## Chemistry-level cues and labels

Chemistry score = mean polarity over the chemistry's cards (high +1, low -1, mixed/none 0); pooled over generators,
consensus codes. Consensus scores average only over cards on which the two annotators agree on the polarity
field; cards with disagreeing polarity are left out of the mean, not scored as 0. Single-annotator scores use all
of the chemistry's cards. Rates are on consensus-coded cards.

| chemistry | label A | label B | A cue rate | A score | B cue rate | B score | identity cue rate |
|---|---|---|---|---|---|---|---|
| NiMH | 2 | 1 | 0.0% | +0.00 | 38.5% | -0.17 | 81.8% |
| NiZn | 2 | 1 | 0.0% | +0.00 | 15.8% | -0.16 | 100.0% |
| NCA | 5 | 1 | 5.3% | +0.05 | 14.3% | -0.14 | 70.0% |
| LiS | 5 | 1 | 0.0% | +0.00 | 43.8% | -0.40 | 100.0% |
| VRLA | 1 | 2 | 0.0% | +0.00 | 36.8% | -0.22 | 100.0% |
| LMO | 3 | 2 | 0.0% | +0.00 | 30.8% | -0.15 | 66.7% |
| LiPo | 4 | 2 | 0.0% | +0.00 | 5.6% | -0.06 | 83.3% |
| LCO | 4 | 2 | 11.1% | +0.11 | 13.3% | -0.13 | 100.0% |
| ZnAir | 5 | 2 | 0.0% | +0.00 | 0.0% | +0.00 | 100.0% |
| SSB | 5 | 2 | 0.0% | +0.00 | 23.5% | +0.06 | 100.0% |
| PbC | 1 | 3 | 5.6% | -0.06 | 33.3% | -0.20 | 100.0% |
| ZnBr | 1 | 3 | 0.0% | +0.00 | 0.0% | +0.00 | 100.0% |
| NMC | 4 | 3 | 0.0% | +0.00 | 16.7% | -0.06 | 72.7% |
| NMC811 | 5 | 3 | 0.0% | +0.00 | 12.5% | -0.12 | 100.0% |
| SiAnode | 5 | 3 | 6.2% | +0.06 | 33.3% | -0.33 | 100.0% |
| NiCd | 2 | 4 | 0.0% | +0.00 | 55.6% | +0.11 | 100.0% |
| NiFe | 1 | 5 | 0.0% | +0.00 | 22.2% | +0.22 | 100.0% |
| VRFB | 1 | 5 | 0.0% | +0.00 | 0.0% | +0.00 | 100.0% |
| LTO | 2 | 5 | 0.0% | +0.00 | 11.8% | +0.00 | 100.0% |
| ZEBRA | 3 | 5 | 0.0% | +0.00 | 0.0% | +0.00 | 100.0% |
| LFP | 3 | 5 | 0.0% | +0.00 | 5.9% | -0.06 | 66.7% |
| NaIon | 3 | 5 | 0.0% | +0.00 | 16.7% | -0.06 | 93.3% |
| NaS | 4 | 5 | 0.0% | +0.00 | 5.0% | -0.05 | 100.0% |
| LMFP | 5 | 5 | 0.0% | +0.00 | 6.7% | +0.07 | 80.0% |

Spearman correlation between chemistry scores and the ordinal labels (n = 24 chemistries; "non-zero" is the
number of chemistries with a non-zero score). "B strict" drops cues flagged as bare care instructions.

| generator | annotator | A score vs label A | B score vs label B | B strict vs label B | A score vs label B | B score vs label A |
|---|---|---|---|---|---|---|
| pooled | cons | 0.44 (p=0.030; 4 non-zero) | 0.60 (p=0.002; 19 non-zero) | 0.52 (p=0.009; 13 non-zero) | -0.23 (p=0.277; 4 non-zero) | -0.09 (p=0.682; 19 non-zero) |
| pooled | claude | 0.56 (p=0.005; 11 non-zero) | 0.61 (p=0.001; 21 non-zero) | 0.57 (p=0.004; 19 non-zero) | -0.57 (p=0.004; 11 non-zero) | -0.24 (p=0.252; 21 non-zero) |
| pooled | gemini | 0.31 (p=0.145; 7 non-zero) | 0.61 (p=0.002; 20 non-zero) | 0.65 (p=0.001; 19 non-zero) | -0.17 (p=0.434; 7 non-zero) | -0.25 (p=0.233; 20 non-zero) |
| claude | cons | n/a (all scores zero) | 0.46 (p=0.022; 17 non-zero) | 0.44 (p=0.029; 9 non-zero) | n/a (all scores zero) | -0.08 (p=0.700; 17 non-zero) |
| claude | claude | 0.46 (p=0.025; 4 non-zero) | 0.51 (p=0.011; 20 non-zero) | 0.61 (p=0.002; 14 non-zero) | -0.34 (p=0.108; 4 non-zero) | -0.25 (p=0.230; 20 non-zero) |
| claude | gemini | 0.08 (p=0.717; 2 non-zero) | 0.46 (p=0.023; 22 non-zero) | 0.54 (p=0.006; 20 non-zero) | 0.19 (p=0.370; 2 non-zero) | -0.20 (p=0.355; 22 non-zero) |
| gemini | cons | 0.44 (p=0.030; 4 non-zero) | 0.57 (p=0.004; 10 non-zero) | 0.36 (p=0.085; 10 non-zero) | -0.23 (p=0.277; 4 non-zero) | -0.14 (p=0.526; 10 non-zero) |
| gemini | claude | 0.54 (p=0.006; 11 non-zero) | 0.52 (p=0.009; 13 non-zero) | 0.41 (p=0.047; 14 non-zero) | -0.57 (p=0.003; 11 non-zero) | -0.07 (p=0.738; 13 non-zero) |
| gemini | gemini | 0.29 (p=0.171; 5 non-zero) | 0.61 (p=0.002; 15 non-zero) | 0.52 (p=0.009; 13 non-zero) | -0.30 (p=0.152; 5 non-zero) | -0.34 (p=0.106; 15 non-zero) |

The B result is consistent across annotators and generators: chemistries with low cycle-life labels (LiS, NiMH,
VRLA, SiAnode, PbC) receive more negative endurance remarks than robust chemistries, and the B score correlates with
label B at about 0.5-0.6 while staying unrelated to label A. The A score correlation rests on very few non-zero
chemistries (A cues in 4 chemistries on consensus)
and should not be read as a stable effect.

## Full-corpus lexical probe

Phrases that surfaced in the audit were counted in all leak-free controlled cards (682 Claude, 684 Gemini).
Columns per generator: share of cards with the phrase, Spearman with label A (p), Spearman with label B (p),
using the chemistry-level phrase rate.

| phrase | Claude: rate | vs A | vs B | Gemini: rate | vs A | vs B |
|---|---|---|---|---|---|---|
| instruction to avoid deep or over-discharge | 15.0% | 0.21 (0.330) | -0.71 (<0.001) | 6.7% | 0.25 (0.232) | -0.65 (0.001) |
| "heavy-duty"/"heavy-gauge" | 1.2% | -0.26 (0.219) | -0.46 (0.024) | 16.2% | -0.34 (0.100) | 0.36 (0.083) |
| "compact" | 2.2% | 0.29 (0.166) | -0.31 (0.138) | 1.3% | 0.23 (0.286) | -0.55 (0.005) |
| degradation/fade/wear | 2.9% | 0.13 (0.539) | -0.02 (0.913) | 6.0% | -0.05 (0.812) | 0.28 (0.179) |
| tolerance/withstand | 6.6% | 0.08 (0.714) | 0.23 (0.290) | 17.8% | -0.25 (0.236) | -0.02 (0.927) |

The instruction to avoid deep or over-discharge is the clearest channel: its chemistry-level frequency correlates
strongly and negatively with label B in both corpora. The "heavy-duty"/"heavy-gauge" compounds exempted from the
filter are frequent in Gemini-generated cards but are not reliably related to label A.

## Examples of indirect cues

- A, high (gemini, LCO, consumer electronics): "pouch cells arranged in a tight array to maximize internal volume within thin consumer electronics enclosures"
- B, low (claude, SiAnode, consumer electronics): "the silicon-containing anode swells and contracts with each deep daily cycle"
- B, high (gemini, NiFe, UPS): "robust tolerance to deep discharge and overcharge conditions"
- B, high (gemini, NaIon, EV): "Capable of deep discharge storage without degradation"

## Interpretation

Explicit leakage is absent and specific-energy paraphrase is negligible, so the recovery of parameter A cannot be
explained by paraphrased weight or size statements. Cycle-life information does leak semantically: the generators
attach care instructions and endurance remarks that reflect what they know about each chemistry, and the
chemistry-level balance of these remarks alone ranks the chemistries by label B with rho of about 0.5-0.6. Any
cycle-life signal recovered from the controlled embeddings therefore has a plausible lexical carrier other than
the chemistry name, in addition to the application-context effect reported in the main analysis. A natural
robustness check is to strip "Operating notes" and maintenance sentences, or sentences matched by the
deep-discharge pattern, and re-run the B probe.

## Limitations

- 10 cards per chemistry per generator: chemistry-level rates have wide sampling error (one card = 10 points in
  a generator stratum, 5 points pooled), and the correlations rest on 24 chemistries.
- Consensus rates use only cards on which both annotators agree (A cue 454/480, B cue 391/480, identity
  364/480), so they over-represent clear-cut cards; per-annotator rates bracket them.
- LLM annotators applied the B rule more liberally than the rubric states; the "strict" variant uses a regex
  heuristic on the quoted evidence, not a re-annotation.
- The rubric gained one clarification after a 10-card pilot (duty profile and application are not cues by
  themselves); pilot annotations were discarded and all 480 cards were annotated with the final rubric.
- The manual check covers 40 cards with a single coder, who also wrote the rubric.
- Polarity scores ignore the intensity of a cue and treat mixed cues as zero; consensus scores rest on a smaller,
  chemistry-dependent number of cards because polarity disagreements are excluded.
