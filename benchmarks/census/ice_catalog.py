"""Small single-table catalog for the private R2 coverage experiment.

Iceberg v2 manifests, metadata, file references, snapshots and validation are
PyIceberg's. An R2 conditional object holds the current metadata location.
No server, local pointer, cloud catalog provisioning or remote listing.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import pyarrow as pa
from pyiceberg.catalog import MetastoreCatalog
from pyiceberg.catalog.noop import NoopCatalog
from pyiceberg.exceptions import CommitFailedException,CommitStateUnknownException,NoSuchTableError
from pyiceberg.io.pyarrow import parquet_file_to_data_file
from pyiceberg.manifest import DataFileContent,ManifestContent,ManifestEntryStatus
from pyiceberg.serializers import FromInputFile
from pyiceberg.table import Table,CommitTableResponse
from pyiceberg.table.snapshots import Operation,Summary
from pyiceberg.table.update.snapshot import _OverwriteFiles
from ice_store import LakeIO,Conflict,UncertainCatalogWrite,clock,dump
from ice_limits import CapacityError,DEFAULT

NAME=('zeroduck','cells')
SCHEMA=pa.schema([(name,pa.int32()) for name in ('cell_id','feature_id','value_count')])

class OneTable(MetastoreCatalog,NoopCatalog):
    def __init__(self,wire):
        super().__init__('r2study')
        self.w=wire
        self.io=LakeIO(wire)
        self.pointer=wire.prefix+'current.json'
        self.commit_ns=None
    def _load_file_io(self,properties=None,location=None):return self.io
    def current(self):
        try:
            obj,data=self.w.read(self.pointer,'catalog')
        except FileNotFoundError as exc:raise NoSuchTableError('empty benchmark catalog') from exc
        ptr=json.loads(data)
        loc=ptr['metadata-location']
        if not loc.startswith(self.w.root+'/metadata/'):raise ValueError('unexpected metadata location')
        return obj.tag,loc
    def open(self,location):
        meta=FromInputFile.table_metadata(self.io.new_input(location))
        if meta.location!=self.w.root or meta.format_version!=2:raise ValueError('unknown table')
        return Table(identifier=NAME,metadata=meta,metadata_location=location,io=self.io,catalog=self)
    def load_table(self,identifier=NAME):
        if self.identifier_to_tuple(identifier)!=NAME:raise NoSuchTableError('wrong identifier')
        return self.open(self.current()[1])
    def commit_table(self,table,requirements,updates):
        self.commit_ns=None
        if table.name()!=NAME:raise ValueError('wrong study')
        try:
            previous,loc=self.current()
            if loc!=table.metadata_location:raise CommitFailedException('stale write')
            head=self.open(loc)
        except NoSuchTableError:previous=head=None
        staged=self._update_and_stage_table(head,NAME,requirements,updates)
        if staged.metadata.location!=self.w.root:raise ValueError('wrong location')
        if not head or staged.metadata!=head.metadata:
            self._write_metadata(staged.metadata,self.io,staged.metadata_location)
            body=dump({'metadata-location':staged.metadata_location})
            try:self.w.put(self.pointer,body,'catalog',previous)
            except Conflict as exc:raise CommitFailedException('catalog changed') from exc
            except UncertainCatalogWrite as exc:
                # Metadata names are unique and write-once. Only the exact
                # proposed location proves success here. A later head might
                # already include our write. Do not invite a blind replay.
                try:confirmed=self.current()[1]
                except Exception as error:
                    raise CommitStateUnknownException('could not reread the catalog after lost reply') from error
                if confirmed!=staged.metadata_location:
                    raise CommitStateUnknownException('check retained commits before retrying') from exc
            self.commit_ns=clock()
        else:staged=head
        return CommitTableResponse(metadata=staged.metadata,metadata_location=staged.metadata_location)
    def register(self,paths):
        # Data is already in the private bucket. Read the Parquet metadata
        # through R2 and create the first snapshot atomically.
        with self.create_table_transaction(NAME,SCHEMA,location=self.w.root,
                properties={'format-version':'2','write.parquet.compression-codec':'snappy'}) as tx:
            tx.add_files(paths)
        return self.load_table()

def check_table(table):
    m=table.metadata
    schema=m.schema()
    if (m.format_version!=2 or not m.spec().is_unpartitioned()
        or [(f.field_id,f.name,str(f.field_type)) for f in schema.fields]!=
            [(i+1,n,'int') for i,n in enumerate(SCHEMA.names)]):
        raise ValueError('unsupported Iceberg schema')
    if m.name_mapping()!=schema.name_mapping:raise ValueError('missing legacy Parquet name mapping')

def check_snapshot(table,snap):
    """Check local catalog evidence even when a reader need not open manifests.

    Snapshot summaries are optional hints. A zero or absent count never
    authorizes skipping the manifest-content check during construction.
    """
    schema=getattr(snap,'schema_id',None)
    if schema is not None and (type(schema) is not int or schema!=table.metadata.current_schema_id):
        raise ValueError('snapshot schema differs from the fixed table schema')
    summary=getattr(snap,'summary',None)
    if summary is None:return
    props=getattr(summary,'additional_properties',summary)
    for key in ('total-delete-files','total-position-deletes','total-equality-deletes'):
        if key not in props:continue
        value=props[key]
        if not (type(value) is str and value=='0' or type(value) is int and value==0):
            raise ValueError('unsupported or invalid snapshot delete count')


def parent_of(t,s):
    """Physical ancestry is authoritative. A sequence alone cannot establish it."""
    if s.parent_snapshot_id is None:return None
    parent=t.snapshot_by_id(s.parent_snapshot_id)
    if parent is not None and (parent.snapshot_id!=s.parent_snapshot_id
                                or parent.sequence_number>=s.sequence_number):
        raise ValueError('invalid Iceberg ancestry')
    return parent


def require_ancestor(t,head,s,*,budget=DEFAULT):
    if s is None or head is None:raise ValueError('missing snapshot')
    left=budget.change_snapshots
    while head is not None and head.sequence_number>s.sequence_number:
        if not left:raise CapacityError('snapshot history too long')
        head=parent_of(t,head)
        left-=1
    if head!=s:raise ValueError('event on another branch')


def descriptor_stream(table,snap,changed=False,*,skip_retired=False):
    """Yield eligible committed entries one manifest at a time.

    The consumer must check duplicate file paths, either in the complete
    inventory or within each deterministic file partition.
    """
    if changed and skip_retired:raise ValueError('cannot prune incremental retirements')
    check_table(table)
    check_snapshot(table,snap)
    for manifest in snap.manifests(table.io):
        if manifest.content!=ManifestContent.DATA:
            raise ValueError('delete files require a delete-aware SQL reader')
        if changed and manifest.added_snapshot_id!=snap.snapshot_id:continue
        if skip_retired and past_retirements(manifest,snap.snapshot_id):continue
        for entry in manifest.fetch_manifest_entry(table.io,discard_deleted=False):
            if changed and (entry.snapshot_id!=snap.snapshot_id or entry.status==ManifestEntryStatus.EXISTING):continue
            retired=entry.status==ManifestEntryStatus.DELETED
            if retired and not changed:continue
            f=entry.data_file
            if f.content!=DataFileContent.DATA or f.file_format.value!='PARQUET':
                raise ValueError('unsupported or duplicate manifest entry')
            table.io.wire.key(f.file_path)
            yield retired,f

def descriptors(table,snap,changed=False,*,charge=None,skip_retired=False):
    """Read committed Avro entries. Never use compaction selections to plan the index."""
    files={}
    removed={}
    for retired,f in descriptor_stream(table,snap,changed,skip_retired=skip_retired):
        if charge is not None:charge(retired,f)
        target=removed if retired else files
        if f.file_path in target:raise ValueError('unsupported or duplicate manifest entry')
        target[f.file_path]=f
    if set(files)&set(removed):raise ValueError('ambiguous file identity')
    return files,removed

def validate_snapshot(table):
    s=table.current_snapshot()
    files,_=descriptors(table,s)
    tasks=list(table.scan().plan_files())
    if (any(task.delete_files for task in tasks) or len(tasks)!=len(files)
            or {task.file.file_path for task in tasks}!=set(files)
            or int(s.summary['total-data-files'])!=len(files)
            or int(s.summary['total-records'])!=sum(f.record_count for f in files.values())
            or int(s.summary['total-files-size'])!=sum(f.file_size_in_bytes for f in files.values())):
        raise ValueError('Iceberg plan or totals differ from live inventory')
    return files

class CompactFiles(_OverwriteFiles):
    """PyIceberg 0.12 provides explicit file add/remove, but its running
    totals helper only handles append/delete/overwrite. Use that arithmetic
    and the standard replace operation for a verified row-preserving rewrite.
    """
    def _summary(self,snapshot_properties):
        summary=super()._summary(snapshot_properties)
        if int(summary['added-records'])!=int(summary['deleted-records']):
            raise ValueError('rewrite would change row count')
        return Summary(operation=Operation.REPLACE,**summary.additional_properties)

def past_retirements(manifest, current_id):
    """Only an older data manifest with known counts and no live entries.

    A DELETED data-file entry records a retirement. It is different from
    a delete file, which may still affect rows in another data file. Never
    hide the current change from a reader following the parent snapshot.
    """
    previous = manifest.added_snapshot_id
    if (manifest.content is not ManifestContent.DATA or type(current_id) is not int or current_id <= 0
            or type(previous) is not int or previous <= 0 or previous == current_id):
        return False
    counts = (manifest.added_files_count, manifest.existing_files_count,
              manifest.added_rows_count, manifest.existing_rows_count)
    deleted = manifest.deleted_files_count
    return (all(type(x) is int and x == 0 for x in counts)
            and type(deleted) is int and deleted > 0)


class CompactLiveManifests(CompactFiles):
    """An opt-in writer comparison. Never modify an earlier manifest list."""
    def _existing_manifests(self):
        return [m for m in super()._existing_manifests()
                if not past_retirements(m, self._snapshot_id)]


def replace(table,inputs,paths,*,before_commit=None,live_manifests=False):
    if not 0<len(set(paths))==len(paths)<len(inputs) or set(paths)&{f.file_path for f in inputs}:
        raise ValueError('expected a compaction to fewer distinct replacement files')
    with ThreadPoolExecutor(max_workers=6) as pool:
        outputs=list(pool.map(lambda p:parquet_file_to_data_file(table.io,table.metadata,p),paths))
    writer = CompactLiveManifests if live_manifests else CompactFiles
    with table.transaction() as tx:
        with writer(operation=Operation.OVERWRITE,transaction=tx,io=table.io) as rewrite:
            for f in inputs:rewrite.delete_data_file(f)
            for f in outputs:rewrite.append_data_file(f)
        if before_commit is not None:
            before_commit(tx.table_metadata.current_snapshot(),outputs)
    return table.current_snapshot()
