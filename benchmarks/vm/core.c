// Read independent cache-resident streams through different Linux AArch64 load instructions.
// External measurement only. No input files or engine linkage.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sched.h>
#include <time.h>
static long stamp(void) { struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000L+t.tv_nsec; }
#define EACH(OP) OP(0,0) OP(1,16) OP(2,32) OP(3,48) OP(4,64) OP(5,80) OP(6,96) OP(7,112)
#define Q(i,off) "ldr q" #i ", [%0,#" #off "]\n"
#define D(i,off) "ldr d" #i ", [%0,#" #off "]\n"
#define X(i,off) "ldr x" #i ", [%0,#" #off "]\n"
#define W(i,off) "ldr w" #i ", [%0,#" #off "]\n"
#define PAIR "ldp q0,q1,[%0]\nldp q2,q3,[%0,#32]\nldp q4,q5,[%0,#64]\nldp q6,q7,[%0,#96]\n"
#define XP "ldp x0,x1,[%0]\nldp x2,x3,[%0,#16]\nldp x4,x5,[%0,#32]\nldp x6,x7,[%0,#48]\n"
#define TEST(label,ops) do { long t=stamp(); \
    for (int j=0;j<8192;j++) for (int i=0;i<16384;i+=128) \
        __asm__ volatile(ops::"r"(p+i):"memory","v0","v1","v2","v3","v4","v5","v6","v7","x0","x1","x2","x3","x4","x5","x6","x7"); \
    printf("%d,%d,%s,%ld\n",sched_getcpu(),r,label,stamp()-t); } while(0)
int main(void){
    unsigned char *p=aligned_alloc(4096,16384);if(!p)return 2;
    memset(p,5,16384);
    for(int r=0;r<=3;r++){
        TEST("w",EACH(W));TEST("x",EACH(X));TEST("d",EACH(D));TEST("q",EACH(Q));
        TEST("pairQ",PAIR);TEST("pairX",XP);
    }
    return 0;
}
