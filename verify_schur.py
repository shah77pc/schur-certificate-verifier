"""Independently verify the coloring and reverse-unit-propagation proof."""

import argparse
from collections import defaultdict
from hashlib import file_digest
import json
from pathlib import Path


class Propagation:
    """Maintain two watched literals per non-unit clause."""

    def __init__(self):
        self.units = set()
        self.watch = defaultdict(set)
        self.clauses = []

    def add(self, clause):
        if len(clause) == 1:
            self.units.add(clause[0])
        elif len(clause) >= 2:
            index = len(self.clauses)
            self.clauses.append(list(clause))
            for literal in clause[:2]:
                self.watch[literal].add(index)
        else:
            raise ValueError("An empty clause is only allowed at the proof conclusion")

    def refutes(self, assumptions):
        queue = list(self.units.union(assumptions))
        values = set(queue)
        if any(-literal in values for literal in values):
            return True
        for literal in queue:
            false = -literal
            for index in tuple(self.watch[false]):
                clause = self.clauses[index]
                if clause[0] == false:
                    clause[0], clause[1] = clause[1], clause[0]
                other = clause[0]
                if other in values:
                    continue
                for position in range(2, len(clause)):
                    replacement = clause[position]
                    if -replacement not in values:
                        clause[1], clause[position] = replacement, false
                        self.watch[false].remove(index)
                        self.watch[replacement].add(index)
                        break
                else:
                    if -other in values:
                        return True
                    values.add(other)
                    queue.append(other)
        return False


def validate_coloring(report):
    colors = report["colors"]
    if len(colors) != report["n"] or set(colors) != {0, 1, 2}:
        raise ValueError("Invalid coloring")
    for color, terms in enumerate((2, 2, report["u"] - 1)):
        elements = [i for i, actual in enumerate(colors, 1) if color == actual]
        bits = (1 << (len(colors) + 1)) - 1
        sums = 1
        for _ in range(terms):
            reach = 0
            for element in elements:
                reach |= sums << element
            sums = reach & bits
        if any(sums & (1 << i) for i in elements):
            raise ValueError(f"Color {color} contains a forbidden sum")
    return "".join(map(str, colors))


def validate_cnf(report, path):
    n, u = report["n"], report["u"]
    needed = []
    for j in range(n):
        a, b, c = (3*j + k for k in (1, 2, 3))
        needed.extend(((a, b, c), (-a, -b), (-a, -c), (-b, -c)))
        needed.append((-b, *range(1, a, 3)))
    for z in range(2, n+1):
        for y in range((z+1) // 2, z):
            x = z-y
            for color in (1, 2):
                needed.append(tuple({-(3*(j-1)+color) for j in (x, y, z)}))
    for lemma in report["cuts"]:
        numbers, target = lemma["summands"], lemma["target"]
        if len(numbers) + 1 != u or sum(numbers) != target or not (0 < min(numbers) <= target <= n):
            raise ValueError("Invalid arithmetic cut")
        needed.append(tuple({-3*j for j in (*numbers, target)}))

    with path.open(encoding="ascii") as stream:
        if stream.readline().split() != ["p", "cnf", str(3*n), str(len(needed))]:
            raise ValueError("Wrong DIMACS header")
        clauses = []
        for line in stream:
            *values, end = map(int, line.split())
            if end != 0 or not values or any(v == 0 or abs(v) > 3*n for v in values):
                raise ValueError("Invalid DIMACS clause")
            clauses.append(tuple(dict.fromkeys(values)))
    if sorted(map(sorted, clauses)) != sorted(map(sorted, needed)):
        raise ValueError("CNF differs from the verified constraints")
    return clauses


def verify_proof(path, clauses, maxvar):
    state = Propagation()
    for clause in clauses:
        state.add(clause)
    additions = 0
    with path.open(encoding="ascii") as stream:
        for line_number, line in enumerate(stream, 1):
            text = line.split()
            if not text or text[0] == "d":
                continue  # Keeping a deleted clause preserves every checked implication.
            *values, end = map(int, text)
            if end != 0 or any(v == 0 or abs(v) > maxvar for v in values):
                raise ValueError(f"Invalid proof clause at line {line_number}")
            if not state.refutes(-v for v in values):
                raise ValueError(f"Clause at line {line_number} fails reverse unit propagation")
            additions += 1
            if not values:
                return additions
            state.add(tuple(dict.fromkeys(values)))
    raise ValueError("Proof did not derive a contradiction")


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upper_report", type=Path)
    parser.add_argument("lower_report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    upper = json.loads(args.upper_report.read_text(encoding="utf-8"))
    lower = json.loads(args.lower_report.read_text(encoding="utf-8"))
    if lower["n"] + 1 != upper["n"] or lower["u"] != upper["u"]:
        raise ValueError("The proofs must meet at a single threshold")
    coloring = validate_coloring(lower)
    cnf = args.upper_report.with_suffix(".cnf")
    drup = args.upper_report.with_suffix(".drup")
    clauses = validate_cnf(upper, cnf)
    additions = verify_proof(drup, clauses, 3 * upper["n"])
    result = {"threshold": upper["n"], "parameters": [3, 3, upper["u"]],
              "verified_coloring": coloring, "cnf_clauses": len(clauses),
              "verified_proof_additions": additions, "verified_sum_cuts": len(upper["cuts"]),
              "sha256": {path.name: digest(path) for path in (args.upper_report, args.lower_report, cnf, drup)}}
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
    print(result, flush=True)


if __name__ == "__main__":
    main()
