"""Cell Ontology helpers built on cellxgene-ontology-guide.

Typical use:
    from celltype_rel.ontology import label, depth, relation, specificity
    label("CL:0000236")                     # 'B cell'
    specificity("CL:0000236")               # 0.43  (0 = vague, 1 = most specific)
    relation("CL:0000236", "CL:0000787")    # 'compatible' (memory B cell is a kind of B cell)
"""
import math
from functools import lru_cache

from cellxgene_ontology_guide.ontology_parser import OntologyParser

ROOT = "CL:0000000"  # "cell": every cell type descends from it
UNKNOWN = "unknown"  # CELLxGENE's value when authors could not assign a type


@lru_cache(maxsize=1)
def parser() -> OntologyParser:
    return OntologyParser()


def is_cl(term_id) -> bool:
    return isinstance(term_id, str) and term_id.startswith("CL:")


@lru_cache(maxsize=None)
def label(term_id: str) -> str:
    if not is_cl(term_id):
        return str(term_id)
    return parser().get_term_label(term_id)


@lru_cache(maxsize=None)
def term_id(label_text: str):
    """Exact Cell Ontology label -> CL ID (None if there is no exact match)."""
    return parser().get_term_id_by_label(label_text, "CL")


@lru_cache(maxsize=None)
def ancestors(term_id: str) -> frozenset:
    if not is_cl(term_id):
        return frozenset()
    return frozenset(parser().get_term_ancestors(term_id))


@lru_cache(maxsize=None)
def descendants(term_id: str) -> frozenset:
    if not is_cl(term_id):
        return frozenset()
    return frozenset(parser().get_term_descendants(term_id))


@lru_cache(maxsize=None)
def ancestors_by_distance(term_id: str) -> list:
    """Ancestors sorted from closest (parent) to furthest (root)."""
    if not is_cl(term_id):
        return []
    dist = parser().get_term_ancestors_with_distances(term_id)
    return sorted(dist, key=dist.get)


@lru_cache(maxsize=1)
def _n_cell_terms() -> int:
    return len(parser().get_term_descendants(ROOT)) + 1


def depth(term_id: str) -> int:
    """Number of ancestors: a simple proxy for how specific a label is."""
    return len(ancestors(term_id))


@lru_cache(maxsize=None)
def specificity(term_id: str) -> float:
    """How specific a label is, from 0 (vague) to 1 (most specific).

    Information content based on the ontology: a term with many descendants
    ("leukocyte", 572 descendants) is vague; a term with none (a leaf) is maximally specific.
        specificity = 1 - log(1 + n_descendants) / log(n_cell_terms)
    'unknown' and anything that is not a CL term get 0.
    """
    if not is_cl(term_id):
        return 0.0
    n_desc = len(descendants(term_id))
    return 1.0 - math.log(1 + n_desc) / math.log(_n_cell_terms())


def relation(pred: str, true: str) -> str:
    """Compare two CL terms.

    'exact'      same term
    'compatible' one is an ancestor of the other (a granularity difference)
    'conflict'   neither contains the other (a real disagreement)
    """
    if pred == true:
        return "exact"
    if pred in ancestors(true) or true in ancestors(pred):
        return "compatible"
    return "conflict"


def compatible(a: str, b: str) -> bool:
    return relation(a, b) in ("exact", "compatible")


def parent(term_id: str):
    """The most specific direct parent (the parent with the highest specificity)."""
    if not is_cl(term_id):
        return None
    parents = parser().get_term_parents(term_id)
    if not parents:
        return None
    return max(parents, key=specificity)


def lowest_common_ancestor(a: str, b: str) -> list:
    """Most specific shared parent term(s) of two CL terms."""
    return parser().get_lowest_common_ancestors(a, b)
