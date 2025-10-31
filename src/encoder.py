from typing import List, Tuple, Set, NamedTuple


class EncodingResult(NamedTuple):
    cnf: List[List[int]]
    nr_vars: int
    encoder: 'GraphIsomorphismEncoder'


class GraphIsomorphismEncoder:
    """Encodes graph isomorphism as a SAT problem."""

    def __init__(self, n1: int, n2: int):
        self.n1 = n1
        self.n2 = n2

    def f_to_var(self, u: int, v: int) -> int:
        """Map vertex pair (u,v) to SAT variable index."""
        return u * self.n2 + v + 1

    def var_to_f(self, var: int) -> Tuple[int, int]:
        """Map SAT variable index back to vertex pair."""
        var = abs(var) - 1
        u = var // self.n2
        v = var % self.n2
        return u, v

    def encode(self, edges1: List[Tuple[int, int]], edges2: List[Tuple[int, int]]) -> Tuple[List[List[int]], int]:
        """Encode graph isomorphism as a CNF formula."""
        cnf = []
        nr_vars = self.n1 * self.n2

        # a) Each vertex in graph1 maps to exactly one vertex in graph2.

        # At least one
        for u in range(self.n1):
            clause = [self.f_to_var(u, v) for v in range(self.n2)]
            clause.append(0)
            cnf.append(clause)

        # At most one
        for u in range(self.n1):
            for v1 in range(self.n2):
                for v2 in range(v1 + 1, self.n2):
                    cnf.append([-self.f_to_var(u, v1), -self.f_to_var(u, v2), 0])

        # b) Each vertex in graph2 is mapped to by exactly one vertex in graph1.

        # At least one
        for v in range(self.n2):
            clause = [self.f_to_var(u, v) for u in range(self.n1)]
            clause.append(0)
            cnf.append(clause)

        # At most one
        for v in range(self.n2):
            for u1 in range(self.n1):
                for u2 in range(u1 + 1, self.n1):
                    cnf.append([-self.f_to_var(u1, v), -self.f_to_var(u2, v), 0])

        # c) Each edge in graph1 maps to an edge in graph2.
        edges1_set: Set[Tuple[int, int]] = set()
        for u, w in edges1:
            edges1_set.add((u, w))
            edges1_set.add((w, u))

        edges2_set: Set[Tuple[int, int]] = set()
        for v, x in edges2:
            edges2_set.add((v, x))
            edges2_set.add((x, v))

        for u, w in edges1:
            for v in range(self.n2):
                for x in range(self.n2):
                    if (v, x) not in edges2_set:
                        cnf.append([-self.f_to_var(u, v), -self.f_to_var(w, x), 0])

        # d) Each edge in graph2 is mapped to by an edge in graph1.
        for v, x in edges2:
            for u in range(self.n1):
                for w in range(self.n1):
                    if (u, w) not in edges1_set:
                        cnf.append([-self.f_to_var(u, v), -self.f_to_var(w, x), 0])

        return cnf, nr_vars


def encode_graph_isomorphism(
        n1: int,
        edges1: List[Tuple[int, int]],
        n2: int,
        edges2: List[Tuple[int, int]]
) -> EncodingResult:
    encoder = GraphIsomorphismEncoder(n1, n2)
    cnf, nr_vars = encoder.encode(edges1, edges2)
    return EncodingResult(cnf, nr_vars, encoder)
