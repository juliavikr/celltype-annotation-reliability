# Findings

## Marker reference (notebook 02)
- Number of cell types with markers:
- Examples of wrong markers removed by the cleaning:

## Manual vs algorithm on PBMC 3k (notebook 03)
- Summary scores, manual vs CellTypist (G, M, S):
- Labels flagged by the algorithm:
- Where my judgement and the algorithm disagree, and why:

## Validation (notebook 04)
- Label noise:
- Coarser labels:
- Swapped labels:
- Fake subtypes:

## CELLxGENE datasets (notebook 05)
- Most specific dataset:
- Best supported dataset:
- Labels I would not use as ground truth:

## Limitations
- Fine subtypes (e.g. memory vs naive T cells) often have no markers of their own and borrow their parent's, so M only checks the parent level for them.
- M depends on which other labels exist in the dataset (they are the comparison group).
- Marker reference is blood-only and comes from a single database.

## Main message (one sentence)
