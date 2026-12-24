// Two concurrent clients, two requests each. Reuse the same SQL setup,
// accounting for forked children and byte-for-byte result checker.
#define main fixed_width_main
#include "measure.c"
#undef main

enum { NSET=3, NCLIENT=2, NREQ=2, NCONF=12, PASSES=6 };
static const char *labels[]={"duck","files","files-codec","buffered-policy"};
static const char *pools[]={"shared8","shared4","split4"};
typedef struct {
    u64 start, end;
    u64 cpu[NREQ],elapsed[NREQ];
} Pair;
typedef struct {
    pid_t pid;
    int command, reply;
} Channel;
static void send_bytes(int fd,const void *value,size_t n) {
    REQUIRE(write(fd,value,n)==(ssize_t)n);
}
static void receive_bytes(int fd,void *value,size_t n) {
    REQUIRE(read(fd,value,n)==(ssize_t)n);
}
static void restrict_to(int lane,int pool) {
    cpu_set_t mask, result_mask;
    CPU_ZERO(&mask);
    for(int i=0;i<8;i++) if(pool!=2 || i/4==lane) CPU_SET(i,&mask);
    REQUIRE(!sched_setaffinity(0,sizeof(mask),&mask));
    REQUIRE(!sched_getaffinity(0,sizeof(result_mask),&result_mask) && CPU_EQUAL(&mask,&result_mask));
    width=pool?4:8;
}
static void verify_pool(Duck *d) {
    cpu_set_t mask,actual;
    REQUIRE(!sched_getaffinity(0,sizeof(mask),&mask));
    for(int i=0;i<d->count;i++)
        REQUIRE(!sched_getaffinity(d->initial[i].tid,sizeof(actual),&actual) &&
                CPU_EQUAL(&mask,&actual));
}
static void path_for(int lane,int request) {
    snprintf(result,sizeof(result),"%s/pair-%d-%d",dir,lane,request);
}
static void submit(Duck *d, Record *r) {
    u64 cpu=now(d->clock), stamp=now(CLOCK_MONOTONIC);
    fprintf(d->in,".once %s\n%s\n.print DONE\n",result,sql);
    char response[256];
    ready(d,response,sizeof(response));
    r->wall=now(CLOCK_MONOTONIC)-stamp;
    r->cpu=now(d->clock)-cpu;
    REQUIRE(!strcmp(response,"DONE\n"));
}
static void client(int lane,int in,int out) {
    alarm(1200);
    for(int p=0;p<NSET;p++) {
        restrict_to(lane,p);
        start(db+p,-1);
        REQUIRE(db[p].count==width+32);
    }
    for(;;) {
        int id;
        receive_bytes(in,&id,sizeof(id));
        if(id==-1) break;
        REQUIRE(id>=0 && id<NCONF);
        int pool=id/4, engine=id%4;
        restrict_to(lane,pool);
        if(!engine) verify_pool(db+pool);
        send_bytes(out,&id,sizeof(id));
        u64 when;
        receive_bytes(in,&when,sizeof(when));
        struct timespec t={.tv_sec=when/1000000000,.tv_nsec=when%1000000000};
        REQUIRE(!clock_nanosleep(CLOCK_MONOTONIC,TIMER_ABSTIME,&t,NULL));
        Pair stats={0};
        stats.start=now(CLOCK_MONOTONIC);
        for(int n=0;n<NREQ;n++) {
            path_for(lane,n);
            Record r={.engine=labels[engine]};
            if(engine) zero_measure(&r,0);
            else submit(db+pool,&r);
            stats.cpu[n]=r.cpu;
            stats.elapsed[n]=r.wall;
        }
        stats.end=now(CLOCK_MONOTONIC);
        send_bytes(out,&stats,sizeof(stats));
        // Ensure the other client is finished before either compares
        // output or changes its CPU mask.
        int ack;
        receive_bytes(in,&ack,sizeof(ack)); REQUIRE(ack==id);
        for(int n=0;n<NREQ;n++) {
            path_for(lane,n);
            verify(0);
        }
        send_bytes(out,&id,sizeof(id));
    }
    for(int p=0;p<NSET;p++) {
        restrict_to(lane,p);
        verify_pool(db+p);
        finish(db+p);
    }
    _exit(0);
}
static Channel launch(int lane) {
    int commands[2], replies[2];
    REQUIRE(!pipe2(commands,O_CLOEXEC) && !pipe2(replies,O_CLOEXEC));
    pid_t pid=fork();
    REQUIRE(pid>=0);
    if(!pid) {
        close(commands[1]); close(replies[0]);
        client(lane,commands[0],replies[1]);
    }
    close(commands[0]); close(replies[1]);
    return (Channel){pid,commands[1],replies[0]};
}
static void sync_clients(Channel *channels,int value) {
    for(int k=0;k<NCLIENT;k++) send_bytes(channels[k].command,&value,sizeof(value));
    if(value<0) return;
    for(int k=0;k<NCLIENT;k++) {
        int ack;
        receive_bytes(channels[k].reply,&ack,sizeof(ack));
        REQUIRE(ack==value);
    }
}
int main(int argc,char **argv) {
    REQUIRE(argc>=7);
    alarm(1200);
    dir=argv[1];
    int reverse=!strcmp(argv[2],"reverse");
    REQUIRE(reverse || !strcmp(argv[2],"forward"));
    name=argv[3]; sql=argv[4]; dim=argv[5]; nfiles=argc-6; paths=argv+6;
    REQUIRE(nfiles>=8 && nfiles<=MAXFILE && strlen(dir)+32<PATH_MAX);
    REQUIRE(!strncmp(sql,"SELECT ",7) && !strchr(sql,'\n') && sql[strlen(sql)-1]==';');
    snprintf(result,sizeof(result),"%s/actual",dir);
    snprintf(wanted,sizeof(wanted),"%s/want",dir);
    // One reference answer. Do not include startup in DuckDB timing.
    width=8;
    Record reference={0};
    start(db,-1); submit(db,&reference); verify(1); finish(db);
    Channel channels[NCLIENT];
    for(int k=0;k<NCLIENT;k++) channels[k]=launch(k);
    const int base[]={0,1,11,2,10,3,9,4,8,5,7,6};
    for(int run=0;run<=PASSES;run++) {
        for(int seat=0;seat<NCONF;seat++) {
            int id=run?(base[seat]+run-1+PASSES*reverse)%NCONF:seat;
            sync_clients(channels,id);
            u64 when=now(CLOCK_MONOTONIC)+2000000;
            Pair stats[NCLIENT];
            for(int k=0;k<NCLIENT;k++) send_bytes(channels[k].command,&when,sizeof(when));
            for(int k=0;k<NCLIENT;k++) receive_bytes(channels[k].reply,stats+k,sizeof(Pair));
            sync_clients(channels,id);
            for(int k=0;k<NCLIENT;k++) {
                Pair r=stats[k];
                REQUIRE(when<=r.start && r.start<r.end);
                printf("%s,%d,%d,%s,%s,%d,%llu,%llu,%llu,%llu,%llu,%llu\n",
                    name,run,seat,labels[id%4],pools[id/4],k,r.start-when,r.end-when,
                    r.elapsed[0],r.elapsed[1],r.cpu[0],r.cpu[1]);
            }
        }
    }
    sync_clients(channels,-1);
    for(int k=0;k<NCLIENT;k++) {
        int status;
        REQUIRE(waitpid(channels[k].pid,&status,0)==channels[k].pid && status==0);
    }
    return 0;
}
