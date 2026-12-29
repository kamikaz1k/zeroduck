"""Check the abstraction used to omit a past retirement-only manifest.

A mask is an arbitrary slice of file identities, not an on-disk encoding.
Choosing a slice that includes a missing identity witnesses a lost file.
A zero *file* count excludes that identity. Zero rows need not do so.
"""
from pathlib import Path
import argparse
import json
from index_publication import verify


MODEL = """
(define-sort Files () (_ BitVec 64))
(define-fun empty () Files (_ bv0 64))
(declare-const adds Files)
(declare-const kept Files)
(declare-const gone Files)
(declare-const elsewhere Files)
(declare-const data Bool)
(declare-const current Bool)
(declare-const knownIDs Bool)
(declare-const knownAdds Bool)
(declare-const knownKept Bool)
(declare-const noAdds Bool)
(declare-const noKept Bool)
(declare-const zeroRows Bool)
(declare-const hasRetirements Bool)

; The visible bitsets are subsets of all entries in this manifest.
; Unknown counts say nothing. A known zero count must be truthful.
(define-fun valid () Bool
 (and (= (bvand adds kept) empty)
      (= (bvand (bvor adds kept) gone) empty)
      (=> (and knownAdds noAdds) (= adds empty))
      (=> (and knownKept noKept) (= kept empty))))
(define-fun past () Bool (and knownIDs (not current)))
(define-fun zeroFiles () Bool (and knownAdds noAdds knownKept noKept))
(define-fun skip () Bool @predicate@)
(define-fun remain () Files (bvor elsewhere (bvor adds kept)))
(define-fun after () Files (ite skip elsewhere remain))
(define-fun removed () Files (ite current gone empty))
(define-fun unsafe () Bool
 (or (distinct after remain)
     (and skip (or (not data) (distinct removed empty)
                   (and current (distinct adds empty))))))
"""


RULE = '(and data past zeroFiles zeroRows hasRetirements)'


def obligations():
    def model(rule):
        return MODEL.replace('@predicate@',rule)
    yield 'preserve-membership-and-changes',model(RULE),'(and valid unsafe)','unsat'
    yield 'leave-uncertain-open',model(RULE),'(and skip (not (and knownIDs knownAdds knownKept)))','unsat'
    for name,expr in [
            ('old-retirement','(and skip (distinct gone empty))'),
            ('current-removal','(and current data (distinct gone empty) (not skip))'),
            ('live-empty-file','(and data past zeroRows (distinct kept empty) (not skip))')]:
        yield name,model(RULE),'(and valid '+expr+')','sat'
    for name,mutation in [
            ('drop-current',RULE.replace(' past','')),
            ('allow-delete-manifest',RULE.replace(' data','')),
            ('only-row-counts',RULE.replace(' zeroFiles','')),
            ('ignore-existing',RULE.replace('zeroFiles','(and knownAdds noAdds)')),
            ('missing-means-zero',RULE.replace('zeroFiles','(and (or (not knownAdds) noAdds) (or (not knownKept) noKept))'))]:
        yield 'broken-'+name,model(mutation),'(and valid unsafe)','sat'
    # Establish that the trust assumption matters, even for the right rule.
    yield 'broken-lying-summary',model(RULE),'(and (not valid) skip unsafe (distinct adds empty) (= kept empty) (= gone empty))','sat'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',type=Path)
    a=parser.parse_args()
    d=verify(obligations)
    d['scope']=('One data manifest in a pinned version. Assumes authoritative zero counts, '
                'correct current status and immutable history. No proof of parsing, storage or implementation.')
    if a.save:
        with a.save.open('x') as f:json.dump(d,f,indent=2)
    print(len(d['conditions']),'manifest model conditions agreed in both solvers')
