"""Prove the net-delta rule by induction on events for one immutable path.

A trusted Iceberg inventory establishes the first action and identity. Once
a path has appeared in the log, even a cancelled pair constrains the next
action. An unrelated event is a stutter. Paths are independent for coverage,
but aggregate budgets or catalog validation may still reject a plan.
"""
from pathlib import Path
import argparse
import json
from index_publication import verify


# The operational state is {untouched, new, gone, cancelled back to present,
# cancelled back to absent}. The last two states retain the identity. Only
# equality matters for the identity, which stands for the full file descriptor.
MODEL = """
(define-sort Phase () (_ BitVec 3))
(define-fun untouched () Phase #b000)
(define-fun added () Phase #b001)
(define-fun removed () Phase #b010)
(define-fun restored () Phase #b011)
(define-fun transient () Phase #b100)
(declare-const base Bool)
(declare-const live Bool)
(declare-const seen Bool)
(declare-const state Phase)
(declare-const adding Bool)
(declare-const sameIdentity Bool)
(declare-const hit Bool)
(declare-const containsKey Bool)
(define-fun inv ((p Phase) (now Bool) (touched Bool)) Bool
 (ite touched
  (= p (ite base (ite now restored removed) (ite now added transient)))
  (and (= base now) (= p untouched))))
(define-fun legal () Bool (and (distinct live adding) sameIdentity))
(define-fun prior () Bool
 (and (inv state live seen) (=> @first@ legal)
      (=> hit base) (=> (and base containsKey) hit)))
(define-fun cancelled () Bool (or (= state restored) (= state transient)))
(define-fun duplicate () Bool
 (or (ite adding (= state added) (= state removed))
     (and @memory@ (ite adding (= state restored) (= state transient)))))
(define-fun accept () Bool
 (and (not duplicate) (or (= state untouched) @identity@)))
(define-fun cancel () Bool (ite adding (= state removed) (= state added)))
(define-fun after () Phase
 (ite cancel @reversal@ (ite adding added removed)))
(define-fun selectGroup () Bool
 (or @force@ (and hit @retain@)))
(define-fun preserves () Bool
 (and (= accept legal)
      (=> accept (and (inv after adding true)
                      (=> (and adding containsKey) selectGroup)
                      (=> selectGroup adding)))))
"""


def model(**changes):
    terms = dict(first='(not seen)', memory='true', identity='sameIdentity',
                 reversal='(ite adding restored transient)',
                 force='(= after added)', retain='(distinct after removed)')
    text = MODEL
    for key, value in (terms | changes).items():
        text = text.replace('@'+key+'@', value)
    return text


def obligations():
    yield 'initial', model(), '(not (inv untouched base false))', 'unsat'
    counterexample = '(and prior (not preserves))'
    yield 'delta-induction', model(), counterexample, 'unsat'
    # None of the legal successor phases is unreachable by construction.
    for p in ('added', 'removed', 'restored', 'transient'):
        yield p+'-reachable', model(), f'(and prior accept (= after {p}))', 'sat'
    for name, mutation in [
            ('invalid-first-action', dict(first='false')),
            ('forget-cancelled-direction', dict(memory='false')),
            ('ignore-changed-descriptor', dict(identity='(or cancelled sameIdentity)')),
            ('erase-cancellation', dict(reversal='untouched')),
            ('skip-new-group', dict(force='false')),
            ('keep-retired-group', dict(retain='true'))]:
        yield 'broken-'+name, model(**mutation), counterexample, 'sat'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save', type=Path)
    args = parser.parse_args()
    result = verify(obligations)
    result.update(scope='Per-path inductive model of accepted manifest changes and conservative group selection. '
                  'Assumes an authoritative first action, immutable descriptors and complete original postings. '
                  'No proof of code, catalog, traversal, capacity or liveness.')
    if args.save:
        with args.save.open('x') as f:
            json.dump(result, f, indent=2)
    print('2 safety obligations, 4 reachability checks and 6 broken controls agreed in both solvers')
