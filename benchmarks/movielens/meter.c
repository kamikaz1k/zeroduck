// Test driver only. Run a whole build under one CLOCK_MONOTONIC interval.
#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
#include <inttypes.h>
static int64_t ns(void){struct timespec t; if(clock_gettime(CLOCK_MONOTONIC,&t))abort();return t.tv_sec*1000000000LL+t.tv_nsec;}
static int64_t us(struct timeval v){return v.tv_sec*1000000LL+v.tv_usec;}
int main(int argc,char **argv){
 if(argc<3) return 2;
 int64_t t=ns();
 pid_t child=fork();
 if(!child){execvp(argv[2],argv+2);_exit(127);}
 int status;struct rusage r;
 if(child<0||wait4(child,&status,0,&r)!=child||status)return 1;
 printf("%s,%" PRId64 ",%" PRId64 ",%" PRId64 ",%ld\n",argv[1],ns()-t,us(r.ru_utime),us(r.ru_stime),r.ru_maxrss);
}
