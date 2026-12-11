"""Consensus marker genes per Cell Ontology term, built from CellMarker 2.0.

    from celltype_rel.markers import load_cellmarker, consensus_markers, markers_for
    cm = load_cellmarker("data/raw/cellmarker2_human.xlsx")
    ref = consensus_markers(cm, tissues=["Blood"], min_papers=3)
    genes, source = markers_for("CL:0000860", ref)   # classical monocyte

Rules (see notes/papers/hu.md for why):
- only healthy ("Normal") entries from the chosen tissues;
- a gene must be reported by at least `min_papers` different papers for that cell type;
- evidence for a child term also counts for its parents (a "CD14+ CD16- classical monocyte"
  marker is evidence for "classical monocyte"), which merges synonyms and split names;
- genes known to be *negative* markers for a type, and genes found on all white blood
  cells, are removed (CellMarker has no +/- column).
"""
from collections import defaultdict

import pandas as pd

from . import ontology as onto

# Present on (almost) all leukocytes: not informative for telling blood cell types apart.
GENERIC_GENES = {"PTPRC", "B2M", "MALAT1", "ACTB", "GAPDH"}

# CellMarker sometimes stores protein names instead of gene symbols. Map the common ones;
# None = drop (the protein isomer cannot be measured with RNA, e.g. CD45RA vs CD45RO).
PROTEIN_ALIASES = {
    "CD3": "CD3E", "CD8a": "CD8A", "CD8": "CD8A", "CD16": "FCGR3A", "CD56": "NCAM1", "CD20": "MS4A1",
    "CD11b": "ITGAM", "CD11c": "ITGAX", "CD25": "IL2RA", "CD127": "IL7R", "CD57": "B3GAT1",
    "CD21": "CR2", "CD45": "PTPRC", "CD45RA": None, "CD45RO": None, "HLA-DR": "HLA-DRA",
    "IgD": "IGHD", "IgM": "IGHM", "IgG": None, "IgA": None, "CD123": "IL3RA", "CD62L": "SELL",
    "CD141": "THBD", "CD1c": "CD1C", "BDCA-2": "CLEC4C", "CD303": "CLEC4C", "CD304": "NRP1",
}

# Genes listed in CellMarker for a type although the type is defined by NOT expressing them.
# Key: CL ID; value: genes to drop for that term and all its descendants.
KNOWN_NEGATIVE = {
    "CL:0000623": {"CD3E", "CD3D", "CD3G", "CD3", "CD19", "CD14"},       # natural killer cell
    "CL:0000860": {"FCGR3A", "FCGR3B"},                                  # classical monocyte (CD16-)
    "CL:0001054": {"FCGR3A", "FCGR3B"},                                  # CD14-positive monocyte
    "CL:0000875": {"CD14"},                                              # non-classical monocyte
    "CL:0002396": {"CD14"},                                              # CD14-low, CD16+ monocyte
    "CL:0000236": {"CD3E", "CD3D", "CD3G", "CD14", "NCAM1"},             # B cell
    "CL:0000084": {"CD19", "MS4A1", "CD14", "NCAM1"},                    # T cell
    "CL:0000624": {"CD8A", "CD8B"},                                      # CD4+ T cell
    "CL:0000625": {"CD4"},                                               # CD8+ T cell
}


def load_cellmarker(path: str) -> pd.DataFrame:
    """Read the CellMarker 2.0 human table and add clean `gene` and `cl_id` columns."""
    cm = pd.read_excel(path)
    gene = cm["Symbol"].fillna(cm["marker"]).astype(str).str.strip()
    cm["gene"] = gene.map(lambda g: PROTEIN_ALIASES.get(g, g))
    cm = cm[cm["gene"].notna()].copy()
    cm["cl_id"] = cm["cellontology_id"].astype(str).str.replace("_", ":", regex=False)
    cm.loc[~cm["cl_id"].str.startswith("CL:"), "cl_id"] = None
    return cm


def _negatives_for(term: str) -> set:
    neg = set(KNOWN_NEGATIVE.get(term, set()))
    for anc in onto.ancestors(term):
        neg |= KNOWN_NEGATIVE.get(anc, set())
    return neg


def consensus_markers(cm: pd.DataFrame, tissues=("Blood",), min_papers: int = 3,
                      species: str = "Human", specificity_ratio: float = 3.0) -> pd.DataFrame:
    """Table of (cl_id, gene, n_papers) with genes supported by >= min_papers papers.

    Paper counts for a term include papers reporting the gene for any of its descendants.
    Specificity filter: a gene is dropped for a term if some *unrelated* term (not an ancestor or
    descendant) has at least `specificity_ratio` times more papers for it. This removes most
    negative markers stored without a sign (e.g. CD3E listed for monocytes) without hand-made rules.
    """
    sub = cm[(cm["species"] == species) & (cm["cancer_type"] == "Normal") & cm["cl_id"].notna()]
    if tissues:
        sub = sub[sub["tissue_class"].isin(tissues)]
    sub = sub[~sub["gene"].isin(GENERIC_GENES)]

    # papers per (term, gene), then propagate evidence up to every ancestor
    papers = defaultdict(set)
    for i, term, gene, pmid in sub[["cl_id", "gene", "PMID"]].itertuples():
        key_pmid = pmid if pd.notna(pmid) else f"no-pmid-{i}"  # each source without a PMID counts once
        for t in {term} | set(onto.ancestors(term)):
            if t == onto.ROOT:
                continue
            papers[(t, gene)].add(key_pmid)

    counts = {k: len(v) for k, v in papers.items()}
    by_gene = defaultdict(list)
    for (t, g), n in counts.items():
        by_gene[g].append((t, n))

    def specific_enough(t, g, n):
        for other, n_other in by_gene[g]:
            if n_other >= specificity_ratio * n and not onto.compatible(t, other):
                return False
        return True

    rows = [(t, g, n) for (t, g), n in counts.items()
            if n >= min_papers and g not in _negatives_for(t) and specific_enough(t, g, n)]
    ref = pd.DataFrame(rows, columns=["cl_id", "gene", "n_papers"])
    ref["cell_type"] = ref["cl_id"].map(onto.label)
    return ref.sort_values(["cl_id", "n_papers"], ascending=[True, False]).reset_index(drop=True)


def markers_for(term: str, ref: pd.DataFrame, min_genes: int = 3, max_genes: int = 10,
                available_genes=None):
    """Marker genes for a CL term, and where they came from.

    Uses the term's own consensus markers; if fewer than `min_genes` are available, falls back
    to the closest ancestor that has enough. Returns (genes, source) where source is
    'own', 'ancestor:<CL id>' or 'none'.
    """
    if not onto.is_cl(term):
        return [], "none"
    by_term = ref.groupby("cl_id")["gene"].apply(list).to_dict()
    negatives = _negatives_for(term)  # never use a gene the label is defined NOT to express

    def usable(t):
        genes = [g for g in by_term.get(t, []) if g not in negatives]
        if available_genes is not None:
            genes = [g for g in genes if g in available_genes]
        return genes[:max_genes]

    genes = usable(term)
    if len(genes) >= min_genes:
        return genes, "own"
    for anc in onto.ancestors_by_distance(term):
        if anc == onto.ROOT:
            break
        genes = usable(anc)
        if len(genes) >= min_genes:
            return genes, f"ancestor:{anc}"
    return [], "none"
