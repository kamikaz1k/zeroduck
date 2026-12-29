// Benchmark transport only. The unmodified ZeroLang binaries build and
// search all lists. No reference sizes, expected masks or corpus positions.
#define main movie_original
#include "../movielens/runner.c"
#undef main
#include <pthread.h>
#define WORKERS 4
#define BATCH 32
#define SLOTS 256
#define BANKS 16
#define MAX_BYTES (4+4*131072)
static struct process builders[WORKERS],banks[BANKS];
static int live=0,groups;
static uint64_t wanted[BANKS*SLOTS];
static unsigned char *body,*built[BATCH];
static size_t offsets[BATCH+1];
static uint32_t sizes[BATCH];
static void *stream(void *arg){
    int k=(int)(intptr_t)arg;
    struct process p=builders[k];
    for(int j=k;j<groups;j+=WORKERS){
        sendall(p.tx,body+offsets[j],offsets[j+1]-offsets[j]);
        receive(p.rx,&sizes[j],4);
        CHECK(sizes[j]>=4&&sizes[j]<=MAX_BYTES&&sizes[j]%4==0);
        built[j]=malloc(sizes[j]);CHECK(built[j]);
        receive(p.rx,built[j],sizes[j]);
        CHECK(!memcmp(built[j],"ZDK1",4));
    }
    return NULL;
}
static void build(size_t len){
    size_t cur=0,total=0;
    for(int j=0;j<groups;j++){
        uint32_t hdr[2];
        CHECK(cur+8<=len);
        memcpy(hdr,body+cur,8);
        CHECK(hdr[0]&&hdr[0]<=131072&&hdr[1]&&hdr[1]<=1048576);
        offsets[j]=cur;
        cur+=8+hdr[1];
    }
    CHECK(cur==len);
    offsets[groups]=cur;
    pthread_t workers[WORKERS];
    for(int i=0;i<WORKERS;i++)CHECK(!pthread_create(&workers[i],NULL,stream,(void*)(intptr_t)i));
    for(int i=0;i<WORKERS;i++)CHECK(!pthread_join(workers[i],NULL));
    for(int j=0;j<groups;j++)total+=4+sizes[j];
    printf("built %zu\n",total);fflush(stdout);
    for(int j=0;j<groups;j++){
        sendall(1,&sizes[j],4);
        sendall(1,built[j],sizes[j]);
        free(built[j]);
    }
}
static void install(size_t len,int first,uint64_t epoch){
    size_t pos=0;
    CHECK(first>=0&&first<=BANKS*SLOTS-groups&&epoch>0&&epoch<(1ULL<<46));
    for(int i=0;i<groups;i++){
        int j=first+i;
        while(live<=j/SLOTS){
            char *argv[]={"./delta",NULL};
            banks[live++]=launch(argv);
        }
        struct process p=banks[j/SLOTS];
        CHECK(pos+4<=len);
        uint32_t n;memcpy(&n,body+pos,4);pos+=4;
        CHECK(n>=4&&n%4==0&&n<=MAX_BYTES&&pos+n<=len&&!memcmp(body+pos,"ZDK1",4));
        uint64_t token=(epoch<<16)+j;
        CHECK(wanted[j]<token);
        struct {uint32_t op,size;uint64_t version,padding[7];} req={17,n,token,{0}};
        uint64_t reply[4];
        sendall(p.tx,&req,72);sendall(p.tx,body+pos,n);
        receive(p.rx,reply,32);
        CHECK(reply[0]==token&&reply[1]==n/4-1&&!reply[3]);
        wanted[j]=token;pos+=n;
    }
    CHECK(pos==len);
    puts("installed");
}
static void probe(void){
    int32_t key;CHECK(live&&scanf("%d",&key)==1);
    unsigned char masks[BANKS*32];
    for(int k=0;k<live;k++){
        struct {uint32_t count,n;int32_t keys[16];uint64_t version[SLOTS];} req={1,SLOTS,{key},{0}};
        for(int j=0;j<SLOTS;j++)req.version[j]=wanted[k*SLOTS+j]?wanted[k*SLOTS+j]:1;
        sendall(banks[k].tx,&req,sizeof req);
    }
    for(int k=0;k<live;k++)receive(banks[k].rx,masks+k*32,32);
    printf("mask ");
    for(int i=0;i<live*32;i++)printf("%02x",masks[i]);
    putchar('\n');
}
int main(int argc,char **argv){
    CHECK(argc==2);
    signal(SIGPIPE,SIG_IGN);
    bool writer=!strcmp(argv[1],"build");
    CHECK(writer||!strcmp(argv[1],"read"));
    if(writer)for(int k=0;k<WORKERS;k++){
        char *a[]={"./ingest-snappy",NULL};builders[k]=launch(a);
    }
    puts("ready");fflush(stdout);
    char op;
    while(scanf(" %c",&op)==1&&op!='X'){
        if(op=='R'){CHECK(!writer);probe();fflush(stdout);continue;}
        unsigned attempt,id;int first;uint64_t epoch;
        CHECK((op=='B'&&writer)||(op=='I'&&!writer));
        CHECK(scanf("%u %u %d %d %" SCNu64,&attempt,&id,&groups,&first,&epoch)==5);
        CHECK(attempt&&id<100000&&groups>0&&groups<=BATCH);
        char path[128];
        snprintf(path,sizeof path,"/inputs/census/project/q%u/%u.bin",attempt,id);
        int fd=open(path,O_RDONLY|O_CLOEXEC);CHECK(fd>=0);
        off_t n=lseek(fd,0,SEEK_END);CHECK(n>0&&n<=BATCH*(1048576+8));
        CHECK(!lseek(fd,0,SEEK_SET));
        body=malloc((size_t)n);CHECK(body);receive(fd,body,(size_t)n);close(fd);
        if(writer)build((size_t)n);else install((size_t)n,first,epoch);
        free(body);fflush(stdout);
    }
    if(writer)for(int k=0;k<WORKERS;k++)finish(builders[k],NULL);
    for(int j=0;j<live;j++)finish(banks[j],NULL);
    return 0;
}
