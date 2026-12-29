"""Optional sharing of concurrent, identical metadata reads on one reader.

There is no persistent response cache here. A subscriber that joins a
download still checks the response and charges the full planned read.
Transport statistics count actual operations, retries and joined calls.
"""
from concurrent.futures import Future
from threading import Lock
from ice_store import Wire


class ReadWire(Wire):
    def rpc(self,kind,key,verb,body=None,headers=None):
        if verb not in ('HEAD','GET'):raise ValueError('read-only transport')
        return super().rpc(kind,key,verb,body,headers)


class JoinedReadWire(ReadWire):
    limit=128

    def __init__(self,*args):
        super().__init__(*args)
        self._guard=Lock()
        self._active={}

    def _eligible(self,path,kind):
        if kind=='metadata':
            return path.startswith(self.prefix+'metadata/') and path.endswith(('.avro','.metadata.json'))
        if kind=='part_root':
            return path.startswith((self.prefix+'bundles/',self.prefix+'parts/')) and path.endswith('.json')
        if kind in ('directory','page','list_root','lists'):
            return path.startswith(self.prefix+'index/') and path.endswith('.idx')
        return kind in ('file_head','header','footer') and path.endswith('.parquet')

    def rpc(self,kind,key,verb,body=None,headers=None):
        # The scope is one transport instance, bucket and run. Never share
        # catalog heads, publication records, SQL payloads or unknown calls.
        path=self.key(key)
        if (verb not in ('GET','HEAD') or body is not None or not self._eligible(path,kind) or
                (headers and set(headers)!={'Range','If-Match'})):
            return super().rpc(kind,key,verb,body,headers)
        h=dict(headers) if headers else None
        request=(verb,path,kind,tuple(sorted((h or {}).items())))
        owner=False
        with self._guard:
            pending=self._active.get(request)
            if pending is None and len(self._active)<self.limit:
                owner=True
                self._active[request]=pending=Future()
        if pending is None:return super().rpc(kind,path,verb,body,h)
        if not owner:
            self.meter(kind,joined=1)
            return pending.result()
        # Neither the download nor another thread's completion runs under
        # the map lock. Remove a failed request before waking its waiters so
        # an immediate retry can never join an already failed operation.
        try:
            value=super().rpc(kind,path,verb,body,h)
        except BaseException as exc:
            with self._guard:del self._active[request]
            pending.set_exception(exc)
            raise
        with self._guard:del self._active[request]
        pending.set_result(value)
        return value
