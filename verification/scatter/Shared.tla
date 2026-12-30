------------------------------- MODULE Shared -------------------------------
EXTENDS Naturals, FiniteSets
\* One coordinator, two queries, two indexed fragments per query.
\* A dispatch slot can be released before the provider stops running.
\* Each index costs one unit. Each data task costs one or three units.
CONSTANT Policy
VARIABLES indexed, active, sent, remote, done, published, calls, charged
vars == <<indexed, active, sent, remote, done, published, calls, charged>>
Queries == 1..2
Tasks == 1..4
Owner(t) == IF t <= 2 THEN 1 ELSE 2
Size(t) == IF t \in {1,3} THEN 3 ELSE 1
Weight(S) == Cardinality(S) + 2*Cardinality(S \cap {1,3})
None == <<0,0>>
WeightAttempts(S) == Cardinality(S) + 2*Cardinality({p \in S : p[1] \in {1,3}})
\* The conservative option retains both a slot and the data reservation
\* for any attempt without an accepted reply, even if it answers later.
Outstanding == {p \in Tasks \X (1..2) :
                 p[2] <= sent[p[1]] /\ done[p[1]] # <<Owner(p[1]),p[2]>>}

Init ==
  /\ indexed = {} /\ active = {} /\ remote = {} /\ published = {}
  /\ sent = [t \in Tasks |-> 0] /\ done = [t \in Tasks |-> None]
  /\ calls = 0 /\ charged = 0

Index(q) ==
  /\ q \notin indexed /\ charged < 12
  /\ indexed' = indexed \cup {q} /\ charged' = charged + 1
  /\ UNCHANGED <<active, sent, remote, done, published, calls>>

Start(t) ==
  /\ Owner(t) \in indexed
  /\ t \notin active /\ sent[t] < 2 /\ done[t] = None
  /\ (Policy = "slots" \/ Cardinality(active) < 2)
  /\ (Policy = "live" \/ Weight(active) + Size(t) <= 5)
  /\ (Policy = "calls" \/ calls < 5)
  /\ (Policy = "bytes" \/ charged + Size(t) <= 12)
  /\ (Policy # "hold" \/
        (Cardinality(Outstanding) < 2 /\ WeightAttempts(Outstanding) + Size(t) <= 5))
  /\ active' = active \cup {t}
  /\ sent' = [sent EXCEPT ![t] = @ + 1]
  /\ remote' = remote \cup {<<t, sent[t] + 1>>}
  /\ calls' = calls + 1 /\ charged' = charged + Size(t)
  /\ UNCHANGED <<indexed, done, published>>

Timeout(t) ==
  /\ t \in active
  /\ active' = active \ {t}
  /\ charged' = IF Policy = "refund" THEN charged - Size(t) ELSE charged
  /\ UNCHANGED <<indexed, sent, remote, done, published, calls>>

\* The delivery identity here abstracts verification of the exact pinned
\* task, query and attempt. A timed-out response may arrive arbitrarily late.
Receive(t,a,q) ==
  /\ <<t,a>> \in remote
  /\ (q = Owner(t) \/ Policy = "foreign")
  /\ remote' = remote \ {<<t,a>>}
  /\ IF t \in active /\ (a = sent[t] \/ Policy = "stale")
        THEN /\ done' = [done EXCEPT ![t] = <<q,a>>]
             /\ active' = active \ {t}
        ELSE UNCHANGED <<active, done>>
  /\ UNCHANGED <<indexed, sent, published, calls, charged>>

Complete(q) == \A t \in Tasks : Owner(t) = q => done[t] # None
Publish(q) ==
  /\ q \in indexed \ published
  /\ (Complete(q) \/ Policy = "partial")
  /\ published' = published \cup {q}
  /\ UNCHANGED <<indexed, active, sent, remote, done, calls, charged>>

Next ==
  \/ (\E q \in Queries : Index(q) \/ Publish(q))
  \/ (\E t \in Tasks : Start(t) \/ Timeout(t))
  \/ (\E t \in Tasks, a \in 1..2, q \in Queries : Receive(t,a,q))
  \/ UNCHANGED vars
Spec == Init /\ [][Next]_vars

Slots == Cardinality(active) <= 2
Live == Weight(active) <= 5
Calls == calls <= 5
Bytes == charged <= 12
Accurate ==
  /\ calls = sent[1]+sent[2]+sent[3]+sent[4]
  /\ charged = Cardinality(indexed)+calls+2*(sent[1]+sent[3])
Isolated == \A t \in Tasks : done[t] = None \/ done[t][1] = Owner(t)
Current == \A t \in Tasks : done[t] = None \/ done[t][2] = sent[t]
Sealed == \A q \in published : Complete(q)
NoRetrySuccess == ~(published = Queries /\ calls = 5 /\ remote = {})
RemoteBound == Cardinality(remote) <= 2
RemoteBytes == WeightAttempts(remote) <= 5
Reserved == remote \subseteq Outstanding /\ Cardinality(Outstanding) <= 2 /\ WeightAttempts(Outstanding) <= 5
=============================================================================
