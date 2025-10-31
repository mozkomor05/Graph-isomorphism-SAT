"""Graph generation utilities for creating test instances."""

from typing import List, Tuple, Optional
from random import Random
import networkx as nx
from .input_parser import GraphPair


def create_rng(seed: Optional[int] = None) -> Random:
    rng = Random()
    if seed is not None:
        rng.seed(seed)
    return rng


def generate_random_graph(n: int, num_edges: int, rng: Random) -> List[Tuple[int, int]]:
    """Generate a random graph with n vertices and exactly num_edges edges."""
    max_edges = n * (n - 1) // 2
    if num_edges > max_edges:
        num_edges = max_edges

    edges = set()
    while len(edges) < num_edges:
        u = rng.randint(0, n - 1)
        v = rng.randint(0, n - 1)
        if u != v:
            edge = (min(u, v), max(u, v))
            edges.add(edge)

    return list(edges)


def permute_edges(edges: List[Tuple[int, int]], n: int, rng: Random) -> List[Tuple[int, int]]:
    """Permute graph vertices using a random permutation."""
    perm = list(range(n))
    rng.shuffle(perm)
    return [(perm[u], perm[v]) for u, v in edges]


def generate_random_isomorphic(n: int, num_edges: Optional[int] = None, seed: Optional[int] = None) -> GraphPair:
    """
    Generate a pair of random isomorphic graphs.
    Creates a random graph and then permutes it to create an isomorphic copy.
    """
    rng = create_rng(seed)

    if num_edges is None:
        max_edges = n * (n - 1) // 2
        num_edges = rng.randint(max(1, max_edges // 4), max(1, 3 * max_edges // 4))

    edges1 = generate_random_graph(n, num_edges, rng)
    edges2 = permute_edges(edges1, n, rng)

    return GraphPair(n, edges1, n, edges2)


def generate_k_regular_pair(n: int, seed: Optional[int] = None) -> GraphPair:
    """
    Generate two k-regular graphs with random high k.

    With high k values, two different k-regular graphs are likely to be non-isomorphic,
    as there are many possible structures and a high probability they differ.
    """
    rng = create_rng(seed)
    k = (n - 1) // 2

    if n * k % 2 != 0:
        k -= 1

    seed1 = rng.randint(0, 2 ** 32 - 1)
    seed2 = rng.randint(0, 2 ** 32 - 1)

    g1 = nx.random_regular_graph(k, n, seed=seed1)
    g2 = nx.random_regular_graph(k, n, seed=seed2)

    edges1 = sorted([(min(u, v), max(u, v)) for u, v in g1.edges()])
    edges2 = sorted([(min(u, v), max(u, v)) for u, v in g2.edges()])

    return GraphPair(n, edges1, n, edges2)


def generate_random_pair_same_edges(n: int, seed: Optional[int] = None) -> GraphPair:
    """
    Generate two random graphs with the same number of edges.

    Both graphs have the same number of vertices and edges, but are independently
    generated, so they're likely to be non-isomorphic.
    """
    rng = create_rng(seed)

    max_edges = n * (n - 1) // 2
    num_edges = rng.randint(max(1, max_edges // 4), max(1, 3 * max_edges // 4))

    edges1 = generate_random_graph(n, num_edges, rng)
    edges2 = generate_random_graph(n, num_edges, rng)

    return GraphPair(n, edges1, n, edges2)
