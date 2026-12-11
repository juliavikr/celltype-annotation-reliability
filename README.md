# How reliable are cell-type annotations?

Public single-cell RNA-seq datasets label every cell with a cell type ("B cell", "CD14-positive monocyte", …).
Can those labels be used as **ground truth** for training future models?

This project builds **one general algorithm that scores the cell-type annotation of any dataset**. It checks two things:
- **Granularity (G):** how specific each label is in the Cell Ontology.
- **Biological identity (M):** whether the labelled cells express the label's known marker genes (consensus markers from CellMarker 2.0).

A third, marker-free check (**S**) measures whether cells with the same label group together.
Every label gets a verdict: *reliable*, *broad*, *overconfident*, *weak* or *untested*.

The algorithm is validated by deliberately damaging labels, compared with manual annotation on PBMC 3k, and applied to blood datasets from [CELLxGENE Census](https://chanzuckerberg.github.io/cellxgene-census/).

The step-by-step plan is in [PLAN.md](PLAN.md).

## Quick start
```bash
conda env create -f environment.yml
conda activate celltype-rel
pytest                      # 9 tests should pass
jupyter lab
```

Use the algorithm in Python:
```python
import pandas as pd
from celltype_rel.score import annotation_report

ref = pd.read_csv("data/processed/markers_blood.csv")          # made by notebook 02
per_label, summary = annotation_report(
    adata,                                   # normalized + log-transformed AnnData
    label_key="cell_type_ontology_term_id",  # CELLxGENE label column (Cell Ontology IDs)
    marker_ref=ref,
    gene_symbol_key="feature_name",          # Census keeps gene symbols here
    use_raw=False,
)
```
or from the command line: `python scripts/score_dataset.py my_data.h5ad --label-key cell_type_ontology_term_id`.

## Repository layout
```
PLAN.md               what to do next, as checklists
src/celltype_rel/     the algorithm
    ontology.py         Cell Ontology lookups, specificity (G)
    markers.py          consensus marker reference from CellMarker 2.0
    score.py            G, M, S, verdicts, dataset summary, label-sabotage helpers
scripts/              command-line tools (score_dataset.py, cellmarker_lookup.py)
notebooks/            analysis, run in numeric order
tests/                checks for the algorithm (run: pytest)
notes/                glossary, paper notes, log, questions, findings
figures/  results/    outputs
data/                 not tracked by git; see data/README.md
```

## Notebooks
| # | Notebook | Purpose |
|---|----------|---------|
| 00 | `00_learning_pbmc3k` | Learning: scanpy workflow, manual annotation, CellTypist |
| 01 | `01_census_metadata` | Browse blood cell metadata in Census |
| 02 | `02_marker_reference` | Build the consensus marker reference |
| 03 | `03_score_pbmc3k` | Manual vs CellTypist annotation, scored by the algorithm |
| 04 | `04_validation` | Sabotage tests: does the score react correctly? |
| 05 | `05_census_datasets` | Apply the score to CELLxGENE blood datasets |
| 06 | `06_figures` | Final figures |

## Results
_In progress._

## References
- Luecken MD, Theis FJ (2019). Current best practices in single-cell RNA-seq analysis: a tutorial. *Mol Syst Biol* 15:e8746.
- Pasquini G, Rojo Arias JE, Schäfer P, Busskamp V (2021). Automated methods for cell type annotation on scRNA-seq data. *Comput Struct Biotechnol J* 19:961–969.
- Hu C, Li T, Xu Y, et al. (2023). CellMarker 2.0. *Nucleic Acids Res* 51:D870–D876.
- CZ CELLxGENE: [cellxgene-ontology-guide](https://github.com/chanzuckerberg/cellxgene-ontology-guide), [Census](https://chanzuckerberg.github.io/cellxgene-census/)

*Supervision (scientific): Arianna. Student: Julia.*
