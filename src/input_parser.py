from typing import List, Tuple, NamedTuple


class GraphPair(NamedTuple):
    n1: int
    edges1: List[Tuple[int, int]]
    n2: int
    edges2: List[Tuple[int, int]]


def load_instance(input_file_name: str) -> GraphPair:
    """Load a graph pair from an instance file."""
    with open(input_file_name, "r") as file:
        lines = file.readlines()

    idx = 0
    n1 = int(lines[idx].strip())
    idx += 1
    m1 = int(lines[idx].strip())
    idx += 1

    edges1: List[Tuple[int, int]] = []
    for _ in range(m1):
        u, v = map(int, lines[idx].strip().split())
        edges1.append((u, v))
        idx += 1

    n2 = int(lines[idx].strip())
    idx += 1
    m2 = int(lines[idx].strip())
    idx += 1

    edges2: List[Tuple[int, int]] = []
    for _ in range(m2):
        u, v = map(int, lines[idx].strip().split())
        edges2.append((u, v))
        idx += 1

    return GraphPair(n1, edges1, n2, edges2)


def serialize_instance(graph_pair: GraphPair) -> str:
    """Serialize a GraphPair into an instance text format."""
    lines = [str(graph_pair.n1), str(len(graph_pair.edges1))]
    for u, v in graph_pair.edges1:
        lines.append(f"{u} {v}")

    lines.append(str(graph_pair.n2))
    lines.append(str(len(graph_pair.edges2)))
    for u, v in graph_pair.edges2:
        lines.append(f"{u} {v}")

    return '\n'.join(lines) + '\n'
