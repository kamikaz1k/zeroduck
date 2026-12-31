--------------------------- MODULE Confirm ----------------------------
EXTENDS Naturals, FiniteSets
\* One endpoint. Three reservations for possibly identical SQL. Up to
\* two failovers with an intact disk and a single coordinator at a time.
\* The ledger's other counters and the rest of the pool are in Ledger.
\* Each reservation authorizes at most one send. A response is evidence
\* only when a trusted synchronous worker has completed that invocation.
CONSTANT Policy
VARIABLES n, spent, disk, state, remote, ended, cache, replies, crashes, recovered
vars == <<n, spent, disk, state, remote, ended, cache, replies, crashes, recovered>>
Key(t) == IF Policy = "reuse" THEN 1 ELSE t
Init ==
  /\ n = 0 /\ spent = 0 /\ disk = 0 /\ state = "idle"
  /\ remote = {} /\ ended = {} /\ cache = {} /\ replies = {}
  /\ crashes = 0 /\ recovered = FALSE

Reserve ==
  /\ disk = 0 /\ state = "idle" /\ n < 3
  /\ n' = n+1 /\ spent' = spent+1 /\ disk' = n+1 /\ state' = "ready"
  /\ UNCHANGED <<remote, ended, cache, replies, crashes, recovered>>

Send ==
  /\ state = "ready" /\ state' = "waiting"
  /\ remote' = remote \cup {disk}
  /\ UNCHANGED <<n, spent, disk, ended, cache, replies, crashes, recovered>>

Finish ==
  /\ disk \in remote
  /\ remote' = remote \ {disk} /\ ended' = ended \cup {disk}
  /\ cache' = cache \cup {Key(disk)}
  /\ UNCHANGED <<n, spent, disk, state, replies, crashes, recovered>>

Evict(k) ==
  /\ k \in cache /\ cache' = cache \ {k}
  /\ UNCHANGED <<n, spent, disk, state, remote, ended, replies, crashes, recovered>>

Lose ==
  /\ state = "waiting" /\ state' = "held"
  /\ UNCHANGED <<n, spent, disk, remote, ended, cache, replies, crashes, recovered>>

Crash ==
  /\ state # "down" /\ crashes < 2 /\ crashes' = crashes+1 /\ state' = "down"
  /\ UNCHANGED <<n, spent, disk, remote, ended, cache, replies, recovered>>

Restart ==
  /\ state = "down"
  /\ disk' = IF Policy = "forget" THEN 0 ELSE disk
  /\ state' = IF disk' = 0 THEN "idle" ELSE "held"
  /\ UNCHANGED <<n, spent, remote, ended, cache, replies, crashes, recovered>>

\* Even a reply lost for arbitrarily long can return more than once.
Probe ==
  /\ state = "held"
  /\ Key(disk) \in cache \/ Policy = "absence"
  /\ replies' = replies \cup {Key(disk)}
  /\ UNCHANGED <<n, spent, disk, state, remote, ended, cache, crashes, recovered>>

Confirm(k) ==
  /\ state = "held" /\ k \in replies
  /\ k = Key(disk) \/ Policy = "stale"
  /\ state' = "idle" /\ disk' = 0
  /\ spent' = IF Policy = "refund" THEN 0 ELSE spent
  /\ recovered' = (recovered \/ crashes = 1)
  /\ UNCHANGED <<n, remote, ended, cache, replies, crashes>>

\* Negative control for proxies which silently send an old invocation
\* again after its worker forgot it. The real contract forbids redelivery.
Redeliver(t) ==
  /\ Policy = "redeliver" /\ t \in ended /\ t # disk /\ Key(t) \notin cache
  /\ remote' = remote \cup {t}
  /\ UNCHANGED <<n, spent, disk, state, ended, cache, replies, crashes, recovered>>

Next ==
  \/ Reserve \/ Send \/ Finish \/ Lose \/ Crash \/ Restart \/ Probe
  \/ (\E t \in 1..3 : Confirm(t) \/ Evict(t) \/ Redeliver(t))
  \/ UNCHANGED vars
Spec == Init /\ [][Next]_vars
Charged == spent = n
Protected == remote \subseteq {disk} /\ ((1..n) \ {disk}) \subseteq ended
NoReuse == ~(recovered /\ crashes = 2 /\ n >= 2 /\ state = "waiting")
=============================================================================
