# Guidance from Arianna

## 11 Dec 2026 (meeting)
- Narrow the focus to two questions: **granularity** (how specific are each study's labels?) and **biological identity** (do labelled cells express the right marker genes?). Cross-study agreement and explaining discrepancies are dropped.
- **Focus on generalising:** find one algorithm that works on all datasets.
- The algorithm should be applicable to other datasets and output a score (explore options) for how good the annotation is, e.g. based on granularity.
- Compare manual vs algorithm.
- Develop a general algorithm.

## 20 Nov 2026
- Focus on blood/PBMC: many datasets, well-characterized cell populations.
- Start with CELLxGENE Census: a standardized framework to compare annotations across studies.
- Not about a specific model: assess whether current annotations are consistent and reliable enough to serve as ground truth.
- Investigate how consistently studies annotate similar cell populations, in **biological identity** and **granularity**.
- Check whether discrepancies are explained by differences in **annotation strategy** or **ontology usage**.

## Initial email
- Learn how cells are annotated in scRNA-seq, what information is used (marker genes, gene signatures), and how annotations are standardized through ontologies.
- Papers: Luecken & Theis 2019, Pasquini et al. 2021, Hu et al. 2023; resource: cellxgene-ontology-guide.
