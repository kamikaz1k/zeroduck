// Benchmark only. Separate reads, writes and mixed streams at several sizes.
#include <stdio.h>
#include <stdint.h>
#include <time.h>
#include <stdlib.h>
#include <string.h>
#include <arm_neon.h>
#include <sys/resource.h>
#include <sys/auxv.h>
#include <unistd.h>
typedef uint64x2_t V;
static volatile uint64_t guard;
#define NOINLINE __attribute__((noinline,noclone))
static NOINLINE void stream(V *restrict b, const V *restrict a, size_t n,int kind) {
    V x={1,2},y={3,4},z={5,6},w={7,8};
    if(kind==0){
        for(size_t i=0;i<n;i+=4){x+=a[i];y+=a[i+1];z+=a[i+2];w+=a[i+3];}
        guard+=vaddvq_u64(x+y+z+w);
    }else if(kind==1){
        for(size_t i=0;i<n;i+=4){b[i]=x;b[i+1]=y;b[i+2]=z;b[i+3]=w;}
    }else if(kind==2){
        for(size_t i=0;i<n;i+=4){b[i]=a[i]+x;b[i+1]=a[i+1]+x;b[i+2]=a[i+2]+x;b[i+3]=a[i+3]+x;}
    }else if(kind==3)memcpy(b,a,n*16);
    else memset(b,0,n*16);
}
static long now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000L+t.tv_nsec;}
int main(void) {
    const size_t max=128UL<<20;
    V *a=aligned_alloc(4096,max),*b=aligned_alloc(4096,max);
    if(!a||!b)return 2;
    memset(a,3,max);memset(b,4,max);
    const size_t sizes[]={16384,524288,8388608,134217728};
    const char *names[]={"read","write","mix","memcpy","memset"};
    printf("size,test,round,bytes,ns,cpu_ns,minflt\n");
    for(int r=0;r<6;r++) for(int j=0;j<4;j++) {
        size_t bytes=sizes[j];
        size_t count=(256UL<<20)/bytes;
        for(int k=0;k<5;k++){
            int kind=(r+k)%5;
            struct rusage u,v;
            getrusage(RUSAGE_SELF,&u);
            long c=clock(),t=now();
            for(size_t i=0;i<count;i++)stream(b,a,bytes/16,kind);
            t=now()-t;c=clock()-c;
            getrusage(RUSAGE_SELF,&v);
            guard+=b[j][0];
            printf("%zu,%s,%d,%zu,%ld,%ld,%ld\n",bytes,names[kind],r,bytes*count,t,c*(1000000000L/CLOCKS_PER_SEC),v.ru_minflt-u.ru_minflt);
        }
    }
    return 0;
}
