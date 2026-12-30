# Schur Certificate Verifier

I wrote this dependency-free Python verifier to check finite generalized Schur coloring certificates independently. I wanted the arithmetic constraints and proof steps to be inspectable without requiring a solver or network connection.

The verifier checks a lower coloring witness, reconstructs the corresponding upper-bound DIMACS constraints (including checks on externally supplied arithmetic sum cuts), and replays reverse unit propagation additions until a contradiction is established. It does not search for colorings or generate proof certificates.

## Usage

Python 3.11 or later is required. There are no third-party packages.

```sh
python verify_schur.py upper.json lower.json result.json
```

Supply your own upper and lower JSON reports. The upper report describes the finite instance and supplied cuts; its companion DIMACS and DRUP files must share the same stem (`upper.cnf` and `upper.drup`). The lower report describes the coloring witness. The output file must not already exist. See the source for the exact input validation.

This repository contains the verifier and synthetic smoke tests only; it contains no precomputed certificates, datasets, or reported mathematical thresholds.

## Tests

```sh
python -B -m unittest -v test_verify_schur
```

The tests exercise a valid miniature coloring, rejection of a forbidden sum, an implied literal, and satisfiable assumptions. They are not evidence of any general theorem.
