"""Translate the frozen dense join without changing relative order or equality."""
from pathlib import Path
import json
import sys

import pyarrow.compute as pc
import pyarrow.parquet as pq

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"hosted"))
from fixtures import write


def translate(root):
    doc = json.loads((root/"catalog.json").read_bytes())
    layouts, cases = {}, []
    for key, offset in (("negative",-(1<<46)), ("positive",1<<46)):
        layout = key+"-16"

        def shift(f):
            table = pq.read_table(root/f["file"])
            col = pc.add_checked(table.column(0), offset)
            name = Path(f["file"]).stem.replace("dense-16",layout)
            return write(root,name,table.set_column(0,table.schema.field(0),col))

        source = doc["layouts"]["dense-16"]
        layouts[layout] = dict(facts=[shift(p) for p in source["facts"]],dimension=shift(source["dimension"]))
        cases.extend(dict(case,layout=layout) for case in doc["cases"] if case["layout"]=="dense-16")
    (root/"offsets.json").write_text(json.dumps(dict(layouts=layouts,cases=cases),indent=2)+"\n")


if __name__=="__main__":
    translate(Path(sys.argv[1]))
