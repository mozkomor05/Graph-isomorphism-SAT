#!/usr/bin/env python3

from argparse import ArgumentParser
from src.input_parser import load_instance
from src.encoder import encode_graph_isomorphism
from src.solver import call_sat_solver, parse_model_from_result, extract_mapping_from_model, SATResult
from src.output_formatter import print_result


def main():
    parser = ArgumentParser(description="Solve graph isomorphism using SAT solver")

    parser.add_argument(
        "-i",
        "--input",
        required=True,
        type=str,
        help="The instance file containing two graphs."
    )
    parser.add_argument(
        "-o",
        "--output",
        default="formula.cnf",
        type=str,
        help="Output file for the DIMACS format (i.e. the CNF formula)."
    )
    parser.add_argument(
        "-s",
        "--solver",
        default="glucose-syrup",
        type=str,
        help="The SAT solver to be used."
    )
    parser.add_argument(
        "-v",
        "--verb",
        default=1,
        type=int,
        choices=range(0, 2),
        help="Verbosity of the SAT solver used."
    )
    parser.add_argument(
        "--visualize",
        action="store_true",
        help="Show graph visualization using matplotlib"
    )

    args = parser.parse_args()

    graphs = load_instance(args.input)

    encoding = encode_graph_isomorphism(graphs.n1, graphs.edges1, graphs.n2, graphs.edges2)
    result = call_sat_solver(encoding.cnf, encoding.nr_vars, args.output, args.solver, args.verb)
    print_result(result, encoding.encoder, graphs.edges1, graphs.edges2)

    if args.visualize:
        try:
            from src.visualizer import visualize_graphs
            model = parse_model_from_result(result)
            mapping = extract_mapping_from_model(model, encoding.encoder) if model else None
            print("Visualisation of mapping:")
            visualize_graphs(graphs.n1, graphs.edges1, graphs.n2, graphs.edges2, mapping=mapping)
        except ImportError:
            print("\nVisualization requires matplotlib. Install with: pip install matplotlib")


if __name__ == "__main__":
    main()
