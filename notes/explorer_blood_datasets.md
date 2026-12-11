# Exploring blood datasets in the CELLxGENE Explorer

Facts below come from the CELLxGENE public API (11 Dec 2026). The "What I saw" parts are mine to fill in.

| # | Dataset | Study (DOI) | Cells | Assay | Curated `cell_type` labels | Explorer |
|---|---|---|---|---|---|---|
| 1 | Tabula Sapiens - Blood | Tabula Sapiens, Science 2022 (10.1126/science.abl4896) | 85,233 | 10x 3'/5', Smart-seq2 | 22 | [open](https://cellxgene.cziscience.com/e/983d5ec9-40e8-4512-9e65-a572a9c486cb.cxg/) |
| 2 | nygc multimodal pbmc | Hao et al., Cell 2021 (10.1016/j.cell.2021.04.048) — the Azimuth PBMC reference, RNA + surface proteins | 161,764 | 10x 3' v3 | 30 | [open](https://cellxgene.cziscience.com/e/ed5d841d-6346-47d4-ab2f-7119ad7e3a35.cxg/) |
| 3 | All cells from human PBMC samples collected in Indonesia | preprint 2026 (10.64898/2026.02.15.704933) | 462,034 | 10x 5' v2 | 13 | [open](https://cellxgene.cziscience.com/e/ca7d95ac-53aa-4a94-8c76-300c608ce6a0.cxg/) |
| bonus | Blood (CellHint harmonization) | Xu et al., Cell 2023 (10.1016/j.cell.2023.11.026) — labels harmonized *automatically* across many studies | 335,916 | several 10x | 24 | [open](https://cellxgene.cziscience.com/e/d86edd6a-4b5d-437a-ad80-1fd976a5e23a.cxg/) |

## Same cells, different labels: monocytes
| Dataset | Monocyte labels used |
|---|---|
| Tabula Sapiens | monocyte · classical monocyte · intermediate monocyte · non-classical monocyte |
| Hao 2021 | CD14-positive monocyte · CD14-low, CD16-positive monocyte |
| Indonesia | CD14-positive monocyte · CD14-positive, CD16-positive monocyte |
| CellHint Blood | classical monocyte · non-classical monocyte |

## What I saw (fill in per dataset)
- Author label columns (names, number of levels):
- Example author label → curated `cell_type`:
- Does the curated label lose detail compared to the author label?
- Clusters on the UMAP that look mixed or unclear:
- Labels like "unknown", "lymphocyte", "leukocyte" (very broad):
