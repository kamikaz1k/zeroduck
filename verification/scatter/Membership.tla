---------------------------- MODULE Membership -----------------------------
EXTENDS Naturals, FiniteSets
CONSTANT Policy

\* One address, two successive processes, two pinned reducers and three
\* tasks on that address. Each reducer needs coverage of every task, even
\* for an empty partition. Reducer acknowledgements can arrive in any order.
Owners == 1..2
VARIABLES gen, live, draining, stopped, leased, issued, held, accepted,
          through, acked, charged, startedLate, crossed, published
vars == <<gen,live,draining,stopped,leased,issued,held,accepted,
          through,acked,charged,startedLate,crossed,published>>
Init ==
  /\ gen = 0 /\ live = FALSE /\ draining = FALSE /\ stopped = 0 /\ leased = FALSE
  /\ issued = 0 /\ held = 0 /\ accepted = 0 /\ charged = 0
  /\ through = [o \in Owners |-> 0] /\ acked = {}
  /\ startedLate = FALSE /\ crossed = {} /\ published = FALSE

Join ==
  /\ ~published /\ ~live /\ gen < 2 /\ issued < 3
  /\ gen' = gen + 1 /\ live' = TRUE
  /\ charged' = IF Policy = "reset" THEN 0 ELSE charged
  /\ UNCHANGED <<draining,stopped,leased,issued,held,accepted,through,
                 acked,startedLate,crossed,published>>

Assign ==
  /\ live /\ (~draining \/ Policy = "assign")
  /\ ~leased /\ issued < 3 /\ acked = {}
  /\ issued' = issued + 1 /\ leased' = TRUE /\ charged' = charged + 1
  /\ startedLate' = draining
  /\ UNCHANGED <<gen,live,draining,stopped,held,accepted,through,acked,
                 crossed,published>>

Withdraw ==
  /\ live /\ ~draining /\ draining' = TRUE
  /\ crossed' = IF leased THEN crossed \cup {gen} ELSE crossed
  /\ UNCHANGED <<gen,live,stopped,leased,issued,held,accepted,through,
                 acked,charged,startedLate,published>>

Reply(g) ==
  /\ leased /\ live /\ (g = gen \/ (Policy = "stale" /\ g < gen))
  /\ leased' = FALSE /\ held' = g
  /\ UNCHANGED <<gen,live,draining,stopped,issued,accepted,through,acked,
                 charged,startedLate,crossed,published>>

Ack(o) ==
  /\ live /\ ~leased /\ held # 0 /\ o \notin acked
  /\ through' = [through EXCEPT ![o] = issued] /\ acked' = acked \cup {o}
  /\ UNCHANGED <<gen,live,draining,stopped,leased,issued,held,accepted,
                 charged,startedLate,crossed,published>>

Trim ==
  /\ acked = Owners \/ (Policy = "first" /\ acked # {})
  /\ accepted' = issued /\ held' = 0 /\ acked' = {}
  /\ UNCHANGED <<gen,live,draining,stopped,leased,issued,through,
                 charged,startedLate,crossed,published>>

Release ==
  /\ live /\ draining
  /\ (~leased \/ Policy = "inflight")
  /\ (held = 0 \/ Policy = "downloaded")
  /\ live' = FALSE /\ draining' = FALSE /\ stopped' = gen
  /\ UNCHANGED <<gen,leased,issued,held,accepted,through,acked,charged,
                 startedLate,crossed,published>>

\* A notification intended for the old occupant cannot stop the new one.
OldStop ==
  /\ Policy = "address" /\ live /\ stopped = 1 /\ gen = 2
  /\ stopped' = gen
  /\ UNCHANGED <<gen,live,draining,leased,issued,held,accepted,through,
                 acked,charged,startedLate,crossed,published>>

Publish ==
  /\ ~published /\ ~live /\ (accepted = 3 \/ Policy = "short")
  /\ published' = TRUE
  /\ UNCHANGED <<gen,live,draining,stopped,leased,issued,held,accepted,
                 through,acked,charged,startedLate,crossed>>

Next ==
  \/ Join \/ Assign \/ Withdraw \/ Trim \/ Release \/ Publish \/ OldStop
  \/ \E o \in Owners: Ack(o)
  \/ \E g \in 1..2: Reply(g)
  \/ UNCHANGED vars
Spec == Init /\ [][Next]_vars
NoLateWork == ~startedLate
Preserved == ~live => ~leased /\ held = 0 /\ issued = accepted
Current == held = 0 \/ held = gen
Coverage == \A o \in Owners: through[o] = (IF o \in acked THEN issued ELSE accepted)
Identity == live => stopped < gen
Meter == charged = issued /\ issued <= 3
Complete == published => accepted = 3 /\ through[1] = 3 /\ through[2] = 3
NoReuse == ~(published /\ crossed = {1,2})
=============================================================================
