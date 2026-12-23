"""The quick note path must neither touch timing evidence nor change scores."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0,'benchmarks')
import progress


def verify():
    assert __debug__
    template=Path('benchmarks/progress.template').read_text()
    with TemporaryDirectory() as directory:
        root=Path(directory)
        data=root/'notes'
        data.mkdir()
        journal=data/'progress.jsonl'
        old=dict(kind='Finding',time='2025-01-02T00:00:00+00:00',title='Old',body='Summary')
        milestone=dict(old,kind='Milestone',title='Probe')
        journal.write_text(json.dumps(old)+'\n')
        evidence=data/'report.md'
        evidence.write_text('Original measurements')
        payload=dict(history=[dict(r=[2.0,1.996],title='A < B')],notes=[old,milestone],
                     pooled=dict(queries=18),updated=old['time'])
        with patch.multiple(progress,ROOT=root,JOURNAL=journal,DATA=data), \
                patch.object(progress,'series',side_effect=AssertionError('read new results')), \
                redirect_stdout(StringIO()):
            progress.publish(payload,template,[old],[milestone],False)
            page=root/'PROGRESS.html'
            command=['progress.py','--note-only','--note','Testing','Progress','</script>','--source']
            with patch.object(sys,'argv',command+['report.md']):
                progress.main()
            notes=list(map(json.loads,journal.read_text().splitlines()))
            html=page.read_text()
            updated=progress.read_published(template,html,notes)
            assert updated['notes']==[notes[1],old,milestone]
            assert updated['updated']==notes[1]['time']>payload['updated']
            assert updated['notes'][0]['body']=='</script>' and r'\u003c/script>' in html
            assert set(payload)==set(updated) and len(notes)==2
            for key in ('history','pooled'):
                assert updated[key]==payload[key]
            for assertion in (
                    lambda: progress.read_published(template,html,[old]),
                    lambda: progress.read_published(template+' ',html,notes),
                    lambda: progress.read_published(template,html[5:],notes),
                    progress.main):
                with patch.object(sys,'argv',command+['missing.md']):
                    try:
                        assertion()
                    except AssertionError:
                        pass
                    else:
                        raise ValueError('published an incomplete or inconsistent note')
            assert page.read_text()==html and evidence.read_text()=='Original measurements'
            assert list(map(json.loads,journal.read_text().splitlines()))==notes
            assert set(data.iterdir())=={evidence,journal}
    print('Journal, escaping, stale page, missing evidence and existing scores checked')


if __name__=='__main__':
    verify()
