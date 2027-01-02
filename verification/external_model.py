"""Local invariants behind external SQL aggregation. Run through Z3 and Bitwuzla."""

import json
from argparse import ArgumentParser
from pathlib import Path

from index_publication import verify

# The logical tuple is (is_null(key), signed key, is_null(measure), signed
# measure). NULL slots have canonical zero data. The physical record is
# two 64-bit words and one flag byte, with zero padding in its top six bits.
PAIR = """
(define-sort U () (_ BitVec 64))
(declare-const k U)
(declare-const m U)
(declare-const b U)
(declare-const c U)
(declare-const nk (_ BitVec 1))
(declare-const nm (_ BitVec 1))
(declare-const nb (_ BitVec 1))
(declare-const nc (_ BitVec 1))
(define-fun canon ((n (_ BitVec 1)) (v U)) Bool (or (= n #b0) (= v (_ bv0 64))))
(assert (and (canon nk k) (canon nm m) (canon nb b) (canon nc c)))
(define-fun bias ((v U)) U (bvxor v #x8000000000000000))
(define-fun word ((i (_ BitVec 1)) (a U) (j (_ BitVec 1)) (d U)) (_ BitVec 136)
    (concat #b000000 (concat j (concat i (concat d a)))))
(define-fun digit ((i (_ BitVec 1)) (a U) (j (_ BitVec 1)) (d U)) (_ BitVec 130)
    (concat i (concat (bias a) (concat j (bias d)))))
(define-fun same () Bool (and (= k b) (= m c) (= nk nb) (= nm nc)))
(define-fun precedes () Bool
 (or (bvult nk nb)
     (and (= nk nb) (or (bvslt k b)
      (and (= k b) (or (bvult nm nc) (and (= nm nc) (bvslt m c))))))))
"""

# Consider one arbitrary group/value, not a checksum or a count for an
# entire run. The presence of the group survives even if the value is NULL.
UNION = """
(declare-const a Bool)
(declare-const b Bool)
(declare-const c Bool)
(declare-const defined Bool)
(declare-const memberA Bool)
(declare-const memberB Bool)
(declare-const memberC Bool)
(assert (and (=> memberA a) (=> memberB b) (=> memberC c)))
(define-fun meet ((g Bool) (v Bool)) (_ BitVec 2)
 (concat (ite g #b1 #b0) (ite (and defined v) #b1 #b0)))
(define-fun left () (_ BitVec 2) (meet a memberA))
(define-fun right () (_ BitVec 2) (meet b memberB))
(define-fun third () (_ BitVec 2) (meet c memberC))
(define-fun grouped () (_ BitVec 2) (bvor left right))
"""

# In a sorted key stream any two equal endpoints force an equal middle.
# This also covers a run boundary. The sort orders NULL after signed values.
ADJACENT = """
(declare-const old (_ BitVec 130))
(declare-const prev (_ BitVec 130))
(declare-const next (_ BitVec 130))
(assert (and (bvule old prev) (bvule prev next)))
"""

# A finished group is immutable. Its local rank is a lower bound on
# global rank. A partial group can still gain members and violates this.
RANK = """
(define-sort U () (_ BitVec 64))
(declare-const better U)
(declare-const extra U)
(declare-const limit U)
(assert (bvugt limit (_ bv0 64)))
(define-fun rank () (_ BitVec 65)
 (bvadd ((_ zero_extend 1) better) ((_ zero_extend 1) extra)))
"""
PARTIAL = """
(declare-const a (_ BitVec 8))
(declare-const b (_ BitVec 8))
(declare-const c (_ BitVec 8))
(assert (and (bvult a b) (bvult a c) (bvult b #x80) (bvult c #x80)))
; A is second to B in one chunk and second to C in another. Its
; disjoint members can still give it the highest combined total.
"""

ACCOUNT = """
(define-sort U () (_ BitVec 64))
(declare-const active U)
(declare-const offset U)
(declare-const bytes U)
(declare-const quota U)
(assert (and (bvule quota #x7ffffffffff00000) (bvule active quota)
             (bvule offset (bvadd quota (_ bv8 64))) (bvule bytes (_ bv1114144 64))))
(define-fun end () U (bvadd offset bytes))
(define-fun allocated () U (bvadd active end))
(define-fun pass () Bool (and (bvuge allocated active) (bvule allocated quota)))
(define-fun exact () (_ BitVec 66)
 (bvadd ((_ zero_extend 2) active)
        (bvadd ((_ zero_extend 2) offset) ((_ zero_extend 2) bytes))))
"""

BARRIER = """
(define-sort S () (_ BitVec 2))
(declare-const a S)
(declare-const b S)
(declare-const c S)
(declare-const enabled Bool)
(declare-const fresh Bool)
; 0 success, 1 capacity, 2 hard error or signal. No work is trusted
; until the waits are complete. Combine status by worst severity.
(assert (and (bvule a #b10) (bvule b #b10) (bvule c #b10)))
(define-fun join ((x S) (y S)) S (ite (bvult x y) y x))
(define-fun observed () S (join (join a b) c))
(define-fun retry () Bool (and enabled fresh (= observed #b01)))
"""

TREE = """
(define-sort U () (_ BitVec 64))
(declare-const n U)
(declare-const j U)
(assert (and (bvuge n (_ bv9 64)) (bvule n (_ bv256 64))
             (bvugt j (_ bv0 64)) (bvult j n)))
(define-fun left () U (bvshl j (_ bv1 64)))
(define-fun right () U (bvadd left (_ bv1 64)))
"""


def obligations():
    yield "wire-identity", PAIR, "(xor same (= (word nk k nm m) (word nb b nc c)))", "unsat"
    yield "scalar-bias", PAIR, "(xor (bvslt k b) (bvult (bias k) (bias b)))", "unsat"
    yield "radix-pair-order", PAIR, "(xor precedes (bvult (digit nk k nm m) (digit nb b nc c)))", "unsat"
    yield "broken-drop-null-bits", PAIR, "(and (not same) (= k b) (= m c))", "sat"
    yield "merge-members", UNION, "(distinct grouped (meet (or a b) (or memberA memberB)))", "unsat"
    yield (
        "merge-associative",
        UNION,
        "(distinct (bvor grouped third) (bvor left (bvor right third)))",
        "unsat",
    )
    yield "duplicate-idempotent", UNION, "(distinct left (bvor left left))", "unsat"
    yield "empty-group-present", UNION, "(and (or a b) (not defined) (distinct grouped #b10))", "unsat"
    yield (
        "broken-add-partial-counts",
        UNION,
        (
            """(and defined memberA memberB
      (distinct (bvadd (bvand left #b01) (bvand right #b01)) (bvand grouped #b01)))"""
        ),
        "sat",
    )
    yield "adjacent-suffices", ADJACENT, "(and (= old next) (distinct prev next))", "unsat"
    yield (
        "broken-unsorted-input",
        ADJACENT.split("(assert")[0],
        "(and (= old next) (distinct prev next))",
        "sat",
    )
    yield (
        "final-top-k",
        RANK,
        "(and (bvuge better limit) (bvult rank ((_ zero_extend 1) limit)))",
        "unsat",
    )
    yield "broken-local-top-one", PARTIAL, "(and (bvugt (bvadd a a) b) (bvugt (bvadd a a) c))", "sat"
    yield (
        "cursor-children",
        TREE,
        "(or (bvule left j) (bvuge right (bvadd n n)) (bvuge right (_ bv512 64)))",
        "unsat",
    )
    yield "scratch-position", ACCOUNT, "(bvult end offset)", "unsat"
    yield "live-file-budget", ACCOUNT, "(xor pass (bvule exact ((_ zero_extend 2) quota)))", "unsat"
    yield (
        "broken-charge-one-file",
        ACCOUNT,
        "(and (bvule end quota) (bvugt exact ((_ zero_extend 2) quota)))",
        "sat",
    )
    yield "status-order", BARRIER, "(distinct observed (join c (join b a)))", "unsat"
    yield (
        "only-capacity-retries",
        BARRIER,
        "(and retry (or (= a #b10) (= b #b10) (= c #b10) (not fresh)))",
        "unsat",
    )
    yield "broken-first-response", BARRIER, "(and enabled fresh (= a #b01) (not retry))", "sat"


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    report = verify(obligations)
    report["scope"] = (
        "Abstract sorted-run reduction over canonical keys, cursor bounds, retry status and "
        "two-file accounting under the parser limits. Assumes exact decoding, immutable inputs, "
        "valid sorted runs and correct I/O. Does not prove the implementation end to end."
    )
    if args.save:
        with args.save.open("x") as f:
            json.dump(report, f, indent=2)
            f.write("\n")
    print(len(report["conditions"]), "model checks agreed including six counterexample controls.")
