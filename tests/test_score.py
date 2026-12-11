"""Checks for the annotation quality score on a small synthetic dataset with known answers."""
import numpy as np
import pandas as pd
import anndata as ad

from celltype_rel import ontology as onto
from celltype_rel.markers import markers_for
from celltype_rel.score import annotation_report, coarsen_labels, shuffle_labels, swap_labels

B, NK, MONO, CD14_MONO = "CL:0000236", "CL:0000623", "CL:0000576", "CL:0001054"
MARKERS = {B: ["CD19", "MS4A1", "CD79A"], NK: ["NKG7", "GNLY", "KLRD1"], MONO: ["CD14", "LYZ", "S100A8"]}
REF = pd.DataFrame([(t, g, 5) for t, gs in MARKERS.items() for g in gs], columns=["cl_id", "gene", "n_papers"])


def make_data(n_per_type=100, seed=0):
    rng = np.random.default_rng(seed)
    genes = [g for gs in MARKERS.values() for g in gs] + [f"NOISE{i}" for i in range(20)]
    labels, rows = [], []
    for t, gs in MARKERS.items():
        for _ in range(n_per_type):
            x = rng.normal(0.5, 0.3, len(genes)).clip(0)
            for g in gs:
                x[genes.index(g)] += 3
            rows.append(x)
            labels.append(t)
    a = ad.AnnData(np.array(rows), obs=pd.DataFrame({"label": labels}), var=pd.DataFrame(index=genes))
    a.obs.index = a.obs.index.astype(str)
    a.obsm["X_pca"] = np.array(rows)[:, :9]
    return a


def summary_for(a, labels):
    a = a.copy()
    a.obs["label"] = labels.to_numpy()
    return annotation_report(a, "label", REF)


def test_specificity_orders_terms():
    assert onto.specificity("CL:0000738") < onto.specificity("CL:0000084") < onto.specificity("CL:0000624")
    assert onto.specificity("unknown") == 0.0


def test_markers_fall_back_to_parent():
    genes, source = markers_for(CD14_MONO, REF)
    assert source == f"ancestor:{MONO}" and genes == MARKERS[MONO]


def test_correct_labels_score_high():
    a = make_data()
    per, s = summary_for(a, a.obs["label"])
    assert s["M_mean"] > 0.95 and s["S_mean"] > 0.9
    assert set(per["verdict"]) <= {"reliable", "broad"}


def test_label_noise_lowers_support():
    a = make_data()
    _, clean = summary_for(a, a.obs["label"])
    _, noisy = summary_for(a, shuffle_labels(a.obs["label"], 0.5, seed=1))
    assert noisy["M_mean"] < clean["M_mean"] - 0.1


def test_swapped_labels_fail():
    a = make_data()
    per, _ = summary_for(a, swap_labels(a.obs["label"], B, NK))
    m = per.set_index("label")["M"]
    assert m[B] < 0.5 and m[NK] < 0.5


def test_coarser_labels_lower_granularity_only():
    a = make_data()
    _, fine = summary_for(a, a.obs["label"])
    _, coarse = summary_for(a, coarsen_labels(a.obs["label"], steps=2))
    assert coarse["G_mean"] < fine["G_mean"]
