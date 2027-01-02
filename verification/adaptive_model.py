"""Check the direct-reader partition and reduction invariants with two solvers.

A build ordinal identifies a selected, non-NULL dimension occurrence. A
fact occurrence is arbitrary and fixed. Equal keys on different rows have
different ordinals, even across files. Input order and filtering are stable.
"""
from argparse import ArgumentParser
import json
from pathlib import Path

from index_publication import verify

WINDOW = """
(define-sort U () (_ BitVec 64))
(declare-const n U)
(declare-const lo U)
(declare-const i U)
(declare-const width U)
(declare-const matches Bool)
(declare-const clean Bool)
(declare-const admitted Bool)
(define-fun zero () U (_ bv0 64))
(assert (bvule n (_ bv9223372036854775807 64)))
(assert (bvule lo n))
(assert (bvult i n))
(assert (bvugt width zero))
(assert (bvule width (_ bv1048576 64)))
(define-fun skip () U (ite (bvult i lo) (bvsub lo i) zero))
(define-fun spent () U (ite (bvult i lo) zero (bvsub i lo)))
(define-fun take () U (ite (bvult spent width) (bvsub width spent) zero))
(define-fun keep () Bool (and (= skip zero) (distinct take zero)))
(define-fun trial () U (bvadd lo width))
(define-fun more () Bool (bvugt n trial))
(define-fun hi () U (ite more trial n))
(define-fun publish () Bool (and admitted clean))
(define-fun after () U (ite publish hi lo))
(define-fun counted () Bool (and matches (bvult i lo)))
(define-fun add () Bool (and matches publish keep))
(define-fun expected () Bool (and matches (bvult i after)))
"""

SUM = """
(define-sort U () (_ BitVec 64))
(define-sort S () (_ BitVec 129))
(declare-const c U)
(declare-const d U)
(define-fun rows ((n U)) S ((_ zero_extend 65) n))
(define-fun scale ((n U)) S (bvshl (rows n) (_ bv63 129)))
(declare-const value S)
; A signed 64-bit operand has magnitude at most 2^63. The triangle
; inequality therefore gives this premise even if some values are NULL.
(define-fun bound () S (bvadd (scale c) (scale d)))
(assert (and (bvsge value (bvneg bound)) (bvsle value bound)))
(define-fun total () U (bvadd c d))
(define-fun safe () Bool (bvuge total c))
(define-fun fits () Bool (= value ((_ sign_extend 1) ((_ extract 127 0) value))))
"""

RANK = """
(declare-const n (_ BitVec 64))
(declare-const last (_ BitVec 64))
(declare-const different Bool)
(assert (bvule n (_ bv131073 64)))
(assert (bvugt n (_ bv0 64)))
; If an arbitrary row has another byte the last bucket can hold at most n-1.
(assert (bvule last (bvsub n (ite different (_ bv1 64) (_ bv0 64)))))
"""


def obligations():
    # Base case and induction step for a single matching pair. A retry
    # can change the width. It cannot advance the committed prefix.
    for name,expr in (
        ("empty-prefix","(and (= lo zero) counted)"),
        ("skip-take-window","(xor keep (and (bvuge i lo) (bvult i hi)))"),
        ("no-double-count","(and counted add)"),
        ("prefix-preserved","(xor (or counted add) expected)"),
        ("no-commit-on-failure","(and (or (not admitted) (not clean)) (or add (distinct lo after)))"),
        ("lookahead","(xor more (bvult hi n))"),
        ("next-window-advances","(and publish more (bvule after lo))"),
        ("final-pair","(and publish (not more) (xor matches (or counted add)))"),
    ):
        yield name,WINDOW,expr,"unsat"
    yield "sum-bound",SUM,"(and safe (distinct bound (scale total)))","unsat"
    yield "exact-signed-128",SUM,"(and safe (not fits))","unsat"
    yield "uniform-pass",RANK,"(and different (= last n))","unsat"
    # These variants must have counterexamples. An inclusive right end
    # duplicates a pair. Retiring a failed batch loses it. Omitting the
    # count guard allows a sum outside signed 128-bit range.
    yield "broken-inclusive-end", WINDOW.replace("(bvult spent width)", "(bvule spent width)").replace(
        "(bvsub width spent)","(bvadd (bvsub width spent) (_ bv1 64))"), "(and add (= i hi))","sat"
    yield "broken-consume-failure",WINDOW.replace("(ite publish hi lo)","hi"),\
        "(and (not clean) (xor (or counted add) expected))","sat"
    yield "broken-unchecked-count",SUM,"(and (not safe) (= value (bvneg bound)) (not fits))","sat"
    yield "broken-near-uniform",RANK,"(and different (= last (bvsub n (_ bv1 64))))","sat"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--save",type=Path)
    args = parser.parse_args()
    report = verify(obligations)
    report.update(scope="Abstract window induction, aggregate width and radix pass. Assumes stable inputs, "
                        "correct filtering, counting and histogram construction. No I/O or whole-reader proof.")
    if args.save:
        with args.save.open("x") as f:
            json.dump(report,f,indent=2)
            f.write("\n")
    print(len(report["conditions"]),"model checks agreed including four counterexample controls.")
