"""A single conditional catalog write with one rival and a diagnostic read.

Opaque names stand for distinct, immutable metadata locations. A rival may
commit before us using the same parent or after us using a fresh parent.
An unanswered request may linearize after the reader has already checked
the pointer. These are abstract storage assumptions, not an R2 proof.
"""
from pathlib import Path
import argparse
import json
from index_publication import verify


MODEL="""
(define-sort Id () (_ BitVec 64))
(define-sort Time () (_ BitVec 3))
(declare-const parent Id)
(declare-const proposal Id)
(declare-const rival Id)
(declare-const seen Id)
(declare-const writeAt Time)
(declare-const otherAt Time)
(declare-const readAt Time)
(declare-const reply Bool)
(declare-const readOK Bool)
(define-fun never () Time #b000)
(define-fun fired ((t Time)) Bool (distinct t never))
(define-fun before ((a Time) (b Time)) Bool (and (fired a) (bvult a b)))

; A committed rival represents a successful update to the pointer.
; We issue one CAS against parent. Time zero means the request never ran.
(define-fun prior () Id (ite (before otherAt writeAt) rival parent))
(define-fun won () Bool (and (fired writeAt) (= prior parent)))
(define-fun head () Id
 (ite (before otherAt readAt) rival
      (ite (and won (before writeAt readAt)) proposal parent)))
(define-fun ordered () Bool
 (and (fired readAt) (distinct writeAt readAt) (distinct otherAt readAt)
      (or (not (fired writeAt)) (distinct writeAt otherAt))
      (=> reply (before writeAt readAt))
      (=> readOK (= seen head))))
(define-fun facts () Bool (and ordered (distinct parent proposal rival)))
; A reliable reply means success or a definite precondition conflict.
; If a reply is lost, a fresh read of our unique location proves success.
(define-fun confirmed () Bool (ite reply (= prior parent) (and readOK (= seen proposal))))
(define-fun rejected () Bool (and reply (distinct prior parent)))
(define-fun unknown () Bool (not (or confirmed rejected)))
(define-fun laterHead () Bool (and (not reply) readOK (= seen rival)))
"""


def obligations():
    for name,error in [
        ('wrong-confirmation','(and confirmed (not won))'),
        ('wrong-rejection','(and rejected won)'),
        ('ambiguous-decision','(and confirmed rejected)'),
        ('lose-successful-readback','(and (not reply) readOK (= seen proposal) (not confirmed))'),
    ]:
        yield name,MODEL,'(and facts '+error+')','unsat'
    # All outcomes must be possible. The same visible head can conceal
    # opposite outcomes, even when the read was strongly consistent.
    for name,example in [
        ('direct-rejection','(and reply rejected)'),
        ('recovered','(and (not reply) confirmed)'),
        ('superseded-success','(and laterHead won unknown)'),
        ('other-writer-first','(and laterHead (not won) unknown)'),
        ('late-delivery','(and readOK unknown (= seen parent) won)'),
        ('lost-request','(and readOK unknown (= seen parent) (not won))'),
    ]:
        yield name,MODEL,'(and facts '+example+')','sat'
    for name,witness in [
        # If our first PUT succeeded, reusing its prior ETag can return 412.
        ('retry-conflict-means-lost','(and (not reply) won (= head proposal) (distinct head parent))'),
        ('new-head-means-success','(and laterHead (not won))'),
        ('different-head-means-failure','(and laterHead won)'),
        ('unchanged-means-failure','(and (not reply) readOK (= seen parent) won)'),
        ('ignore-read-error','(and (not reply) (not readOK) (= seen proposal) (not won))'),
    ]:
        yield 'broken-'+name,MODEL,'(and facts '+witness+')','sat'
    yield 'broken-reused-location',MODEL,'(and ordered (= proposal rival) (distinct proposal parent) confirmed (not won))','sat'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    result=verify(obligations)
    result.update(scope='One conditional pointer update, a diagnostic read and one rival. '
                  'Assumes linearizable storage, unique immutable locations and reliable definite replies. '
                  'No proof of transport, implementation or progress.')
    if args.save:
        with args.save.open('x') as f:json.dump(result,f,indent=2)
    print(len(result['conditions']),'catalog model checks agreed')
