"""Only serve this campaign's dashboard. Use a loopback proxy behind Tailscale Serve."""
from pathlib import Path
import argparse, gzip, hashlib, json, os, re, tempfile
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs, quote

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
WORK = ROOT / ".build/ml32"
STATE = WORK / "status.json"
RESULTS = Path(os.environ.get("ML_RESULTS",ROOT / "benchmarks/results/movielens"))
DEFAULT_GOAL = 'Make new ratings searchable right away without downloading the whole dataset.'
def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
def write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as f:
        json.dump(data, f, allow_nan=False,ensure_ascii=False,separators=(",",":"))
    os.replace(f.name, path)
def read(path, fallback):
    return json.loads(path.read_text()) if path.is_file() else fallback
def status():
    # Keep the existing research log when changing the headline on a fresh
    # checkout, before the first local status file has been written.
    return read(STATE, read(RESULTS/"status.json", {}))
def repeat_metrics(repeated,fresh):
    """Only expose trial durations and aggregates. No paths or client data."""
    from statistics import median
    trials=repeated['trials']
    times=[round(x['visible_ns']/1e9,4) if 'visible_ns' in x else None for x in trials]
    pairs=[(x['producer_ns']/1e9,y['producer_ns']/1e9)
           for x,y in zip(trials,repeated['controls']) if 'producer_ns' in x]
    paired=median(s/c-1 for s,c in pairs) if pairs else None
    return dict(fresh=fresh,times=times,summary={k:repeated['summary'][k] for k in
                ('trials','measured','met','p50','p95','maximum','producer_p50')},
                pairs=len(pairs),overhead=paired,done='finished' in repeated)


def snapshot():
    s = status()
    s.setdefault('log',[])
    s.setdefault('goal',DEFAULT_GOAL)
    s["runs"] = [json.loads(p.read_text()) for p in sorted(RESULTS.glob("summary/*.json"))]
    s["data"] = read(RESULTS/"overview.json",{})
    s["progress"] = read(WORK/"progress.json",{})
    track=s.get('roadmap',{})
    v=track.get('visibility')
    if v and not v.get('done') and not s.get('done'):
        # stage_trials uses atomic renames. The database and its receipts stay private.
        data=read(ROOT/'.build/census/stage-trials-1.json',None)
        if data and len(data['trials'])>=len(v['times']):
            track['visibility']=repeat_metrics(data,v['fresh'])
    return s
def serialize(value):
    return json.dumps(value,separators=(",",":"),allow_nan=False,ensure_ascii=False)
def export(path, plan=None):
    html=(BASE/'index.html').read_text()
    if plan is None:
        html=re.sub(r'<a class="reviewLink"[^>]*>[^<]*</a>', '', html)
        html=re.sub(r'<a href="/movielens/plan#[a-z]+">([^<]*)</a>', r'\1', html)
    else:
        html=html.replace('href="/movielens/plan"', 'href="'+quote(plan.name)+'"')
        html=html.replace('href="/movielens/plan#', 'href="'+quote(plan.name)+'#')
    payload=serialize(snapshot()).replace('<','\\u003c')
    assert html.count('<script>')==1
    data='<script type="application/json" id="frozen">'+payload+'</script>'
    path.write_text(html.replace('<script>',data+'<script>').replace(
        'Only this report is served over the tailnet. Refreshes every 20 seconds while visible.',
        'Offline copy with the measurements recorded at export time.'))
def export_plan(path):
    import roadmap
    report=path.with_name(path.stem+'-benchmarks.html')
    data,_=roadmap.render(quote(report.name),live=False)
    export(report,plan=path)
    path.write_bytes(data)
def report_payload(query):
    # On phones only ship the latest progress until the measurements change.
    report=snapshot()
    progress=report.pop('progress')
    # Live only. Avoid invalidating the full report or exporting a stale
    # disk reading. Do not expose mount names, file inventories or paths.
    if report.get("scatter"):
        try:
            disk=os.statvfs(ROOT)
            progress["freeGiB"]=(disk.f_bavail*disk.f_frsize)//(1<<30)
        except OSError:
            progress.pop("freeGiB",None)
    token=hashlib.sha256(serialize(report).encode()).hexdigest()[:24]
    if parse_qs(query).get('since')==[token]:report={'unchanged':True}
    return serialize(dict(report,progress=progress,token=token)).encode()
class Handler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.do_GET()
    def do_GET(self):
        request=urlsplit(self.path)
        path=request.path
        revision=None
        if path in ("/","/movielens","/movielens/"):
            data=(BASE/"index.html").read_bytes()
            mime="text/html"
        elif path in ("/movielens/plan","/movielens/plan/"):
            import roadmap
            try:
                data,revision=roadmap.render()
            except (ValueError,KeyError,TypeError,OSError):
                self.send_error(503,"The roadmap is being updated. Please retry.")
                return
            mime="text/html"
        elif path in ("/status.json","/movielens/status.json"):
            data=report_payload(request.query)
            mime="application/json"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        if revision:
            self.send_header("ETag",'W/"'+revision+'"')
        if len(data)>1024 and 'gzip' in self.headers.get('Accept-Encoding','').lower().split(', '):
            data=gzip.compress(data,compresslevel=3,mtime=0)
            self.send_header("Content-Encoding","gzip")
        self.send_header("Vary","Accept-Encoding")
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(data)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; img-src data:; frame-ancestors 'none'")
        self.end_headers()
        if self.command!="HEAD":
            self.wfile.write(data)
    def log_message(self,*args):
        pass
def set_goal(goal):
    goal=' '.join(goal.split())
    if not goal or goal[-1] not in '.!?' or re.search(r'[!?]|\.(?!\d)',goal[:-1]) or len(goal)==1:
        raise ValueError('Use one sentence for the current goal.')
    state=status() or {"log":[],"at":now(),"phase":1,"done":False}
    state.update(goal=goal,title=goal,detail="")
    write(STATE,state)
def update(phase,title,detail,done=False):
    state=status() or {"log":[]}
    # Keep the headline independent from the newest research log entry.
    # Older open tabs still render the title and detail fields.
    goal=state.get('goal',DEFAULT_GOAL)
    state.update(phase=phase,goal=goal,title=goal,detail="",at=now(),done=done)
    state["log"].insert(0,[state["at"],title,detail])
    write(STATE,state)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--serve",action="store_true")
    p.add_argument("--export",type=Path)
    p.add_argument("--export-roadmap",type=Path,help="Offline plan and linked benchmark report")
    p.add_argument("--port",type=int,default=8798)
    p.add_argument("--done",action="store_true")
    p.add_argument("--goal",help="Set the one-sentence goal without changing the research log")
    p.add_argument("message",nargs="*")
    a=p.parse_args()
    if a.export_roadmap:
        export_plan(a.export_roadmap)
    elif a.export:
        export(a.export)
    elif a.serve:
        ThreadingHTTPServer(("127.0.0.1",a.port),Handler).serve_forever()
    elif a.goal is not None:
        if a.message or a.done:p.error('Set the goal separately from a log entry')
        set_goal(a.goal)
    else:
        phase,title,detail=a.message
        update(int(phase),title,detail,a.done)
