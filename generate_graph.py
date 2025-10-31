#!/usr/bin/env python3
import argparse
import sys
from src.generation import (
    generate_random_isomorphic,
    generate_k_regular_pair,
    generate_random_pair_same_edges,
)
from src.input_parser import serialize_instance


def main():
    parser = argparse.ArgumentParser(
        description='Generate graph isomorphism problem instances',
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )

    parser.add_argument('n', type=int, help='Number of vertices in each graph')
    parser.add_argument('--seed', type=int, default=None, help='Random seed for reproducibility')

    type_group = parser.add_mutually_exclusive_group(required=True)
    type_group.add_argument('--isomorphic', action='store_true',
                            help='Generate isomorphic graphs (guaranteed SAT)')
    type_group.add_argument('--regular', action='store_true',
                            help='Generate k-regular graph pair (likely UNSAT for high N)')
    type_group.add_argument('--random', action='store_true',
                            help='Generate random graphs with same edges (likely UNSAT for high N)')

    args = parser.parse_args()

    if args.n < 1:
        print("Error: n must be at least 1", file=sys.stderr)
        sys.exit(1)

    if args.isomorphic:
        graphs = generate_random_isomorphic(args.n, seed=args.seed)
    elif args.regular:
        graphs = generate_k_regular_pair(args.n, seed=args.seed)
    elif args.random:
        graphs = generate_random_pair_same_edges(args.n, seed=args.seed)
    else:
        print("Error: Must specify graph type", file=sys.stderr)
        sys.exit(1)

    print(serialize_instance(graphs), end='')


if __name__ == '__main__':
    main()
