# Project plan

**Question:** Are existing cell-type annotations reliable enough to be used as ground truth for training future models?

**Approach (agreed with Arianna, 11 Dec):** build **one general algorithm** that takes any annotated single-cell dataset and scores how good its labels are, then compare it with manual judgement and apply it to several blood datasets.

**Scope:** human blood / PBMC, data from CELLxGENE Census, markers from CellMarker 2.0.

## The algorithm in one table

For every label in a dataset (code: `src/celltype_rel/score.py`):

| Score | Question | How | Range |
|---|---|---|---|
| **G** granularity | How specific is the label? | Information content in the Cell Ontology (few descendants = specific) | 0 vague … 1 specific |
| **M** biological identity | Do labelled cells express the label's marker genes? | AUROC of a consensus-marker score, labelled cells vs unrelated cells | 0.5 random … 1 perfect |
| **S** structure | Do cells with the label group together? | Share of 15 nearest neighbours with the same label | 0 … 1 |

**Verdict per label:** *reliable* (specific + supported) · *broad* (supported, vague) · *overconfident* (specific, not supported) · *weak* · *untested* (no markers).
**Dataset summary:** cell-weighted G, M, S and the share of cells in each verdict.

---

## Done
- [x] Setup: repo, conda environment, tests
- [x] Background: Luecken, Pasquini, Hu (notes in `notes/papers/`), glossary
- [x] Notebook 00: PBMC 3k tutorial, manual annotation, CellTypist comparison
- [x] CellMarker 2.0 downloaded; marker lookup for B / CD14+ monocyte / NK (`scripts/cellmarker_lookup.py`)
- [x] Explored blood datasets in CELLxGENE (`notes/explorer_blood_datasets.md`)
- [x] Algorithm v1 written and unit-tested (`src/celltype_rel/markers.py`, `score.py`, `tests/`)

## Step 1 · Understand the algorithm
- [ ] Read `src/celltype_rel/score.py` top to bottom (the docstring at the top explains everything); ask about anything unclear
- [ ] Run `pytest`: 9 tests should pass
- [ ] In `notes/glossary.md`, explain in your own words: information content, AUROC, kNN purity

## Step 2 · Marker reference (`notebooks/02_marker_reference`)
- [ ] Run the notebook; it saves `data/processed/markers_blood.csv`
- [ ] Check the marker lists for B, NK, CD4 T, CD8 T, monocytes, DC: do they make biological sense?
- [ ] Note 2–3 examples of wrong markers that the cleaning removed (for a slide)
- [ ] Write the section "Marker reference" in `notes/findings.md`

## Step 3 · Manual vs algorithm on PBMC 3k (`notebooks/03_score_pbmc3k`)
- [ ] Score your manual labels and the CellTypist labels
- [ ] Make the G-vs-M plot for both (saved to `figures/`)
- [ ] Fill the "my verdict vs algorithm" table in the notebook: where do you and the algorithm disagree, and why?
- [ ] Write the section "Manual vs algorithm" in `notes/findings.md`

## Step 4 · Validation (`notebooks/04_validation`)
- [ ] Run the four sabotage tests (noise, coarser labels, swapped labels, fake subtypes)
- [ ] Check every test behaves as expected; save `figures/validation_noise.png`
- [ ] Write the section "Validation" in `notes/findings.md`

## Step 5 · Apply to CELLxGENE blood datasets (`notebooks/05_census_datasets`)
- [ ] Run on the 4 datasets from `notes/explorer_blood_datasets.md` (20,000 cells each)
- [ ] Record the Census version in `notes/log.md`
- [ ] Compare the datasets: most specific? best supported? which labels would you *not* trust as ground truth?
- [ ] Optional: try the command-line version on one file: `python scripts/score_dataset.py ...`
- [ ] Write the section "CELLxGENE datasets" in `notes/findings.md`

## Step 6 · Results and presentation (`notebooks/06_figures`)
- [ ] Make the final figures (A: G vs M per dataset, B: verdict shares, C: validation, D: manual vs CellTypist)
- [ ] Fill in the README results section
- [ ] Send a short summary + figures to Arianna; ask the open questions in `notes/questions.md`
- [ ] Build the slides (outline below), rehearse twice
- [ ] `git tag v1.0-presentation && git push --tags`

### Slide outline
1. Title
2. Why labels matter: models learn from them as ground truth
3. How cells are annotated (manual markers, references, classifiers) and why labels differ
4. Two dimensions of a good label: granularity and biological identity
5. The algorithm: G, M, S and the four verdicts (one diagram)
6. Marker reference: CellMarker 2.0 and its cleaning
7. Validation: the score reacts correctly to sabotage
8. Manual vs algorithm on PBMC 3k
9. CELLxGENE blood datasets: G vs M
10. Which labels are usable as ground truth?
11. Limitations (marker coverage of fine subtypes, blood only, AUROC depends on which other labels exist) and next steps
12. Thanks + repo link

## Possible extensions (only if time allows)
- Another tissue (needs `tissues=[...]` in the marker reference)
- A second marker database (PanglaoDB) to check that the results do not depend on CellMarker
- Tune the thresholds (G ≥ 0.5, M ≥ 0.8) and see how the verdicts change

## Daily habits
- Commit at the end of each working day: `git add -A && git commit -m "what changed" && git push`
- One line per day in `notes/log.md`: did · learned · stuck on
- Stuck for more than 45 min → write down the question and what you tried, then ask
