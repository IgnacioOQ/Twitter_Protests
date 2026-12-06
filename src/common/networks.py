"""Weighted retweet networks, built from a table of retweets.

Shared by both pipelines; the column names are the pipeline's and are passed in.
Ids are mapped to integers once, so a table of tens of millions of retweets is
counted in arrays rather than in Python dictionaries. Connected components come
from SciPy, which both Colab and the core requirements provide.

The node set follows the BLM legacy method (blm/BLM_LEGACY.md): a node is a user
who wrote at least one original tweet. An edge runs from the original tweet's
author to the retweeter, weighted by the number of retweets, and is kept only
when the retweeter is also an author; a user retweeting themselves adds nothing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components


@dataclass(frozen=True)
class RetweetNetwork:
    """``ids[i]`` is the user id of node ``i``; edge ``k`` runs ``src[k] -> dst[k]`` with ``weight[k]``."""

    ids: np.ndarray
    src: np.ndarray
    dst: np.ndarray
    weight: np.ndarray

    @property
    def n_nodes(self) -> int:
        """Nodes that carry at least one edge (an author with no edge is not a node)."""
        return int(np.union1d(self.src, self.dst).size)

    def edges_frame(self, author_column: str = "author_id", retweeter_column: str = "retweeter_id") -> pd.DataFrame:
        return pd.DataFrame({author_column: self.ids[self.src], retweeter_column: self.ids[self.dst],
                             "weight": self.weight})


def retweet_network(chunks: Callable[[], Iterable[pd.DataFrame]], author: str, retweeter: str) -> RetweetNetwork:
    """The weighted author -> retweeter network from a retweet table read in chunks.

    *chunks* is called twice and must return a fresh iterable of DataFrames each
    time (for example ``lambda: pd.read_csv(path, usecols=[...], dtype=str,
    chunksize=...)``): the first pass collects the authors, the second counts the
    edges between them.
    """
    authors: set[str] = set()
    for chunk in chunks():
        authors.update(chunk[author].dropna().unique())
    ids = np.array(sorted(authors), dtype=object)
    index = pd.Index(ids)
    n = len(ids)
    pairs = []
    for chunk in chunks():
        a = index.get_indexer(chunk[author])
        r = index.get_indexer(chunk[retweeter])
        keep = (a >= 0) & (r >= 0) & (a != r)
        pairs.append(a[keep].astype(np.int64) * n + r[keep])
    codes, weight = np.unique(np.concatenate(pairs) if pairs else np.empty(0, np.int64), return_counts=True)
    return RetweetNetwork(ids=ids, src=codes // n, dst=codes % n, weight=weight.astype(np.int64))


def giant_component(network: RetweetNetwork, connection: str = "strong") -> RetweetNetwork:
    """The largest connected component, with its edges; ``connection`` is ``"strong"`` or ``"weak"``.

    Only nodes that carry an edge are considered, as in a graph built from its
    edge list. igraph's ``giant()`` on a directed graph uses strong components.
    """
    n = len(network.ids)
    adjacency = csr_matrix((np.ones(len(network.src), dtype=np.int8), (network.src, network.dst)), shape=(n, n))
    _, labels = connected_components(adjacency, directed=True, connection=connection)
    on_edges = np.union1d(network.src, network.dst)
    if on_edges.size == 0:
        return network
    sizes = np.bincount(labels[on_edges])
    largest = int(np.argmax(sizes))
    inside = labels == largest
    keep = inside[network.src] & inside[network.dst]
    return RetweetNetwork(ids=network.ids, src=network.src[keep], dst=network.dst[keep], weight=network.weight[keep])
