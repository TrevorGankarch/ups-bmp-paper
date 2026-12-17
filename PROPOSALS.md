# Three paper proposals — BMS/UPS dataset × Explainable AI × Semantic/ontology × BMP

Assets available:
- **BMS on-battery hourly dataset** (real, anonymized, 2,343 h, 31 Aug–7 Dec 2026,
  prevalence 1.54%) + tested Kaggle baselines (chronological CV: LogReg PR-AUC 0.121,
  XGB 0.049, EBM 0.041, baseline 0.015; permutation importance: time-of-day features
  only positive contributors; `ob_alarm_roll_72h` **harmful**, −0.19)
- **UPS fault ontology** `ups_fault.ttl` (OWL 2, IEC 62040-3 aligned, HermiT-validated,
  99 triples — kumulcloud score service)
- EBM/glass-box toolchain + SAS audit metric from the ISIE line
- Governance: paper reports aggregates only; dataset stays private

Differentiation from ISIE 2027 paper (must not overlap):
ISIE = glass-box vs black-box **failure prediction** on a **synthetic** benchmark,
SAS stability metric. None of the three below is a failure-prediction bake-off;
all three use the **real** event stream and add **semantics + practice**.

---

## Topic A — Semantic feature construction
**Title:** *"From Alarm Counts to Ontology-Annotated Events: Semantic Feature
Construction for On-Battery Activity Forecasting in Weak-Grid Facilities"*

- **RQ:** Does annotating raw NMC/BMS event logs with IEC 62040-3 fault concepts
  (transfer cause, duration, depth, severity) yield better and more meaningful
  predictors than raw hourly counts?
- **Method:** SPARQL feature pipeline over the ontology → semantic feature space
  (cause-typed transfers, event-sequence patterns) vs the raw-count baseline
  (already measured: counts ≈ 0 importance, clock dominates). EBM glass-box;
  chronological CV; permutation importance as audit.
- **Novelty:** ontology-driven *feature construction* evaluated on a real weak-grid
  facility stream — the ISIE paper never touches real events or semantics.
  Expected finding (already visible): raw counts are noise; semantics is the
  only route to signal — the paper makes that case with evidence.
- **Zenodo artifact:** paper + feature-pipeline code (data private).
- **Effort:** medium — needs one SPARQL/feature build pass over the event export.

## Topic B — BMP as machine-executable knowledge ★ recommended
**Title:** *"Machine-Encoded Care: An Ontology of UPS Best Management Practices
and Its Alignment with Explainable Data-Driven Alerts"*

- **RQ:** Can UPS best management practices (IEEE 1188 battery care, IEC 62040-3
  operating envelopes, transfer-test cadence, temperature derating, vendor guidance)
  be encoded as an OWL+SHACL ruleset, and do its rule-firings agree with — or
  correct — an explainable ML alert stream?
- **Method:** build BMP ontology (concepts, thresholds, temporal obligations);
  run over the 10-week event log; compare rule-firings vs ML risk flags
  (agreement/divergence analysis); divergence cases are the contribution:
  BMP says act, ML is silent (and vice versa). Deliver a two-vocabulary
  explanation: every alert cites both its shape-function driver and the BMP
  clause it violates.
- **Novelty:** nobody publishes BMP-as-ontology with ML alignment; complements
  ISIE (prediction) with *practice* (prescription). Directly usable by BPNG-type
  institutions — strong impact statement for Zenodo.
- **Zenodo artifact:** paper + BMP ontology TTL file (open, no facility data) —
  a reusable standard-adjacent artifact, citable forever.
- **Effort:** medium-high on the ontology; evaluation is rule-firing counts +
  case studies, no model training needed.

## Topic C — Audit / negative-result methodology
**Title:** *"When the Clock Beats the Sensor: An Ontology-Grounded Explainability
Audit of Small-N On-Battery Forecasting"*

- **RQ:** What can 10 weeks × 36 events honestly support? An audit methodology:
  prevalence-aware metrics, chronological splits, permutation-importance
  falsification (harmful feature found: 72 h alarm roll-up, −0.19 PR-AUC),
  and ontology-based *feature-semantics validation* (does the data even measure
  what the concept claims — the impedance-gap lesson generalized).
- **Method:** the tested Kaggle pipeline as the audit instrument; formalize
  "audit checks" (leakage, prevalence floor, harmful-feature, semantic drift);
  apply to the real stream; publish the checklist as the contribution.
- **Novelty:** negative-result/audit papers are rare in applied PHM and highly
  citable; zero overlap with ISIE (which is a positive-result prediction paper).
- **Zenodo artifact:** paper + audit checklist + notebook (data private).
- **Effort:** low — everything is already built and tested; mostly writing.

---

### Recommendation
**B** if you want the most unique, career-building artifact (an open BMP ontology
is a standard-adjacent public good — great for PhD applications and the kumulcloud
product story). **C** if you want the fastest ship (pipeline already tested).
A is the natural journal-follow-up to either.

Venue note: Zenodo accepts all three as preprints; B and C also fit IEEE
Access/ARRP-style OA journals later. All three keep the real dataset private —
only aggregates and the TTL/checklist artifacts are public.
