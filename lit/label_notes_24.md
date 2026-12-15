# Label evidence for the 14 added chemistries

Companion to battery_label_evidence_24.csv (62 rows: the 23 original rows unchanged, 39 new). One line per new value: chemistry | value | source key | location in source | caveat. Rows with no number are qualitative statements and are listed under each chemistry. Values are reported as given; ordinal labels are not assigned here.

value_type: *secondary* = compilation or review statement citing other work or manufacturers; *data-sheet* = single commercial cell specification; *demonstrated* = measured on lab, prototype or pouch-scale cells reported in the source; *projected* = 2030 expectation (Hasselwander et al. 2023, Table 2).

## PbC lead-carbon (family: lead)
- PbC | 35-40 Wh/kg | yin2022leadcarbon | Table 2, p. 22 (LCB vs. LIB comparison) | secondary. Table footnote: cycle life tested at 80% DoD; it varies with DoD, architecture and manufacturing. The same table gives LIB 200-300 Wh/kg and 1000-5000 cycles.
- PbC | 1500-2000 cycles | yin2022leadcarbon | Table 2, p. 22 (LCB vs. LIB comparison) | secondary. Table footnote: cycle life tested at 80% DoD; it varies with DoD, architecture and manufacturing. The same table gives LIB 200-300 Wh/kg and 1000-5000 cycles.
- PbC | 30-41 Wh/kg | lach2019carbon | p. 6 (practical lead-acid 30-40 Wh/kg); p. 8 (Firefly OASIS battery with carbon-foam negative collectors, ca. 41 Wh/kg) | secondary. Cycle life is given only relative to conventional VRLA: carbon black roughly doubles cycle life (p. 2, Fig. 2); UltraBattery completes >5x the cycles of a control VRLA under the EUCAR power-assist profile (p. 11); manufacturer claim of ~15x longer PSoC cycle life (p. 11). No absolute cycle count.

## NiFe (family: aqueous)
- NiFe | 30 Wh/kg | shukla2015electrochemical | Table 1, p. 892; text p. 894 | secondary. Text p. 894: 'typically 3000 cycles, corresponding to a calendar life of about 20 years'. Crossref lists the author as 'A.K. Shuklaa' only; the PDF gives A. K. Shukla and T. Prem Kumar.
- NiFe | 3000 cycles | shukla2015electrochemical | Table 1, p. 892; text p. 894 | secondary. Text p. 894: 'typically 3000 cycles, corresponding to a calendar life of about 20 years'. Crossref lists the author as 'A.K. Shuklaa' only; the PDF gives A. K. Shukla and T. Prem Kumar.
- NiFe | 19-55 Wh/kg | abarro2023nickeliron | p. 2 (commercial Ni-Fe 19-55 Wh/kg, citing their ref. [15]); pp. 2-3 (Edison cell 30 Wh/kg vs. theoretical 314 Wh/kg) | secondary. Calendar life 'up to 25 years' (p. 2). No cell-level cycle count; the many-thousand-cycle figures in Table 1 are laboratory electrode tests and are not used.
- NiFe | 30-60 Wh/kg | hossain2020comprehensive | Table 10, p. 46 | secondary. Text p. 46 says only that Ni-Fe has 'a very long life cycle' (no number).

## NiZn (family: aqueous)
- NiZn | 80-100 Wh/kg | hossain2020comprehensive | Table 10, p. 46; text p. 46 | secondary. Text: 'the Ni-Zn suffers from a very short life cycle' because of zinc dendrites and shape change. No openable peer-reviewed source gave a numeric NiZn cycle life (Bello et al. 2024, EcoMat, CC BY, could not be downloaded: publisher refused automated access).
- NiZn | qualitative | shukla2015electrochemical | p. 894 | secondary. Qualitative only: progress of Ni-Zn is 'hampered by the poor cyclability of the zinc anode'.

## ZnAir rechargeable zinc-air (family: aqueous)
- ZnAir | 300-460 Wh/kg | yadav2022zincair | p. 19 (Zn-O2 cell: 300 Wh/kg, >200 cycles); p. 23 (solid-state zinc-air pouch cell from their ref. [83]: 460 Wh/kg_cell, >1100 cycles at 70% DoD; 6000 cycles at 25 mA/cm2) | demonstrated (lab prototype). Laboratory prototypes only; abstract: secondary Zn-air is not commercialized on a broader scale. The 6000-cycle figure is at low DoD and is not used as the high value.
- ZnAir | 200-1100 cycles | yadav2022zincair | p. 19 (Zn-O2 cell: 300 Wh/kg, >200 cycles); p. 23 (solid-state zinc-air pouch cell from their ref. [83]: 460 Wh/kg_cell, >1100 cycles at 70% DoD; 6000 cycles at 25 mA/cm2) | demonstrated (lab prototype). Laboratory prototypes only; abstract: secondary Zn-air is not commercialized on a broader scale. The 6000-cycle figure is at low DoD and is not used as the high value.
- ZnAir | qualitative | durmus2020side | p. 17 | secondary. Qualitative only: electrically rechargeable Zn-air systems 'could not take off beyond the research level'; primary Zn-air is commercial (hearing aids, signal devices).

## NaS (family: sodium)
- NaS | 150-240 Wh/kg | fan2020grid | Table 2, p. 102; text p. 98 | secondary. Text: practical 150-240 Wh/kg (theoretical 760 Wh/kg), 'typically ~2500 cycles'. Operating temperature 300-350 C.
- NaS | 2500 cycles | fan2020grid | Table 2, p. 102; text p. 98 | secondary. Text: practical 150-240 Wh/kg (theoretical 760 Wh/kg), 'typically ~2500 cycles'. Operating temperature 300-350 C.
- NaS | 100-240 Wh/kg | hossain2020comprehensive | Table 14, p. 74 (specific energy); Table 15, p. 75 (cycling times) | secondary. Compilation table citing their ref. [26].
- NaS | 2500-4500 cycles | hossain2020comprehensive | Table 14, p. 74 (specific energy); Table 15, p. 75 (cycling times) | secondary. Compilation table citing their ref. [26].
- NaS | 2500-4400 cycles | aramendia2021vanadium | Table 1, p. 3 | secondary. 'Max cycles or lifetime' column.

## NaIon sodium-ion (family: sodium)
- NaIon | 100-115 Wh/kg | durmus2020side | Table 1, p. 6 | secondary. Cell level: NaxV2(PO4)Fy/hard carbon ~100 Wh/kg; NaxTMO2/hard carbon ~115 Wh/kg (2020 state).
- NaIon | 100-160 Wh/kg | li2023sodium | p. 2 (CATL gen-1: 160 Wh/kg, 3000-6000 cycles depending on scenario; HiNa >145 Wh/kg cell, >4500 cycles at 83% retention); p. 3 (Tiamat 18650: 100-120 Wh/kg cell level) | secondary. Manufacturer claims reported by the review. The CATL 160 Wh/kg is called 'per pack' on p. 2 but a cell energy density on p. 3.
- NaIon | 3000-6000 cycles | li2023sodium | p. 2 (CATL gen-1: 160 Wh/kg, 3000-6000 cycles depending on scenario; HiNa >145 Wh/kg cell, >4500 cycles at 83% retention); p. 3 (Tiamat 18650: 100-120 Wh/kg cell level) | secondary. Manufacturer claims reported by the review. The CATL 160 Wh/kg is called 'per pack' on p. 2 but a cell energy density on p. 3.
- NaIon | 160-175 Wh/kg | machin2026sodium | Section 8.1, p. 23 | secondary. CATL ~160 Wh/kg (first generation, 2021) and ~175 Wh/kg (Naxtra). The authors state that corporate announcements are not substitutes for peer-reviewed validation.
- NaIon | 150-200 Wh/kg | hasselwander2023techno | Table 2, p. 9 (Sodium-Ion column: literature 150-200 Wh/kg, 1000 cycles; expert interviews 2500-3500 cycles) | projected. Table 2 lists KPIs expected for 2030, not present-day products.
- NaIon | 1000-3500 cycles | hasselwander2023techno | Table 2, p. 9 (Sodium-Ion column: literature 150-200 Wh/kg, 1000 cycles; expert interviews 2500-3500 cycles) | projected. Table 2 lists KPIs expected for 2030, not present-day products.

## VRFB vanadium redox flow (family: flow)
- VRFB | 10-50 Wh/kg | fan2020grid | Table 2, p. 102; text p. 99 | secondary. Basis of the Wh/kg value (electrolyte or full system) is not stated.
- VRFB | 12000-14000 cycles | fan2020grid | Table 2, p. 102; text p. 99 | secondary. Basis of the Wh/kg value (electrolyte or full system) is not stated.
- VRFB | 15-25 Wh/kg | aramendia2021vanadium | Table 2, p. 7 (V/V in H2SO4, specific energy for 80% SOC range); Table 1, p. 3 (redox flow battery: 12,000-14,000 cycles) | secondary. Specific energy is on an electrolyte basis; tanks, pumps and power electronics are excluded, so true system-level values are lower. Cycle figure is for redox flow batteries in general.
- VRFB | 12000-14000 cycles | aramendia2021vanadium | Table 2, p. 7 (V/V in H2SO4, specific energy for 80% SOC range); Table 1, p. 3 (redox flow battery: 12,000-14,000 cycles) | secondary. Specific energy is on an electrolyte basis; tanks, pumps and power electronics are excluded, so true system-level values are lower. Cycle figure is for redox flow batteries in general.
- VRFB | 10-30 Wh/kg | hossain2020comprehensive | Table 14, p. 74; Table 15, p. 75 | secondary. 
- VRFB | 12000 cycles | hossain2020comprehensive | Table 14, p. 74; Table 15, p. 75 | secondary. 
- VRFB | 10000-20000 cycles | puleston2022vanadium | p. 4 (text: 10,000-20,000 cycles; Table 2 on the same page gives 20,000); Section 4.3, p. 33 (10,000-15,000) | secondary. 
- VRFB | 15-25 Wh/kg | olabi2023redox | p. 16 | secondary. 'specific energy and energy density typically ranging from 15 to 25 Wh/kg and 20 to 33 Wh/L' (electrolyte basis).

## ZnBr zinc-bromine flow (family: flow)
- ZnBr | 75-85 Wh/kg | fan2020grid | Table 2, p. 102 | secondary. Cycle life given as '>2000' (lower bound). Basis of the Wh/kg value not stated; it is well above other system-level estimates.
- ZnBr | >= 2000 cycles | fan2020grid | Table 2, p. 102 | secondary. Cycle life given as '>2000' (lower bound). Basis of the Wh/kg value not stated; it is well above other system-level estimates.
- ZnBr | 30-80 Wh/kg | hossain2020comprehensive | Table 14, p. 74; Table 15, p. 75 | secondary. 
- ZnBr | 1500-2000 cycles | hossain2020comprehensive | Table 14, p. 74; Table 15, p. 75 | secondary. 
- ZnBr | 2000 cycles | puleston2022vanadium | Table 2, p. 4 (zinc-bromine: 75 Wh/L, 2000 cycles) | secondary. The review notes that zinc-bromine has a much shorter useful life than VRFB.

## LTO (family: lithium)
- LTO | 50-80 Wh/kg | salgado2021trends | Table 4, p. 22 | secondary. Table 4 ('Commercially available anodes') gives no reference; the values match Battery University. Not independent of the hossain2020comprehensive row.
- LTO | 3000-7000 cycles | salgado2021trends | Table 4, p. 22 | secondary. Table 4 ('Commercially available anodes') gives no reference; the values match Battery University. Not independent of the hossain2020comprehensive row.
- LTO | 10000 cycles | hesse2017grid | Table 3, p. 6 (Toshiba SCiB titanate cell, MOX:LTO, 10,000 FEC to 80% SOH) | data-sheet. Single-cell data sheet value.
- LTO | 50-80 Wh/kg | hossain2020comprehensive | Table 8, pp. 31-32 (Lithium Titanate column, citing their ref. [97]) | secondary. Same values as salgado2021trends, probably the same underlying (Battery University) source; not an independent confirmation.
- LTO | 3000-7000 cycles | hossain2020comprehensive | Table 8, pp. 31-32 (Lithium Titanate column, citing their ref. [97]) | secondary. Same values as salgado2021trends, probably the same underlying (Battery University) source; not an independent confirmation.

## LMFP (family: lithium)
- LMFP | 210 Wh/kg | nekahi2026lmfp | p. 2 | secondary. 'LMFP achieves ~210 Wh/kg for a cell, ~15% more than LFP' (citing their refs. [10,11]).
- LMFP | 450-500 cycles | jung2025lmfp | Table 2, p. 15 (LMFP/graphite full cells at 25 C: 89% after 450 cycles, 78.4% after 500 cycles, 85-95% after 300 cycles) | demonstrated (lab full cells). Test lengths of laboratory full cells, not end-of-life counts of commercial cells; the 500-cycle cell is near 80% retention. No openable peer-reviewed source gave a commercial LMFP cycle life.
- LMFP | 200-250 Wh/kg | hasselwander2023techno | Table 2, p. 9 (LFP2030/LMFP2030 column: literature 200-250 and 210 Wh/kg; expert interviews 5000 cycles) | projected. 2030 projection; the column combines LFP and LMFP.
- LMFP | 5000 cycles | hasselwander2023techno | Table 2, p. 9 (LFP2030/LMFP2030 column: literature 200-250 and 210 Wh/kg; expert interviews 5000 cycles) | projected. 2030 projection; the column combines LFP and LMFP.

## NMC811 (family: lithium)
- NMC811 | 244-300 Wh/kg | hasselwander2023techno | Table 1, pp. 6-7 (NMC-811 column: literature 244-300 Wh/kg; lifecycles 1250, 1500, 1750) | secondary. Expert interviews in the same table: 240-340 and 260-280 Wh/kg, 1000-1200 cycles; model assumption 280 Wh/kg, 1000 cycles.
- NMC811 | 1250-1750 cycles | hasselwander2023techno | Table 1, pp. 6-7 (NMC-811 column: literature 244-300 Wh/kg; lifecycles 1250, 1500, 1750) | secondary. Expert interviews in the same table: 240-340 and 260-280 Wh/kg, 1000-1200 cycles; model assumption 280 Wh/kg, 1000 cycles.
- NMC811 | qualitative | salgado2021trends | p. 11 | secondary. Qualitative only: microcracking and other degradation mechanisms explain 'the short cycle life of Ni-rich cathodes'.

## SiAnode silicon-anode Li-ion (family: lithium)
- SiAnode | 435 Wh/kg | salgado2021trends | Table 4, p. 22 (Silicon nanowire row: Amprius 435 Wh/kg; >2000 cycles) | secondary. Table without reference. The 435 Wh/kg (Amprius cells) and '>2000' (SiNW) need not refer to the same cell; high-energy Si cells usually trade cycle life.
- SiAnode | >= 2000 cycles | salgado2021trends | Table 4, p. 22 (Silicon nanowire row: Amprius 435 Wh/kg; >2000 cycles) | secondary. Table without reference. The 435 Wh/kg (Amprius cells) and '>2000' (SiNW) need not refer to the same cell; high-energy Si cells usually trade cycle life.
- SiAnode | 288-502 Wh/kg | saidi2025silicon | p. 12 (Si-C full cell 288.4 Wh/kg; Si anode vs. NMC111 502 Wh/kg with 84% retention after 400 cycles); p. 8 (433 Wh/kg vs. NCM111) | demonstrated (lab full cells). Laboratory full cells; the mass basis of the Wh/kg values is not stated and may exclude packaging. The 400 cycles are a test length with 84% retention (lower bound).
- SiAnode | >= 400 cycles | saidi2025silicon | p. 12 (Si-C full cell 288.4 Wh/kg; Si anode vs. NMC111 502 Wh/kg with 84% retention after 400 cycles); p. 8 (433 Wh/kg vs. NCM111) | demonstrated (lab full cells). Laboratory full cells; the mass basis of the Wh/kg values is not stated and may exclude packaging. The 400 cycles are a test length with 84% retention (lower bound).

## LiS lithium-sulfur (family: lithium-metal)
- LiS | 400-600 Wh/kg | meeks2026lithium | Table 1, p. 3 (cell level, research prototypes; life cycle typically 100-500); p. 5 (prototype cells ~400-500 Wh/kg) | demonstrated (prototype). Prototype and research cells, not commercial products.
- LiS | 100-500 cycles | meeks2026lithium | Table 1, p. 3 (cell level, research prototypes; life cycle typically 100-500); p. 5 (prototype cells ~400-500 Wh/kg) | demonstrated (prototype). Prototype and research cells, not commercial products.
- LiS | 400-590 Wh/kg | hasselwander2023techno | Table 2, p. 9 (Lithium-Sulfur column: literature 400, 500, 590 Wh/kg; 100 cycles [their ref. 34]; expert estimate 800 cycles) | projected. 2030 projection.
- LiS | 100-800 cycles | hasselwander2023techno | Table 2, p. 9 (Lithium-Sulfur column: literature 400, 500, 590 Wh/kg; 100 cycles [their ref. 34]; expert estimate 800 cycles) | projected. 2030 projection.

## SSB solid-state Li-metal (family: lithium-metal)
- SSB | 350-400 Wh/kg | hernandha2025solid | Section 8, pp. 26-27 | demonstrated (company prototypes). Factorial FEST (quasi-solid, Li-metal) ~400 Wh/kg in a 106 Ah cell, >97% retention after 675 cycles; QuantumScape prototype >95% retention after 1000 cycles and >80% after ~800 cycles (promised); Gotion all-solid-state 350 Wh/kg cell (announced); Solid Power ~400 Wh/kg promised. Company-reported, not independently verified.
- SSB | 675-1000 cycles | hernandha2025solid | Section 8, pp. 26-27 | demonstrated (company prototypes). Factorial FEST (quasi-solid, Li-metal) ~400 Wh/kg in a 106 Ah cell, >97% retention after 675 cycles; QuantumScape prototype >95% retention after 1000 cycles and >80% after ~800 cycles (promised); Gotion all-solid-state 350 Wh/kg cell (announced); Solid Power ~400 Wh/kg promised. Company-reported, not independently verified.
- SSB | 270-280 Wh/kg | liu2026scaleup | Table 1, p. 3 (pouch cells >50 Ah: 280 Wh/kg, <500 cycles to 80%); text pp. 2 and 4 (commercial semi-solid 30 Ah cells, 270 Wh/kg) | demonstrated (pouch scale). Cycle value is an upper bound ('<500'). Coin cells in the same table: 400 Wh/kg, 2000-3000 cycles (laboratory, not practical).
- SSB | <= 500 cycles | liu2026scaleup | Table 1, p. 3 (pouch cells >50 Ah: 280 Wh/kg, <500 cycles to 80%); text pp. 2 and 4 (commercial semi-solid 30 Ah cells, 270 Wh/kg) | demonstrated (pouch scale). Cycle value is an upper bound ('<500'). Coin cells in the same table: 400 Wh/kg, 2000-3000 cycles (laboratory, not practical).
- SSB | 300-450 Wh/kg | hasselwander2023techno | Table 2, p. 9 (Solid State Battery column: literature 300-450 Wh/kg; 800-1000 and 2500 cycles; expert interviews 350-500 Wh/kg, 300-800 cycles) | projected. 2030 projection.
- SSB | 800-2500 cycles | hasselwander2023techno | Table 2, p. 9 (Solid State Battery column: literature 300-450 Wh/kg; 800-1000 and 2500 cycles; expert interviews 350-500 Wh/kg, 300-800 cycles) | projected. 2030 projection.

## Feasible-application check (design24.py FEASIBLE; not edited)

Application codes: CE consumer electronics, EV traction, GRID grid storage, UPS backup, TOOLS power tools.

- PbC [GRID, UPS, EV]: GRID supported (yin2022leadcarbon: Section 6 on grid-scale storage; p. 21, advanced LCBs in renewable storage systems). EV is supported only as hybrid traction: the UltraBattery replaced NiMH in a hybrid car road test (lach2019carbon p. 11; yin2022leadcarbon pp. 1-3 on HEVs). Proposed change: keep EV only if the EV class includes hybrids; otherwise drop EV. UPS is not stated explicitly for lead-carbon in the opened sources (it holds for lead-acid generally).
- NiFe [GRID, UPS]: supported. Stationary PV storage (shukla2015electrochemical p. 894), backup power for railway vehicles and off-grid systems (abarro2023nickeliron p. 2), grid peak shaving and frequency regulation tests (shamim2024feni, abstract and Sections 2-3). No change.
- NiZn [TOOLS, UPS, CE]: not verified. The opened sources (hossain2020comprehensive, shukla2015electrochemical) give chemistry and limitations but no application list. No change proposed without a source; treat as provisional.
- ZnAir [GRID, UPS]: aspirational. No commercial electrically rechargeable product (yadav2022zincair abstract; durmus2020side p. 17). yadav2022zincair p. 1 names electric automobiles and grid energy storage as target uses. UPS is unsupported. Proposed change: GRID only, marked as a target application.
- NaS [GRID, UPS]: supported. Grid peak shaving and load leveling (fan2020grid p. 98); load levelling, peak shaving, renewable integration and emergency power (hossain2020comprehensive p. 34). No change.
- NaIon [EV, GRID]: supported (durmus2020side p. 6: a 30 kW/100 kWh stationary plant and a small vehicle; machin2026sodium p. 23: stationary storage and light mobility). Proposed addition: TOOLS (machin2026sodium p. 23 names power tools among the power-oriented uses).
- VRFB [GRID, UPS]: supported. Grid storage in all flow-battery sources; backup power in critical applications such as hospitals (puleston2022vanadium p. 3); UPS listed among flow-battery applications (olabi2023redox, application table pp. 3-4). No change.
- ZnBr [GRID, UPS]: GRID supported (hossain2020comprehensive p. 50, grid-scale storage). UPS rests on the generic flow-battery statement in puleston2022vanadium p. 3. No change.
- LTO [EV, GRID, UPS]: supported. UPS and EV powertrains (Mitsubishi i-MiEV, Honda Fit EV) in hossain2020comprehensive Table 8, p. 32; LTO cell listed among commercial cells used in stationary storage (hesse2017grid Table 3, p. 6). No change.
- LMFP [EV, GRID]: EV is supported indirectly. nekahi2026lmfp (pp. 1-2) presents LMFP as the higher-energy successor of LFP, which is widely used in EVs; jung2025lmfp (p. 6) notes that olivine cathodes fall short of long-range EV requirements. GRID is not stated for LMFP in any opened source and rests on the analogy with LFP. Keep both as provisional.
- NMC811 [EV, TOOLS]: EV supported (hasselwander2023techno p. 3: the latest BEVs already use NMC-811). TOOLS is not supported by any opened source. Proposed change: EV only, unless a source for tools is added.
- SiAnode [CE, EV]: supported (saidi2025silicon abstract and Section 4.1.1, p. 15: consumer electronics and mobile devices; p. 15: EVs, Tesla cells with 5% Si). No change.
- LiS [EV, CE]: EV supported as a target (meeks2026lithium p. 2: EVs, aircraft, drones, grid storage; p. 5 on EV range). CE is not named; the near-term markets named are drones and aviation (meeks2026lithium p. 28, Sion cells; p. 25, Oxis for aviation and Sion for EVs). Proposed change: drop CE (EV only, optionally GRID per meeks2026lithium p. 2).
- SSB [EV, CE]: EV supported (hernandha2025solid pp. 26-27: VW/QuantumScape, Mercedes road trials with Factorial cells). CE is not stated for solid-state Li-metal cells in the opened sources. liu2026scaleup discusses grid storage only as a future target (TRL 4-5). Proposed change: EV only, CE provisional.

## Gaps and limitations

- NiZn: no numeric cycle life from an openable peer-reviewed source. The CC BY review by Bello et al. (EcoMat 2024, doi 10.1002/eom2.12505) could not be downloaded (Wiley refused automated access; the NVA repository record has no file), so it is not cited.
- LMFP: no peer-reviewed end-of-life cycle count for commercial cells. Lab full cells (jung2025lmfp) and a 2030 expert estimate (hasselwander2023techno) are the only numbers. Industry figures (e.g., Gotion 4000 cycles) come from grey literature that cannot be verified against Crossref/OpenAlex, so they are excluded.
- Flow batteries: no opened source gives a full system-level specific energy including tanks, pumps and power electronics. The VRFB values (10-50 Wh/kg) are electrolyte- or stack-based, so true system values are lower. ZnBr values disagree (75-85 Wh/kg in fan2020grid vs. 30-80 Wh/kg in hossain2020comprehensive).
- LTO: the two Wh/kg sources (salgado2021trends, hossain2020comprehensive) report identical Battery University values and are not independent. The cycle-life evidence is independent (hesse2017grid data sheet).
- May et al. 2018 (may2018lead, already in references.bib) was not used for PbC: the publisher copy could not be fetched and the author copy at batteryinnovation.org returned HTTP 403.
- Emerging chemistries (ZnAir, LiS, SSB) rest on laboratory, prototype or company-reported values plus 2030 projections. value_type separates them.
- Bibliography: 19 entries added (96 keys in total, no duplicate keys or DOIs). Every field was checked against Crossref and OpenAlex. Two deviations: (i) shukla2015electrochemical: Crossref lists one author, 'A.K. Shuklaa'; the entry follows the PDF (Shukla and Prem Kumar) and the PDF page range 891-902, which Crossref and OpenAlex do not give. (ii) aramendia2021vanadium: Crossref dates the online issue 2020-12-31; the entry uses 2021, the volume year that the article itself prints (Energies 2021, 14, 176). jung2025lmfp uses article number 500118 from the PDF; Crossref has no page or article number for it.
