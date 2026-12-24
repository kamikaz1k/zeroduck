// Same eight-CPU affinity for everyone. Change only the ZeroLang reader's
// number of forked workers. Use the same comparison and timing boundaries.
#define main fixed_width_main
#include "measure.c"
#undef main

int main(int argc,char **argv) {
    REQUIRE(argc>=8);
    alarm(900);
    dir=argv[1];
    int reverse=!strcmp(argv[2],"reverse");
    REQUIRE(reverse || !strcmp(argv[2],"forward"));
    name=argv[3]; sql=argv[4]; dim=argv[5]; nfiles=argc-6; paths=argv+6;
    REQUIRE(nfiles>=8 && nfiles<=MAXFILE && strlen(dir)+32<PATH_MAX);
    REQUIRE(!strncmp(sql,"SELECT ",7) && !strchr(sql,'\n') && sql[strlen(sql)-1]==';');
    snprintf(result,sizeof(result),"%s/actual",dir);
    snprintf(wanted,sizeof(wanted),"%s/want",dir);
    cpu_set_t cpus;
    REQUIRE(!sched_getaffinity(0,sizeof(cpus),&cpus) && CPU_COUNT(&cpus)==8);
    for(int i=0;i<8;i++) REQUIRE(CPU_ISSET(i,&cpus));
    width=8;
    start(db,-1);
    const char *tags[]={"duck","two-workers","four-workers","eight-workers"};
    const int counts[]={8,2,4,8};
    const char *bases[]={"0123","0231","0312","0132","0213","0321"};
    int count=0;
    for(int run=0;run<=12;run++) {
        int b=((run>0?run-1:0)/4+3*reverse)%6;
        for(int seat=0;seat<4;seat++) {
            int i=run?(bases[b][seat]-'0'+(run-1)%4)%4:seat;
            Record *r=samples+count++;
            r->round=run; r->position=seat;
            width=counts[i];
            if(!i) duck_measure(r,db);
            else {
                r->engine="buffered-policy";
                zero_measure(r,0);
            }
            r->engine=tags[i];
            REQUIRE(r->cpu && r->wall);
            verify(count==1);
        }
    }
    width=8;
    finish(db);
    for(int i=0;i<count;i++) show(samples+i);
    return 0;
}
