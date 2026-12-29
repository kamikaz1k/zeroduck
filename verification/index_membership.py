"""Link the specifications of the posting writer, tail merge and SQL reader.

For one arbitrary 256-bit row, mark an arbitrary slot with byte operations.
Compare arbitrary other slots through two independent word views. These are
SMT-LIB obligations on the formats, not an interpretation of Python or ARM.
Together with the machine contracts and a guest round trip these check three
different parts of the same claim.
"""
from pathlib import Path
import argparse
import json
from index_publication import verify


FORMAT="""
(define-sort Bits () (_ BitVec 256))
(declare-const before Bits)
(declare-const written (_ BitVec 8))
(declare-const queried (_ BitVec 8))
(define-fun wi () Bits ((_ zero_extend 248) written))
(define-fun qi () Bits ((_ zero_extend 248) queried))
(define-fun bit ((x Bits)) (_ BitVec 1) ((_ extract 0 0) (bvlshr x qi)))

; Writer replaces byte i/8 with old | (1 << (i%8)).
(define-fun byteStart () Bits (bvand wi (_ bv248 256)))
(define-fun local () (_ BitVec 8) (bvand written #x07))
(define-fun oldByte () (_ BitVec 8) ((_ extract 7 0) (bvlshr before byteStart)))
(define-fun newByte () (_ BitVec 8) (bvor oldByte (bvshl #x01 @local@)))
(define-fun keep () Bits (bvand before (bvnot (bvshl (_ bv255 256) byteStart))))
(define-fun after () Bits (bvor keep (bvshl ((_ zero_extend 248) newByte) byteStart)))
(define-fun want () (_ BitVec 1) (ite (= written queried) #b1 (bit before)))

; The merge reads one little-endian word of 32 bits. The reader's
; separate framing extracts a word of 64 bits. Low slot bits are offsets.
(define-fun merged () (_ BitVec 32)
 ((_ extract 31 0) (bvlshr after (bvand qi (_ bv@merge@ 256)))))
(define-fun lane () (_ BitVec 64)
 ((_ extract 63 0) (bvlshr after (bvand qi (_ bv@lane@ 256)))))
(define-fun mergeBit () (_ BitVec 1)
 ((_ extract 0 0) (bvlshr merged ((_ zero_extend 27) ((_ extract 4 0) queried)))))
(define-fun sqlBit () (_ BitVec 1)
 ((_ extract 0 0) (bvlshr lane ((_ zero_extend 58) ((_ extract 5 0) queried)))))
"""


def layout(local='local',merge=224,lane=192):
    return FORMAT.replace('@local@',local).replace('@merge@',str(merge)).replace('@lane@',str(lane))


def obligations():
    # Quantification is by free constants and unsatisfiability of the negation.
    yield 'byte-preserves-neighbours',layout(),'(distinct (bit after) want)','unsat'
    yield 'merge-word-selects-slot',layout(),'(distinct mergeBit (bit after))','unsat'
    yield 'reader-lane-selects-slot',layout(),'(distinct sqlBit (bit after))','unsat'
    yield 'broken-reversed-byte',layout(local='(bvxor local #x07)'),'(distinct (bit after) want)','sat'
    yield 'broken-merge-word',layout(merge=192),'(distinct mergeBit (bit after))','sat'
    yield 'broken-reader-lane',layout(lane=224),'(distinct sqlBit (bit after))','sat'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path)
    args=p.parse_args()
    result=verify(obligations)
    result.update(scope='One membership row in little-endian order, two arbitrary slot numbers, no I/O or loop proof.',
                  slots=256,word_bits=[8,32,64])
    if args.save:
        with args.save.open('x') as f:json.dump(result,f,indent=2)
    print('3 format implications and 3 negative controls agreed in both solvers')
