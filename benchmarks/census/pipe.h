// One benchmark command per physical file. In both paths the guest ships
// the actual output of the ZeroLang builders for verification and publication.
#define FILE_GROUPS 32
#define CLIENTS 4
static int cached_input=-1;
static bool streaming,compressed_frames;
static struct {
    int first,count,file;
    unsigned attempt;
    char method;
    unsigned char *data;
    unsigned char *input;
    size_t split[FILE_GROUPS+1];
} packet;

// Delimit input frames only. Snappy decoding, key sorting and
// deduplication are done by a resident ZeroLang writer per worker.
static void open_frames(void){
    char path[192];
    int n=snprintf(path,sizeof path,ROOT "/project/q%u/%04d.parquet",packet.attempt,packet.file);
    CHECK(n>0&&n<(int)sizeof path);
    int fd=open(path,O_RDONLY|O_CLOEXEC);
    CHECK(fd>=0);
    off_t len=lseek(fd,0,SEEK_END);
    CHECK(len>0&&len<=packet.count*(8+1048576));
    packet.input=malloc((size_t)len);CHECK(packet.input);
    load(fd,packet.input,(size_t)len,0);close(fd);
    size_t cursor=0;
    for(int k=0;k<packet.count;k++){
        packet.split[k]=cursor;
        CHECK(cursor+8<=(size_t)len);
        uint32_t h[2];memcpy(h,packet.input+cursor,8);
        CHECK(h[0]>0&&h[0]<=131072&&h[1]>0&&h[1]<=1048576);
        cursor+=8+h[1];
    }
    CHECK(cursor==(size_t)len);
    packet.split[packet.count]=cursor;
}

static void *make_keys(void *arg){
    int id=(int)(intptr_t)arg;
    for(int pos=id;pos<packet.count;pos+=CLIENTS){
        int j=packet.first+pos;
        CHECK(requested[j]==generation);
        struct part *part=&parts[j];
        unsigned char *out=packet.data+(part->offset-parts[packet.first].offset);
        if(packet.method!='P'){
            unsigned char *input=NULL;
            if(packet.method=='C'){
                size_t at=packet.split[pos];
                sendall(enc[id].tx,packet.input+at,packet.split[pos+1]-at);
            }else{
                input=malloc(MAX_FRAME);CHECK(input);
                size_t n=8+4*part->rows;
                load(cached_input,input,n,part->input);
                CHECK(((uint32_t*)input)[0]==part->rows&&!((uint32_t*)input)[1]);
                sendall(enc[id].tx,input,n);
            }
            receive(enc[id].rx,out,4);
            CHECK(*(uint32_t*)out==part->bytes);
            receive(enc[id].rx,out+4,part->bytes);
            free(input);
        }else{
            // A sparse file contains the unchanged predicate column only.
            char path[192],choice[FILE_GROUPS+2];
            int len=snprintf(path,sizeof path,ROOT "/project/q%u/%04d.parquet",packet.attempt,packet.file);
            CHECK(len>0&&len<(int)sizeof path);
            memset(choice,'0',packet.count);
            choice[packet.count-pos-1]='1';
            choice[packet.count]=',';choice[packet.count+1]='\0';
            char *args[]={"./keybuild","--sql","SELECT feature_id,count(*) FROM t GROUP BY feature_id;",
                           choice,"",path,NULL};
            struct process child=launch(args);
            close(child.tx);child.tx=-1;
            memcpy(out,&part->bytes,4);
            receive(child.rx,out+4,part->bytes);
            char extra;CHECK(read(child.rx,&extra,1)==0);
            finish(child,NULL);
        }
        put(j,generation,out+4);
    }
    return NULL;
}

static void begin_stream(bool compressed){
    CHECK(!streaming);
    compressed_frames=compressed;
    if(!compressed){
        cached_input=open(getenv("CENSUS_CACHE")?getenv("CENSUS_CACHE"):ROOT "/frames",O_RDONLY|O_CLOEXEC);
        CHECK(cached_input>=0&&lseek(cached_input,0,SEEK_END)==(off_t)frames_size);
    }
    for(int id=0;id<CLIENTS;id++){
        char *args[]={compressed?"./ingest-snappy":"./ingest",NULL};
        enc[id]=launch(args);
    }
    streaming=true;
    puts("open");
}
static void stream_file(void){
    CHECK(streaming&&generation);
    CHECK(scanf(" %c %d %u",&packet.method,&packet.file,&packet.attempt)==3);
    CHECK(packet.method=='P'||packet.method==(compressed_frames?'C':'W'));
    CHECK(packet.file>=0&&packet.file<nfiles);
    CHECK((packet.method=='W')==(packet.attempt==0));
    packet.first=packet.file*FILE_GROUPS;
    packet.count=groups-packet.first;
    if(packet.count>FILE_GROUPS)packet.count=FILE_GROUPS;
    CHECK(packet.count>0);
    size_t size=0;
    for(int k=0;k<packet.count;k++)size+=4+parts[packet.first+k].bytes;
    packet.data=malloc(size);CHECK(packet.data);
    uint64_t started=stamp();
    if(packet.method=='C')open_frames();
    pthread_t clients[CLIENTS];
    for(int id=0;id<CLIENTS;id++)CHECK(!pthread_create(&clients[id],NULL,make_keys,(void*)(intptr_t)id));
    for(int id=0;id<CLIENTS;id++)CHECK(!pthread_join(clients[id],NULL));
    free(packet.input);packet.input=NULL;
    printf("created %zu %" PRIu64 "\n",size,stamp()-started);
    fflush(stdout);
    sendall(STDOUT_FILENO,packet.data,size);
    free(packet.data);
}
static void close_stream(void){
    if(!streaming)return;
    if(cached_input>=0)close(cached_input);
    for(int i=0;i<CLIENTS;i++)finish(enc[i],NULL);
}
