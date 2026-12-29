// Schedule precommitted immutable file arrivals, pin manifests and time IPC.
// All indexing and SQL execute in other processes. No keys are inferred
// from SQL here. Queries and bind keys are frozen in the input fixture.
#define main steady_state_main
#include "runner.c"
#undef main
#include <pthread.h>

enum {BASE=28, WINDOW=8, STEP=17, CYCLE=32*STEP, INPUTS=BASE+CYCLE, MAXACTIVE=52,
      MAXSEG=4+4*131072, NS=1000000000};
struct object {int slot,rows,user,movie; char path[100],partial[100];};
struct version {int object; uint64_t token;};
struct manifest {int n;struct version v[MAXACTIVE];};
struct record {uint64_t start,ready,lock,stop,user,sys;long rss;int size;};
static struct object objects[INPUTS];
static struct record *records;
static uint64_t installed[256],protected_token[256],origin,pin_started;
static struct process directory,db,ingest;
static int decoded_fd;
static off_t offset[INPUTS];
static pthread_mutex_t access_lock=PTHREAD_MUTEX_INITIALIZER;
static int applied,rate,seconds,events,nqueries;
static bool cached,writer_only,decoded,lease,combine;
static unsigned char segment[MAXSEG+1];
// Only the deterministic 16-to-1 rewrite has this lineage. Keep all
// sixteen complete input vectors in order, excluding their magic words.
// The original rows for a rewrite already fit in one ingest frame.
static unsigned char parents[4*1048576];
static size_t parent_bytes, parent_rows;
static int parent_count;

static int object_for(int event){
    CHECK(event> -CYCLE);
    return BASE+(event-1+CYCLE)%CYCLE;
}
static struct version event_version(int event){
    int file=object_for(event);
    return (struct version){file, ((uint64_t)(256+event)<<8)+objects[file].slot};
}
static struct manifest pin(int visible){
    struct manifest s={.n=BASE};
    for(int i=0;i<BASE;i++)s.v[i]=(struct version){i,256u+i};
    int compact=visible-visible%STEP;
    for(int j=WINDOW-1;j>=0;j--)s.v[s.n++]=event_version(compact-j*STEP);
    for(int j=compact+1;j<=visible;j++)s.v[s.n++]=event_version(j);
    CHECK(s.n<=MAXACTIVE);
    return s;
}
static void inputs(void){
    FILE *f=fopen("stream/manifest","r");CHECK(f);
    for(int i=0;i<INPUTS;i++){
        struct object *o=objects+i;
        CHECK(fscanf(f,"%d%99s%d%d%d",&o->slot,o->path,&o->rows,&o->user,&o->movie)==5);
        CHECK(o->rows>0 && o->slot>=0 && o->slot<256 && !strchr(o->path,39));
        if(i)offset[i]=offset[i-1]+4*(off_t)objects[i-1].rows;
        snprintf(o->partial,sizeof o->partial,"stream-cache/%03d.keys",i);
    }
    CHECK(fscanf(f," %*c")==EOF);
    fclose(f);
    f=fopen("stream/requests","r");CHECK(f);
    char *row=NULL;size_t cap=0;
    while(getline(&row,&cap,f)>0){
        CHECK(nqueries<MAXQ);loadreq(req+nqueries++,row);
    }
    CHECK(!ferror(f)&&nqueries==54);
    free(row);fclose(f);
}
static int readvector(int fd){
    int n=0;
    for(;;){
        ssize_t k=read(fd,segment+n,sizeof segment-n);
        CHECK(k>=0);if(!k)break;
        n+=k;
        CHECK(n<=MAXSEG);
    }
    CHECK(n>=4 && n%4==0 && !memcmp(segment,"ZDK1",4));
    return n;
}
static int build(int file,struct rusage *stats){
    if(decoded){
        // Replay the column already available to a writer. Include the
        // local read and both IPC copies. The caller performs no sorting.
        int position=combine && file>=BASE?(file-BASE)%STEP:-1;
        bool compact=position==STEP-1;
        if(position>=0)CHECK(position==parent_count);
        if(compact)CHECK(parent_rows==(size_t)objects[file].rows);
        uint32_t header[2]={compact?parent_bytes/4:(size_t)objects[file].rows,0},bytes;
        sendall(ingest.tx,header,sizeof header);
        if(compact){
            // No read at the compacted file's offset. All ordering and
            // duplicate removal still execute inside the ZeroLang builder.
            sendall(ingest.tx,parents,parent_bytes);
            parent_count=0;parent_rows=parent_bytes=0;
        }else{
            size_t len=(size_t)objects[file].rows*4;
            for(size_t at=0;at<len;){
                ssize_t k=pread(decoded_fd,segment,len-at>MAXSEG?MAXSEG:len-at,offset[file]+at);
                CHECK(k>0);sendall(ingest.tx,segment,k);at+=k;
            }
        }
        receive(ingest.rx,&bytes,4);
        CHECK(bytes>=4 && bytes<=MAXSEG && bytes%4==0);
        receive(ingest.rx,segment,bytes);
        CHECK(!memcmp(segment,"ZDK1",4));
        if(position>=0 && !compact){
            CHECK(parent_bytes+bytes-4<=sizeof parents);
            memcpy(parents+parent_bytes,segment+4,bytes-4);
            parent_bytes+=bytes-4;
            parent_rows+=objects[file].rows;
            parent_count++;
        }
        return (int)bytes;
    }
    if(cached){
        int fd=open(objects[file].partial,O_RDONLY|O_CLOEXEC);CHECK(fd>=0);
        int n=readvector(fd);close(fd);return n;
    }
    char *args[]={"./keybuild","--sql","SELECT movie_id,count(*) FROM t GROUP BY movie_id;","","",objects[file].path,NULL};
    struct process p=launch(args);
    close(p.tx);p.tx=-1;
    int n=readvector(p.rx);
    finish(p,stats);
    return n;
}
static void cache_all(void){
    for(int i=0;i<INPUTS;i++){
        int n=build(i,NULL);
        if(!decoded){
            int fd=open(objects[i].partial,O_CREAT|O_WRONLY|O_TRUNC,0600);CHECK(fd>=0);
            sendall(fd,segment,n);
            CHECK(!close(fd));
        }
        sendall(1,segment,n);
    }
}
// Timed whole-dataset control. Frame boundaries reflect existing file or
// row group sizes. The same ZeroLang builder and folder serve every layout.
static void capture(const char *layout,const char *folder){
    char path[80];
    CHECK(!strcmp(layout,"u32")||!strcmp(layout,"u128")||!strcmp(layout,"g256"));
    snprintf(path,sizeof path,"stream/%s.sizes",layout);
    FILE *f=fopen(path,"r");CHECK(f);
    int count=atoi(layout+1);
    off_t begin=0;
    for(int i=0;i<count;i++){
        CHECK(fscanf(f,"%d",&objects[0].rows)==1 && objects[0].rows>0 && objects[0].rows<=1048576);
        offset[0]=begin;
        begin+=objects[0].rows*4;
        int n=build(0,NULL);
        CHECK(snprintf(path,sizeof path,"%s/%03d.keys",folder,i)<(int)sizeof path);
        int fd=open(path,O_CREAT|O_WRONLY|O_TRUNC,0600);CHECK(fd>=0);
        sendall(fd,segment,n);CHECK(!close(fd));
    }
    CHECK(fscanf(f," %*c")==EOF && begin==lseek(decoded_fd,0,SEEK_END));
    fclose(f);
}
static void install(struct version v,int sequence,struct record *r){
    struct rusage stats={0};
    r->start=stamp();
    int n=build(v.object,&stats);
    r->ready=stamp();
    uint64_t cmd[9]={17u|((uint64_t)n<<32),v.token},answer[4];
    CHECK(!pthread_mutex_lock(&access_lock));
    r->lock=stamp();
    // A single reader can pin at most one revision per logical slot.
    // If its ordinary slot is in use, put the next revision in the
    // alternate slot. Both physical versions retain monotone epochs.
    unsigned slot=v.token&255u;
    CHECK(slot<128);
    if(lease && protected_token[slot] && protected_token[slot]!=v.token){
        CHECK(!protected_token[slot+128]);
        v.token+=128;
        cmd[1]=v.token;
    }
    sendall(directory.tx,cmd,sizeof cmd);sendall(directory.tx,segment,n);
    receive(directory.rx,answer,sizeof answer);
    uint64_t *old=&installed[v.token&255];
    CHECK(answer[0]==v.token && answer[1]==(uint64_t)n/4-1 && answer[2]==*old && !answer[3]);
    *old=v.token;
    applied=sequence;
    r->stop=stamp();
    CHECK(!pthread_mutex_unlock(&access_lock));
    r->size=n;r->user=micros(stats.ru_utime);r->sys=micros(stats.ru_stime);r->rss=stats.ru_maxrss;
}
static uint64_t scheduled(int i){return origin+(uint64_t)(i-1)*NS/rate;}
static void *writer(void *unused){
    (void)unused;
    for(int i=1;i<=events;i++){
        uint64_t due=scheduled(i);
        if(stamp()<due){
            struct timespec t={due/NS,due%NS};
            CHECK(!clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&t,NULL));
        }
        install(event_version(i),i,records+i);
    }
    return NULL;
}
// Query through the same serialized command stream as publication. Save
// its linearization point so the host can recompute the exact expected mask.
static int probe_live(const struct manifest *s,const struct request *q,uint32_t mask[8]){
    struct {uint32_t count,paths;int32_t terms[16];uint64_t tokens[MAXACTIVE];} msg;
    _Static_assert(sizeof msg==72+MAXACTIVE*8,"wire format");
    msg.count=q->frame[0];msg.paths=s->n;
    memcpy(msg.terms,q->frame+1,sizeof msg.terms);
    for(int i=0;i<s->n;i++)msg.tokens[i]=s->v[i].token;
    CHECK(!pthread_mutex_lock(&access_lock));
    int state=applied;
    sendall(directory.tx,&msg,72+s->n*8);
    receive(directory.rx,mask,32);
    CHECK(!pthread_mutex_unlock(&access_lock));
    for(int i=2;i<8;i++)CHECK(!mask[i]);
    return state;
}
static void bundle(int group,int visible,int which,int offset,uint64_t elapsed){
    struct manifest s=pin(visible);
    if(lease && group>=0){
        // reads() took this lock before sampling the commit clock.
        // No writer can assign a token between taking the snapshot
        // and pinning the physical slots. Unknown tokens stay eligible.
        memset(protected_token,0,sizeof protected_token);
        for(int i=0;i<s.n;i++){
            uint64_t v=s.v[i].token;
            unsigned slot=v&255u;CHECK(slot<128);
            if(installed[slot+128]==v+128)v+=128;
            s.v[i].token=v;
            CHECK(!protected_token[v&255u]);
            protected_token[v&255u]=v;
        }
        CHECK(!pthread_mutex_unlock(&access_lock));
        uint64_t pin_ns=stamp()-pin_started;
        printf("L,%d,%"PRIu64"\n",group,pin_ns);
    }
    nfiles=s.n;
    for(int i=0;i<nfiles;i++)files[i]=objects[s.v[i].object].path;
    struct request newest={.id="newest",.family="newest"};
    struct request *q;
    if(which<0){
        struct object *o=objects+s.v[s.n-1].object;
        newest.frame[0]=1;newest.frame[1]=o->movie;
        snprintf(newest.pred,sizeof newest.pred,"movie_id = %d AND user_id = %d",o->movie,o->user);
        q=&newest;
    }else q=req+which;
    for(int seat=0;seat<4;seat++){
        int e=(seat+offset)%4;
        char *za[MAXF+6]={"./zero","--sql",sql,"",""};
        char output[200];
        uint32_t mask[8]={0};
        int prefix=-1;
        uint64_t start=stamp();
        if((e&1)&&q->frame[0])prefix=probe_live(&s,q,mask);
        uint64_t bits=(uint64_t)mask[0]|((uint64_t)mask[1]<<32);
        int selected=render(q,za,mask,bits!=0,false);
        uint64_t ready=stamp();
        if(e>=2){
            struct process p=launch(za);
            close(p.tx);p.tx=-1;
            line(p.rx,output,sizeof output,false);
            finish(p,NULL);
        }else{
            sendall(db.tx,sql,strlen(sql));line(db.rx,output,sizeof output,true);
        }
        uint64_t stop=stamp();
        printf("Q,%d,%"PRIu64",%d,%s,%s,%d,%s,%d,%"PRIu64",%d,%d,%"PRIu64",%"PRIu64",\"%s\"\n",
               group,elapsed,visible,q->id,q->family,seat,names[e],prefix,bits,s.n,selected,
               ready-start,stop-start,output);
    }
    fflush(stdout);
}
static void reads(void){
    // Snapshot sequence depends only on elapsed time, never on writer progress.
    int group=0,round=0,order[MAXQ],first[MAXQ+1];
    seed=98064;
    for(int j=0;j<=nqueries;j++)first[j]=rng()%4;
    for(;;round++){
        for(int i=0;i<nqueries;i++){
            int j=rng()%(i+1);
            if(j!=i)order[i]=order[j];
            order[j]=i;
        }
        for(int i=0;i<nqueries;i++){
            for(int k=0;k<1+(i%4==0);k++){
                uint64_t t=stamp();
                if(t<origin){struct timespec ts={origin/NS,origin%NS};CHECK(!clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&ts,NULL));t=stamp();}
                if(lease){
                    pin_started=t;
                    CHECK(!pthread_mutex_lock(&access_lock));
                    t=stamp();
                }
                if(t>=origin+(uint64_t)seconds*NS){
                    if(lease){
                        memset(protected_token,0,sizeof protected_token);
                        CHECK(!pthread_mutex_unlock(&access_lock));
                    }
                    return;
                }
                int visible=rate?1+(int)((t-origin)*rate/NS):8;
                int which=(i%4==0 && !k)?-1:order[i];
                int offset=which<0?group%4:(first[which]+round)%4;
                bundle(group++,visible,which,offset,t-origin);
            }
        }
    }
}
// Same unmodified inputs and cached segments as a PUT, but re-fold the
// whole active list. Count output bytes without writing a durable catalog.
static void refold(int steps){
    cached=true;
    for(int i=1;i<=steps;i++){
        struct manifest s=pin(i);
        char *args[MAXACTIVE+2]={"./fold"};
        for(int j=0;j<s.n;j++)args[j+1]=objects[s.v[j].object].partial;
        struct rusage stats;
        char buf[65536];size_t total=0;
        uint64_t start=stamp();
        struct process child=launch(args);
        close(child.tx);child.tx=-1;
        for(;;){
            ssize_t got=read(child.rx,buf,sizeof buf);CHECK(got>=0);
            if(!got)break;
            total+=got;
        }
        finish(child,&stats);
        uint64_t stop=stamp();CHECK(total>0);
        struct record r;
        install(event_version(i),i,&r);
        printf("M,%d,%d,%zu,%"PRIu64",%"PRIu64",%"PRIu64",%d\n",i,s.n,total,stop-start,r.stop-r.start,r.stop-r.lock,r.size);
    }
}
int main(int argc,char **argv){
    CHECK(argc==4);signal(SIGPIPE,SIG_IGN);
    inputs();
    if(!strcmp(argv[1],"prepare")){cache_all();return 0;}
    bool capturing=!strcmp(argv[1],"capture");
    bool combining=!strcmp(argv[1],"combine");
    bool verify_combined=!strcmp(argv[1],"combine-check");
    lease=combining||!strcmp(argv[1],"lease");
    decoded=lease||capturing||verify_combined||!strcmp(argv[1],"decoded")||!strcmp(argv[1],"preflight");
    if(decoded){
        char *args[]={"./ingest",NULL};
        decoded_fd=open(capturing?"stream/column":"stream/columns",O_RDONLY|O_CLOEXEC);CHECK(decoded_fd>=0);
        ingest=launch(args);
        if(capturing){
            capture(argv[2],argv[3]);finish(ingest,NULL);close(decoded_fd);return 0;
        }
        if(verify_combined||!strcmp(argv[1],"preflight")){
            combine=verify_combined;
            cache_all();finish(ingest,NULL);close(decoded_fd);return 0;
        }
    }
    rate=atoi(argv[2]);seconds=atoi(argv[3]);
    CHECK(rate>=0 && rate<=100000 && seconds>0 && seconds<=1800 && (int64_t)rate*seconds<=2000000);
    bool merge=!strcmp(argv[1],"merge");
    cached=!strcmp(argv[1],"cached")||merge;
    writer_only=!strcmp(argv[1],"writer")||merge;
    CHECK(decoded||cached||writer_only||!strcmp(argv[1],"live"));
    CHECK(!writer_only || rate);
    CHECK(!combining || rate);
    events=rate*seconds;
    records=calloc(events+1,sizeof *records);CHECK(records);
    char *args[]={"./delta",NULL};
    directory=launch(args);applied=-2;
    if(!writer_only){
        strcpy(threads,"SET threads=4;");
        db=dbstart();
        // In a cold directory every file must still be seen.
        bundle(-4,0,-1,0,0);
        bundle(-3,0,0,1,0);
    }
    int initial=rate?0:8;
    struct manifest boot=pin(initial);
    struct record r;
    uint64_t start=stamp();
    for(int i=0;i<boot.n;i++)install(boot.v[i],initial,&r);
    // Initial state contains pre-existing compacted files, not their parents.
    combine=combining;
    printf("B,%d,%"PRIu64"\n",initial,stamp()-start);
    if(merge)refold(rate);
    else{
        if(!writer_only){
            bundle(-2,initial,0,2,0);
            bundle(-1,initial,-1,3,0);
        }
        origin=stamp()+10000000;
        pthread_t thread;
        if(rate)CHECK(!pthread_create(&thread,NULL,writer,NULL));
        if(!writer_only)reads();
        if(rate)CHECK(!pthread_join(thread,NULL));
        for(int i=1;i<=events;i++){
            struct record *z=records+i;
            printf("U,%d,%"PRIu64",%"PRIu64",%"PRIu64",%"PRIu64",%"PRIu64",%d,%"PRIu64",%"PRIu64",%ld\n",
                   i,scheduled(i)-origin,z->start-origin,z->ready-origin,z->lock-origin,z->stop-origin,
                   z->size,z->user,z->sys,z->rss);
        }
    }
    struct rusage usage;
    if(decoded){
        finish(ingest,&usage);close(decoded_fd);
        printf("I,%"PRIu64",%"PRIu64",%ld\n",micros(usage.ru_utime),micros(usage.ru_stime),usage.ru_maxrss);
    }
    finish(directory,&usage);
    printf("R,%"PRIu64",%"PRIu64",%ld\n",micros(usage.ru_utime),micros(usage.ru_stime),usage.ru_maxrss);
    if(!writer_only)finish(db,NULL);
    free(records);
    return 0;
}
