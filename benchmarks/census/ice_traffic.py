"""Optional foreground priority when a writer shares the reader's link.

Wrap only the background object client. Readers never queue behind a writer.
A read burst can begin with requests already in flight. Those finish in place.
"""
from contextlib import contextmanager
from threading import Condition

class ReadPriority:
    def __init__(self,during=2):
        if type(during) is not int or not 1<=during<=32:raise ValueError('background request limit')
        self.during=during
        self.cv=Condition()
        self.readers=self.active=self.peak=self.waiting=self.blocked=0
        self.admitted=self.busy_peak=self.busy_requests=self.initial=0

    @contextmanager
    def reading(self):
        # One overlapping stream or any number of simultaneous queries.
        # No lock is held during read I/O or the SQL request.
        with self.cv:
            if not self.readers:self.initial=max(self.initial,self.active)
            self.readers+=1
        try:yield
        finally:
            with self.cv:
                self.readers-=1
                if not self.readers:self.cv.notify_all()

    @contextmanager
    def background(self):
        with self.cv:
            if self.readers and self.active>=self.during:
                self.blocked+=1
                self.waiting+=1
                try:self.cv.wait_for(lambda:not self.readers or self.active<self.during)
                finally:self.waiting-=1
            self.active+=1
            self.admitted+=1
            self.peak=max(self.peak,self.active)
            if self.readers:
                self.busy_requests+=1
                self.busy_peak=max(self.busy_peak,self.active)
        try:yield
        finally:
            with self.cv:
                self.active-=1
                if self.waiting:self.cv.notify()

    def metrics(self):
        with self.cv:
            return dict(during=self.during,active=self.active,waiting=self.waiting,readers=self.readers,
                        peak=self.peak,started=self.admitted,blocked=self.blocked,at_start=self.initial,
                        busy_peak=self.busy_peak,busy_requests=self.busy_requests)

    def wrap(self,wire):return Background(self,wire)

class Background:
    """One admission per logical request, including any transport retries."""
    def __init__(self,gate,wire):
        self.gate=gate
        self.wire=wire
    def __getattr__(self,name):return getattr(self.wire,name)
    def span(self,*a,**k):
        with self.gate.background():return self.wire.span(*a,**k)
    def head(self,*a,**k):
        with self.gate.background():return self.wire.head(*a,**k)
    def put(self,*a,**k):
        with self.gate.background():return self.wire.put(*a,**k)
    def read(self,*a,**k):
        with self.gate.background():return self.wire.read(*a,**k)
