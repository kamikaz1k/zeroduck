------------------------------ MODULE Rounds -------------------------------
EXTENDS Naturals, FiniteSets
CONSTANT Policy

\* Two key owners, two left batches and a right batch. Equal keys occur
\* on both sides and cross a batch boundary. Owner 2's first batch is
\* empty. Keep its acknowledgement in the barrier even then.
Owners == 1..2
Zero == [i \in Owners |-> 0]
Left(o,r) == (IF o = 1 THEN <<0,2,5,5>> ELSE <<0,0,1,1>>)[r+1]
Right(o,r) == (IF o = 1 THEN <<0,0,0,7>> ELSE <<0,0,0,11>>)[r+1]
VARIABLES r, live, prepared, acked, trimmed, tried, moved, lost, session,
          tokens, a, b, reads, spent, published, pin, prior
vars == <<r,live,prepared,acked,trimmed,tried,moved,lost,session,
          tokens,a,b,reads,spent,published,pin,prior>>
Init ==
  /\ pin = 17 /\ prior = 0
  /\ r = 0 /\ live = FALSE /\ prepared = {} /\ acked = {} /\ trimmed = {}
  /\ tried = FALSE /\ moved = FALSE /\ lost = FALSE /\ session = 1
  /\ tokens = Zero /\ a = Zero /\ b = Zero /\ reads = 0 /\ spent = 0 /\ published = FALSE

MoveHead ==
  /\ ~moved /\ ~published /\ session = 1 /\ r > 0
  /\ moved' = TRUE
  /\ UNCHANGED <<pin,prior,r,live,prepared,acked,trimmed,tried,lost,session,tokens,a,b,reads,spent,published>>

Load ==
  /\ ~live /\ ~lost /\ r < 3 /\ spent < 6
  /\ live' = TRUE /\ reads' = reads + 1 /\ spent' = spent + 1
  /\ UNCHANGED <<pin,prior,r,prepared,acked,trimmed,tried,moved,lost,session,tokens,a,b,published>>

Prepare(o) ==
  /\ ~lost /\ live /\ o \notin prepared
  /\ prepared' = prepared \cup {o}
  /\ tokens' = [tokens EXCEPT ![o] = IF Policy = "old" THEN 1 ELSE session]
  /\ a' = [a EXCEPT ![o] = (IF Policy = "truncate" THEN 0 ELSE @)
                           + (Left(o,r+1) - Left(o,r))]
  /\ b' = [b EXCEPT ![o] = @ + (Right(o,r+1) - Right(o,r))]
  /\ UNCHANGED <<pin,prior,r,live,acked,trimmed,tried,moved,lost,session,reads,spent,published>>

\* If an acknowledgement disappears, replay its receipt without summing again.
Retry(o) ==
  /\ ~lost /\ o \in (prepared \ acked) /\ ~tried
  /\ tried' = TRUE
  /\ a' = IF Policy = "repeat" THEN [a EXCEPT ![o] = @ + Left(o,r+1)] ELSE a
  /\ UNCHANGED <<pin,prior,r,live,prepared,acked,trimmed,moved,lost,session,tokens,b,reads,spent,published>>

Ack(o) ==
  /\ ~lost /\ o \in (prepared \ acked)
  /\ acked' = acked \cup {o}
  /\ UNCHANGED <<pin,prior,r,live,prepared,trimmed,tried,moved,lost,session,tokens,a,b,reads,spent,published>>

Trim(o) ==
  /\ ~lost /\ live /\ o \notin trimmed
  /\ (acked = Owners \/ (Policy = "early" /\ o \in acked))
  /\ trimmed' = trimmed \cup {o}
  /\ UNCHANGED <<pin,prior,r,live,prepared,acked,tried,moved,lost,session,tokens,a,b,reads,spent,published>>

\* A delayed previous trim must not clear the current live window.
Late ==
  /\ ~lost /\ live /\ r > 0 /\ Policy = "late"
  /\ live' = FALSE
  /\ UNCHANGED <<pin,prior,r,prepared,acked,trimmed,tried,moved,lost,session,tokens,a,b,reads,spent,published>>

Advance ==
  /\ ~lost /\ live /\ trimmed = Owners
  /\ live' = FALSE /\ r' = r+1 /\ prepared' = {} /\ acked' = {} /\ trimmed' = {}
  /\ UNCHANGED <<pin,prior,tried,moved,lost,session,tokens,a,b,reads,spent,published>>

Lose ==
  /\ ~published /\ ~lost /\ session = 1 /\ r > 0 /\ r < 3
  /\ lost' = TRUE
  /\ UNCHANGED <<pin,prior,r,live,prepared,acked,trimmed,tried,moved,session,tokens,a,b,reads,spent,published>>

Replay ==
  /\ lost /\ session = 1
  /\ pin' = IF moved /\ Policy = "follow" THEN 18 ELSE pin
  /\ prior' = reads
  /\ session' = 2 /\ lost' = FALSE /\ live' = FALSE
  /\ r' = 0 /\ prepared' = {} /\ acked' = {} /\ trimmed' = {}
  /\ spent' = IF Policy = "refund" THEN 0 ELSE spent
  /\ a' = IF Policy = "carry" THEN a ELSE Zero
  /\ b' = Zero /\ tokens' = Zero
  /\ UNCHANGED <<tried,moved,reads,published>>

Publish ==
  /\ ~published /\ ~lost /\ (r = 3 \/ Policy = "partial")
  /\ published' = TRUE
  /\ UNCHANGED <<pin,prior,r,live,prepared,acked,trimmed,tried,moved,lost,session,tokens,a,b,reads,spent>>

Next ==
  \/ MoveHead \/ Load \/ Advance \/ Late \/ Lose \/ Replay \/ Publish
  \/ \E o \in Owners: Prepare(o) \/ Retry(o) \/ Ack(o) \/ Trim(o)
  \/ UNCHANGED vars
Spec == Init /\ [][Next]_vars
Barrier == trimmed # {} => acked = Owners
Covered == reads = spent /\ spent <= 6
Occupancy == reads = prior + r + (IF live THEN 1 ELSE 0)
Pinned == pin = 17
Current == \A o \in prepared: tokens[o] = session
Applied(o) == r + (IF o \in prepared THEN 1 ELSE 0)
Exact == \A o \in Owners: a[o] = Left(o,Applied(o)) /\ b[o] = Right(o,Applied(o))
Complete == published => r = 3 /\ a[1]*b[1]+a[2]*b[2] = 46
NoRecovery == ~(published /\ moved /\ tried /\ session = 2)
=============================================================================
