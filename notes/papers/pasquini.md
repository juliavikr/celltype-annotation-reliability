# Pasquini et al. (2021): Automated methods for cell type annotation

## Main point (in plain words)
After clustering, someone has to say *what* each group of cells is. Doing it by hand is slow and partly subjective, so many tools try to do it automatically. They all compare your new, unlabelled data (the **query**) with some prior knowledge (the **reference**). The review sorts the tools into three families, based on what kind of reference they use.

## The three families (section 2)

**1. Marker-gene database methods (2.1).** Reference = lists of marker genes per cell type, from databases like CellMarker or PanglaoDB. The tool finds which genes are high in each cluster and scores which cell type's marker list fits best.
*Analogy:* identifying a bird with a field guide ("red chest + black cap = robin").

**2. Correlation-based methods (2.2).** Reference = another dataset that is already labelled (single-cell, or bulk RNA of purified cell types). The tool compares the whole expression profile of each query cell or cluster with each reference cell type and picks the most similar (Spearman or Pearson correlation, cosine similarity).
*Analogy:* matching a photo against a photo album.

**3. Supervised classification (2.3).** Reference = a labelled dataset used to **train** a machine-learning model (random forest, SVM, kNN, neural network). The trained model then predicts labels for the query.
*Analogy:* training a spam filter on emails someone already marked as spam/not spam.

| Method family | Input needed | Example tools | Weak spot |
|---|---|---|---|
| Marker-gene database | Marker list per cell type (database or hand-made) + clusters of the query | scCATCH, SCSA, SCINA, CellAssign | Marker lists are noisy and inconsistent across sources; results depend on how you clustered; struggles when clusters are not "clean" |
| Correlation with a reference | An annotated reference dataset (single-cell or bulk), plus a choice of genes to compare | SingleR, scmap, CHETAH, ClustifyR | Can only give labels that exist in the reference; sensitive to which genes are used and to batch/technology differences |
| Supervised classifier | A labelled training dataset with enough cells per type | SingleCellNet, scPred, Garnett, ACTINN, scClassify (today also CellTypist) | **Copies the reference's labels, errors included**; some tools force a known label onto cell types never seen in training; good benchmark scores may come from easy tissues like PBMCs |

Other useful points:
- Tools differ in extras: an "unassigned/unknown" option, using several references at once, and **hierarchical** labels (e.g. first "lymphocyte", then "T cell", then "CD8 T cell"). OnClass even uses the Cell Ontology to predict labels not in the training data.
- Clustering choices (how many clusters, "granularity") change the labels before annotation even starts.
- Benchmarks suggest combining several tools improves accuracy.

## Cell type vs cell state (a source of disagreement)
- **Cell type** = what a cell *is*: a stable identity (a B cell stays a B cell).
- **Cell state** = what a cell is *doing right now*: dividing, activated, stressed, or in transition between types.
- scRNA-seq only sees RNA, and RNA changes with both. So a cluster can be defined by a state (e.g. cell-cycle genes) rather than a type. The paper notes that gene expression is often gradual, not on/off, and that some expression differences have no functional meaning.
- **Why it matters for my project:** one study may label activated or dividing cells as their own "type", while another merges them into the parent type. Both can be right, but the labels disagree. When I compare studies I should check whether a mismatch is about type or about state.

## What it means for my project
- Every label in CELLxGENE was made with one of these strategies (or by hand from markers). The strategy is a likely explanation for disagreements (Finding 4), so I record it in the annotation strategy table.
- Reference-based labels inherit the reference's mistakes and its level of detail, so two studies using the same reference may agree with each other for the "wrong" reason.
- PBMCs are among the easiest tissues, so disagreements there are a conservative estimate; other tissues are probably worse.
- Hierarchical labels plus the Cell Ontology are a fair way to compare studies: "T cell" vs "CD8 T cell" is a level-of-detail difference, not an error.

## Questions
- How do I tell automatically whether a label describes a type or a state?
- Which CELLxGENE blood datasets used a classifier (e.g. CellTypist or Azimuth) vs manual markers? Do those groups agree more with each other?
