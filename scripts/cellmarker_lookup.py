"""Count CellMarker 2.0 markers for a few cell types (reproduces the table in notes/papers/hu.md).

Run from the repo root:  python scripts/cellmarker_lookup.py
Needs data/raw/cellmarker2_human.xlsx (CellMarker 2.0 > Download > Human cell markers).
"""
import pandas as pd

df = pd.read_excel("data/raw/cellmarker2_human.xlsx")
df["gene"] = df.Symbol.fillna(df.marker).astype(str).str.strip()
blood = df[(df.tissue_class == "Blood") & (df.cancer_type == "Normal")]

GROUPS = {
    "B cell": ["B cell"],
    "CD14+ monocyte": ["CD14+ monocyte", "CD14 monocyte", "CD14++CD16- monocyte", "Classical monocyte"],
    "NK cell": ["Natural killer cell"],
}

for name, cell_names in GROUPS.items():
    for scope, table in [("all tissues", df), ("blood", blood)]:
        sub = table[table.cell_name.isin(cell_names)]
        papers_per_marker = sub.groupby("gene").PMID.nunique().sort_values(ascending=False)
        print(f"{name:15s} {scope:11s} markers={len(papers_per_marker):4d} papers={sub.PMID.nunique():4d} "
              f"only-1-paper={(papers_per_marker <= 1).mean():.0%} >=5-papers={(papers_per_marker >= 5).sum()}")
    print("   top:", ", ".join(f"{g}({n})" for g, n in papers_per_marker.head(8).items()))
