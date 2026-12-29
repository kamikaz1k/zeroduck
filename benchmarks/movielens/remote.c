// Single-client test transport. The guest has no network. A host client
// requests routing, downloads the ranges and then asks the engine for SQL.
// Keys and SQL results never enter the published timing data.
#define main original_trial
#include "runner.c"
#undef main

enum { MAX_UNITS=64, MAX_OBJECTS=572, MAX_VECTOR=4+4*131072 };
static unsigned char *vectors[MAX_OBJECTS];
static uint32_t lengths[MAX_OBJECTS];
static uint64_t generation;
static int units,objects;
static struct process idx,db;
static const char *key_col,*measure,*directory;
static unsigned char *frames[MAX_UNITS],result[MAX_VECTOR];
static uint32_t sizes[MAX_UNITS];
static struct process builder;

static void read_vectors(void){
    // Built once by the same ZeroLang decoded-column image, offline.
    char path[160];
    CHECK(snprintf(path,sizeof path,"%s/vectors",directory)<(int)sizeof path);
    FILE *in=fopen(path,"rb");
    CHECK(in);
    for(;;){
        uint32_t n=0;size_t got=fread(&n,1,sizeof n,in);
        if(!got)break;
        CHECK(got==4 && n>=4 && n<=MAX_VECTOR && !(n&3) && objects<MAX_OBJECTS);
        vectors[objects]=malloc(n);
        CHECK(vectors[objects] && fread(vectors[objects],1,n,in)==n);
        CHECK(!memcmp(vectors[objects],"ZDK1",4));
        lengths[objects++]=n;
    }
    CHECK(feof(in)&&!ferror(in)&&objects);
    fclose(in);
}
static void put(int slot,const void *data,uint32_t bytes){
    struct {uint32_t op,bytes;uint64_t token,reserved[7];} header={
        17,bytes,generation*256+slot,{0}};
    _Static_assert(sizeof header==72,"delta header");
    uint64_t reply[4];
    sendall(idx.tx,&header,sizeof header);
    sendall(idx.tx,data,bytes);
    receive(idx.rx,reply,sizeof reply);
    CHECK(reply[0]==header.token&&reply[1]==bytes/4-1&&!reply[3]);
}
static void pin_objects(void){
    uint64_t known;
    CHECK(scanf("%d %" SCNu64,&units,&known)==2 && units>0 && units<=MAX_UNITS);
    CHECK(units==64||!(known>>units));
    CHECK(++generation < (1ULL<<55));
    for(int j=0;j<units;j++){
        int src;
        CHECK(scanf("%d",&src)==1 && src>=0 && src<objects);
        // Leave old versions in the other slots. An absent or older
        // version must be included by the actual ZeroLang lookup.
        if(!(known&(1ULL<<j)))continue;
        put(j,vectors[src],lengths[src]);
    }
    puts("pinned");
}
static void preload(void){
    CHECK(objects>0 && objects<=MAX_UNITS && !builder.pid);
    char path[160];
    CHECK(snprintf(path,sizeof path,"%s/frames",directory)<(int)sizeof path);
    FILE *in=fopen(path,"rb");
    CHECK(in);
    for(int i=0;i<objects;i++){
        uint32_t header[2];
        CHECK(fread(header,4,2,in)==2 && header[0]<=1048576 && !header[1]);
        sizes[i]=header[0]*4+8;
        frames[i]=malloc(sizes[i]);
        CHECK(frames[i]);
        memcpy(frames[i],header,8);
        CHECK(fread(frames[i]+8,4,header[0],in)==header[0]);
    }
    CHECK(fgetc(in)==EOF && !ferror(in));
    fclose(in);
    char *args[]={"./ingest",NULL};
    builder=launch(args);
    puts("loaded");
}
static void refresh_group(void){
    char mode;
    int j;
    CHECK(builder.pid && units==objects && scanf(" %c %d",&mode,&j)==2 && j>=0 && j<units);
    uint32_t size=0;
    uint64_t start=stamp();
    if(mode=='W'||mode=='E'){
        sendall(builder.tx,frames[j],sizes[j]);
        receive(builder.rx,&size,4);
        CHECK(size==lengths[j]);
        receive(builder.rx,result,size);
    }else{
        CHECK(mode=='P');
        char path[160];
        CHECK(snprintf(path,sizeof path,"%s/group%d.parquet",directory,j)<(int)sizeof path);
        char query[128];
        int n=snprintf(query,sizeof query,"SELECT %s,count(*) FROM t GROUP BY %s;",key_col,key_col);
        CHECK(n>0 && n<(int)sizeof query);
        char *args[]={"./keybuild","--sql",query,"","",path,NULL};
        struct process child=launch(args);
        close(child.tx);child.tx=-1;
        size=lengths[j];
        receive(child.rx,result,size);
        char extra;
        CHECK(read(child.rx,&extra,1)==0);
        finish(child,NULL);
    }
    uint64_t made=stamp();
    CHECK(!memcmp(result,vectors[j],size));
    put(j,result,size);
    printf("indexed %" PRIu64 " %" PRIu64 " %u\n",made-start,stamp()-made,size);
    if(mode=='E')CHECK(fwrite(result,1,size,stdout)==size);
}
static void probe_key(void){
    int32_t key;
    CHECK(units && scanf("%" SCNd32,&key)==1);
    struct {uint32_t count,n;int32_t keys[16];uint64_t versions[MAX_UNITS];} q={1,(uint32_t)units,{key},{0}};
    for(int j=0;j<units;j++)q.versions[j]=generation*256+j;
    uint64_t bits[4];
    uint64_t start=stamp();
    sendall(idx.tx,&q,72+8*units);
    receive(idx.rx,bits,sizeof bits);
    uint64_t elapsed=stamp()-start;
    CHECK(!bits[1]&&!bits[2]&&!bits[3]&&(units==64||!(bits[0]>>units)));
    printf("mask %" PRIu64 " %" PRIu64 "\n",bits[0],elapsed);
}
static void execute(char engine){
    int32_t key;
    int attempt,n;
    CHECK(scanf("%" SCNd32 " %d %d",&key,&attempt,&n)==3 && attempt>0 && n>0 && n<=MAX_UNITS);
    char paths[MAX_UNITS][160],*argv[MAX_UNITS+6]={"./zero","--sql",sql,"",""};
    char answer[200];
    uint64_t start=stamp();
    int at=snprintf(sql,sizeof sql,"SELECT count(*),sum(%s) FROM %s",measure,engine=='Z'?"t":"read_parquet([");
    for(int j=0;j<n;j++){
        int len=snprintf(paths[j],sizeof paths[j],"%s/q%d-%d.parquet",directory,attempt,j);
        CHECK(len>0&&len<(int)sizeof paths[j]);
        if(engine=='Z')argv[5+j]=paths[j];
        else{
            CHECK(at>0&&at<LEN-512);
            at+=snprintf(sql+at,LEN-at,"%s'%s'",j?",":"",paths[j]);
        }
    }
    CHECK(at>0&&at<LEN-512);
    at+=snprintf(sql+at,LEN-at,"%s WHERE %s = %" PRId32 ";\n",engine=='Z'?"":"])",key_col,key);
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
int main(int argc,char **argv){
    CHECK(argc==3);
    directory=argv[1];
    if(!strcmp(argv[2],"orders")){
        key_col="o_custkey";measure="o_orderkey";
    }else{
        CHECK(!strcmp(argv[2],"movie"));
        key_col="movie_id";measure="rating_x2";
    }
    signal(SIGPIPE,SIG_IGN);
    read_vectors();
    strcpy(threads,"SET threads=4;");
    db=dbstart();
    char *args[]={"./delta",NULL};
    idx=launch(args);
    printf("ready %d\n",objects);fflush(stdout);
    char command;
    while(scanf(" %c",&command)==1){
        if(command=='P')pin_objects();
        else if(command=='L')preload();
        else if(command=='U')refresh_group();
        else if(command=='R')probe_key();
        else if(command=='D'||command=='Z')execute(command);
        else {CHECK(command=='X');break;}
        fflush(stdout);
    }
    finish(idx,NULL);finish(db,NULL);
    if(builder.pid)finish(builder,NULL);
    for(int j=0;j<MAX_UNITS;j++)free(frames[j]);
    for(int j=0;j<objects;j++)free(vectors[j]);
    return 0;
}
