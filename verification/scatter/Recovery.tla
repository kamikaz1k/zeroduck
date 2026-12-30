----------------------------- MODULE Recovery -----------------------------
EXTENDS Naturals, Sequences
\* Two waves of two tasks, one takeover, two attempts per task.
\* The immutable receipt log is abstracted by its committed prefix length.
\* 'merged' is ghost history for the one currently running private merge.
CONSTANT Policy
VARIABLES durable, leader, writer, lease, attempt, reply, merged, latest,
          phase, moved, verified
vars == <<durable,leader,writer,lease,attempt,reply,merged,latest,phase,moved,verified>>
Slots == 1..2
None == <<0,0,0>>
Reset == [i \in Slots |-> 0]
Clean == [i \in Slots |-> None]
Running == phase="run"
Ready == \A i \in Slots : reply[i] # None
Count == 2*durable

Init ==
  /\ durable=0 /\ leader=1 /\ writer=1 /\ lease=0
  /\ attempt=Reset /\ reply=Clean /\ merged= <<>>
  /\ latest=1 /\ phase="run" /\ moved=FALSE /\ verified=FALSE

\* A restart can abandon already uploaded bodies or a speculative merge.
\* An open reservation survives. Its new owner must change every attempt.
Takeover ==
  /\ Running /\ leader=1
  /\ leader'=2 /\ writer'=2 /\ reply'=Clean /\ merged'= <<>>
  /\ moved'=(lease#0 /\ durable=1)
  /\ UNCHANGED <<durable,lease,attempt,latest,phase,verified>>

Replay ==
  /\ Running /\ Len(merged)<Count
  /\ merged'=Append(merged,IF Policy="duplicate" THEN 1 ELSE Len(merged)+1)
  /\ UNCHANGED <<durable,leader,writer,lease,attempt,reply,latest,phase,moved,verified>>

Reserve ==
  /\ Running /\ durable<2 /\ Len(merged)=Count /\ lease#leader
  /\ \A i \in Slots : attempt[i]<2
  /\ lease'=leader /\ attempt'=[i \in Slots |-> attempt[i]+1]
  /\ UNCHANGED <<durable,leader,writer,reply,merged,latest,phase,moved,verified>>

Retry(i) ==
  /\ Running /\ lease=leader /\ reply[i]=None /\ attempt[i]<2
  /\ attempt'=[attempt EXCEPT ![i]=@+1]
  /\ UNCHANGED <<durable,leader,writer,lease,reply,merged,latest,phase,moved,verified>>

Respond(i,a) ==
  /\ Running /\ lease=leader /\ reply[i]=None /\ a \in 1..attempt[i]
  /\ a=attempt[i] \/ Policy="late"
  /\ reply'=[reply EXCEPT ![i]= <<a,IF Policy="drift" THEN latest ELSE 1,
                                     IF Policy="corrupt" THEN 0 ELSE 1>>]
  /\ UNCHANGED <<durable,leader,writer,lease,attempt,merged,latest,phase,moved,verified>>

\* Only the head CAS makes a whole wave authoritative. No committed
\* prefix is ever updated by a worker. The new stage validates all bytes.
Checkpoint ==
  /\ Running /\ Ready /\ lease=leader
  /\ merged'=merged \o <<Count+1,Count+2>>
  /\ durable'=durable+1 /\ lease'=0 /\ attempt'=Reset /\ reply'=Clean
  /\ UNCHANGED <<leader,writer,latest,phase,moved,verified>>

\* A reply or upload from a dead leader may arrive, but its old ETag
\* cannot mutate the head after a successful change of ownership.
OldHead ==
  /\ Running /\ leader=2
  /\ writer'=(IF Policy="unfenced" THEN 1 ELSE writer)
  /\ UNCHANGED <<durable,leader,lease,attempt,reply,merged,latest,phase,moved,verified>>

NewSnapshot ==
  /\ Running /\ latest=1 /\ latest'=2
  /\ UNCHANGED <<durable,leader,writer,lease,attempt,reply,merged,phase,moved,verified>>

Seal ==
  /\ Running /\ durable=2 /\ (Len(merged)=4 \/ Policy="omit")
  /\ phase'="closed" /\ verified'=(Policy#"unverified")
  /\ UNCHANGED <<durable,leader,writer,lease,attempt,reply,merged,latest,moved>>

Next == Takeover \/ Replay \/ Reserve \/ Checkpoint \/ NewSnapshot \/ Seal \/ OldHead
       \/ (\E i \in Slots : Retry(i) \/ (\E a \in 1..2 : Respond(i,a)))
       \/ UNCHANGED vars
Spec == Init /\ [][Next]_vars
Fenced == writer=leader
Current == \A i \in Slots : reply[i]=None \/ reply[i][1]=attempt[i]
Pinned == \A i \in Slots : reply[i]=None \/ reply[i][2]=1
Intact == \A i \in Slots : reply[i]=None \/ reply[i][3]=1
Prefix == \A i \in 1..Len(merged) : merged[i]=i
Complete == phase="closed" => (durable=2 /\ Len(merged)=4 /\ verified)
NoRecovery == ~(phase="closed" /\ leader=2 /\ moved /\ latest=2)
=============================================================================
