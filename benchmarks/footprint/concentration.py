"""Attribute dispatches to a few ranges in the public ELF symbol table.

Symbol spans include any inlined work. No disassembly or source is needed.
"""
from argparse import ArgumentParser
import csv
import io
import json
import lzma
from pathlib import Path
import struct
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from footprint.report import ROOT, OUT, CASES, EXE, FILES, digest, noncode

# Identify one unambiguous ELF symbol per label, without depending on
# a host demangler. Do not charge out-of-line callees to the caller.
TARGETS = {
    "DictionaryDecoder::Filter": "_ZN6duckdb17DictionaryDecoder6FilterE",
    "DictionaryDecoder::Read": "_ZN6duckdb17DictionaryDecoder4ReadE",
    "Snappy::DecompressBranchless": "_ZN13duckdb_snappy20DecompressBranchlessIPcE",
    "JoinHashTable::TryProbeDictionary": "_ZN6duckdb13JoinHashTable18TryProbeDictionaryE",
    "JoinHashTable::GetRowPointers": "_ZN6duckdb13JoinHashTable14GetRowPointersE",
    "PerfectAggregateHashTable::AddChunk": "_ZN6duckdb25PerfectAggregateHashTable8AddChunkE",
}
BINARY = ROOT/".build/runtime-bin/duckdb"


def capture():
    assert digest(BINARY)==FILES["DuckDB"]["sha256"]
    raw = BINARY.read_bytes()
    off, = struct.unpack_from("<Q",raw,40)
    step,n = struct.unpack_from("<HH",raw,58)
    sections = list(struct.iter_unpack("<IIQQQQIIQQ",raw[off:off+step*n]))
    sym, = (r for r in sections if r[1]==2)
    table = sections[sym[6]][4]
    functions = [(a,a+size,k) for k,info,_,idx,a,size in
                 struct.iter_unpack("<IBBHQQ",raw[sym[4]:sym[4]+sym[5]])
                 if size and info&15==2 and idx]
    out = {}
    for label,prefix in TARGETS.items():
        (start,end,k), = [row for row in functions if raw.startswith(prefix.encode(),table+row[2])]
        assert sum(a<end and b>start for a,b,_ in functions)==1
        out[label] = dict(address=start, size=end-start, name=raw[table+k:raw.index(0,table+k)].decode())
    return out


def ranges(profile,base):
    start=base
    for gap,n,value in profile["runs"]:
        start+=4*gap
        end=start+4*n
        yield start,end,value
        start=end


def calculate(folder, symbols):
    with lzma.open(folder/"traces.json.xz","rt") as f:
        saved=json.load(f)
    counts=json.loads((folder/"summary.json").read_text())
    assert saved["images"]["duck"]==FILES["DuckDB"]["sha256"]
    assert list(symbols)==list(TARGETS)
    first=EXE["duck"]["address"]
    limit=first+EXE["duck"]["file_bytes"]
    for name,d in symbols.items():
        assert d["name"].startswith(TARGETS[name])
        assert first<=d["address"]<d["address"]+d["size"]<=limit
        assert not (d["address"]|d["size"])&3
    lo=min(d["address"] for d in symbols.values())
    hi=max(d["address"]+d["size"] for d in symbols.values())
    bands=[(d["address"],d["address"]+d["size"]) for d in symbols.values()]
    union={"duck":set(),"sql":set()}
    stream=io.StringIO()
    writer=csv.writer(stream,lineterminator="\n")
    writer.writerow(["case","trace","main_dispatches",*symbols])
    for case in CASES:
        for i,trial in enumerate(saved["cases"][case]):
            amounts=[0]*len(bands)
            for engine,seen in union.items():
                base=EXE[engine]["address"]
                for a,b,hits in ranges(trial[engine],base):
                    seen.update(range(a,b,4))
                    if engine!="duck" or a>=hi or b<=lo: continue
                    for j,(x,y) in enumerate(bands):
                        amounts[j]+=hits*(max(0,min(b,y)-max(a,x))//4)
            total=counts["cases"][case]["trials"][i]["duck"]["main"]
            assert sum(amounts)<=total
            writer.writerow([case,i+1,total,*amounts])
    slots={"duck":(limit-first)//4,"sql":EXE["sql"]["file_bytes"]//4-len(noncode())}
    for k in union:
        print(f"{k} used {len(union[k]):,} of {slots[k]:,} positions ({100*len(union[k])/slots[k]:.3f}%) across all 22 statements")
    return stream.getvalue()


def main():
    args=ArgumentParser(description=__doc__)
    args.add_argument("--out",type=Path,default=OUT)
    args.add_argument("--capture",action="store_true")
    opt=args.parse_args()
    if not __debug__: sys.exit("Enable assertions")
    sym=opt.out/"functions.json"
    csvfile=opt.out/"functions.csv"
    if opt.capture:
        sym.write_text(json.dumps(capture(),indent=2)+"\n")
    records=json.loads(sym.read_text())
    if BINARY.is_file():
        assert records==capture()
    text=calculate(opt.out,records)
    if opt.capture: csvfile.write_text(text)
    assert csvfile.read_text()==text
    print("Six symbol ranges and all 44 DuckDB profiles agree")


if __name__=="__main__":
    main()
