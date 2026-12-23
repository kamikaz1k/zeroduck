// Standalone guest diagnostics. No Parquet parsing and no query-engine code.
#define _GNU_SOURCE
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/mman.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <pthread.h>
#include <sched.h>
#include <string.h>
#include <time.h>
#include <stdatomic.h>

#define MB (1UL<<20)
#define CHECK(x) do {if (!(x)) {perror(#x); exit(1);}} while(0)
static volatile uint64_t guard;
static long stamp(clockid_t id) {
    struct timespec t; CHECK(!clock_gettime(id,&t)); return t.tv_sec*1000000000L+t.tv_nsec;
}
static long us(struct timeval t){return 1000000L*t.tv_sec+t.tv_usec;}
static struct rusage before;
static long start;
static int rep;
static void begin(void) {
    CHECK(!getrusage(RUSAGE_SELF,&before)); start=stamp(CLOCK_MONOTONIC);
}
static void finish(const char *name,int workers,long ops,long extra) {
    long ns=stamp(CLOCK_MONOTONIC)-start;
    struct rusage r; CHECK(!getrusage(RUSAGE_SELF,&r));
    printf("%s,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld\n",name,workers,rep,ops,ns,
        us(r.ru_utime)-us(before.ru_utime),us(r.ru_stime)-us(before.ru_stime),
        r.ru_minflt-before.ru_minflt,r.ru_majflt-before.ru_majflt,
        r.ru_nvcsw-before.ru_nvcsw,r.ru_nivcsw-before.ru_nivcsw,extra);
    fflush(stdout);
}
static unsigned char *buf(size_t n) {
    void *p=mmap(NULL,n,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS,-1,0);
    CHECK(p!=MAP_FAILED);return p;
}
static void touch(volatile unsigned char *p,size_t n) {
    for(size_t j=0;j<n;j+=4096) p[j]=27;
}
static uint32_t *cycle(size_t n) {
    // Uniform insertion creates a single shuffled pointer cycle.
    uint32_t *p=(uint32_t*)buf(4*n),r=98745;
    p[0]=0;
    for(size_t i=1;i<n;i++) {
        r=r*1664525+1013904223;
        size_t a=((uint64_t)r*i)>>32;
        p[i]=p[a];p[a]=i;
    }
    return p;
}
static void latency(const char *name,const uint32_t *p,int n) {
    uint32_t index=0; begin();
    for(int i=0;i<n;i++)index=p[index];
    guard+=index;finish(name,1,n,0);
}
static void memory(void) {
    size_t n=128*MB;
    unsigned char *a=buf(n),*b=buf(n);
    memset(a,0x45,n);memset(b,0x99,n);
    uint32_t *small=cycle(4096),*big=cycle(16*MB);
    for(rep=0;rep<=5;rep++) {
        begin(); for(int i=0;i<6;i++){memcpy(b,a,n);guard+=b[i];}
        finish("copy",1,6*n,0);
        latency("dependent16K",small,20000000);
        latency("dependent64M",big,2000000);
        begin();for(int i=0;i<64;i++)touch(a,n);finish("reuse",1,n/4096*64,0);
        begin();
        for(int i=0;i<4;i++){unsigned char *p=buf(n);touch(p,n);CHECK(!munmap(p,n));}
        finish("map-touch-unmap",1,4*n,0);
        begin();
        for(int i=0;i<4;i++){CHECK(!madvise(b,n,MADV_DONTNEED));touch(b,n);}
        finish("discard-refault",1,4*n,0);
    }
}
static pthread_barrier_t barrier;
struct slot { _Alignas(128) atomic_ulong value; };
static struct slot slots[16];
struct arg { int id,kind,bind; long migrations,ns; uint64_t result; };
static void *run(void *v) {
    struct arg *a=v;
    if(a->bind) {
        cpu_set_t m;CPU_ZERO(&m);CPU_SET(a->id%8,&m);
        CHECK(!pthread_setaffinity_np(pthread_self(),sizeof(m),&m));
    }
    int last=sched_getcpu(); uint64_t x=1823+a->id;
    atomic_ulong *val=&slots[a->kind==2?0:a->id].value;
    pthread_barrier_wait(&barrier);
    long t=stamp(CLOCK_THREAD_CPUTIME_ID);
    for(int part=0;part<128;part++) {
        if(!a->kind) {
            for(int j=0;j<250000;j++){x^=x>>13;x*=UINT64_C(0x9e3779b97f4a7c15);x+=9;}
        } else {
            for(int j=0;j<8192;j++) atomic_fetch_add_explicit(val,1,memory_order_relaxed);
        }
        int c=sched_getcpu(); a->migrations+=(last!=c);last=c;
    }
    a->ns=stamp(CLOCK_THREAD_CPUTIME_ID)-t;a->result=x;
    return NULL;
}
static void parallel(int n,int kind,int bind){
    struct arg a[16]={0};pthread_t p[16];
    CHECK(!pthread_barrier_init(&barrier,NULL,n+1));
    for(int i=0;i<n;i++){
        a[i].id=i;a[i].kind=kind;a[i].bind=bind;
        CHECK(!pthread_create(p+i,NULL,run,a+i));
    }
    begin();pthread_barrier_wait(&barrier);
    long migrations=0;
    for(int i=0;i<n;i++){
        CHECK(!pthread_join(p[i],NULL));guard+=a[i].result;migrations+=a[i].migrations;
    }
    finish(kind==0?(bind?"cpu-pinned":"cpu"):kind==1?"atomic-private":"atomic-shared",
           n,(kind?1048576L:32000000L)*n,migrations);
    pthread_barrier_destroy(&barrier);
}
static void workers(void){
    for(rep=0;rep<=5;rep++) {
        parallel(1,0,0);parallel(4,0,0);parallel(8,0,rep%2);parallel(8,0,1-rep%2);
        parallel(16,0,0);parallel(8,1,0);parallel(8,2,0);
    }
}
static long checksum(const unsigned char *p,size_t bytes) {
    long s=0; for(size_t i=0;i<bytes;i+=4096)s+=p[i];return s;
}
static void fileio(const char *filename) {
    int fd=open(filename,O_RDONLY);CHECK(fd>=0);struct stat st;CHECK(!fstat(fd,&st));
    size_t n=st.st_size;unsigned char *b=buf(1024*1024);memset(b,7,MB);
    long expected=-1;
    for(rep=0;rep<=5;rep++) {
        for(int i=0;i<3;i++){
            int mode=(i+rep)%3;long sum=0;begin();
            if(mode==0){
                const unsigned char *p=mmap(NULL,n,PROT_READ,MAP_PRIVATE,fd,0);
                CHECK(p!=MAP_FAILED);
                sum=checksum(p,n);CHECK(!munmap((void*)p,n));
            }else {
                size_t block=mode==1?MB:16384;
                for(size_t pos=0;pos<n;pos+=block){
                    size_t size=n-pos<block?n-pos:block;CHECK(pread(fd,b,size,pos)==(ssize_t)size);
                    sum+=checksum(b,size);
                }
            }
            finish(mode==0?"mmap":mode==1?"pread1M":"pread16K",1,n,sum);
            if(expected<0)expected=sum;
            CHECK(sum==expected);
        }
    }
    close(fd);
}
int main(int argc,char **argv){
    if(argc<2)return 2;
    puts("case,workers,round,units,ns,user_us,sys_us,minflt,majflt,voluntary,involuntary,extra");
    if(!strcmp(argv[1],"cpu"))workers();
    else if(!strcmp(argv[1],"memory"))memory();
    else if(!strcmp(argv[1],"io") && argc==3)fileio(argv[2]);
    else return 2;
    return 0;
}
