---------------------------- MODULE Scatter ----------------------------
EXTENDS Naturals, Sequences

\* Local S13 semantics. Two identities stand for the entire immutable
\* task (including its pinned root and SQL), and a different task.
\* A worker can run more than once. The ordered fold is private until seal.
CONSTANTS N, Window, MaxAttempts, Policy
VARIABLES issued, epoch, received, merged, latest, sealed, phase
vars == <<issued, epoch, received, merged, latest, sealed, phase>>
Jobs == 1..N
Empty == <<0,0>>
Running == phase = "running"
NextId == Len(merged) + 1
Ready(i) == received[i] # Empty

Init ==
  /\ issued = 0
  /\ epoch = [i \in Jobs |-> 0]
  /\ received = [i \in Jobs |-> Empty]
  /\ merged = <<>>
  /\ latest = 1
  /\ sealed = FALSE
  /\ phase = "running"

Issue ==
  /\ Running /\ issued < N
  /\ (Policy = "unbounded" \/ issued < Len(merged) + Window)
  /\ issued' = issued + 1
  /\ epoch' = [epoch EXCEPT ![issued+1] = 1]
  /\ UNCHANGED <<received, merged, latest, sealed, phase>>

\* Loss can occur before or after computation. Previous attempts may
\* still be delivered later. Exhaustion is a possible Abort.
Retry(i) ==
  /\ Running /\ i \in NextId..issued /\ ~Ready(i)
  /\ epoch[i] < MaxAttempts
  /\ epoch' = [epoch EXCEPT ![i] = @ + 1]
  /\ UNCHANGED <<issued, received, merged, latest, sealed, phase>>

\* Rejected duplicates, late deliveries and identity mismatches leave the
\* state unchanged or end in Abort. An accepted reply binds to its lease.
Receive(i, a, k) ==
  /\ Running /\ i \in NextId..issued /\ ~Ready(i)
  /\ a \in 1..epoch[i] /\ (a = epoch[i] \/ Policy = "stale")
  /\ k = (IF Policy = "follow" THEN latest ELSE 1)
  /\ received' = [received EXCEPT ![i] = <<a,k>>]
  /\ UNCHANGED <<issued, epoch, merged, latest, sealed, phase>>

Fold(i) ==
  /\ Running /\ i \in 1..issued /\ Ready(i)
  /\ (i = NextId \/ (Policy = "duplicate" /\ i < NextId)
                 \/ (Policy = "skip" /\ i > NextId))
  /\ merged' = Append(merged, i)
  /\ UNCHANGED <<issued, epoch, received, latest, sealed, phase>>

MoveHead ==
  /\ Running /\ latest = 1
  /\ latest' = 2
  /\ UNCHANGED <<issued, epoch, received, merged, sealed, phase>>

Seal ==
  /\ Running /\ ~sealed /\ issued = N
  /\ sealed' = TRUE
  /\ UNCHANGED <<issued, epoch, received, merged, latest, phase>>

Publish ==
  /\ Running /\ (sealed \/ Policy = "unsealed")
  /\ (Len(merged) = N \/ Policy = "missing")
  /\ phase' = "published"
  /\ UNCHANGED <<issued, epoch, received, merged, latest, sealed>>

\* Missing input, checksum failure, lost coordinator or exhausted budget.
\* There is no reuse of this private fold after abort.
Abort ==
  /\ Running /\ phase' = "aborted"
  /\ UNCHANGED <<issued, epoch, received, merged, latest, sealed>>

Next == Issue \/ MoveHead \/ Seal \/ Publish \/ Abort
        \/ (\E i \in Jobs : Retry(i) \/ Fold(i)
              \/ (\E a \in 1..MaxAttempts, k \in {1,2}: Receive(i,a,k)))
        \/ (~Running /\ UNCHANGED vars)
Spec == Init /\ [][Next]_vars

Bounded == issued <= Len(merged) + Window
Pinned == \A i \in Jobs : Ready(i) => received[i][2] = 1
Current == \A i \in Jobs : Ready(i) => received[i][1] = epoch[i]
Prefix == \A j \in 1..Len(merged): merged[j] = j
Complete == phase = "published" => (sealed /\ issued = N /\ Len(merged) = N)
\* Ask TLC for a non-vacuity witness, including a retry and a head change.
NoRecovery == ~(phase = "published" /\ latest = 2 /\ (\E i \in Jobs : epoch[i] > 1))
=============================================================================
