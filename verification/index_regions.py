"""Safety of reusing a file-list region and rejecting impossible headers.

Two independent solvers check an arbitrary slice of physical group slots
and a separate arithmetic bound. The model assumes verified inputs.
It does not run the adapter or the ZeroLang binary.
"""
from pathlib import Path
import argparse
import json
from index_publication import verify


MEMBERSHIP="""
(define-sort Slots () (_ BitVec 64))
(define-fun empty () Slots (_ bv0 64))
(define-fun within ((a Slots) (b Slots)) Bool (= (bvand a b) a))
(declare-const oldLive Slots)
(declare-const live Slots)
(declare-const previousMatch Slots)
(declare-const currentMatch Slots)
(declare-const oldScan Slots)
(declare-const scan Slots)
(declare-const oldPosting Slots)
(declare-const posting Slots)
(declare-const corrupt Slots)
(declare-const unchanged Bool)
(declare-const sameLength Bool)
(declare-const routed Bool)
(declare-const present Bool)
(declare-const verified Bool)
(declare-const fits Bool)
; Unchanged means that the ordered (partition, child identity) inputs
; match. An equal file count alone implies no membership equivalence.
(define-fun facts () Bool
 (and (within previousMatch oldLive) (within currentMatch live)
      (within oldScan oldLive) (within scan live)
      (=> unchanged (and sameLength (= previousMatch currentMatch)
                         (= oldLive live) (= oldScan scan)))
      (within previousMatch (bvor oldScan oldPosting))
      (within currentMatch (bvor scan posting))
      (=> (not routed) (= (bvor currentMatch scan) empty))))
(define-fun useOld () Bool @reuse@)
(define-fun forced () Slots (ite useOld oldScan scan))
(define-fun hits () Slots (ite useOld oldPosting posting))
; An absent or invalid packet supplies no trustworthy membership.
(define-fun observed () Slots
 (ite present (ite verified (bvor hits @force@) corrupt) empty))
(define-fun accepted () Bool
 (and @budget@ (or (not routed) (and @available@ @valid@))))
(define-fun selected () Slots (ite routed (bvand observed @live@) empty))
(define-fun wrong () Bool
 (and accepted (or (not fits) (not (within (bvor currentMatch scan) selected))
                   (not (within selected live)))))
"""


def model(reuse='unchanged',force='forced',budget='fits',available='present',valid='verified',live='live'):
    return (MEMBERSHIP.replace('@reuse@',reuse).replace('@force@',force).replace('@budget@',budget)
            .replace('@available@',available).replace('@valid@',valid).replace('@live@',live))


# A valid frame has at most 16,000,000 bytes. Packets each hold up to
# 64 file slices and up to 256 indexed group positions. Mandatory groups
# do not consume indexed positions. The input caps keep all products and
# rounded numerators below 2^64, as in unbounded Python arithmetic.
CAPACITY="""
(define-sort Count () (_ BitVec 64))
(declare-const bytes Count)
(declare-const files Count)
(declare-const indexed Count)
(declare-const mandatory Count)
(declare-const packets Count)
(define-fun room () Bool
 (and (bvule bytes (_ bv16000000 64))
      (bvule packets bytes)
      (bvule (bvmul packets (_ bv88 64)) bytes)
      (bvule files (bvmul packets (_ bv64 64)))
      (bvule indexed (bvmul packets (_ bv256 64)))
      (bvule mandatory (_ bv4294967296 64))
      (bvule mandatory (bvmul files (_ bv4096 64)))))
(define-fun fileUnits () Count (bvlshr (bvadd files (_ bv63 64)) (_ bv6 64)))
(define-fun stripeUnits () Count (bvlshr (bvadd @groups@ (_ bv255 64)) (_ bv8 64)))
(define-fun need () Count (bvmul (_ bv88 64)
      (ite (bvugt fileUnits stripeUnits) fileUnits stripeUnits)))
(define-fun tooSmall () Bool (bvugt need bytes))
"""


def obligations():
    yield 'regional-coverage',model(),'(and facts wrong)','unsat'
    for name,expr in [('reuse','(and unchanged accepted routed (distinct currentMatch empty))'),
                      ('rebuild','(and (not unchanged) accepted routed (distinct selected empty))'),
                      ('skip','(and (not routed) (not present) accepted)'),
                      ('refusal','(and routed (not present) (not accepted) fits)')]:
        yield 'example-'+name,model(),f'(and facts {expr})','sat'
    for name,m in [('same-length',model(reuse='sameLength')),('omit-required',model(force='empty')),
                   ('missing-means-empty',model(available='true')),('skip-validation',model(valid='true')),
                   ('include-retired',model(live='(bvnot empty)')),('ignore-budget',model(budget='true'))]:
        yield 'broken-'+name,m,'(and facts wrong)','sat'
    yield 'safe-size-floor',CAPACITY.replace('@groups@','indexed'),'(and room tooSmall)','unsat'
    # One packet of a single mandatory file is allowed to cover 4096 groups.
    example='(and room tooSmall (= packets (_ bv1 64)) (= indexed (_ bv0 64)) (= files (_ bv1 64)) (= mandatory (_ bv4096 64)) (= bytes (_ bv1024 64)))'
    yield 'broken-count-mandatory',CAPACITY.replace('@groups@','(bvadd indexed mandatory)'),example,'sat'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save',type=Path)
    a=parser.parse_args()
    d=verify(obligations)
    d['scope']=('Abstract regional coverage and size floor. Assumes trusted source identities, '
                'posting coverage and routing. No proof of the adapter, storage or liveness.')
    if a.save:
        with a.save.open('x') as f:json.dump(d,f,indent=2)
    print(len(d['conditions']),'region model conditions agreed in both solvers')
