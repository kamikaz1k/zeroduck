"""Pack only the handwritten planner words and the fixed schema witness."""
from pathlib import Path
import shutil,subprocess
from common import ROOT,SHARED,WORK
from ice_store import digest

IMAGE='7ec36ab4e3fda83a8d6ff3978a9c67c0f7c9d2f43c9c2b74c2b04e0bd038ac1b'
SCHEMA_IMAGE='6d066dbcc0d5c12f945d85e9768435e5ff7c995bdaeef716cd0f8e9484a876e0'


def check(folder):
    for name,h in [('planner',IMAGE),('schema.parquet',SCHEMA_IMAGE)]:
        if digest((folder/name).read_bytes())!=h:raise ValueError('different native image or schema')


def build():
    from test_creation import table_bytes
    native=SHARED/'native'
    native.mkdir(exist_ok=True)
    words=WORK/'native.hex'
    with words.open('wb') as f:
        subprocess.run(['bash','engine/index/native-source.sh'],cwd=ROOT,stdout=f,check=True)
    subprocess.run([ROOT/'.tools/zero','pack','--file',words,'--out',native/'planner','--executable'],check=True)
    (native/'schema.parquet').write_bytes(table_bytes([0],canonical=True))
    check(native)
    for role in ('reader-a','reader-b'):
        dest=WORK/'nodes'/role/'native'
        if dest.parent.is_dir():
            dest.mkdir(exist_ok=True)
            for f in ('planner','schema.parquet'):shutil.copy2(native/f,dest/f)
            check(dest)


if __name__=='__main__':build()
