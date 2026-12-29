"""Abstract safety obligations for one table version and a reader's pinned plan.

Neither solver is asked to execute Python, Iceberg, ZeroLang or R2. The model
assumes linearizable conditional updates, a trusted validator, immutable
objects and opaque, non-reused identifiers. Data values are arbitrary values
in finite sorts. A failed write or a duplicate ACK stutters. A lost ACK can
also follow any successful transition. There is no liveness assumption.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse,hashlib,json,shutil,subprocess
from toolchain import bitwuzla


# An open ticket is represented by (term, owner). Work and target identity
# are part of the record matched by the storage precondition. A successful
# replacement advances the term. Zero denotes absence, not an object digest.
FENCE="""
(define-sort Id () (_ BitVec 64))
(define-fun none () Id (_ bv0 64))
(define-fun maxTerm () Id #x7fffffffffffffff)
(define-fun inv ((k Id) (o Id) (c Id) (p Id)) Bool
  (and (bvule k maxTerm) (= (= k none) (= o none))
       (=> (= k none) (= c none)) (=> (distinct p none) (= c p))))
(declare-const term Id)
(declare-const owner Id)
(declare-const sealed Id)
(declare-const visible Id)
(declare-const ticketTerm Id)
(declare-const ticketOwner Id)
(declare-const actor Id)
(declare-const candidate Id)
(declare-const op (_ BitVec 2))
(declare-const validated Bool)
(declare-const sameTarget Bool)
(declare-const sameWork Bool)
(define-fun current () Bool (and (= term ticketTerm) (= owner ticketOwner)))
(define-fun claim () Bool
 (and (= op #b00) current sameTarget (= sealed none) (bvult term maxTerm) (distinct actor none)))
(define-fun seal () Bool
 (and (= op #b01) @cas@ (distinct term none) (= sealed none)
      sameTarget sameWork @valid@ (distinct candidate none)))
(define-fun install () Bool
 (and (= op #b10) sameTarget (distinct sealed none) (= visible none) @winner@))
(define-fun k1 () Id (ite claim (bvadd term (_ bv1 64)) term))
(define-fun o1 () Id (ite claim actor owner))
(define-fun c1 () Id (ite seal candidate sealed))
(define-fun p1 () Id (ite install candidate visible))
(define-fun unchanged () Bool
 (and (= term k1) (= owner o1) (= sealed c1) (= visible p1)))
(define-fun valid () Bool (inv term owner sealed visible))
(define-fun safety () Bool
 (and (inv k1 o1 c1 p1) (bvule term k1)
      (=> (distinct sealed none) (and (= term k1) (= owner o1) (= sealed c1)))
      (=> (distinct visible none) (= visible p1))
      (=> (distinct sealed c1)
          (and current sameTarget sameWork validated (= sealed none) (distinct term none)))
      (=> (distinct visible p1) (and sameTarget (= p1 sealed) (distinct sealed none)))
      (=> (not sameTarget) unchanged)
      (=> (and (not current) (or (= op #b00) (= op #b01))) unchanged)))
"""


def fence(cas='current',valid='validated',winner='(= candidate sealed)'):
    return FENCE.replace('@cas@',cas).replace('@valid@',valid).replace('@winner@',winner)


# One group, with an arbitrary number of other groups abstracted away.
# Surviving immutable groups may have old false positives. An authenticated
# plan is complete only for its own version, key and layout. Missing coverage
# is mandatory even after a timeout. An expired pin cannot return a result.
READER="""
(declare-const isLive Bool)
(declare-const added Bool)
(declare-const unverified Bool)
(declare-const match Bool)
(declare-const oldHit Bool)
(declare-const newHit Bool)
(declare-const cachedHit Bool)
(declare-const cached Bool)
(declare-const samePin Bool)
(declare-const sameKey Bool)
(declare-const sameLayout Bool)
(declare-const ready Bool)
(declare-const admissible Bool)
(define-fun exactPin () Bool (and samePin sameKey sameLayout))
(define-fun forced () Bool (or unverified (and (not ready) added)))
(define-fun facts () Bool
 (and (=> match isLive)
      (=> (and match (not added) (not unverified)) oldHit)
      (=> (and ready match (not unverified)) newHit)
      (=> (and cached exactPin match) cachedHit)))
(define-fun useCache () Bool (and cached @same@))
(define-fun chosen () Bool
 (and @live@ (ite useCache cachedHit (or @forced@ (ite ready newHit oldHit)))))
(define-fun safety () Bool
 (=> admissible (and (=> match chosen) (=> chosen isLive))))
"""


def reader(same='exactPin',live='isLive',forced='forced'):
    return READER.replace('@same@',same).replace('@live@',live).replace('@forced@',forced)


def obligations():
    yield 'initial-state',fence(),'(not (inv none none none none))','unsat'
    yield 'one-step-preserves-safety',fence(),'(and valid (not safety))','unsat'
    for name,possible in [('claim','(and claim (= term none))'),('takeover','(and claim (distinct term none))'),
                          ('seal','seal'),('install','install')]:
        yield name+'-reachable',fence(),f'(and valid {possible})','sat'
    for name,model in [('detached-ownership-check',fence(cas='true')),
                       ('accept-unverified-draft',fence(valid='true')),
                       ('install-different-root',fence(winner='true'))]:
        yield 'broken-'+name,model,'(and valid (not safety))','sat'
    yield 'pinned-group-coverage',reader(),'(and facts (not safety))','unsat'
    for name,model in [('stale-version',reader(same='(and sameKey sameLayout)')),
                       ('different-query',reader(same='(and samePin sameLayout)')),
                       ('skip-uncovered-addition',reader(forced='unverified')),
                       ('keep-retirements',reader(live='true'))]:
        yield 'broken-'+name,model,'(and facts (not safety))','sat'


def verify(checks=obligations):
    binaries=[shutil.which('z3'),bitwuzla()]
    if not binaries[0]:raise RuntimeError('Z3 required')
    out=dict(scope='Abstract safety model only. No proof of implementation, storage or progress.',
             conditions=[])
    with TemporaryDirectory() as folder:
        for name,model,expr,expected in checks():
            text='(set-logic QF_BV)\n'+model+'\n(assert '+expr+')\n(check-sat)\n(exit)\n'
            path=Path(folder)/(name+'.smt2')
            path.write_text(text)
            row=dict(name=name,expected=expected,formula=hashlib.sha256(text.encode()).hexdigest())
            for binary in binaries:
                check=subprocess.run([binary,path],capture_output=True,text=True,timeout=20)
                value=check.stdout.strip()
                if value!=expected or check.returncode not in (0,10 if value=='sat' else 20):
                    raise ValueError((name,binary,value,check.stderr))
                row[Path(binary).name]=value
            out['conditions'].append(row)
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--save',type=Path)
    a=p.parse_args()
    result=verify()
    if a.save:
        with a.save.open('x') as f:json.dump(result,f,indent=2)
    print(len(result['conditions']),'model obligations agreed, including',
          sum(q['name'].startswith('broken-') for q in result['conditions']),'broken controls')
