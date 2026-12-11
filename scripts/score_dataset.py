"""Score the cell-type annotation of any .h5ad file.

Examples (run from the repo root):
    # a CELLxGENE dataset: labels are Cell Ontology IDs, gene symbols in var['feature_name']
    python scripts/score_dataset.py data/processed/<id>_sub20000.h5ad \
        --label-key cell_type_ontology_term_id --gene-symbol-key feature_name --no-raw

    # any other dataset whose labels are exact Cell Ontology names (e.g. "B cell")
    python scripts/score_dataset.py my_data.h5ad --label-key cell_type --labels-are-names

Writes <output>_per_label.csv and <output>_summary.csv (default output: results/<file name>).
Expression must be normalized + log-transformed.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd
import scanpy as sc

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from celltype_rel import ontology as onto  # noqa: E402
from celltype_rel.score import annotation_report  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("h5ad")
    ap.add_argument("--label-key", default="cell_type_ontology_term_id")
    ap.add_argument("--labels-are-names", action="store_true", help="map exact CL names to IDs")
    ap.add_argument("--gene-symbol-key", default=None, help="var column with gene symbols")
    ap.add_argument("--no-raw", action="store_true", help="use adata.X instead of adata.raw")
    ap.add_argument("--markers", default="data/processed/markers_blood.csv")
    ap.add_argument("--output", default=None)
    args = ap.parse_args()

    adata = sc.read_h5ad(args.h5ad)
    if "X_pca" not in adata.obsm:
        sc.pp.pca(adata, n_comps=30)
    ref = pd.read_csv(args.markers)
    mapper = (lambda x: onto.term_id(x) or x) if args.labels_are_names else None

    per, summary = annotation_report(adata, args.label_key, ref, label_to_cl=mapper,
                                     use_raw=not args.no_raw, gene_symbol_key=args.gene_symbol_key)
    out = Path(args.output or f"results/{Path(args.h5ad).stem}")
    out.parent.mkdir(parents=True, exist_ok=True)
    per.to_csv(f"{out}_per_label.csv", index=False)
    pd.DataFrame([summary]).to_csv(f"{out}_summary.csv", index=False)

    print(per.drop(columns="markers").to_string(index=False))
    print({k: round(v, 3) if isinstance(v, float) else v for k, v in summary.items()})


if __name__ == "__main__":
    main()
