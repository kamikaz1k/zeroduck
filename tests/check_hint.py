"""The branch sentinel may only replace madvise's address and syscall ID."""
from pathlib import Path
for name in ('join','join-by'):
    reader,marker=[Path('.build',f).read_bytes()[120:] for f in (name,'mark-'+name)]
    assert len(marker)==len(reader)
    changes={i//4:marker[i:i+4].hex() for i in range(0,len(reader),4) if reader[i:i+4]!=marker[i:i+4]}
    assert changes=={1318:'e00280d2',1321:'a80b80d2'},(name,changes)
print('Hint sentinels match the checked readers apart from exit(23)')
