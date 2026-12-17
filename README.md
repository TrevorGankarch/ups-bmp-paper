# Machine-Encoded Care — UPS Best Management Practices × Explainable Alerts

Paper + open artifacts for: *Machine-Encoded Care: An Ontology of UPS Best
Management Practices and Its Alignment with Explainable Data-Driven Alerts*
(Gankarch & Liu).

**Cite as:** doi:[10.5281/zenodo.25333960](https://doi.org/10.5281/zenodo.25333960)

## Contents
| path | what |
|---|---|
| `main.tex` / `main.pdf` | manuscript (IEEE, 4 pp) |
| `ontology/ups_bmp.ttl` | UPS-BMP ontology — 6 machine-checkable practices, declared parameters (CC BY 4.0) |
| `scripts/bmp_alignment.py` | practice engine + chronological model + day-level alignment |
| `generated/alignment.json` | study results (BMP 31d / ML 13d / concordant 2 / Jaccard 0.048) |
| `refs.bib` | 23 verified references |

## Reproduce
```
python3 scripts/bmp_alignment.py path/to/bms_on_battery_hourly_ml_v2.csv
```
The facility observation table is **not included** (data agreement); only
hourly aggregates were ever derived, and the paper reports aggregates only.

## Headline result
Codified practices and the learned risk model agree on 2 of 42 flagged days
(Jaccard 0.048): 94% of practice findings (mostly absence-based, e.g. 30-day
exercise gaps) are invisible to event-prediction by construction; 85% of model
flags correspond to no codified practice. Divergence is the contribution.

License: CC BY 4.0 (code and ontology); paper CC BY 4.0.
