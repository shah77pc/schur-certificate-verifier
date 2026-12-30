# Demo: the classic three-color Schur number

I included this small, independently constructed example so you can see what the verifier actually checks. This is a classical result, not a new mathematical discovery or a claim of novelty.

The question is whether we can color each integer from 1 to N with three colors without a monochromatic equation x + y = z. Repetition is allowed, so 5 + 5 = 10 also counts.

## Lower witness: 13 is possible

The three color classes in `lower.json` are:

- A: 1, 4, 10, 13
- B: 2, 3, 11, 12
- C: 5, 6, 7, 8, 9

The verifier independently checks each class for every forbidden sum.

## Upper certificate: 14 is impossible

For each integer j, SAT variables 3j-2, 3j-1 and 3j represent A, B and C.

The 217 clauses in `upper.cnf` consist of 56 exactly-one-color clauses, 14 interchangeable-color ordering clauses, and 147 monochromatic-sum prohibitions (49 possible unordered sum triples times three colors). The ordering clauses only require the first A to precede the first B, which is harmless because these colors are interchangeable. The third-color constraints are listed as externally supplied sum cuts in `upper.json`.

The short DRUP certificate has 179 reverse-unit-propagation additions ending with the empty clause. I constructed it by ordinary case splitting: conflicting branches yield a clause excluding those assumptions, and the two child clauses imply the corresponding parent clause. The checker verifies each step rather than trusting the procedure that produced it. This is just a fixed demonstration, not a new search algorithm.

Together, the valid witness at 13 and contradiction at 14 establish this finite case exactly. Under the usual maximum-size convention the Schur number S(3) equals 13; this checker reports the first impossible size, or threshold, 14.

## Replay

Python 3.11+; no extra packages or network connection.

```sh
cd examples/classical-s3
python -B ../../verify_schur.py upper.json lower.json checked.json
```

Choose a fresh output filename, because the verifier will not overwrite an existing file. The included `result.json` is the genuine result of a local replay. File hashes may differ if Git normalizes line endings on your platform; proof and coloring checks remain the same. `demo.svg` is a diagram generated from that checked result, not a screenshot or an invented metric.

The example proves only the stated finite case. It does not prove a universal formula or establish a novel bound.
