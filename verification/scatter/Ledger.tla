------------------------------- MODULE Ledger -------------------------------
EXTENDS Naturals, FiniteSets, Sequences
\* One exclusive owner, at most two calls in flight and one crash.
\* History and remote are ghosts. Only charge and reserved survive a crash.
\* An index fetch (0) costs 1 byte and one GET. A task (1 or 3) costs
\* its size, one call and one or two GETs. Sequence positions identify
\* attempts, including retries of the same logical work.
CONSTANT Policy
VARIABLES history, charge, reserved, ready, remote, running, phase, abandoned, finished
vars == <<history, charge, reserved, ready, remote, running, phase, abandoned, finished>>
Zero == [bytes |-> 0, gets |-> 0, calls |-> 0]
Plus(c,k) == [bytes |-> c.bytes + (IF k = 3 THEN 3 ELSE 1),
              gets |-> c.gets + (IF k = 3 THEN 2 ELSE 1),
              calls |-> c.calls + (IF k = 0 THEN 0 ELSE 1)]
Large(S) == Cardinality({i \in S : history[i] = 3})
Size(S) == Cardinality(S) + 2*Large(S)
Limit(c) == c.bytes <= 7 /\ c.gets <= 5 /\ c.calls <= 3
Capacity(S) == Cardinality(S) <= 2 /\ Size(S) <= 4
Init ==
  /\ history = <<>> /\ charge = Zero
  /\ reserved = {} /\ ready = {} /\ running = {} /\ remote = {}
  /\ phase = "first" /\ abandoned = {} /\ finished = FALSE

Reserve(k) ==
  LET n == Len(history)+1
      cost == Plus(charge,k)
      extra == IF k = 0 THEN {} ELSE {n}
  IN
  /\ phase # "down" /\ Len(history) < 6
  /\ (Policy = "budget" \/ Limit(cost))
  /\ (k = 0 \/ (Cardinality(reserved) < 2 /\ Size(reserved)+k <= 4))
  /\ history' = Append(history,k)
  /\ charge' = IF Policy = "index" /\ k = 0 THEN charge ELSE cost
  /\ ready' = ready \cup extra
  /\ reserved' = IF Policy = "late" THEN reserved ELSE reserved \cup extra
  /\ UNCHANGED <<remote, running, phase, abandoned, finished>>

Send(t) ==
  /\ t \in ready /\ phase # "down"
  /\ ready' = ready \ {t}
  /\ remote' = remote \cup {t} /\ running' = running \cup {t}
  /\ UNCHANGED <<history, charge, reserved, phase, abandoned, finished>>

Lose(t) ==
  /\ t \in running
  /\ running' = running \ {t}
  /\ reserved' = IF Policy = "timeout" THEN reserved \ {t} ELSE reserved
  /\ UNCHANGED <<history, charge, ready, remote, phase, abandoned, finished>>

Receive(t) ==
  /\ t \in remote
  /\ remote' = remote \ {t} /\ running' = running \ {t}
  /\ reserved' = IF t \in running THEN reserved \ {t} ELSE reserved
  /\ finished' = (finished \/ (phase = "second" /\ t \in running))
  /\ UNCHANGED <<history, charge, ready, phase, abandoned>>

Crash ==
  /\ phase = "first" /\ history # <<>>
  /\ phase' = "down" /\ abandoned' = remote /\ ready' = {} /\ running' = {}
  /\ UNCHANGED <<history, charge, reserved, remote, finished>>

Restart ==
  /\ phase = "down" /\ phase' = "second"
  /\ charge' = IF Policy = "reset" THEN Zero ELSE charge
  /\ reserved' = IF Policy = "forget" THEN {} ELSE reserved
  /\ UNCHANGED <<history, ready, running, remote, abandoned, finished>>

Next ==
  \/ (\E k \in {0,1,3} : Reserve(k))
  \/ (\E t \in 1..6 : Send(t))
  \/ (\E t \in 1..6 : Lose(t))
  \/ (\E t \in 1..6 : Receive(t))
  \/ Crash \/ Restart \/ UNCHANGED vars
Spec == Init /\ [][Next]_vars
Accurate ==
  /\ charge.bytes = Size(DOMAIN history)
  /\ charge.gets = Len(history) + Large(DOMAIN history)
  /\ charge.calls = Cardinality({i \in DOMAIN history : history[i] # 0})
Bound == Limit(charge)
Covered == remote \subseteq reserved
Safe == Capacity(reserved) /\ Capacity(remote)
\* A witness must complete new work after restart while an old call
\* could still be running remotely.
NoHandoff == ~(finished /\ (remote \cap abandoned) # {})
=============================================================================
