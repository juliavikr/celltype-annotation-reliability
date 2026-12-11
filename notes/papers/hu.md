# Hu et al. (2023): CellMarker 2.0

## Main point (in plain words)
CellMarker 2.0 is a big, free lookup table: **which genes mark which cell type, in which tissue**, for human and mouse, collected by hand from published papers. It also offers web tools for analysing single-cell data. It is the "field guide" that marker-based annotation (Pasquini family 1) relies on.

## Key numbers (from the abstract and Table 1)
- 83,361 tissue–cell type–marker entries (v1.0 had 47,061)
- 26,915 markers, 2,578 cell types, 656 tissues
- Human alone: 52,987 entries, 1,715 cell types, 16,679 markers, 429 tissues
- Markers come from 48 sequencing technologies (10x Chromium, Smart-seq2, Drop-seq...) and 26 gene types (protein-coding, lncRNA, microRNA...)

## How the database was built
1. Searched PubMed (~102,000 studies, mostly 2019–2022) with keywords such as "single cell RNA sequencing" and "identify cell marker".
2. Kept papers from journals with impact factor > 7, leaving 24,591 studies.
3. Extracted markers confirmed by experiments, reviews or sequencing, recording species, tissue, cancer type, technology and the paper (PMID).
4. Linked each entry to standard IDs: **Cell Ontology** for cell types, Uberon for tissues, NCBI Gene and UniProt for genes. The CL ID column is what lets me connect markers to CELLxGENE labels.

## Web tools (skimmed)
Six tools on top of 108 public datasets (~1.47 million cells): cell annotation (paste your top genes, get a cell type score), clustering, malignancy (copy-number changes), differentiation trajectories, feature-gene plots, and cell–cell communication. Useful to explore, but my project uses the downloadable table.

## My lookup: B cell, CD14+ monocyte, NK cell
Done on the downloaded human table (`data/raw/cellmarker2_human.xlsx`, 60,877 rows), on 11 Dec 2026. "Papers" = distinct PMIDs. "Blood" = tissue class Blood, non-cancer.

| Cell type | Scope | Unique markers | Papers | Markers in only 1 paper | Markers in ≥5 papers | Most-reported markers (papers) |
|---|---|---|---|---|---|---|
| B cell | all tissues | 947 | 435 | 87% | 33 | |
| B cell | blood | 99 | 112 | 71% | 7 | CD19 (65), MS4A1 (37), CD79A (24), CD79B (11), PTPRC (8), CD27 (7) |
| CD14+ monocyte* | blood | 58 | 30 | 88% | 3 | CD14 (24), FCGR3A (7), LYZ (6), HLA-DR (3), S100A8 (2), S100A9 (2) |
| NK cell | all tissues | 281 | 306 | 70% | 39 | |
| NK cell | blood | 84 | 115 | 58% | 10 | NCAM1 (59), FCGR3A (27), NKG7 (22), GNLY (19), KLRF1 (13), KLRD1 (10) |

\*CD14+ monocytes are stored under four different names; I combined them (details below).

### Do sources agree?
**On the core, yes; beyond it, mostly no.**
- Each cell type has a small, stable core that many papers agree on: **CD19, MS4A1 (CD20), CD79A** for B cells; **CD14, LYZ** for monocytes; **NCAM1 (CD56), NKG7, GNLY, KLRF1** for NK cells. These match the textbook markers.
- But most listed markers come from **a single paper** (58–88% depending on type). A long tail of one-off markers is noise for my purposes.
- Some markers are shared between types: PTPRC (CD45) is on all white blood cells, and FCGR3A (CD16) appears for both NK cells and monocytes.

### Problems I found (useful for the project)
1. **Same cells, four names, three ontology IDs.** CD14+ monocytes appear as "CD14+ monocyte" (CL:0001054), "CD14++CD16- monocyte" (CL:0002057), "Classical monocyte" (CL:0000860) and "CD14 monocyte" (no ID). In the Cell Ontology, CL:0002057 is a child of both of the other two terms. This is the naming/granularity problem of my project, already inside the marker database.
2. **"Negative" markers are listed as if positive.** CD3 is listed for NK cells and FCGR3A (CD16) for CD14+ monocytes, but NK cells are defined as CD3-*negative*, and classical monocytes as CD16-*negative*. The table has no +/- column, so I must not blindly use every listed gene as a positive marker.
3. **Mixed gene naming.** Some entries use protein names (CD11b, HLA-DR, IgM) instead of gene symbols (ITGAM, HLA-DRA, IGHM). They won't match gene names in my data unless I convert them.
4. **The website is now CellMarker 3.0.** It adds over 1.2 million entries, including markers *predicted by machine learning*, not only hand-curated ones. For a "trusted" marker list I use the **2.0 table** (still downloadable at bio-bigdata.hrbmu.edu.cn/CellMarker2.0), matching the paper. I should mention the version in my methods.

## What it means for my project
- For Finding 2 (marker support), use only markers reported by **≥ 3–5 independent papers** in blood, restricted to positive markers, with symbols cleaned up.
- The CL ID column lets me link marker lists to CELLxGENE's `cell_type_ontology_term_id`. Synonyms and parent/child terms must be merged, using the ontology helper `relation()`.
- Example for the talk: "even the marker database names the same monocytes four ways."

## Questions
- Should I compare CellMarker with PanglaoDB to see whether the core markers agree across databases?
- Is a threshold like "≥ 5 papers" reasonable, or should I ask Arianna?
