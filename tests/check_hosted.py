"""Cross-check the pooled Actions results via SQL and exercise rejection paths."""
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import re
import shutil
import sys

import duckdb

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"benchmarks"))
from hosted import campaign, report


def crosscheck():
    folders = [campaign.OUT/vm for vm in campaign.VMS]
    primary = report.audit(folders, "release")["pooled"]
    statement = (ROOT/"benchmarks/hosted/totals.sql").read_text()
    with duckdb.connect(config={"threads":1}) as db:
        rows = db.execute(statement).fetchall()
    assert len(rows) == 5
    for key, lists, count, z, d, summed, geometric, passes, faster, double in rows:
        block = primary[key]["lists" if lists else "stats"]
        assert count == block["passes" if lists else "pairs"]
        assert isclose(z,block["z"]) and isclose(d,block["d"])
        if lists:
            assert isclose(passes,block["median"])
        else:
            assert isclose(summed,block["summed"]) and isclose(geometric,block["geometric"])
            assert (faster,double) == (block["faster"],block["double"])
        print(key, "full lists" if lists else "pairs", count, "SQL agrees")


def reject(folder, path, old, new):
    file = folder/path
    original = file.read_text()
    assert old in original
    file.write_text(original.replace(old,new,1))
    try:
        report.read(folder, "release")
    except AssertionError:
        pass
    else:
        raise ValueError(f"An invalid {path} passed the audit")
    finally:
        file.write_text(original)


if __name__ == "__main__":
    if not __debug__ or Path.cwd()!=ROOT:
        sys.exit("Run with assertions enabled from the repository root")
    campaign.verify()
    for vm in campaign.VMS:
        receipt = json.loads((campaign.OUT/vm/"artifact.json").read_text())
        assert receipt["archive"] == "hosted-arm64-"+vm+".zip"
        assert re.fullmatch("[a-f0-9]{64}", receipt["digest"])
        assert (str(receipt["run"]),receipt["sha"]) == campaign.JOBS[vm=="reference"]
    crosscheck()
    with TemporaryDirectory() as name:
        folder = Path(name)/"check"
        shutil.copytree(campaign.OUT/"reference",folder)
        report.read(folder,"release")
        reject(folder,"inputs.log",": OK",": FAILED")
        reject(folder,"release/fixtures.sha256","parquet","other")
        reject(folder,"release/config.txt","sql-compact 4","sql-compact 8")
        reject(folder,"release/archive-pairs-forward.log",report.base.SHARED,report.FOUR)
        reject(folder,"release/joins-forward.log","answer taxi ","answer taxi 0")
        reject(folder,"release/other-lists-forward.csv",",0,0,sql,",",0,0,duck,")
        reject(folder,"release/joins-reverse.csv",",1,0,sql,",",1,0,duck,")
    print("Seven corruptions rejected")
