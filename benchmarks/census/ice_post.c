// Transport for the unmodified ZeroLang fold and probe binaries. A slot
// owns a single immutable ZDI1 page. All keys and mask searches stay in
// the ZeroLang programs. One serial command stream, no remote credentials.
#define main unused_movie_main
#include "../movielens/runner.c"
#undef main
#include <sys/mman.h>
#define MAX_PAIRS (1U<<22)
#define PAGE_LIMIT (256U<<10)
#define NPROBES 256
static struct process probes[NPROBES];
static int active[NPROBES];
static void drop(unsigned slot){
    CHECK(slot<NPROBES);
    if(active[slot]){finish(probes[slot],NULL);active[slot]=0;}
}
static void file_write(int fd,const void *src,size_t n){
    sendall(fd,src,n);
    CHECK(lseek(fd,0,SEEK_SET)==0);
}
static void load(unsigned slot,unsigned length){
    CHECK(slot<NPROBES&&!active[slot]&&length>=16&&length<=PAGE_LIMIT);
    unsigned char *b=malloc(length);CHECK(b);
    receive(0,b,length);
    int fd=memfd_create("postings",0);CHECK(fd>=0);
    file_write(fd,b,length);free(b);
    char path[64];snprintf(path,sizeof path,"/proc/self/fd/%d",fd);
    char *args[]={"./probe",path,NULL};
    probes[slot]=launch(args);
    close(fd);
    // A fully read zero-term request confirms the mmap and header.
    unsigned char zero[68]={0},mask[32];
    sendall(probes[slot].tx,zero,68);receive(probes[slot].rx,mask,32);
    CHECK(!memcmp(mask,zero,32));
    active[slot]=1;
}
static void find_keys(int key,unsigned n){
    CHECK(n>0&&n<=NPROBES);
    int32_t frame[17]={1,key};unsigned slots[NPROBES];bool sent[NPROBES]={0};
    for(unsigned i=0;i<n;i++){
        CHECK(scanf("%u",slots+i)==1);
        unsigned s=slots[i];
        CHECK(s<NPROBES&&active[s]&&!sent[s]);sent[s]=true;
        sendall(probes[s].tx,frame,sizeof frame);
    }
    printf("hits");
    for(unsigned i=0;i<n;i++){
        unsigned char mask[32];receive(probes[slots[i]].rx,mask,sizeof mask);
        putchar(' ');
        for(int j=0;j<32;j++)printf("%02x",mask[j]);
    }
    putchar('\n');
}
static void fold(unsigned attempt,unsigned serial,unsigned groups){
    CHECK(attempt&&serial&&groups&&groups<=256);
    char name[160];
    snprintf(name,sizeof name,"/inputs/census/project/q%u/%u.bin",attempt,serial);
    int in=open(name,O_RDONLY|O_CLOEXEC);
    CHECK(in>=0);
    int fd[256];char paths[256][48];char *args[258]={"./fold"};
    uint32_t pairs=0;unsigned char buf[4+4*131072];
    for(unsigned i=0;i<groups;i++){
        uint32_t n;receive(in,&n,4);
        CHECK(n>=4&&n<=sizeof buf&&!(n%4));
        pairs+=n/4-1;CHECK(pairs<=MAX_PAIRS);
        receive(in,buf,n);CHECK(!memcmp(buf,"ZDK1",4));
        fd[i]=memfd_create("lists",0);CHECK(fd[i]>=0);
        file_write(fd[i],buf,n);
        snprintf(paths[i],sizeof paths[i],"/proc/self/fd/%d",fd[i]);
        args[i+1]=paths[i];
    }
    CHECK(read(in,buf,1)==0);close(in);
    struct process child=launch(args);
    for(unsigned i=0;i<groups;i++)close(fd[i]);
    uint32_t hdr[4];receive(child.rx,hdr,16);
    CHECK(!memcmp(hdr,"ZDI1",4)&&hdr[1]==groups&&hdr[2]==4+4*((groups+31)/32)&&hdr[3]<=pairs);
    size_t rem=(size_t)hdr[2]*hdr[3];
    printf("folded %zu\n",16+rem);fflush(stdout);
    sendall(1,hdr,16);
    while(rem){
        size_t n=rem>sizeof buf?sizeof buf:rem;
        receive(child.rx,buf,n);sendall(1,buf,n);rem-=n;
    }
    finish(child,NULL);
}
int main(void){
    signal(SIGPIPE,SIG_IGN);
    setvbuf(stdin,NULL,_IONBF,0);
    puts("ready");fflush(stdout);
    char cmd;
    while(scanf(" %c",&cmd)==1&&cmd!='X'){
        unsigned a,b,c;int key;
        switch(cmd){
        case 'F':CHECK(scanf("%u%u%u",&a,&b,&c)==3);fold(a,b,c);break;
        case 'P':CHECK(scanf("%u%u",&a,&b)==2&&getchar()=='\n');load(a,b);puts("loaded");break;
        case 'D':CHECK(scanf("%u",&a)==1);drop(a);puts("dropped");break;
        case 'R':CHECK(scanf("%d%u",&key,&a)==2);find_keys(key,a);break;
        default:CHECK(0);
        }
        fflush(stdout);
    }
    for(int i=0;i<NPROBES;i++)drop(i);
    return 0;
}
