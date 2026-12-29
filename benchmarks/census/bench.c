// Test transport for the existing ZeroLang writer, index, and SQL images.
// The guest cannot access R2. The host handles versioned storage and checks.
#define main movie_benchmark
#include "../movielens/runner.c"
#undef main
#include <pthread.h>
#include <stdatomic.h>

#define ROOT "/inputs/census"
#define STORE "/store/parquet/census"
#define SLOTS 256
#define SHARDS 64
#define LIMIT (SLOTS*SHARDS)
#define MAX_RECORD (4+4*131072)
#define MAX_FRAME (8+4*1048576)
#define NS 1000000000ULL
struct shard {
    struct process p;
    pthread_mutex_t lock;
};
static struct shard bank[SHARDS];
static struct process db;
struct part { uint32_t rows,bytes; uint64_t input,offset; };
static struct part parts[LIMIT];
static int groups,shards;
static uint64_t frames_size,index_size;

static void metadata(void){
    FILE *f=fopen(getenv("CENSUS_DICTIONARY")?ROOT "/dict-sizes":ROOT "/sizes","r");
    CHECK(f && fscanf(f,"%d %d",&groups,&nfiles)==2);
    CHECK(groups>0&&groups<=LIMIT&&nfiles>0&&nfiles<=MAXF);
    for(int j=0;j<groups;j++){
        struct part *p=&parts[j];
        CHECK(fscanf(f,"%u %u",&p->rows,&p->bytes)==2);
        CHECK(p->rows>0&&p->rows<=1048576&&p->bytes>=4&&p->bytes<=MAX_RECORD&&p->bytes%4==0);
        p->input=frames_size;p->offset=index_size;
        frames_size+=8+4*p->rows;
        index_size+=4+p->bytes;
    }
    fclose(f);
    shards=(groups+SLOTS-1)/SLOTS;
    for(int j=0;j<shards;j++){
        char *args[]={"./delta",NULL};
        bank[j].p=launch(args);
        CHECK(!pthread_mutex_init(&bank[j].lock,NULL));
    }
}
static void put(int j,uint64_t generation,unsigned char *raw){
    struct shard *owner=&bank[j/SLOTS];
    struct process p=owner->p;
    uint32_t n=parts[j].bytes;
    struct {uint32_t op,size;uint64_t version,padding[7];} req={17,n,(generation<<16)+j,{0}};
    _Static_assert(sizeof req==72,"frame header");
    uint64_t reply[4];
    CHECK(!memcmp(raw,"ZDK1",4));
    CHECK(!pthread_mutex_lock(&owner->lock));
    sendall(p.tx,&req,sizeof req);sendall(p.tx,raw,n);
    receive(p.rx,reply,sizeof reply);
    CHECK(!pthread_mutex_unlock(&owner->lock));
    CHECK(reply[0]==req.version&&reply[1]==n/4-1&&reply[3]==0);
}
static void load(int fd,void *out,size_t n,uint64_t offset){
    while(n){
        ssize_t k=pread(fd,out,n,(off_t)offset);
        CHECK(k>0);
        out=(char*)out+k;offset+=k;n-=k;
    }
}

struct timing { uint64_t start,read,made,installed,done; };
static struct timing *logrows;
static int in_fd,out_fd,workers,rate,rounds,begin;
static uint64_t origin,period;
static unsigned char *resident;
static unsigned char *reference;
static struct process enc[8];
static atomic_int completed;
static void *worker(void *arg){
    int id=(int)(intptr_t)arg;
    struct process p=enc[id];
    unsigned char *frame=malloc(MAX_FRAME),*segment=malloc(MAX_RECORD+4);
    CHECK(frame&&segment);
    for(int pass=0;pass<rounds;pass++){
        for(int j=begin+id;j<groups;j+=workers){
            struct part *part=&parts[j];
            int step=pass*(groups-begin)+j-begin;
            struct timing *t=&logrows[step];
            uint64_t due=origin+(rate?step*NS/rate:pass*period);
            if(due>stamp()){
                struct timespec z={(time_t)(due/NS),(long)(due%NS)};
                int status;
                do status=clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&z,NULL);
                while(status==EINTR);
                CHECK(!status);
            }
            t->start=stamp();
            size_t bytes=8+4*part->rows;
            const unsigned char *src=frame;
            if(resident)src=resident+(part->input-parts[begin].input);
            else load(in_fd,frame,bytes,part->input);
            CHECK(((const uint32_t*)src)[0]==part->rows && !((const uint32_t*)src)[1]);
            t->read=stamp();
            sendall(p.tx,src,bytes);
            receive(p.rx,segment,4);
            CHECK(*(uint32_t*)segment==part->bytes);
            receive(p.rx,segment+4,part->bytes);
            t->made=stamp();
            put(j,pass+1,segment+4);
            t->installed=stamp();
            if(reference)CHECK(!memcmp(reference+part->offset,segment,4+part->bytes));
            // Each frame owns its range. Record true output for independent verification.
            CHECK(pwrite(out_fd,segment,4+part->bytes,(off_t)part->offset)==4+part->bytes);
            t->done=stamp();
            int count=atomic_fetch_add(&completed,1)+1;
            if(count%1024==0)fprintf(stderr,"verified writer response %d/%d\n",count,(groups-begin)*rounds);
        }
    }
    free(frame);free(segment);return NULL;
}
static void benchmark(char **argv){
    workers=atoi(argv[2]);rate=atoi(argv[3]);rounds=atoi(argv[4]);begin=atoi(argv[5]);
    CHECK(workers>=1&&workers<=8&&rate>=0&&rate<=100000&&rounds>=1&&rounds<=64);
    CHECK(begin>=0&&begin<groups);
    if(getenv("CENSUS_PERIOD_MS")){
        int ms=atoi(getenv("CENSUS_PERIOD_MS"));
        CHECK(!rate&&ms>0&&ms<=3600000);
        period=ms*1000000ULL;
    }
    in_fd=open(getenv("CENSUS_CACHE")?getenv("CENSUS_CACHE"):ROOT "/frames",O_RDONLY|O_CLOEXEC);
    out_fd=open(STORE "/writing",O_RDWR|O_CREAT|O_TRUNC|O_CLOEXEC,0600);
    CHECK(in_fd>=0&&out_fd>=0&&lseek(in_fd,0,SEEK_END)==(off_t)frames_size);
    CHECK(!ftruncate(out_fd,index_size));
    if(getenv("WARM_INPUT")){
        size_t len=frames_size-parts[begin].input;
        CHECK(len<=(2ULL<<30));
        resident=malloc(len);
        CHECK(resident);
        uint64_t start=stamp();
        load(in_fd,resident,len,parts[begin].input);
        fprintf(stderr,"preloaded %zu bytes in %" PRIu64 " ns\n",len,stamp()-start);
    }
    if(rounds>1){
        int verify=open(STORE "/vectors",O_RDONLY|O_CLOEXEC);
        CHECK(verify>=0);
        reference=malloc(index_size);
        CHECK(reference);
        load(verify,reference,index_size,0);
        close(verify);
    }
    int count=(groups-begin)*rounds;
    logrows=calloc(count,sizeof *logrows);
    CHECK(logrows);
    pthread_t clients[8];
    for(int j=0;j<workers;j++){
        char *args[]={"./ingest",NULL};
        enc[j]=launch(args);
    }
    origin=stamp()+50000000;
    for(int j=0;j<workers;j++)CHECK(!pthread_create(&clients[j],NULL,worker,(void*)(intptr_t)j));
    for(int j=0;j<workers;j++)CHECK(!pthread_join(clients[j],NULL));
    CHECK(atomic_load(&completed)==count);
    uint64_t start=stamp();CHECK(!fsync(out_fd));
    fprintf(stderr,"final fsync ns %" PRIu64 "\n",stamp()-start);
    close(in_fd);close(out_fd);
    for(int j=0;j<workers;j++)finish(enc[j],NULL);
    for(int i=0;i<count;i++){
        struct timing t=logrows[i];
        printf("%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 ",%" PRIu64 "\n",
            t.start-origin,t.read-origin,t.made-origin,t.installed-origin,t.done-origin);
    }
    free(resident);free(reference);free(logrows);
}

static uint64_t generation,requested[LIMIT];
#include "pipe.h"
static int vector_fd;
static void replace_range(void){
    int first,end;
    CHECK(generation&&scanf("%d %d",&first,&end)==2&&first>=0&&first<end&&end<=groups);
    CHECK(++generation<(1ULL<<46));
    // Keep unchanged entries in their previous immutable generation. The
    // old vectors remain present, but they no longer match these tokens.
    for(int j=first;j<end;j++)requested[j]=generation;
    puts("changed");
}
static void pin(void){
    char bits[LIMIT+1];
    CHECK(scanf("%16384s",bits)==1&&strlen(bits)==(size_t)groups);
    CHECK(++generation<(1ULL<<46));
    unsigned char frame[MAX_RECORD+4];
    for(int j=0;j<groups;j++){
        requested[j]=generation;
        CHECK(bits[j]=='0'||bits[j]=='1');
        if(bits[j]=='0')continue;
        load(vector_fd,frame,4+parts[j].bytes,parts[j].offset);
        uint32_t n=0;memcpy(&n,frame,4);CHECK(n==parts[j].bytes);
        put(j,generation,frame+4);
    }
    puts("pinned");
}
static void probe(void){
    int key;CHECK(generation&&scanf("%d",&key)==1);
    unsigned char bits[LIMIT/8]={0};
    uint64_t start=stamp();
    for(int s=0;s<shards;s++){
        int n=groups-SLOTS*s;if(n>SLOTS)n=SLOTS;
        struct {uint32_t count,n;int32_t keys[16];uint64_t version[SLOTS];} req={1,n,{key},{0}};
        for(int k=0;k<n;k++)req.version[k]=(requested[s*SLOTS+k]<<16)+s*SLOTS+k;
        sendall(bank[s].p.tx,&req,72+n*8);
    }
    for(int s=0;s<shards;s++)receive(bank[s].p.rx,bits+s*32,32);
    printf("mask %" PRIu64 " ",stamp()-start);
    for(int j=0;j<shards*32;j++)printf("%02x",bits[j]);
    putchar('\n');
}
static void runsql(void){
    int key;
    char engine,where,chosen[MAXF+1];
    CHECK(scanf(" %c %c %d %256s",&engine,&where,&key,chosen)==4);
    CHECK((engine=='Z'||engine=='D') && (where=='L'||where=='R'||where=='V') && strlen(chosen)==(size_t)nfiles);
    char paths[MAXF][160],*argv[MAXF+6]={"./zero","--sql",sql,"",""};
    char remote[100];
    if(where=='R'){
        unsigned int attempt;
        CHECK(scanf("%u",&attempt)==1 && attempt>0);
        snprintf(remote,sizeof remote,ROOT "/project/q%u",attempt);
    }
    const char *path=where=='R'?remote:where=='V'?STORE "/data":ROOT "/data";
    char answer[160];
    uint64_t start=stamp();
    int n=0;
    int at=snprintf(sql,sizeof sql,"SELECT count(*),sum(value_count) FROM %s",engine=='Z'?"t":"read_parquet([");
    for(int j=0;j<nfiles;j++){
        CHECK(chosen[j]=='1'||chosen[j]=='0');
        if(chosen[j]=='0')continue;
        snprintf(paths[n],sizeof paths[n],"%s/%04d.parquet",path,j);
        if(engine=='Z')argv[5+n]=paths[n];
        else{
            CHECK(at>0&&at<LEN-512);
            at+=snprintf(sql+at,LEN-at,"%s'%s'",n?",":"",paths[n]);
        }
        n++;
    }
    CHECK(n&&at>0&&at<LEN-512);
    at+=snprintf(sql+at,LEN-at,"%s WHERE feature_id = %d;\n",engine=='Z'?"":"])",key);
    if(engine=='Z'){
        argv[5+n]=NULL;
        struct process z=launch(argv);
        close(z.tx);z.tx=-1;
        line(z.rx,answer,sizeof answer,false);
        finish(z,NULL);
    }else{
        sendall(db.tx,sql,(size_t)at);
        line(db.rx,answer,sizeof answer,true);
    }
    printf("answer %" PRIu64 " %s\n",stamp()-start,answer);
}
static void server(const char *source){
    int remote=!strcmp(source,"remote");
    if(!remote){
        CHECK(!strcmp(source,"local")||!strcmp(source,"restored"));
        vector_fd=open(!strcmp(source,"local")?STORE "/vectors":ROOT "/restored",O_RDONLY|O_CLOEXEC);
        CHECK(vector_fd>=0&&lseek(vector_fd,0,SEEK_END)==(off_t)index_size);
    }
    strcpy(threads,"SET threads=4;");
    db=dbstart();
    printf("ready %d %d\n",groups,nfiles);fflush(stdout);
    char command;
    while(scanf(" %c",&command)==1){
        CHECK(!remote||command=='Q'||command=='X');
        if(command=='O'||command=='S')begin_stream(command=='S');
        else if(command=='B')stream_file();
        else if(command=='E')replace_range();
        else if(command=='P')pin();
        else if(command=='R')probe();
        else if(command=='Q')runsql();
        else {CHECK(command=='X');break;}
        fflush(stdout);
    }
    if(!remote){close_stream();close(vector_fd);}
    finish(db,NULL);
}

int main(int argc,char **argv){
    signal(SIGPIPE,SIG_IGN);
    metadata();
    if(argc==6&&!strcmp(argv[1],"writer"))benchmark(argv);
    else {CHECK(argc==3&&!strcmp(argv[1],"serve"));server(argv[2]);}
    for(int s=0;s<shards;s++)finish(bank[s].p,NULL);
    return 0;
}
