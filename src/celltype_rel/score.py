"""Annotation quality score: one algorithm for any annotated single-cell dataset.

    from celltype_rel.score import annotation_report
    per_label, summary = annotation_report(adata, label_key="cell_type_ontology_term_id", marker_ref=ref)

For every label it measures
  G  granularity      how specific the label is in the Cell Ontology (0 vague .. 1 specific)
  M  marker support   AUROC: do the label's marker genes separate its cells from the rest?
                      (1 perfect, 0.5 random, <0.5 the markers point the wrong way)
  S  structure        kNN purity: share of each cell's nearest neighbours with the same label
and puts it in one of four groups:
  reliable        specific and supported
  broad           supported but vague
  overconfident   specific but not supported by markers
  weak            neither
Labels whose markers cannot be tested are 'untested'.

Input requirements
- `label_key` holds Cell Ontology IDs (CELLxGENE: `cell_type_ontology_term_id`), or names plus a
  `label_to_cl` mapping.
- Expression must be normalized + log-transformed (scanpy normalize_total + log1p). If `adata.raw`
  exists it is used (all genes), otherwise `adata.X`.
- Gene symbols are taken from `var_names`, or from `gene_symbol_key` (Census: 'feature_name').
"""
import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.metrics import roc_auc_score
from sklearn.neighbors import NearestNeighbors

from . import ontology as onto
from .markers import markers_for

VAGUE_THRESHOLD = 0.30       # specificity below this = vague label (e.g. leukocyte 0.22, lymphocyte 0.28)
SPECIFIC_THRESHOLD = 0.50    # G at or above this counts as "specific" (T cell 0.37, CD4 T 0.55, NK 0.57)
SUPPORT_THRESHOLD = 0.80     # AUROC at or above this counts as "supported"


# ---------------------------------------------------------------- helpers
def _to_cl(labels: pd.Series, label_to_cl=None) -> pd.Series:
    labels = labels.astype(str)
    if label_to_cl is None:
        return labels
    if callable(label_to_cl):
        return labels.map(label_to_cl)
    return labels.map(lambda x: label_to_cl.get(x, x))


def _expression(adata, use_raw=True, gene_symbol_key=None):
    """Return (matrix, list of gene symbols) for normalized log expression."""
    src = adata.raw if (use_raw and adata.raw is not None) else adata
    var = src.var
    genes = var[gene_symbol_key].astype(str).tolist() if gene_symbol_key else list(map(str, src.var_names))
    return src.X, genes


def _gene_score(X, idx):
    """Mean z-scored expression of the given gene columns, per cell."""
    sub = X[:, idx]
    sub = sub.toarray() if sp.issparse(sub) else np.asarray(sub)
    mu, sd = sub.mean(axis=0), sub.std(axis=0)
    sd[sd == 0] = 1.0
    return ((sub - mu) / sd).mean(axis=1)


# ---------------------------------------------------------------- the three scores
def granularity(cl_labels: pd.Series) -> pd.DataFrame:
    """Per-label specificity (G) and whether it is vague."""
    counts = cl_labels.value_counts()
    df = pd.DataFrame({"label": counts.index, "n_cells": counts.values})
    df["name"] = df["label"].map(onto.label)
    df["G"] = df["label"].map(onto.specificity)
    df["vague"] = df["G"] < VAGUE_THRESHOLD
    return df


def marker_support(X, genes, cl_labels: pd.Series, marker_ref, min_genes=3, max_genes=10,
                   min_cells=10) -> pd.DataFrame:
    """Per-label marker AUROC (M).

    Positives: cells with the label. Negatives: cells whose label is neither the label itself nor
    one of its ancestors/descendants (a "T cell" is not counted against "CD4 T cell").
    """
    gene_pos = {}
    for i, g in enumerate(genes):
        gene_pos.setdefault(g, i)
    available = set(gene_pos)
    labels = cl_labels.to_numpy()
    uniq = pd.unique(labels)
    rows = []
    for lab in uniq:
        is_pos = labels == lab
        ok_neg = np.array([not onto.compatible(lab, other) for other in uniq])
        neg_labels = set(uniq[ok_neg])
        is_neg = np.isin(labels, list(neg_labels))
        markers, source = markers_for(lab, marker_ref, min_genes=min_genes, max_genes=max_genes,
                                      available_genes=available)
        row = {"label": lab, "markers": ",".join(markers), "n_markers": len(markers),
               "marker_source": source, "M": np.nan}
        if markers and is_pos.sum() >= min_cells and is_neg.sum() >= min_cells:
            s = _gene_score(X, [gene_pos[g] for g in markers])
            keep = is_pos | is_neg
            row["M"] = roc_auc_score(is_pos[keep], s[keep])
        rows.append(row)
    return pd.DataFrame(rows)


def structure(rep: np.ndarray, cl_labels: pd.Series, n_neighbors: int = 15) -> pd.DataFrame:
    """Per-label kNN purity (S) in a low-dimensional representation (e.g. PCA)."""
    labels = cl_labels.to_numpy()
    nn = NearestNeighbors(n_neighbors=n_neighbors + 1).fit(rep)
    idx = nn.kneighbors(rep, return_distance=False)[:, 1:]
    same = (labels[idx] == labels[:, None]).mean(axis=1)
    return (pd.DataFrame({"label": labels, "S": same}).groupby("label", as_index=False)["S"].mean())


def classify(G, M):
    if np.isnan(M):
        return "untested"
    specific, supported = G >= SPECIFIC_THRESHOLD, M >= SUPPORT_THRESHOLD
    if specific and supported:
        return "reliable"
    if supported:
        return "broad"
    if specific:
        return "overconfident"
    return "weak"


# ---------------------------------------------------------------- main entry point
def annotation_report(adata, label_key, marker_ref, label_to_cl=None, use_raw=True,
                      gene_symbol_key=None, rep_key="X_pca", n_neighbors=15, min_genes=3):
    """Score the annotation of one dataset.

    Returns (per_label, summary):
      per_label  one row per label: n_cells, name, G, vague, M, markers, S, verdict
      summary    dict with cell-weighted dataset scores
    """
    cl = _to_cl(adata.obs[label_key], label_to_cl).reset_index(drop=True)
    X, genes = _expression(adata, use_raw=use_raw, gene_symbol_key=gene_symbol_key)

    per = granularity(cl)
    per = per.merge(marker_support(X, genes, cl, marker_ref, min_genes=min_genes), on="label", how="left")
    if rep_key and rep_key in adata.obsm:
        per = per.merge(structure(np.asarray(adata.obsm[rep_key]), cl, n_neighbors), on="label", how="left")
    else:
        per["S"] = np.nan
    per["verdict"] = [classify(g, m) for g, m in zip(per["G"], per["M"])]
    per = per.sort_values("n_cells", ascending=False).reset_index(drop=True)

    w = per["n_cells"] / per["n_cells"].sum()
    tested = per["M"].notna()
    summary = {
        "n_cells": int(per["n_cells"].sum()),
        "n_labels": int(len(per)),
        "G_mean": float((per["G"] * w).sum()),
        "frac_vague": float(w[per["vague"]].sum()),
        "M_mean": float(np.average(per.loc[tested, "M"], weights=per.loc[tested, "n_cells"])) if tested.any() else np.nan,
        "frac_tested": float(w[tested].sum()),
        "S_mean": float((per["S"] * w).sum()) if per["S"].notna().all() else np.nan,
    }
    for v in ["reliable", "broad", "overconfident", "weak", "untested"]:
        summary[f"frac_{v}"] = float(w[per["verdict"] == v].sum())
    # one-number version, if needed: harmonic mean of G and M (high only if both are high)
    g, m = summary["G_mean"], summary["M_mean"]
    summary["GM_harmonic"] = float(2 * g * m / (g + m)) if g > 0 and m == m and m > 0 else np.nan
    return per, summary


# ---------------------------------------------------------------- label sabotage (validation)
def shuffle_labels(labels: pd.Series, frac: float, seed: int = 0) -> pd.Series:
    """Give a random `frac` of cells a label drawn from the other cells (label noise)."""
    rng = np.random.default_rng(seed)
    out = labels.astype(object).copy()
    n = int(round(frac * len(out)))
    idx = rng.choice(len(out), size=n, replace=False)
    out.iloc[idx] = rng.permutation(out.iloc[idx].to_numpy())
    return out


def coarsen_labels(labels: pd.Series, steps: int = 1) -> pd.Series:
    """Replace every CL label by its parent term, `steps` times (less granular labels)."""
    def up(t):
        for _ in range(steps):
            p = onto.parent(t)
            if p is None or p == onto.ROOT:
                break
            t = p
        return t
    return labels.astype(str).map(up)


def swap_labels(labels: pd.Series, a: str, b: str) -> pd.Series:
    """Swap two labels everywhere (a systematic mislabelling)."""
    labels = labels.astype(str)
    return labels.map(lambda x: b if x == a else a if x == b else x)
