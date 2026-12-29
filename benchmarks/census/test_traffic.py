"""A read burst can throttle future work without preempting in-flight requests."""
import unittest
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import SimpleNamespace
from ice_traffic import ReadPriority

class Traffic(unittest.TestCase):
    def test_nested_queries_and_restore(self):
        gate=ReadPriority(2)
        running=[Event() for _ in range(4)]
        resume=[Event() for _ in range(4)]
        def hold(i):
            with gate.background():
                running[i].set()
                if not resume[i].wait(5):raise TimeoutError('stalled test')
        with ThreadPoolExecutor(max_workers=4) as pool:
            try:
                jobs=[pool.submit(hold,i) for i in range(3)]
                self.assertTrue(all(running[i].wait(2) for i in range(3)))
                with gate.reading():
                    with gate.reading():
                        jobs.append(pool.submit(hold,3))
                        self.assertEqual(gate.metrics()['readers'],2)
                        resume[0].set()
                        jobs[0].result(2)
                        self.assertEqual(gate.metrics()['active'],2)
                    self.assertFalse(running[3].is_set())
                    resume[1].set()
                    jobs[1].result(2)
                    self.assertTrue(running[3].wait(2))
                    self.assertEqual(gate.metrics()['active'],2)
                    self.assertEqual(gate.metrics()['busy_peak'],2)
                with gate.background():self.assertEqual(gate.metrics()['active'],3)
            finally:
                for e in resume:e.set()
            for f in jobs:f.result(2)
        self.assertEqual(gate.metrics()['active'],0)

    def test_read_exit_wakes_queued_writer(self):
        gate=ReadPriority(1)
        def extra():
            with gate.background():return gate.metrics()['active']
        with ThreadPoolExecutor(max_workers=1) as pool,gate.background():
            with gate.reading():
                waiting=pool.submit(extra)
                # The extra task has no free slot until the reader leaves.
                self.assertFalse(waiting.done())
            self.assertEqual(waiting.result(2),2)
        self.assertEqual(gate.metrics()['waiting'],0)

    def test_failure_releases_both_sides(self):
        for bad in (-1,0,33,True):
            with self.assertRaises(ValueError):ReadPriority(bad)
        gate=ReadPriority()
        def fail():raise OSError('transport error')
        client=gate.wrap(SimpleNamespace(prefix='local/',span=fail,head=fail,put=fail,read=fail))
        self.assertEqual(client.prefix,'local/')
        for call in (client.span,client.read,client.head,client.put):
            with self.assertRaises(OSError),gate.reading():call()
            self.assertEqual(gate.metrics()['active'],0)
            self.assertEqual(gate.metrics()['readers'],0)

if __name__=='__main__':unittest.main()
