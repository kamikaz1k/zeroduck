// Matched width study. Share the clock boundaries and CSV validation
// with measure.c. No entry/exit probes in any of the three widths.
#define main fixed_width_main
#include "measure.c"
#undef main

enum { NCONFIG=12, ROUNDS=6 };
static const int widths[]={8,4,1};

static void pin(int count) {
    cpu_set_t mask, actual;
    CPU_ZERO(&mask);
    for(int i=0;i<count;i++) CPU_SET(i,&mask);
    REQUIRE(!sched_setaffinity(0,sizeof(mask),&mask));
    REQUIRE(!sched_getaffinity(0,sizeof(actual),&actual) && CPU_EQUAL(&mask,&actual));
    width=count;
}
static void check_pool(Duck *d) {
    cpu_set_t mask, actual;
    REQUIRE(!sched_getaffinity(0,sizeof(mask),&mask));
    for(int i=0;i<d->count;i++)
        REQUIRE(!sched_getaffinity(d->initial[i].tid,sizeof(actual),&actual) &&
                CPU_EQUAL(&mask,&actual));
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
    const char *names[]={"duck","files","files-codec","buffered-policy"};
    // Every configuration has every seat once and immediately precedes
    // each other configuration once over twelve rounds, both orders pooled.
    const int base[]={0,1,11,2,10,3,9,4,8,5,7,6};
    for(int i=0;i<3;i++) {
        pin(widths[i]);
        start(db+i,-1);
        check_pool(db+i);
    }
    int count=0, which[(ROUNDS+1)*NCONFIG];
    for(int run=0;run<=ROUNDS;run++) {
        for(int seat=0;seat<NCONFIG;seat++) {
            int id=run?(base[seat]+run-1+reverse*ROUNDS)%NCONFIG:seat;
            int pool=id/4, engine=id%4;
            pin(widths[pool]);
            Record *r=samples+count;
            which[count++]=pool;
            r->engine=names[engine]; r->round=run; r->position=seat;
            if(!engine) duck_measure(r,db+pool);
            else zero_measure(r,0);
            REQUIRE(r->cpu && r->wall);
            verify(count==1);
        }
    }
    for(int i=0;i<3;i++) {
        pin(widths[i]);
        check_pool(db+i);
        finish(db+i);
    }
    for(int i=0;i<count;i++) {
        width=widths[which[i]];
        printf("%d,",width);
        show(samples+i);
    }
    return 0;
}
