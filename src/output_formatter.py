from typing import List, Tuple, Dict
from .solver import parse_model_from_result, extract_mapping_from_model, SATResult


def verify_isomorphism(
        mapping: Dict[int, int],
        edges1: List[Tuple[int, int]],
        edges2: List[Tuple[int, int]]
) -> Tuple[bool, List[str]]:
    """Verify that mapping preserves all edges."""
    edges1_set = set()
    for u, w in edges1:
        edges1_set.add((u, w))
        edges1_set.add((w, u))

    edges2_set = set()
    for v, x in edges2:
        edges2_set.add((v, x))
        edges2_set.add((x, v))

    errors = []
    for u, w in edges1:
        v = mapping.get(u)
        x = mapping.get(w)
        if v is not None and x is not None:
            if (v, x) not in edges2_set:
                errors.append(f"Edge ({u},{w}) maps to ({v},{x}) which is not in Graph2!")

    return len(errors) == 0, errors


def print_result(
        result,
        encoder,
        edges1: List[Tuple[int, int]],
        edges2: List[Tuple[int, int]]
) -> None:
    """Print isomorphism result with verification."""
    for line in result.stdout.decode('utf-8').split('\n'):
        print(line)

    print()
    print("##################################################################")
    print("###########[ Graph Isomorphism Result ]###########################")
    print("##################################################################")
    print()

    if result.returncode == SATResult.UNSAT:
        print("The graphs are NOT isomorphic.")
        return

    if result.returncode != SATResult.SAT:
        print("Solver returned unexpected result.")
        return

    model = parse_model_from_result(result)
    if model is None:
        print("Failed to parse model from solver output.")
        return

    print("The graphs ARE isomorphic!")
    print()
    print("Isomorphism mapping (Graph1 vertex -> Graph2 vertex):")

    mapping = extract_mapping_from_model(model, encoder)
    for u, v in mapping.items():
        print(f"  {u} -> {v}")

    print()
    print("Verification:")
    valid, errors = verify_isomorphism(mapping, edges1, edges2)

    if valid:
        print("  All edges preserved correctly!")
    else:
        for error in errors:
            print(f"  ERROR: {error}")
