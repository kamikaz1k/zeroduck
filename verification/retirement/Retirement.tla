--------------------------- MODULE Retirement ---------------------------
EXTENDS Naturals

\* One old index object X. Snapshot A uses X. Its replacement B does
\* not. Snapshot C needs identical bytes again, possibly under a new key Y.
\* The middle version B and all unrelated objects remain readable.
\* Each action represents one atomic registry or object-store step.
CONSTANTS Policy, Duplicate, RespectPins, ProtectSeal, FairRecovery
ASSUME /\ Policy \in {"check", "hold", "retire"}
       /\ {Duplicate, RespectPins, ProtectSeal, FairRecovery} \subseteq BOOLEAN

VARIABLES expired, pins, gc, late, objects, writer, target
vars == <<expired, pins, gc, late, objects, writer, target>>
Readers == {1, 2}
Init ==
    /\ expired = FALSE /\ pins = {}
    /\ gc = "idle" /\ late = FALSE
    /\ objects = {"X"}
    /\ writer = "idle" /\ target = "-"

Pin(r) ==
    /\ ~expired /\ r \notin pins /\ pins' = pins \cup {r}
    /\ UNCHANGED <<expired, gc, late, objects, writer, target>>
Release ==
    /\ \E r \in pins : pins' = pins \ {r}
    /\ UNCHANGED <<expired, gc, late, objects, writer, target>>
Expire ==
    /\ ~expired /\ expired' = TRUE
    /\ UNCHANGED <<pins, gc, late, objects, writer, target>>

\* Only a quiescent writer permits collection. The deliberately broken
\* ProtectSeal=FALSE case loses track of a seal whose reply was lost.
Eligible ==
    /\ expired /\ (RespectPins => pins = {})
    /\ (writer = "idle" \/ (~ProtectSeal /\ writer = "uncertain"))

Mark ==
    /\ Eligible /\ gc = "idle" /\ gc' = "marked"
    /\ UNCHANGED <<expired, pins, late, objects, writer, target>>

\* Collapse the quiet grace interval and second inventory into one
\* transition. A writer starting after Mark invalidates that observation.
\* In the retire policy the physical name X becomes permanently reserved
\* at this point, independent of the fate of any later delete request.
Confirm ==
    /\ Eligible /\ gc = "marked" /\ gc' = "approved"
    /\ UNCHANGED <<expired, pins, late, objects, writer, target>>

\* A delayed duplicate represents an outstanding retry, e.g. after an
\* uncertain reply. This is a test schedule, not a claim about R2 retries.
Delete ==
    /\ gc = "approved" /\ gc' = "done"
    /\ late' \in {FALSE, Duplicate}
    /\ objects' = objects \ {"X"}
    /\ UNCHANGED <<expired, pins, writer, target>>
DeliverRetry ==
    /\ late /\ late' = FALSE
    /\ objects' = objects \ {"X"}
    /\ UNCHANGED <<expired, pins, gc, writer, target>>

\* "check" permits immediate reuse after approval. "hold" waits for one
\* successful deletion. "retire" puts identical bytes at a new physical
\* address if X has ever been approved for deletion.
Stage ==
    /\ writer = "idle" /\ writer' = "staged"
    /\ (Policy = "hold" => gc # "approved")
    /\ gc' = IF gc = "marked" THEN "idle" ELSE gc
    /\ target' = IF Policy = "retire" /\ gc \in {"approved", "done"}
                 THEN "Y" ELSE "X"
    /\ objects' = objects \cup {target'}
    /\ UNCHANGED <<expired, pins, late>>
Seal ==
    /\ writer = "staged" /\ writer' \in {"sealed", "uncertain"}
    /\ UNCHANGED <<expired, pins, gc, late, objects, target>>
Recover ==
    /\ writer = "uncertain" /\ writer' = "sealed"
    /\ UNCHANGED <<expired, pins, gc, late, objects, target>>
Publish ==
    /\ writer = "sealed" /\ writer' = "visible"
    /\ target \in objects
    /\ UNCHANGED <<expired, pins, gc, late, objects, target>>

CollectedOrReused ==
    /\ expired /\ pins = {} /\ ~late
    /\ (gc = "done" \/ (writer = "visible" /\ target = "X"))
Finished == writer = "visible" /\ CollectedOrReused
WriterStep == Stage \/ Seal \/ Publish
SweepStep == Mark \/ Confirm \/ Delete \/ DeliverRetry
Next ==
    \/ \E r \in Readers : Pin(r)
    \/ Release \/ Expire \/ WriterStep \/ Recover \/ SweepStep
    \/ (Finished /\ UNCHANGED vars)

\* No timing bound. Weak fairness means a continuously enabled action
\* eventually runs. Recovery is an explicit environmental assumption.
Spec ==
    /\ Init /\ [][Next]_vars
    /\ WF_vars(Expire) /\ WF_vars(Release)
    /\ WF_vars(WriterStep) /\ WF_vars(SweepStep)
    /\ (FairRecovery => WF_vars(Recover))

TypeOK ==
    /\ expired \in BOOLEAN /\ pins \subseteq Readers /\ late \in BOOLEAN
    /\ gc \in {"idle", "marked", "approved", "done"}
    /\ objects \subseteq {"X", "Y"} /\ target \in {"-", "X", "Y"}
    /\ writer \in {"idle", "staged", "sealed", "uncertain", "visible"}
    /\ (late => gc = "done")
    /\ ((writer = "idle") <=> (target = "-"))
OldReadable == (~expired \/ pins # {}) => "X" \in objects
NewReadable == writer = "visible" => target \in objects
DraftReadable == writer \in {"staged", "uncertain", "sealed"} => target \in objects
Progress == <>Finished
\* Deliberately false invariants to ensure important schedules are explored.
NoOverlap == ~(writer = "visible" /\ target = "Y" /\ late)
NoOldReaders == ~(expired /\ pins = Readers)
=============================================================================
