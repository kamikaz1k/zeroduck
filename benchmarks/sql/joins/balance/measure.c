// External timing observer for Linux ARM64. Starts the same two CLIs as guest.sh.
// No SQL operators, callbacks, background sampling or query-engine code here.
#define _GNU_SOURCE
#include <dirent.h>
#include <err.h>
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <sched.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

typedef unsigned long long u64;
enum { WIDTH=8, MAXTASK=80, MAXDB=4, MAXFILE=128, MAXRUN=48 };
#define REQUIRE(test) do { if (!(test)) errx(2, "line %d: %s", __LINE__, #test); } while(0)

typedef struct {
    int tid;
    u64 cpu, queue, slices;
} Task;
typedef struct {
    pid_t pid;
    FILE *in, *out;
    clockid_t clock;
    int count;
    Task initial[MAXTASK];
    int compute[WIDTH];
} Duck;
typedef struct {
    const char *engine;
    Duck *owner;
    int round, position, count;
    u64 wall, cpu, measured, switches, hz;
    Task tasks[MAXTASK];
    u64 parent, first, spread, tail;
} Record;
static const char *dir, *name, *sql, *dim;
static int width, nfiles;
static char **paths, result[PATH_MAX], wanted[PATH_MAX], marks[PATH_MAX];
static Duck db[MAXDB];
static Record samples[(MAXRUN+1)*4];

static u64 now(clockid_t id) {
    struct timespec t;
    if (clock_gettime(id,&t)) err(2,"clock");
    return (u64)t.tv_sec*1000000000+t.tv_nsec;
}
static u64 ns(struct timeval t) {
    return ((u64)t.tv_sec*1000000+t.tv_usec)*1000;
}
static int compare_tid(const void *a,const void *b) {
    return ((Task *)a)->tid - ((Task *)b)->tid;
}
static int snapshot(Duck *d,Task *tasks) {
    char path[128];
    snprintf(path,sizeof(path),"/proc/%d/task",d->pid);
    DIR *folder=opendir(path);
    if (!folder) err(2,"query tasks");
    int n=0;
    struct dirent *entry;
    while ((entry=readdir(folder))) {
        if (entry->d_name[0]=='.') continue;
        REQUIRE(n<MAXTASK);
        Task *p=tasks+n++;
        p->tid=atoi(entry->d_name);
        snprintf(path,sizeof(path),"/proc/%d/task/%d/schedstat",d->pid,p->tid);
        FILE *f=fopen(path,"r");
        if (!f) err(2,"thread accounting");
        REQUIRE(fscanf(f,"%llu %llu %llu",&p->cpu,&p->queue,&p->slices)==3);
        fclose(f);
    }
    closedir(folder);
    qsort(tasks,n,sizeof(*tasks),compare_tid);
    REQUIRE(n>0 && tasks[0].tid==d->pid);
    return n;
}
static void ready(Duck *d, char *line,size_t len) {
    REQUIRE(fflush(d->in)==0);
    if(!fgets(line,len,d->out)) errx(2,"no response for %s",name);
}
static void start(Duck *d, int async) {
    int in[2], out[2];
    REQUIRE(pipe2(in,O_CLOEXEC)==0 && pipe2(out,O_CLOEXEC)==0);
    d->pid=fork();
    if (d->pid<0) err(2,"fork");
    if (!d->pid) {
        REQUIRE(dup2(in[0],0)==0 && dup2(out[1],1)==1);
        execlp("stdbuf","stdbuf","-oL","-eL","./duckdb","-batch","-bail","-csv","-noheader","-nullvalue","NULL",(char*)NULL);
        err(2,"DuckDB CLI");
    }
    close(in[0]); close(out[1]);
    d->in=fdopen(in[1],"w"); d->out=fdopen(out[0],"r");
    REQUIRE(d->in && d->out && !clock_getcpuclockid(d->pid,&d->clock));
    fprintf(d->in,"SET threads=%d; ",width);
    if (async>=0) fprintf(d->in,"SET async_threads=%d; ",async);
    fputs("CREATE TEMP VIEW t AS SELECT * FROM read_parquet([",d->in);
    for (int i=0;i<nfiles;i++) fprintf(d->in,"%s'%s'",i?",":"",paths[i]);
    fprintf(d->in,"]); CREATE TEMP VIEW d AS SELECT * FROM read_parquet('%s'); "
            "SELECT current_setting('threads'),current_setting('async_threads');\n",dim);
    char response[256]; int workers=-1, extra=-1;
    ready(d,response,sizeof(response));
    REQUIRE(sscanf(response,"%d,%d",&workers,&extra)==2 && workers==width);
    REQUIRE(extra>=0 && (async<0 || extra==async));
    d->count=snapshot(d,d->initial);
    REQUIRE(d->count==width+extra);
}
static void finish(Duck *d) {
    // After the last observation, shrink just the auxiliary pool. Verify
    // rather than assume which original task IDs ran the query pool.
    fputs("SET async_threads=0; SELECT current_setting('async_threads');\n",d->in);
    char response[256];
    ready(d,response,sizeof(response));
    REQUIRE(!strcmp(response,"0\n"));
    Task left[MAXTASK];
    REQUIRE(snapshot(d,left)==width);
    for(int k=0;k<width;k++) {
        int i=0;
        while (i<d->count && left[k].tid!=d->initial[i].tid) i++;
        REQUIRE(i<d->count);
        d->compute[k]=left[k].tid;
    }
    fputs(".quit\n",d->in); fclose(d->in); fclose(d->out);
    int status;
    REQUIRE(waitpid(d->pid,&status,0)==d->pid && status==0);
}
static void duck_measure(Record *r,Duck *d) {
    r->owner=d;
    Task before[MAXTASK];
    r->count=snapshot(d,before);
    REQUIRE(r->count==d->count);
    u64 cpu=now(d->clock), stamp=now(CLOCK_MONOTONIC);
    fprintf(d->in,".once %s\n%s\n.print DONE\n",result,sql);
    char response[256];
    ready(d,response,sizeof(response));
    r->wall=now(CLOCK_MONOTONIC)-stamp;
    r->cpu=now(d->clock)-cpu;
    if (strcmp(response,"DONE\n")) errx(2,"DuckDB response: %s",response);
    // Let the CLI block on the next input and let Linux update schedstat.
    // Both clocks above have stopped. The independent sums are archived.
    usleep(300);
    REQUIRE(snapshot(d,r->tasks)==d->count);
    for (int i=0;i<d->count;i++) {
        Task *p=r->tasks+i;
        REQUIRE(p->tid==before[i].tid && p->tid==d->initial[i].tid);
        REQUIRE(p->cpu>=before[i].cpu && p->queue>=before[i].queue && p->slices>=before[i].slices);
        p->cpu-=before[i].cpu;
        p->queue-=before[i].queue;
        p->slices-=before[i].slices;
        r->measured+=p->cpu;
        r->switches+=p->slices;
    }
}

typedef struct { u64 pid, kind, tick, hz, sec, ns; } Event;
static u64 cpu_time(Event e) { return e.sec*1000000000+e.ns; }
static void markers(Record *r) {
    Event begin[WIDTH+1]={0}, end[WIDTH+1]={0}, e;
    int seen=0;
    FILE *f=fopen(marks,"rb");
    if (!f) err(2,"time markers");
    for (int k=0;k<2*(width+1);k++) {
        REQUIRE(fread(&e,sizeof(e),1,f)==1);
        REQUIRE(e.pid && e.tick && e.hz && e.kind<=3 && e.ns<1000000000);
        if (!k) { REQUIRE(e.kind==0); r->hz=e.hz; }
        REQUIRE(r->hz==e.hz);
        int i=0;
        while (i<seen && begin[i].pid!=e.pid) i++;
        if(i==seen) {
            REQUIRE(seen<=width && e.kind==(i?1:0));
            begin[seen++]=e;
        } else {
            REQUIRE(e.kind==(i?2:3) && end[i].pid==0);
            end[i]=e;
        }
    }
    REQUIRE(seen==width+1 && fgetc(f)==EOF && !ferror(f)); fclose(f);
    u64 first=ULLONG_MAX, last=0, early=ULLONG_MAX;
    for(int i=0;i<seen;i++) {
        REQUIRE(begin[i].tick<end[i].tick && cpu_time(begin[i])<cpu_time(end[i]));
        u64 ns=cpu_time(end[i])-cpu_time(begin[i]);
        r->measured+=ns;
        if(!i) { r->parent=ns; continue; }
        REQUIRE(begin[i].tick>=begin[0].tick && end[i].tick<=end[0].tick);
        if(begin[i].tick<first) first=begin[i].tick;
        if(end[i].tick<early) early=end[i].tick;
        if(end[i].tick>last) last=end[i].tick;
        r->tasks[i-1].cpu=ns;
    }
    r->count=width;
    r->first=first-begin[0].tick;
    r->spread=last-early;
    r->tail=end[0].tick-last;
}
static void zero_measure(Record *r,int marked) {
    char reader[PATH_MAX];
    REQUIRE(snprintf(reader,sizeof(reader),"%s/%s-%d%s",dir,r->engine,width,marked?"-time":"")<(int)sizeof(reader));
    char *args[MAXFILE+6]={reader,"--sql",(char *)sql,"",(char *)dim};
    for(int i=0;i<nfiles;i++) args[i+5]=paths[i];
    int out=open(result,O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC,0600);
    int diag=marked?open(marks,O_WRONLY|O_CREAT|O_TRUNC|O_CLOEXEC,0600):2;
    REQUIRE(out>2 && diag>=2);
    u64 stamp=now(CLOCK_MONOTONIC);
    pid_t pid=fork();
    if (pid<0) err(2,"reader fork");
    if (!pid) {
        REQUIRE(dup2(out,1)==1 && dup2(diag,2)==2);
        execv(reader,args);
        err(2,"ZeroDuck CLI");
    }
    int status;
    struct rusage ru;
    REQUIRE(wait4(pid,&status,0,&ru)==pid && status==0);
    r->wall=now(CLOCK_MONOTONIC)-stamp;
    r->cpu=ns(ru.ru_utime)+ns(ru.ru_stime);
    r->switches=ru.ru_nvcsw+ru.ru_nivcsw;
    close(out);
    if(marked) { close(diag); markers(r); }
}
static void verify(int first) {
    if(first) { REQUIRE(rename(result,wanted)==0); return; }
    // Compare the entire output, including the last newline and SQL NULLs.
    FILE *a=fopen(result,"rb"), *b=fopen(wanted,"rb");
    REQUIRE(a && b);
    char x[16384],y[16384]; size_t total=0;
    for(;;) {
        size_t n=fread(x,1,sizeof(x),a);
        REQUIRE(fread(y,1,sizeof(y),b)==n && !memcmp(x,y,n));
        if (!n) break;
        total+=n;
    }
    REQUIRE(total>0 && feof(a) && feof(b) && !ferror(a) && !ferror(b));
    fclose(a); fclose(b);
}
static void show(Record *r) {
    // Shrinking the query pool at startup can put new workers after
    // older I/O helpers in ID order. Partition by verified membership.
    if (r->owner) {
        Task ordered[MAXTASK]; int primary=0, async=width;
        for (int i=0;i<r->count;i++) {
            Task t=r->tasks[i];
            if(primary<width && r->owner->compute[primary]==t.tid)
                ordered[primary++]=t;
            else {
                REQUIRE(async<r->count);
                ordered[async++]=t;
            }
        }
        REQUIRE(primary==width && async==r->count);
        memcpy(r->tasks,ordered,r->count*sizeof(Task));
    }
    printf("%s,%d,%d,%s,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu",
        name,r->round,r->position,r->engine,r->wall,r->cpu,r->measured,r->parent,
        r->switches,r->hz,r->first,r->spread,r->tail);
    for(int i=0;i<2;i++) {
        putchar(',');
        for(int k=0;k<r->count;k++) {
            Task *t=r->tasks+k;
            if(k)putchar('|');
            printf("%llu",i?t->queue:t->cpu);
        }
    }
    putchar('\n');
}

int main(int argc,char **argv) {
    REQUIRE(argc>=10);
    alarm(900);
    dir=argv[1]; const char *mode=argv[2];
    int reverse=!strcmp(argv[3],"reverse");
    width=atoi(argv[4]); int rounds=atoi(argv[5]);
    name=argv[6]; sql=argv[7]; dim=argv[8]; nfiles=argc-9; paths=argv+9;
    REQUIRE((reverse || !strcmp(argv[3],"forward")) && (width==8 || width==4));
    REQUIRE(nfiles>=width && nfiles<=MAXFILE && rounds>=0 && rounds<=MAXRUN && !(rounds%4));
    cpu_set_t cpus;
    REQUIRE(!sched_getaffinity(0,sizeof(cpus),&cpus) && CPU_COUNT(&cpus)==width);
    for(int i=0;i<width;i++) REQUIRE(CPU_ISSET(i,&cpus));
    REQUIRE(strncmp(sql,"SELECT ",7)==0 && !strchr(sql,'\n') && sql[strlen(sql)-1]==';');
    REQUIRE(strlen(dir)+32<PATH_MAX);
    snprintf(result,sizeof(result),"%s/actual",dir);
    snprintf(wanted,sizeof(wanted),"%s/want",dir);
    snprintf(marks,sizeof(marks),"%s/markers",dir);
    const char *engines[]={"duck","files","files-codec","buffered-policy"};
    int marked=0, ndb=1;
    if(!strcmp(mode,"profile")) marked=1;
    else if(!strcmp(mode,"layout")) {
        engines[1]="files-codec"; engines[2]="groups-codec"; marked=1;
    } else if(!strcmp(mode,"helpers")) {
        engines[1]="duck-0"; engines[2]="duck-8"; ndb=3;
    } else REQUIRE(!strcmp(mode,"plain"));
    const int pools[]={-1,0,8};
    for(int i=0;i<ndb;i++) start(db+i,pools[i]);
    // Twelve permutations per direction. Six blocks of four rows keep
    // every engine in every position equally often, even for shorter runs.
    const char *bases[]={"0123","0231","0312","0132","0213","0321"};
    int count=0;
    for(int run=0;run<=rounds;run++) {
        int b=((run>0?run-1:0)/4+3*reverse)%6;
        for(int seat=0;seat<4;seat++) {
            int i=run?(bases[b][seat]-'0'+(run-1)%4)%4:seat;
            Record *r=samples+count++;
            r->engine=engines[i]; r->round=run; r->position=seat;
            if(i<ndb) duck_measure(r,db+i);
            else zero_measure(r,marked);
            REQUIRE(r->cpu>0 && r->wall>0);
            verify(count==1);
        }
    }
    for(int i=0;i<ndb;i++) finish(db+i);
    for(int i=0;i<count;i++) show(samples+i);
    return 0;
}
