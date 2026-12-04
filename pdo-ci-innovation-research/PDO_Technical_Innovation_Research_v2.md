# Breakthrough Technical CI Innovation for PDO (Research v2)

*Technical innovation research for PDO, focused on electrical, reliability, maintenance and production. December 2026.*

> **How v2 differs from v1.** The first report (`PDO_CI_Innovation_Research.md`) focused on safety and ways of working (Energy Lens, Clutter Busters, PitStop). As requested, v2 drops safety observation, culture and procedure-simplification topics entirely and repeats none of v1's ideas. The one related item, *Hoist Queue Optimiser*, is deliberately different from PitStop: PitStop made each move *faster*; this one decides *which well gets the hoist next*.

---

## 0. The answer in one page

**Flagship recommendation: "MILLISECOND BARRELS".** It is a programme to stop oil being lost to electrical disturbances that last less than a second.

**The insight.** PDO has an unusual combination:

- **It owns a utility-scale private power system.** Press coverage describes it as more than 28 generating units, more than 40 substations at 132 kV and about 4,000 km of lines.
- **That grid feeds a large fleet of electrically driven artificial-lift wells.** PDO managed about 850 ESPs in 2014, and around 1,600 wells sit in its ESP Well Management System (2018).

In a system like this, every lightning strike, dust flashover or self-clearing fault produces a voltage dip lasting a few hundred milliseconds. That dip can trip dozens of well drives at once. Each tripped well then loses hours of production while it is restarted, sometimes after a failed restart.

**The gap nobody owns.** The grid's event records live with **Power Systems**. The well-trip records live with **Production / Well & Reservoir Management**. The link between them, *barrels lost per electrical event*, sits between two departments and is very likely nobody's KPI. This needs internal confirmation.

**The innovation.** Join those two existing datasets and act on three levers:

1. **Prevent.** Anticipate failing feeders and equipment from relay waveform data before they fault. The technique is *Distribution Fault Anticipation* (DFA), developed by Texas A&M University and the Electric Power Research Institute (EPRI) for US utilities.
2. **Ride through.** Make well drives immune to short dips. The semiconductor industry did this with its SEMI F47 voltage-sag standard, and Boscan field in Venezuela did it with drive ride-through coordinated with line reclosers.
3. **Recover.** Restart wells in a smart, tiered sequence. In an SLB-reported case in Ecuador, 42 wells were restarted in **2.8 hours instead of the estimated 16.8**. In North Africa, an SLB-reported case recovered **about 90 hours of production time in 5 months**.

**Why it is the flagship:**

- **It uses data PDO already collects.** PDO's PREW system already retrieves relay records remotely, and the Well Management System already logs well trips.
- **An electrical technician can start it.** The pilot begins as a spreadsheet join.
- **The result is measured in barrels.** That is the language senior management responds to.
- **It is specific to PDO's situation.** Few operators combine a grid this size with this many ESPs, so no one sells an off-the-shelf answer.

**The other four of the Top 5:**

| # | Initiative | Type | One line |
|---|---|---|---|
| 2 | **Fault Code Navigator** | 1 → 2 | Aerospace-style code-indexed troubleshooting for drives, gensets and switchgear, built by mining PDO's own work-order history. |
| 3 | **Golden Settings** | 1 → 2 | Intel's "Copy Exactly!" applied to configuration: find the best settings among hundreds of identical drives, relays and controllers, copy them, and alarm on drift. |
| 4 | **Hoist Queue Optimiser** | 2 | Petrobras-style mathematical scheduling so PDO's hoists always go to the well where a day matters most. |
| 5 | **Repeat-Failure Killer** | 2 | Amazon's Correction-of-Error process combined with Toyota's *yokoten* (horizontal deployment): every significant failure produces a verified fix on every identical asset. |

Types follow your brief: **Type 1** is a smart technical improvement a small team can pilot; **Type 2** is transformational across sites; **Type 3** is a flagship breakthrough.

---

## 1. What PDO already does (so we don't reinvent it)

Before recommending anything I checked what PDO has made public. The ideas below are chosen to build on these, not duplicate them.

**Status key:**

- 🟢 **Confirmed:** published by PDO or credible press.
- 🟡 **May exist:** needs internal verification.
- 🔵 **Appears new:** no public evidence it exists at PDO, which does *not* prove it is absent.

| Area | Status | Public evidence | Implication |
|---|---|---|---|
| ESP surveillance | 🟢 | Automated Well Management System for ESP surveillance, with exception-based pattern recognition. PDO reports about 30% less ESP downtime from earlier detection, and about 50% of wells running in upthrust/downthrust brought back into range. ([Weatherford/SPE 2018](https://www.weatherford.com/documents/papers/2018/towards-a-fully-automated-well-management-system-for-esp-surveillance-and-optimization-in-pdo/), [2019](https://www.weatherford.com/documents/papers/2019/case-study-toward-digital-oil-field-how-the-esp-operation-is-changing-by-using-automatic-well-model/), [2017](https://weatherford.com/documents/papers/2017/successful-standardization-and-sustainable-well-management-system-for-esp-well-surveillance-optimi)) | "Build ESP surveillance" or "optimise ESP operating range" would add little. **But the WMS is a data source for Millisecond Barrels.** |
| Remote relay records | 🟢 | Press coverage (Oct 2026) describes **PREW**, a remote relay-records system: 555 electrical incidents and protection events, about half resolved remotely, and about 275 field dispatches avoided (2024 to mid-2026). I could only read a search excerpt of the [Oman Observer article](https://www.omanobserver.om/article/1197986/business/energy/pdo-remote-system-cuts-electrical-field-visits), not the full text, so treat these figures as unconfirmed. | PREW is used *after* faults. **Using the same data *before* faults (anticipation) and *against production* (deferment) is the new step.** |
| Grid scale | 🟢 | More than 28 generating units, more than 40 substations at 132 kV, about 4,000 km of lines (same article). PDO is also part of the planned 400 kV interconnection between Oman's main grid and the south and Duqm. ([Frontiers in Energy Research](https://www.frontiersin.org/articles/10.3389/fenrg.2021.724501/full)) | A utility-scale grid means utility-grade methods apply. |
| Spare parts 3D printing | 🟢 | Spare Parts 3D (SP3D) assessed 150,000 parts, built a decision tool for more than 60,000, and shortlisted 200 opportunities. ([Zawya](https://www.zawya.com/en/press-release/companies-news/spare-parts-3d-partners-with-pdo-h20yjnwr), [VoxelMatters](https://www.voxelmatters.com/omans-national-oil-company-partners-with-spare-parts-3d-sp3d.md)) | Additive manufacturing excluded as already covered. |
| AI / digital | 🟢 | ADAM GenAI assistant, agentic AI, Autonomous Production Programme, Digital Twin. ([Times of Oman](https://timesofoman.com/article/178397-pdo-unveils-ai-autonomous-production-initiatives-new-strategic-partnerships)) | "Buy an AI copilot" is excluded. **ADAM becomes the delivery channel for Fault Code Navigator.** |
| Wells fleet | 🟢 | 51 rigs, 49 hoists, more than 800 wells and more than 2,300 hoist workovers a year. ([SLB](https://www.slb.com/resource-library/case-study-with-navigation/di/enhancing-operational-efficiency-pdos)) | Scale for Hoist Queue Optimiser. |
| Engineering standards | 🟡 | PDO engineering spec SP-1103 lists dynamic supply limits (for example ±15% voltage at common buses). ([Scribd copy](https://es.scribd.com/document/339271871/SP-1103-Electrical-Engineering-Guidelines)) | **Check whether PDO specs already require VSD dip ride-through**, which is central to the flagship. |
| Root-cause analysis, failure reporting, hoist scheduling tools | 🟡 | Not found publicly. Very likely to exist in some form. | Verify before pitching #4 and #5. |

---

## 2. Longlist: 30 international innovations researched

Each entry records where the idea came from, what makes it innovative, the evidence, and its PDO status. "Vendor" means the figures are self-reported by the company that sells the product.

### A. Electrical and power-system innovations

| # | Innovation | Origin / implementer | What makes it innovative | Evidence | PDO status |
|---|---|---|---|---|---|
| 1 | **Distribution Fault Anticipation (DFA)** | Texas A&M University with EPRI; deployed at US utilities and cooperatives | High-fidelity substation current and voltage waveforms reveal *incipient* failures (failing clamps, arcing, cracked insulators, vegetation) **before** they become outages. | Incipient-failure signatures were documented on 60 instrumented feeders. A four-year Texas A&M study showed many fires can be prevented. Utilities report locating faults accurately. **No published count of outages prevented.** ([TEES](https://tees.tamu.edu/news/2020/03/a-crystal-ball-to-prevent-power-outages-and-wildfires.html), [EPRI 1016036](https://restservice.epri.com/publicdownload/000000000001016036/0/Product), [TAMU 2023 paper](https://wildfiremitigation.tees.tamus.edu/wp-content/uploads/2025/11/Effective_Use_of_Incipient_Failure_Detection.pdf)) | 🔵 PREW handles post-fault records. Anticipation appears new. |
| 2 | **SEMI F47 voltage-sag immunity** | Semiconductor industry (SEMI) | An *industry-wide equipment purchasing standard* making tools ride through sags (e.g. to 50% for 200 ms). It treats a power-quality problem as an equipment specification problem. | Widely adopted in fabs. SEMI's own 2025 task force notes three-phase sags still cause up to 20% of downtime incidents, so the standard is being revised. ([SEMI](https://www.semi.org/en/standards-watch-2025-dec/semi-voltage-sag-immunity-task-force-workshop-held-at-semicon-west), [PG&E bulletin](https://PGE.com/assets/pge/docs/contact-us/report-an-issue/Power_Quality_Bulletin_Issue3.pdf)) | 🟡 Check whether SP-1103 or the VSD specs cover dips. |
| 3 | **VSD ride-through plus recloser coordination** | Boscan field (Venezuela); KFUPM study | Coordinates drive stored energy (ultracapacitors / kinetic buffering) with line recloser timing so that most disturbances have no effect on production. | A prototype was built for PCP drives. ESPs are about 75% of that field's production. The production impact is described qualitatively. ([KFUPM project](https://faculty.kfupm.edu.sa/ee/ibrahimh/projects/P07.pdf), [ABB on PQ](https://library.e.abb.com/public/100692f9348347cfaa1e626c8becaf3f/9AKK108471A7607_en_A_Power-quality%20disturbances.pdf), [PG&E VFD sag mitigation](https://PGE.com/assets/pge/docs/contact-us/report-an-issue/VFDSag_Impact_Mitigation.pdf)) | 🔵 / 🟡 |
| 4 | **Smart tiered mass-restart after power events** | SLB remote-surveillance teams (Ecuador, North Africa); Schweitzer Engineering Laboratories (SEL) tiered restart schemes | Treats post-dip restart as an optimisation problem: who restarts first, when, and how fast to ramp up. | Ecuador: 42 wells restarted in **2.8 h vs 16.8 h**. North Africa: failed restarts had cost about 6 h each, and **about 90 h of production time** was recovered in 5 months (vendor). ([SLB Ecuador](https://slb.com/resource-library/case-study-with-navigation/al/lift-iq-reduces-restart-time-ecuador-cs), [SLB North Africa](https://www.slb.com/resource-library/case-study-with-navigation/al/plc-esp-north-africa-cs), [SEL](https://selinc.com/api/download/101192)) | 🟡 PDO may already restart remotely. Verify whether the sequence is optimised. |
| 5 | **Surface electrical signature analysis (ESA) for ESPs** | Various operators and vendors | High-frequency surface current and voltage used as a downhole sensor, with no new downhole hardware. | A 30-ESP pilot predicted one failure **12 days ahead**. A University of Oklahoma study found most ESP failures were electrical and that prediction degrades beyond about 3 days. ([JPT](https://jpt.spe.org/artificial-intelligence-can-reduce-esp-failures), [Pumps & Systems](https://pumpsandsystems.com/maximizing-esp-uptime-electrical-signature-analysis), [OU thesis](https://shareok.org/handle/11244/336890)) | 🟡 Overlaps with the WMS. An incremental gain only. |
| 6 | **Motor current signature analysis (MCSA) on surface motors** | Academia and industry (EPRI, MIT, Brunel) | Finds broken rotor bars and some mechanical faults from stator current. | Well proven for rotor bars on direct-on-line motors. **Weak on inverter-fed motors and for bearings.** Protection CTs and relays may lack the bandwidth. ([MIT reading](https://resenv.media.mit.edu/classarchive/MAS961/readings/InductionMotorsSignature.pdf), [Brunel](https://bura.brunel.ac.uk/bitstream/2438/18232/1/FullText.pdf)) | 🟡 An honest limitation for VSD-fed loads. |
| 7 | **Acoustic imaging for partial discharge and corona** | Utilities (e.g. Counties Energy, NZ); peer-reviewed studies | A 124-microphone camera "sees" discharge at up to about 120 m, in daylight, live. | Caught a discharge that a thermal camera missed, caused by **dust-covered bushings**, a very relevant failure mode in a desert. Peer-reviewed work confirms early corona detection, with less accuracy than PD instruments. Savings figures are vendor. ([Fluke](https://www.fluke.com/en-us/learn/blog/leak-detection/pd-detection), [PMC9570823](https://pmc.ncbi.nlm.nih.gov/articles/PMC9570823), [FLIR](https://www.flir.com/discover/instruments/acoustic-imaging/quickly-locate-partial-discharge-pd-with-acoustic-imaging/)) | 🟡 PDO may use it. Verify. |
| 8 | **Battery as spinning reserve** | Woodside (Goodwyn A); Roy Hill mine; ABB, Hitachi Energy | A 1 MW / 1 MWh battery replaces the N+1 spinning turbine, so the remaining turbines run at efficient load. | Goodwyn A: three turbines run optimally instead of four sub-optimally (expected, not audited). Roy Hill reported payback under 5 years. ([APPEA paper](https://publish.csiro.au/AJ/AJ17059), [OE Digital](https://www.oedigital.com/news/513102-energy-storage-on-o-g-platforms-a-safety-boost-too), [Hitachi Energy](https://www.hitachienergy.com/news-and-events/features/2022/09/deploying-battery-energy-storage-systems-in-mining)) | 🟡 Depends on PDO's reserve policy and its interconnection with the national grid. |
| 9 | **Grid-powered drilling rigs** | Nabors PowerTAP; Hess (Bakken); Diamondback | Rigs take grid power instead of diesel generators. | About 20 t CO₂ saved per rig per day. Hess projects about 70% lower energy costs (a projection). ([World Oil](https://worldoil.com/magazine/2023/october-2023/special-focus-advances-in-drilling/rig-electrification-drives-down-emissions-bolsters-efficiency-while-improving-onshore-drilling-economics/), [JPT](https://jpt.spe.org/nabors-inks-multimillion-dollar-agreement-on-mobile-low-carbon-power-for-its-rigs)) | 🟡 Verify the PDO rig power strategy. |
| 10 | **Power-quality "dip fingerprinting"** | Utilities, EPRI power-quality monitoring | Classifies each dip by cause (lightning, fault, motor start) from its waveform shape. | Mature at utilities. Folded into #1 and #3 for PDO. | 🔵 |

### B. Maintenance and reliability innovations

| # | Innovation | Origin / implementer | What makes it innovative | Evidence | PDO status |
|---|---|---|---|---|---|
| 11 | **Fault Isolation Manual (FIM): code-indexed troubleshooting** | Boeing and Airbus civil aviation; US Air Force | Every fault code maps to a step-by-step isolation procedure, so technicians don't start from scratch. | 30–50% of troubleshooting attempts fail to resolve the problem (NATO/NRC). An F-15 FIM isolated faults correctly 77.7% of the time. Boeing ReliablePlane: 737 flap-lockout cause found in **about 20 min vs a full shift** (vendor). ([NATO STO](https://www.sto.nato.int/publications/STO%20Meeting%20Proceedings/RTO-MP-AVT-144/MP-AVT-144-19.pdf), [Boeing](https://services.boeing.com/maintenance-engineering/maintenance-optimization/reliable-plane)) | 🔵 |
| 12 | **No Fault Found (NFF) management** | Aerospace and defence (RAF, Cranfield University) | Tracks parts removed that test healthy, a hidden cost of "swap until it works". | NFF is estimated to cost the US DoD more than $2bn a year. 47% of aerospace organisations surveyed did not collect NFF data. Computers and multi-input control units are the most NFF-prone. ([Cranfield](https://insights.cranfield.ac.uk/blog/what-are-the-safety-implications-of-no-fault-found), [Aviation Today](https://aviationtoday.com/2005/08/01/special-report-avoiding-nff), [Erkoyuncu et al.](https://openaccess.city.ac.uk/id/eprint/22201/1/1-s2.0-S0925527315005381-main.pdf)) | 🔵 Relevant to VSD cards, relays and PLC cards. |
| 13 | **Technical Language Processing of work orders** | NIST (Nestor tool) | Turns decades of free-text technician notes into structured problem / solution / item data. | An open-source method validated in NIST research, used for problem identification, duration prediction and skill assessment. ([NIST J. Res. 2019](https://nvlpubs.nist.gov/nistpubs/jres/124/jres.124.029.pdf), [NIST KPI paper](https://www.nist.gov/publications/discovering-critical-kpi-factors-natural-language-maintenance-work-orders)) | 🔵 |
| 14 | **Correction of Error (COE)** | Amazon / AWS | A blameless, structured post-mortem ending in *mechanisms* and new "readiness checks", not just actions. | It is a standard Amazon/AWS mechanism. Published outcome metrics are rare. ([AWS Well-Architected](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_testing_resiliency_rca_resiliency.html), [AWS blog](https://aws.amazon.com/blogs/mt/why-you-should-develop-a-correction-of-error-coe)) | 🟡 PDO certainly does root-cause analysis. The readiness-check loop may be new. |
| 15 | **Yokoten (horizontal deployment)** | Toyota | Every countermeasure is deliberately copied to *all* similar processes, with owners and verification. | Known pitfalls: lessons stored but not deployed, and "communication ≠ adoption". 58% of people in non-Toyota organisations studied said they could not retrieve lessons at the right time (GAO / Szulanski, via secondary source). ([LEI](https://www.lean.org/the-lean-post/articles/yokoten-capturing-and-sharing-best-practices/), [Gemba Academy](https://blog.gembaacademy.com/?p=11688)) | 🟡 |
| 16 | **Copy Exactly!** | Intel | Replicate *everything* exactly (equipment, settings, procedures), allowing change only through a controlled process. | Intel reports that its post-transfer yield drop (the "Intel U") was largely eliminated (self-reported). ([Intel Technology Journal 1998](https://www.intel.com:443/content/dam/www/public/us/en/documents/research/1998-vol02-iss-4-intel-technology-journal.pdf), [Wikipedia](https://en.wikipedia.org/wiki/Copy_Exactly!)) | 🔵 As a *configuration* discipline for drives and relays. |
| 17 | **Outcome-based contracts (Power-by-the-Hour)** | Rolls-Royce TotalCare | The supplier is paid per hour of performance, so its incentive becomes reliability. | Wharton study: reliability **25–40% higher** under performance-based contracts vs time-and-materials. ([Guajardo & Cohen, Wharton](https://faculty.wharton.upenn.edu/wp-content/uploads/2012/01/PBC-Reliability-Empirical-final-jg-sk-mc.pdf), [Rolls-Royce](https://www.rolls-royce.com/media/our-stories/discover/2017/totalcare.aspx)) | 🟡 PDO ESP contracts may already include run-life terms. |
| 18 | **Rotable spares pooling between operators** | Airlines (Lufthansa Technik, AFI KLM, Boeing pools) | Competitors share a pool of expensive, slow-moving spares. | Kilpi & Vepsäläinen (2004) show savings from balanced pooling. A typical airline holds hundreds of millions of dollars in rotables. ([J. Air Transport Mgmt](https://ideas.repec.org/a/eee/jaitra/v10y2004i2p137-146.html), [FlightGlobal](https://flightglobal.com/spare-parts-cash-on-the-shelf/89864.article)) | 🔵 Between operators in Oman. |
| 19 | **Workover-rig scheduling optimisation** | Petrobras with PUC-Rio and UFRJ | A mathematical model sends rigs to the wells with the highest loss rate, accounting for travel and duration. | Variable neighbourhood search (VNS) on 8 real Petrobras problems: savings above project expectations, adopted as an operational tool. A 2023 data-driven model gives schedules more often feasible and cheaper than the company's method. ([Optimization Online](https://optimization-online.org/2003/10/751/), [Aalto / C&CE 2023](https://acris.aalto.fi/ws/portalfiles/portal/98106004/A_data_driven_optimization_model_for_the_workover_rig_scheduling_problem.pdf), [SciELO](https://scielo.br/j/pope/a/xBqQvKX769th63v7gvM79Bp/?lang=en)) | 🟡 Verify PDO's hoist scheduling tool. |
| 20 | **Industrial GenAI maintenance copilot** | Siemens with Schaeffler | Conversational access to manuals and machine data on the shop floor. | Siemens pilots: about 25% less reactive maintenance time (vendor). ([Siemens](https://press.siemens.com/global/en/pressrelease/siemens-expands-industrial-copilot-new-generative-ai-powered-maintenance-offering)) | 🟢 PDO has ADAM. Not recommended as a purchase. |
| 21 | **Predictive-maintenance platforms** | Siemens Senseye, GE, AVEVA | ML on machine data. | Senseye claims 40% lower maintenance cost (vendor). ([Siemens](https://press.siemens.com/global/en/pressrelease/siemens-expands-industrial-copilot-new-generative-ai-powered-maintenance-offering)) | 🟢 / 🟡 Excluded: buying technology, overlaps the Digital Twin. |
| 22 | **ESP thrust-envelope management** | SLB (Permian) | Keeps pumps out of down-thrust. | 31% run-life improvement in about 40 Spraberry wells (vendor). ([SLB SPE-201761](https://www.slb.com/resource-library/technical-paper/al/spe-201761)) | 🟢 PDO already does this. Excluded. |
| 23 | **Additive-manufactured spares** | Siemens Energy, Shell, ADNOC | Print obsolete parts on demand. | — | 🟢 PDO with SP3D. Excluded. |

### C. Production, data and unexpected innovations

| # | Innovation | Origin / implementer | What makes it innovative | Evidence | PDO status |
|---|---|---|---|---|---|
| 24 | **ML classification of dynamometer cards** | Chinese oilfields, US operators | Auto-diagnoses rod-pump condition (more than 20 card types). | Field studies are effective, but published large-scale accuracy is thin. ([Frontiers 2022](https://www.frontiersin.org/articles/10.3389/feart.2022.852633), [PMC8271678](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8271678/)) | 🟡 Depends on PDO's beam-pump population. |
| 25 | **Digital field worker / 3D twin** | Equinor (Echo) | — | Covered in v1. | 🟢 Excluded. |
| 26 | **Error budgets** (Google Site Reliability Engineering) | Google | Teams get an explicit allowance of unreliability; overspending it freezes new change. | Strong in software. **No evidence in physical-asset maintenance**, so listed as an idea only. | 🔵 Not shortlisted (no evidence). |
| 27 | **Remote-surveillance "restart desk"** | SLB, Weatherford service models | One central team restarts and stabilises all wells after events. | See #4. | 🟡 Folded into the flagship. |
| 28 | **Equipment "fleet learning" (Tesla model)** | Tesla | Every car's data improves the whole fleet's software. | Concept is strong; Tesla publishes little on maintenance. Adapted in Golden Settings. | 🔵 |
| 29 | **Dust-mitigation coatings for insulators (RTV silicone)** | Utilities in desert and coastal regions | Reduces pollution flashover. | Mature utility practice. Listed as a *countermeasure* within the flagship. | 🟡 |
| 30 | **Configuration / settings management database for protection relays** | US utilities (NERC-driven), SEL tools | One source of truth for relay settings. | Mature at utilities. Extended to drives in Golden Settings. | 🟡 |

---

## 3. Shortlist: the 12 strongest, ranked

Each idea is scored 1–10 on eight criteria (maximum 80):

- **Orig.** = originality
- **Impact** = business impact
- **Tech** = technical innovation
- **Feas.** = feasibility in PDO
- **Scale** = scalability
- **Fin.** = financial benefit
- **Long** = long-term value
- **Diff.** = difference from current PDO practice

| Rank | Initiative | Built from | Type | Orig. | Impact | Tech | Feas. | Scale | Fin. | Long | Diff. | **Total** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **1** | **Millisecond Barrels** | #1, #2, #3, #4, #10, #29 | 3 | 9 | 9 | 9 | 7 | 9 | 9 | 9 | 9 | **70** |
| **2** | **Fault Code Navigator** | #11, #12, #13 | 1→2 | 8 | 8 | 7 | 9 | 9 | 7 | 9 | 8 | **65** |
| **3** | **Golden Settings** | #16, #28, #30 | 1→2 | 9 | 7 | 7 | 9 | 9 | 6 | 8 | 9 | **64** |
| **4** | **Hoist Queue Optimiser** | #19 | 2 | 8 | 9 | 8 | 7 | 7 | 9 | 8 | 7 | **63** |
| **5** | **Repeat-Failure Killer** | #14, #15, #12 | 2 | 7 | 8 | 6 | 9 | 9 | 8 | 9 | 7 | **63** |
| 6 | Battery spinning reserve | #8 | 3 | 7 | 8 | 8 | 6 | 6 | 8 | 8 | 7 | 58 |
| 7 | Run-life outcome contracts | #17 | 2 | 8 | 8 | 4 | 5 | 7 | 8 | 8 | 7 | 55 |
| 8 | Surface ESA for ESPs | #5 | 2 | 7 | 7 | 8 | 6 | 8 | 7 | 7 | 5 | 55 |
| 9 | Acoustic-imaging patrols | #7 | 1 | 6 | 6 | 6 | 9 | 8 | 6 | 6 | 6 | 53 |
| 10 | Oman inter-operator rotable pool | #18 | 3 | 9 | 6 | 3 | 4 | 7 | 7 | 7 | 9 | 52 |
| 11 | ML dynacard diagnosis | #24 | 1 | 5 | 6 | 7 | 7 | 7 | 6 | 6 | 4 | 48 |
| 12 | Grid-powered rigs | #9 | 2 | 6 | 7 | 5 | 4 | 6 | 7 | 7 | 5 | 47 |

**Why the top 5 beat the rest:**

1. **None of them is a purchase.** Each makes better use of data, people or assets PDO already has.
2. **Each fills a gap between existing PDO systems.** Power Systems ↔ Production; work orders ↔ technicians; identical assets ↔ each other; hoists ↔ deferment; failures ↔ the rest of the fleet.
3. **Each can start with a small team and a laptop**, then scale.

Ranks 6–12 are still valuable. The battery spinning reserve and the Oman rotable pool are both good Type 3 ideas, but both depend on decisions far outside a CI team's reach.

---

## 4. The Top 5 in detail

### 4.1 ⭐ MILLISECOND BARRELS: turning grid disturbances into recovered production (Type 3, flagship)

**Concept, simply.** A lightning strike 60 km away causes a 150-millisecond voltage dip. Forty well drives see their DC bus sag, trip on undervoltage, and stop. The grid recovers in less than a second. The wells take hours, and a few fail to restart at all. Millisecond Barrels measures this loss, prevents the disturbances that can be prevented, makes the wells ride through the ones that can't, and restarts the rest intelligently.

**The problem it solves.**

- **The loss is invisible on current reports.** Deferment from power events is usually booked as "power trip" across many wells, so it never appears as one large, ownable number.
- **Drives are naturally fragile to dips.** A brief sag lowers the DC-link voltage and triggers an undervoltage or overcurrent trip. Sags as small as 20% lasting 12 cycles can trip an adjustable-speed drive. ([KFUPM](https://faculty.kfupm.edu.sa/ee/ibrahimh/projects/P07.pdf)) ABB notes that the real cause of most production stoppages is often a momentary sag, not an outage. ([ABB](https://library.e.abb.com/public/100692f9348347cfaa1e626c8becaf3f/9AKK108471A7607_en_A_Power-quality%20disturbances.pdf))
- **Desert overhead lines are exposed.** They face lightning, dust and salt contamination on insulators and bushings, and wildlife. Many of the resulting faults are self-clearing, so they cause dips rather than outages and the network looks "fine" while production suffers.
- **Restart is the hidden multiplier.** Each ESP restart has constraints (backspin, motor cool-down, fluid fall-back) and a risk of a failed start. In one SLB-reported case, each failed restart cost about 6 hours. ([SLB](https://www.slb.com/resource-library/case-study-with-navigation/al/plc-esp-north-africa-cs))

**International evidence.**

| Lever | Case | Result |
|---|---|---|
| Prevent | Texas A&M / EPRI Distribution Fault Anticipation | Incipient-failure signatures documented on 60 feeders; utilities use it to find failing equipment before it fails. **No published count of outages prevented.** ([TEES](https://tees.tamu.edu/news/2020/03/a-crystal-ball-to-prevent-power-outages-and-wildfires.html), [EPRI](https://restservice.epri.com/publicdownload/000000000001016036/0/Product)) |
| Ride through | SEMI F47, semiconductor fabs | An industry-wide sag-immunity equipment standard; still being improved (three-phase sags cause up to 20% of remaining downtime). ([SEMI](https://www.semi.org/en/standards-watch-2025-dec/semi-voltage-sag-immunity-task-force-workshop-held-at-semicon-west)) |
| Ride through | Boscan field, Venezuela | VSD ride-through coordinated with reclosers so "most disturbances would have no effect on production" (prototype, qualitative). ([KFUPM](https://faculty.kfupm.edu.sa/ee/ibrahimh/projects/P07.pdf)) |
| Recover | SLB Ecuador | 42 wells restarted in **2.8 h vs 16.8 h** (vendor). ([SLB](https://slb.com/resource-library/case-study-with-navigation/al/lift-iq-reduces-restart-time-ecuador-cs)) |
| Recover | SLB North Africa | **About 90 h of production time recovered in 5 months** via restart rules and gradual ramp-up (vendor). ([SLB](https://www.slb.com/resource-library/case-study-with-navigation/al/plc-esp-north-africa-cs)) |
| Recover | SEL tiered motor restart | Tiered restart timers for motor groups based on process need and system capacity. ([SEL](https://selinc.com/api/download/101192)) |

*Honest assessment.* Each lever is proven separately. I found **no public case of an operator combining all three, tied to a production-deferment ledger.** That combination is the innovation, and it is also why there are no published end-to-end results.

**How it would work in PDO.**

1. **The Ledger (core innovation, nearly zero cost).**
   - Time-align three datasets: (a) PREW / relay event and disturbance records with timestamps, (b) SCADA well-trip alarms, (c) Well Management System production rates and restart times.
   - Output, per electrical event: *wells tripped, hours down, barrels deferred, failed restarts.*
   - Roll up monthly: **barrels per feeder, per substation, per cause** (lightning, dust flashover, equipment, protection mis-operation).
   - This creates a ranking that does not exist today: *which 10 feeders cost PDO the most oil.*
2. **Prevent: "Grid Whisper".**
   - Use relay disturbance records already retrieved by PREW to flag *precursor* patterns, DFA-style: repeated self-clearing faults, reclose operations, growing fault-current signatures on the same feeder or phase.
   - Rank feeders by risk multiplied by barrels-at-stake from the Ledger. Send targeted acoustic-camera and thermal patrols (#7) to the top-risk sections.
   - Apply countermeasures: insulator washing, RTV coating (#29), clamp replacement, wildlife guards, protection setting review.
3. **Ride through: "Dip-Proof Wells".**
   - Build a *PDO dip profile* from the PREW records: typical depth and duration of real dips.
   - Audit VSD ride-through settings against it: undervoltage trip level, kinetic buffering, flying restart, auto-restart permissives. These are often **parameter changes, not hardware.**
   - Bench-test with a rented sag generator on a spare drive.
   - Long term, write a *PDO "F47" clause* into VSD purchasing specifications.
4. **Recover: "Smart Restart".**
   - A tiered restart plan ranked by well value and restart risk, with auto-restart where safe and SEL-style staggered timers to protect generators from inrush.
   - A "restart desk" playbook for large events. Track failed restarts as a KPI.

**Realistic pilot.**

| Step | Duration | What | Resources |
|---|---|---|---|
| 0. Verify | 2 weeks | Confirm with Power Systems and Production what exists: dip studies, VSD ride-through specs, restart procedures, any existing deferment-by-cause reporting. | Sponsor meeting |
| 1. Ledger pilot | 6–8 weeks | One production area: one 132/33 kV substation and its feeders. 12 months of PREW events + SCADA trips + WMS rates. Excel/Python join. Produce the first **"barrels per electrical event"** chart. | 1 electrical technician + 1 production engineer (part-time) + data access |
| 2. Quick wins | Month 3–6 | Review ride-through parameters on that area's drive population. Run a restart-sequence trial on the next events. Patrol the top 3 feeders by barrels-at-stake. | Drive vendor support, acoustic camera (rent or borrow), sag-generator rental |
| 3. Measure | Month 6–9 | Compare against baseline: wells tripped per dip, hours to 90% recovery, failed restarts. | Same team |
| 4. Scale | Year 2 | Automate the Ledger (Power BI or the PDO data platform). Roll out to all areas. Add the anticipation analytics. Update VSD specs. | Data engineer, Power Systems ownership |
| 5. Embed | Year 3 | "Barrels lost to power disturbances" becomes a joint Power Systems / Production KPI. | Management |

**Resources and complexity.**

- **Pilot:** low. People time, data access, a few rented instruments.
- **Scale-up:** medium. Data integration, possibly hardware ride-through (ultracapacitor modules or DC-bus support) for the highest-value wells.
- **Technical challenges, stated honestly:**
  1. **Time synchronisation** between relay records and SCADA (relay clocks must be GPS-synced, or matching windows must be tolerant).
  2. **Mixed drive fleets** from different vendors and firmware versions, each with different ride-through capabilities.
  3. **ESP physics** (backspin, gas, downhole protection). Some trips *should* happen, and ride-through must never defeat motor protection.
  4. **Ownership boundaries** between Power Systems, Production and Well Engineering.
  5. **Incipient-fault detection needs adequate sampling** in relay disturbance records. Some older relays may not capture enough.

**KPIs.**

- Barrels deferred per electrical event; total per month by cause.
- % of artificial-lift wells tripped per dip of a given depth and duration (the "immunity rate").
- Time to restore 90% of pre-event production.
- Failed-restart rate per event.
- Repeat-fault feeders, and incipient alerts confirmed by patrol.
- Field dispatches avoided (continuing PREW's KPI).

**Financial and operational benefits (illustrative; replace with Ledger data).** A single dip that trips 40 wells averaging 150 bbl/d for 6 hours defers about **1,500 bbl**. At 50 such events a year, that is **75,000 bbl/yr in one area**. Halving the trips (ride-through) and halving restart time would recover a large share. **These numbers are hypothetical.** Producing the real number is the first deliverable of the pilot, and it alone justifies the pilot.

Secondary benefits:

- **Fewer ESP starts, so longer run life.** Every start stresses motor insulation and the cable.
- **Fewer generator trips from restart inrush.**
- **Fewer emergency dispatches.**

**How it expands across PDO.**

- **Area by area** across all production areas.
- **Into other loads:** gas compression, water injection pumps, utilities.
- **Into contracts:** VSD purchasing standards.
- **Into planning:** new well-pad electrical design ("dip-immune by design").
- **Beyond PDO:** a potential Oman-wide practice with OETC and other operators.

---

### 4.2 FAULT CODE NAVIGATOR: from "hours of troubleshooting" to "minutes" (Type 1 → 2)

**Concept, simply.** When an aircraft shows a fault code, the technician opens the Fault Isolation Manual at that code and follows the most likely checks in order. Fault Code Navigator builds the same thing for PDO's own equipment. **The content is mined from PDO's own work-order history**, not written from scratch: "on drives of model X, fault code F0002 was fixed 46% of the time by Y, 22% by Z…".

**The problem it solves.**

- **Troubleshooting is unstructured.** Skill varies by technician; 30–50% of troubleshooting attempts fail to resolve the problem (aerospace data, [NATO STO](https://www.sto.nato.int/publications/STO%20Meeting%20Proceedings/RTO-MP-AVT-144/MP-AVT-144-19.pdf)).
- **Parts get swapped until the fault clears.** This creates **No Fault Found** returns: drive control cards, relays and PLC I/O cards that test healthy. NFF is a recognised multi-billion-dollar problem in aerospace ([Cranfield](https://insights.cranfield.ac.uk/blog/what-are-the-safety-implications-of-no-fault-found)).
- **The knowledge is trapped.** It sits in free-text work orders and in the heads of senior technicians.

**International evidence.**

- **Aerospace FIMs:**
  - An F-15 FIM isolated faults correctly **77.7%** of the time.
  - Boeing reports 737 flap-lockout diagnosis in **about 20 minutes vs a full shift** (vendor). ([Boeing ReliablePlane](https://services.boeing.com/maintenance-engineering/maintenance-optimization/reliable-plane))
- **NIST Technical Language Processing (Nestor):** a validated, open-source method for structuring free-text work orders into *problem / solution / item*. ([NIST](https://nvlpubs.nist.gov/nistpubs/jres/124/jres.124.029.pdf))
- **Siemens Industrial Copilot:** about 25% less reactive maintenance time in pilots (vendor; it shows the value of guided diagnosis, not a purchase recommendation). ([Siemens](https://press.siemens.com/global/en/pressrelease/siemens-expands-industrial-copilot-new-generative-ai-powered-maintenance-offering))

**How it would work in PDO.**

1. **Pick one equipment family** where an electrical technician lives every day: for example the ESP surface VSD fleet, gas-engine generator controllers, or MV motor protection relays.
2. **Extract** 5–10 years of work orders for that family: fault code, free text, parts used, labour hours, repeat visits.
3. **Structure** them, NIST-style, into a *fault code → confirmed cause → fix → parts → time* table. ADAM (PDO's GenAI assistant) can help tag text, with a human reviewing.
4. **Publish one "Navigator page" per fault code.** It lists the top causes in order of probability, the quickest discriminating check first, typical time, the parts *not* to swap blindly (NFF list), and the OEM manual reference.
5. **Deliver it** on mobile, as a QR code on the equipment panel, and through ADAM.
6. **Close the loop.** Each new work order records which Navigator step fixed it, so the probabilities update. The tool learns.
7. **NFF tracking.** Parts returned to the workshop and found healthy are flagged back to the code page.

**Pilot.**

- **Duration:** 3–4 months.
- **Scope:** one equipment family in one area. Build Navigator pages for the top 20 fault codes, which typically cover the majority of callouts (Pareto). Train 10 technicians, then compare mean time to repair (MTTR) and repeat visits against the previous year.
- **Team:** 1 senior electrical technician (content owner), 1 data / CMMS analyst, a reliability engineer reviewer.
- **Complexity:** low to medium. The main effort is data cleaning.

**KPIs.**

- Mean time to diagnose and MTTR per fault code.
- First-time-fix rate; repeat callouts within 30 days.
- NFF rate on returned electronic cards and relays; spares consumption per callout.
- Navigator usage, and the % of work orders recording the step that fixed the fault.

**Benefits.**

- **Faster repairs, so less downtime.**
- **Fewer unnecessary card swaps**, which directly saves spares cost on expensive electronics.
- **Junior technicians reach senior-level diagnosis faster.**
- **Senior knowledge is preserved** in a usable form (a far stronger version of v1's knowledge idea, because it is generated from data rather than interviews).

**Expansion.** Family by family: VSDs → generators → switchgear → instrumentation → rotating equipment. Eventually a "PDO Fault Isolation Library" that becomes part of OEM contract requirements, with OEMs required to contribute their fault trees.

---

### 4.3 GOLDEN SETTINGS: "Copy Exactly!" for configuration (Type 1 → 2)

**Concept, simply.** PDO operates hundreds of nominally identical drives, relays and controllers. Over the years each one's **parameters drift**:

- different trip thresholds,
- different restart delays,
- different ramp rates,
- different protection settings,

changed during commissioning, troubleshooting or by a vendor visit. Some of these settings perform much better than others, and nobody knows which. Golden Settings does three things:

1. **Extracts** the settings of a whole fleet.
2. **Correlates** setting variants with outcomes (trips, failures, run life).
3. **Defines** a best-practice "golden" configuration, copies it everywhere, and alarms on any drift.

**The problem it solves.** *Configuration* is an invisible cause of reliability differences between identical assets. It costs nothing to fix once found, but nobody looks systematically.

**International evidence.**

- **Intel "Copy Exactly!":** Intel replicates process equipment and settings exactly between fabs. It reports that the yield drop after each technology transfer was largely eliminated (self-reported). ([Intel Technology Journal](https://www.intel.com:443/content/dam/www/public/us/en/documents/research/1998-vol02-iss-4-intel-technology-journal.pdf))
- **Utilities:** many US utilities keep relay-settings management databases as standard practice. That is the precedent for treating settings as managed assets.
- **Tesla's fleet model:** one fleet, continuously improved configuration, deployed to all units.
- *Honest assessment:* I found **no published oilfield case** of fleet-wide setting-versus-outcome correlation. The method is borrowed; PDO would be pioneering its application.

**How it would work in PDO.**

1. Choose a fleet: for example 200 ESP surface drives of the same model.
2. Export the parameter files (most drives allow bulk upload via software or SCADA).
3. Build a matrix: assets × parameters. Find the parameters that **vary** when they shouldn't.
4. Join with outcomes from the WMS and CMMS: trips per year, failed restarts, run life.
5. A reliability engineer and the drive OEM agree a golden set for each well category.
6. Deploy it via managed change. Re-export quarterly. **The drift report becomes routine.**
7. **Synergy:** the ride-through and restart parameters from Millisecond Barrels are the first golden settings.

**Pilot.**

- **Duration:** 2–3 months for one fleet.
- **Team:** 1 electrical technician + 1 reliability engineer + OEM support.
- **Complexity:** low. The main barrier is access to parameter files across vendors.

**KPIs.**

- Number of distinct parameter variants per fleet (should fall).
- Trips per drive-year and failed restarts, golden vs non-golden.
- Drift findings per quarter; time to correct.

**Benefits.**

- **Fewer nuisance trips and failures** at almost zero cost.
- **Faster commissioning**: settings are pre-defined.
- **Resilience to cyber or tampering:** unauthorised changes become visible.

**Expansion.** Drives → protection relays → generator controllers → PLC and control-loop tuning → gas-turbine control settings. Eventually: a "golden settings" library as part of PDO standards.

---

### 4.4 HOIST QUEUE OPTIMISER: recovering production from hoists PDO already has (Type 2)

**Concept, simply.** PDO's 49 hoists perform more than 2,300 workovers a year. When an ESP fails, the well waits in a queue, losing oil every day. **Which well gets the next hoist** is a mathematical problem with a big payoff: well loss rates, travel time, job duration, crew and equipment availability. Petrobras has studied this problem for over 20 years.

**The problem it solves.** Manual or rule-based queues tend to favour proximity, first-come-first-served, or the loudest asset team, rather than **maximum barrels restored per hoist-day**.

**International evidence.**

- **Petrobras / Potiguar field:** a variable neighbourhood search heuristic on eight real problems reduced losses. Projected annual savings were "larger than expected when the project was contracted", and the tool was adopted for operational scheduling. ([Optimization Online](https://optimization-online.org/2003/10/751/))
- **2023 data-driven model (Petrobras-supported):** predicts each job's duration with ML and then optimises the schedule. Its schedules were more often feasible and cheaper than the company's method. ([Aalto / Computers & Chemical Engineering](https://acris.aalto.fi/ws/portalfiles/portal/98106004/A_data_driven_optimization_model_for_the_workover_rig_scheduling_problem.pdf), [PUC-Rio thesis](https://www.maxwell.vrac.puc-rio.br/61875/61875.PDF))
- *Honest assessment:* the evidence is academic plus one operator. I found no published percentage gain, and PDO may already have a scheduling tool (🟡).

**How it would work in PDO.**

1. Data: the list of wells waiting for a hoist, each with its deferred rate (from the WMS), location, job type and estimated duration. Plus hoist positions and capabilities.
2. Model: start simple (rank by *barrels per day ÷ estimated job days*, plus travel penalty). Then, if justified, a mixed-integer linear programming (MILP) or heuristic optimiser as in the Petrobras research.
3. **Shadow mode first.** Each week, compare the optimiser's sequence with the actual sequence and compute the barrels difference.
4. If the gap is significant, move to decision support for the hoist planners.

**Pilot.**

- **Duration:** 3 months in shadow mode, one area / hoist group.
- **Team:** 1 production engineer, 1 data scientist or operations-research graduate (Sultan Qaboos University is a possible partner), and the hoist planners.
- **Complexity:** medium. Duration prediction quality is the key technical challenge.

**KPIs.**

- Average and weighted (by bbl/d) days waiting for a hoist.
- Barrels deferred while waiting for a hoist, per month.
- Hoist utilisation and non-productive move time; forecast vs actual job duration.

**Benefits (illustrative, verify).** If 1,000 of the 2,300 jobs a year are production-restoring and wait-time for high-rate wells falls by one day at an average of 100 bbl/d, that is about **100,000 bbl/yr recovered, using the same hoists.**

**Expansion.** All hoist groups → drilling rig sequencing → wireline and coiled-tubing unit scheduling → integration with Millisecond Barrels: wells that failed to restart after a power event join the queue automatically.

---

### 4.5 REPEAT-FAILURE KILLER: every failure teaches the whole fleet, permanently (Type 2)

**Concept, simply.** Most organisations investigate failures. Few make sure the fix **reaches every identical asset** and **changes the standards that would let it happen again**. This idea combines three practices:

- **Amazon's Correction of Error (COE).** A blameless analysis ending in *mechanisms* and new *readiness checks*.
- **Toyota's yokoten.** Mandatory horizontal deployment, with an owner and verification that every similar asset was actually fixed.
- **Aviation's No Fault Found discipline.** Removed parts that test healthy are tracked and fed back.

**The problem it solves.**

- **Lessons get stored, not deployed.** The known yokoten pitfalls are "lessons stored but not deployed" and "communication ≠ adoption". ([Six Sigma Kaizen BoK](https://sixsigmakaizen-com.pages.dev/body-of-knowledge/yokoten-horizontal-deployment/))
- **Root-cause analysis stops at the failed asset**, while the same failure mode sits latent in 50 others.

**International evidence.**

- AWS documents the COE structure in the Well-Architected Framework: timeline, 5 Whys, corrective actions tracked to completion, and new readiness checks. ([AWS](https://docs.aws.amazon.com/wellarchitected/latest/framework/rel_testing_resiliency_rca_resiliency.html))
- Toyota yokoten is described by the Lean Enterprise Institute as a core Toyota learning mechanism. ([LEI](https://www.lean.org/the-lean-post/articles/yokoten-capturing-and-sharing-best-practices/))
- *Honest assessment:* both are well-established mechanisms, but **published quantitative outcomes are rare.** The innovation for PDO is the **"blast radius" tracker**, not the root-cause analysis itself.

**How it would work in PDO.**

1. **Trigger:** any failure above a threshold (production loss, cost, or repeat within 12 months).
2. **COE document:** a one-page template with timeline, 5 Whys, mechanism, and the *readiness check* to add (to a commissioning checklist, PM routine, spec or Golden Setting).
3. **Blast-radius query:** using the asset register, list **every asset with the same make / model / configuration / environment.**
4. **Yokoten tracker:** each asset on the list gets an action. The tracker shows % deployed and **verified** (photo, test result or setting export), not just "communicated".
5. **NFF feedback:** workshop "no fault found" results go back to the COE and to the Fault Code Navigator.
6. **Monthly 30-minute COE review** chaired by an Asset Manager. Two or three cases, focused on mechanisms.

**Pilot.**

- **Duration:** 6 months, one asset / Directorate. Take the 10 most costly repeat failures of the last 2 years and run them through the process.
- **Team:** reliability engineer (owner), electrical and mechanical technicians, a CMMS analyst.
- **Complexity:** low technically, medium organisationally.

**KPIs.**

- Repeat-failure rate (same failure mode within 12 months, fleet-wide).
- **% of blast-radius assets with verified fixes** (headline KPI); median days from COE to fleet-wide deployment.
- Readiness checks added to standards; NFF rate.

**Benefits.**

- **Fewer repeat failures** across the whole fleet, not just at the failed site.
- **Standards that improve with each failure.**
- **A visible culture of permanent learning** for engineering staff.

**Expansion.** It becomes PDO's engineering learning loop, feeding Golden Settings (configuration lessons), Fault Code Navigator (diagnostic lessons) and Millisecond Barrels (power-related lessons).

---

## 5. How the five fit together

```
            ┌──────────────────────── MILLISECOND BARRELS (flagship) ───────────────────────┐
            │  Power-event ledger → Prevent (Grid Whisper) → Ride through → Smart Restart   │
            └───────┬───────────────────────────┬──────────────────────────────┬────────────┘
                    │ ride-through & restart     │ failed restarts               │ power-related
                    │ parameters                 │ join the queue                │ failures
            ┌───────▼────────┐          ┌────────▼─────────┐            ┌───────▼────────────┐
            │ GOLDEN SETTINGS│◄─────────┤ HOIST QUEUE      │            │ REPEAT-FAILURE     │
            │ (configuration)│  lessons │ OPTIMISER        │            │ KILLER (COE+yokoten)│
            └───────▲────────┘          └──────────────────┘            └───────┬────────────┘
                    │                                                            │ diagnostic lessons
                    └────────────────────── FAULT CODE NAVIGATOR ◄───────────────┘
```

Together they form a coherent **"Electrical Reliability & Production Recovery" portfolio**. An electrical technician can personally lead the first steps of three of them: the Ledger, the Navigator and Golden Settings.

---

## 6. The flagship: why MILLISECOND BARRELS is a major innovation, not an ordinary suggestion

1. **It reveals a loss nobody currently owns.** Ordinary CI improves a known process. This *discovers* a production loss hidden between two departments' data. The first chart, "barrels lost per electrical event, ranked by feeder", is new information for management.
2. **It is specific to PDO.** It exploits something unusual: a utility-scale private grid serving a very large electrically lifted well population. Operators who buy power from a utility can't do this. Utilities without wells don't care. PDO is in an ideal position to pioneer it.
3. **It transfers proven ideas across industries:**
   - From **electric utilities**: Distribution Fault Anticipation.
   - From **semiconductors**: SEMI F47 sag immunity.
   - From **oilfield surveillance**: smart restart.
   - From **Intel**: Copy-Exactly settings management.

   Each is evidenced on its own. The combination appears to be new, at least publicly.
4. **It starts with data PDO already collects.** PREW already brings relay records to the office. The WMS already records well trips and rates. The first deliverable is a data join, not a capital project.
5. **Many fixes are free.** VSD ride-through and restart improvements are often *parameter* changes.
6. **It speaks the language of senior management (barrels)**, while being deeply technical (waveforms, DC-bus dynamics, protection coordination). That pairing is rare in CI submissions.
7. **It scales and stays.** It extends to every area, every electrically driven load and every future well pad, through standards and specifications.

**What could make it fail, and how to prevent it:**

- **The Ledger shows the loss is small.** Then PDO has proof and closes the topic cheaply. The pilot is designed to answer that first.
- **Data time-sync problems.** Handle with tolerant matching windows and GPS-synced relays.
- **Ownership.** Get a joint sponsor from Power Systems and Production from day one.
- **Overlap with existing PDO work.** Run the two-week verification step before anything else.

### Suggested first 4 weeks (achievable by one electrical technician with support)

1. **Week 1.** Ask Power Systems for 12 months of PREW event records for one substation, and Production for the SCADA trip log and WMS rates for its wells. Confirm what dip or ride-through studies already exist.
2. **Weeks 2–3.** Time-align the data in Excel or Python. For each event: wells tripped, hours down, estimated barrels.
3. **Week 4.** Produce one slide titled **"Barrels lost in milliseconds"** for that area: events, wells, barrels, top feeders, and failed restarts. Use it to win sponsorship for the full pilot.

---

## 7. Evidence quality and limitations

- **PDO status comes from public sources only.** No 🟡 or 🔵 tag claims something is absent from PDO. Each needs internal checking, especially VSD ride-through specs, restart procedures, hoist scheduling tools and RCA processes.
- **Unverified PDO figures:** the PREW and grid-size figures come from a search excerpt of an October 2026 press article that I could not open in full.
- **Self-reported evidence:**
  - *Vendor case studies:* SLB restart cases, Boeing ReliablePlane, Siemens Copilot.
  - *Company self-reported:* Intel Copy Exactly!, Woodside BESS (expected, not audited).
- **Stronger evidence:**
  - *Independent:* the Wharton performance-contract study (#17).
  - *Academic:* NIST TLP research, Petrobras optimisation research, Texas A&M / EPRI DFA research.
- **No published results** were found for:
  - outages prevented by DFA,
  - an oilfield combining all three Millisecond Barrels levers,
  - fleet-wide setting-versus-outcome correlation in oil and gas.

  These gaps are why each top-5 idea begins with a **measurement-first pilot**.
- **All production and barrel figures in §4 are illustrations with stated assumptions.** Replace them with PDO data before any business case is submitted.
