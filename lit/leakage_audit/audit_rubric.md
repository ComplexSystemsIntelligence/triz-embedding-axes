# Semantic leakage audit: coding rubric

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
