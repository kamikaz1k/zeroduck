------------------------------ MODULE Exchange ------------------------------
EXTENDS Naturals, FiniteSets
CONSTANT Policy

\* Two tasks on input 1, one on input 2. One non-null key per owner.
\* The first contribution to key 2 is empty and still needs a receipt.
Tasks == 1..3
Owners == 1..2
Side(t) == IF t = 3 THEN 2 ELSE 1
Rows(o,t) == (IF o = 1 THEN <<2,3,7>> ELSE <<0,1,11>>)[t]
Pin(t) == IF t = 3 THEN 27 ELSE 11
Zero == [o \in Owners |-> 0]
Empty == [o \in Owners |-> {}]

VARIABLES head, mapTry, chosen, pins, missing, seen, a, b, ownerTry,
          accepted, total, published
vars == <<head,mapTry,chosen,pins,missing,seen,a,b,ownerTry,accepted,total,published>>
Sealed == \A t \in Tasks : chosen[t] # 0
Ready == \A o \in Owners : accepted[o] # 0

Init ==
  /\ head = 0 /\ mapTry = [t \in Tasks |-> 1]
  /\ chosen = [t \in Tasks |-> 0] /\ pins = chosen
  /\ missing = FALSE /\ seen = Empty /\ a = Zero /\ b = Zero
  /\ ownerTry = [o \in Owners |-> 1] /\ accepted = Zero
  /\ total = 0 /\ published = FALSE

MoveHead ==
  /\ ~published
  /\ head = 0 /\ chosen[1] # 0 /\ chosen[3] = 0 /\ head' = 1
  /\ UNCHANGED <<mapTry,chosen,pins,missing,seen,a,b,ownerTry,accepted,total,published>>

\* The original reply might arrive after the replacement is issued.
RetryMap(t) ==
  /\ ~published
  /\ chosen[t] = 0 /\ mapTry[t] = 1
  /\ mapTry' = [mapTry EXCEPT ![t] = 2]
  /\ UNCHANGED <<head,chosen,pins,missing,seen,a,b,ownerTry,accepted,total,published>>

Seal(t,k) ==
  /\ ~published
  /\ chosen[t] = 0 /\ k <= mapTry[t]
  /\ k = mapTry[t] \/ Policy = "late_map"
  /\ chosen' = [chosen EXCEPT ![t] = k]
  /\ pins' = [pins EXCEPT ![t] = Pin(t) + (IF Policy = "follow" THEN head ELSE 0)]
  /\ UNCHANGED <<head,mapTry,missing,seen,a,b,ownerTry,accepted,total,published>>

\* Model loss of the only copy of one piece. No reconstruction is assumed.
LosePiece ==
  /\ ~published
  /\ Sealed /\ ~missing /\ missing' = TRUE
  /\ UNCHANGED <<head,mapTry,chosen,pins,seen,a,b,ownerTry,accepted,total,published>>

Pull(o,t,s) ==
  /\ ~published
  /\ Sealed /\ accepted[o] = 0 /\ ~(missing /\ o = 2 /\ t = 1)
  /\ t \notin seen[o] \/ Policy = "duplicate_piece"
  /\ s = Side(t) \/ Policy = "swap"
  /\ seen' = [seen EXCEPT ![o] = @ \cup {t}]
  /\ a' = [a EXCEPT ![o] = @ + (IF s = 1 THEN Rows(o,t) ELSE 0)]
  /\ b' = [b EXCEPT ![o] = @ + (IF s = 2 THEN Rows(o,t) ELSE 0)]
  /\ UNCHANGED <<head,mapTry,chosen,pins,missing,ownerTry,accepted,total,published>>

\* A complete reducer reply is lost. A new attempt must be independent.
RetryOwner(o) ==
  /\ ~published
  /\ seen[o] = Tasks /\ accepted[o] = 0 /\ ownerTry[o] = 1
  /\ ownerTry' = [ownerTry EXCEPT ![o] = 2]
  /\ seen' = [seen EXCEPT ![o] = {}]
  /\ a' = [a EXCEPT ![o] = IF Policy = "carry" THEN @ ELSE 0]
  /\ b' = [b EXCEPT ![o] = 0]
  /\ UNCHANGED <<head,mapTry,chosen,pins,missing,accepted,total,published>>

Accept(o,k) ==
  /\ ~published
  /\ Sealed /\ (accepted[o] = 0 \/ Policy = "duplicate_owner")
  /\ seen[o] = Tasks \/ (Policy = "omit_empty" /\ missing /\ o = 2 /\ seen[o] = {2,3})
  /\ k <= ownerTry[o] /\ (k = ownerTry[o] \/ Policy = "late_owner")
  /\ accepted' = [accepted EXCEPT ![o] = k]
  /\ total' = total + a[o] * b[o]
  /\ UNCHANGED <<head,mapTry,chosen,pins,missing,seen,a,b,ownerTry,published>>

Publish ==
  /\ ~published
  /\ Sealed /\ (Ready \/ Policy = "early")
  /\ published' = TRUE
  /\ UNCHANGED <<head,mapTry,chosen,pins,missing,seen,a,b,ownerTry,accepted,total>>

Next ==
  \/ MoveHead \/ LosePiece \/ Publish
  \/ \E t \in Tasks : RetryMap(t)
  \/ \E t \in Tasks, k \in 1..2 : Seal(t,k)
  \/ \E o \in Owners : RetryOwner(o)
  \/ \E o \in Owners, t \in Tasks, s \in 1..2 : Pull(o,t,s)
  \/ \E o \in Owners, k \in 1..2 : Accept(o,k)
  \/ UNCHANGED vars
Spec == Init /\ [][Next]_vars

MapCurrent == \A t \in Tasks : chosen[t] \in {0,mapTry[t]}
Pinned == \A t \in Tasks : chosen[t] # 0 => pins[t] = Pin(t)
OwnerCurrent == \A o \in Owners : accepted[o] \in {0,ownerTry[o]}
Coverage == \A o \in Owners : accepted[o] # 0 => seen[o] = Tasks
Contribution(o,t) == IF t \in seen[o] THEN Rows(o,t) ELSE 0
Bags == \A o \in Owners :
     /\ a[o] = Contribution(o,1) + Contribution(o,2)
     /\ b[o] = Contribution(o,3)
Once == total = (IF accepted[1] = 0 THEN 0 ELSE 35)
                + (IF accepted[2] = 0 THEN 0 ELSE 11)
Complete == published => (Sealed /\ Ready /\ total = 46)
NoRecovery == ~(published /\ head = 1 /\ chosen[1] = 2 /\ accepted[2] = 2)
=============================================================================
