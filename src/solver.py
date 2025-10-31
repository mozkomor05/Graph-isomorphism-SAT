import subprocess
from typing import List, Dict, Optional
from dataclasses import dataclass
from enum import IntEnum


class SATResult(IntEnum):
    SAT = 10
    UNSAT = 20


@dataclass
class CNFFormula:
    clauses: List[List[int]]
    nr_vars: int


def write_cnf_to_file(cnf: List[List[int]], nr_vars: int, output_name: str) -> None:
    """Write CNF formula to DIMACS format file."""
    with open(output_name, "w") as file:
        file.write("p cnf " + str(nr_vars) + " " + str(len(cnf)) + '\n')
        for clause in cnf:
            file.write(' '.join(str(lit) for lit in clause) + '\n')


def call_sat_solver(
        cnf: List[List[int]],
        nr_vars: int,
        output_name: str,
        solver_name: str,
        verbosity: int
) -> subprocess.CompletedProcess:
    """Call an external SAT solver on CNF formula."""
    write_cnf_to_file(cnf, nr_vars, output_name)

    return subprocess.run(
        ['./' + solver_name, '-model', '-verb=' + str(verbosity), output_name],
        stdout=subprocess.PIPE
    )


def parse_model_from_result(result: subprocess.CompletedProcess) -> Optional[List[int]]:
    """Parse SAT model from solver output."""
    if result.returncode == SATResult.UNSAT:
        return None
    if result.returncode != SATResult.SAT:
        return None

    model = []
    for line in result.stdout.decode('utf-8').split('\n'):
        if line.startswith("v"):
            parts = line.split()
            for part in parts[1:]:
                try:
                    val = int(part)
                    if val != 0:
                        model.append(val)
                except ValueError:
                    continue

    return model if model else None


def extract_mapping_from_model(model: List[int], encoder) -> Dict[int, int]:
    """Extract vertex mapping from SAT model."""
    mapping = {}
    for var in model:
        if var > 0:
            u, v = encoder.var_to_f(var)
            mapping[u] = v
    return mapping
