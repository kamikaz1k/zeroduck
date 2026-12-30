// Test timer and process transport only. Reuse the original four-way
// protocol. ZeroDuck binds its own SQL and chooses files in the same ELF.
// For DuckDB, pass the shared ZeroLang probe's result as a literal file list.
#define main movielens_test_main
#include "../movielens/runner.c"
#undef main

struct trial { int64_t key; uint64_t mask; char expected[128]; };
static struct trial cases[64];
static const char *modes[]={"zero","zero_index","duck","duck_index"};
static char *paths[1024];
static bool window;
static int mapfd;

// Translate the shared ZeroLang probe's sorted ID result into DuckDB's
// read_parquet arguments. Charge the timer for reading the local map too.
// In the 1024-file case the fixture's second column is a count, not a mask.
static uint64_t window_lookup(struct process lookup, const char *pin, const struct trial *t,
                              bool chosen[1024]) {
    uint64_t map[1028], request[3], count, matches[1024];
    CHECK(pread(mapfd,map,sizeof map,32832)==sizeof map);
    memcpy(&request[1],pin,8);
    CHECK(map[0]==request[1] && map[1]>=1024 && map[2]==1024 && !map[3]);
    request[0]=(uint64_t)t->key;
    request[2]=map[1];
    sendall(lookup.tx,request,sizeof request);
    receive(lookup.rx,&count,sizeof count);
    CHECK(count<=1024);
    if(count)receive(lookup.rx,matches,count*8);
    uint64_t read=0;
    for(int i=0;i<1024;i++){
        CHECK(map[i+4]<map[1] && (!i||map[i+4]>map[i+3]));
        if(read<count && matches[read]==map[i+4]){
            chosen[i]=true;
            read++;
        }
    }
    CHECK(read==count);
    return count;
}

static void run_trial(struct process duck, struct process lookup, const char *name,
                      int round, int mode, const struct trial *t) {
    char answer[256], stmt[512],locator[128];
    int n=snprintf(stmt,sizeof stmt,"SELECT count(*),sum(l_extendedprice) FROM t WHERE l_partkey=%" PRId64 ";",t->key);
    CHECK(n>0 && n<(int)sizeof stmt);
    const char *pin=window?"win-v001":!strcmp(name,"sf1")?"sf1-v001":"wide0001";
    n=snprintf(locator,sizeof locator,"l_partkey:%s:%s/index.%s",pin,name,window?"zdp":"zdt");
    CHECK(n>0 && n<(int)sizeof locator);
    uint64_t start=stamp(), mask=0, probe=0;
    if(mode<2){
        char *args[1030]={mode?(window?"./tree-local":"./tree-sql"):"./sql","--sql",stmt,mode?locator:"",""};
        for(int i=0;i<nfiles;i++)args[i+5]=paths[i];
        struct process z=launch(args);
        close(z.tx);z.tx=-1;
        line(z.rx,answer,sizeof answer,false);
        finish(z,NULL);
    } else {
        bool chosen[1024]={false};
        if(mode==3 && window){
            mask=window_lookup(lookup,pin,t,chosen);
            probe=stamp()-start;
        } else if(mode==3){
            struct {int64_t key; uint64_t pin;} input={t->key,0};
            memcpy(&input.pin,pin,8);
            uint64_t out[4];
            sendall(lookup.tx,&input,sizeof input);
            receive(lookup.rx,out,sizeof out);
            CHECK(out[1]>=1 && out[1]<=5);
            mask=out[0];
            probe=stamp()-start;
        }
        // The SQL reader falls back to a full scan if the mask is empty.
        // Give DuckDB the same input on both actual misses and no-index runs.
        n=snprintf(sql,sizeof sql,"SELECT count(*),sum(l_extendedprice) FROM read_parquet([");
        int seen=0;
        for(int i=0;i<nfiles;i++)if(!mask || (window?chosen[i]:((mask>>i)&1))){
            CHECK(n>0 && n<LEN-128);
            n+=snprintf(sql+n,LEN-n,"%s'%s'",seen++?",":"",paths[i]);
        }
        CHECK(seen && n<LEN-128);
        n+=snprintf(sql+n,LEN-n,"]) WHERE l_partkey=%" PRId64 ";\n",t->key);
        sendall(duck.tx,sql,n);
        line(duck.rx,answer,sizeof answer,true);
    }
    uint64_t elapsed=stamp()-start;
    CHECK(mode!=3 || mask==t->mask);
    if(strcmp(t->expected,answer)){
        fprintf(stderr,"%s %s key %" PRId64 " wanted %s, got %s\n",name,modes[mode],t->key,t->expected,answer);
        exit(4);
    }
    if(round)printf("%s,%d,%s,%" PRId64 ",%" PRIu64 ",%" PRIu64 "\n",name,round,modes[mode],t->key,elapsed,probe);
}
int main(int argc,char **argv){
    CHECK(argc>=4);
    const char *name=argv[1];
    window=!strcmp(name,"window");
    CHECK(window ? argc==1027 : (argc<=67 && (!strcmp(name,"sf1")||!strcmp(name,"wide"))));
    char path[128],total[96];
    snprintf(path,sizeof path,"%s/cases.tsv",name);
    FILE *f=fopen(path,"r");CHECK(f);
    int count=0;
    while(count<64){
        uint64_t rows;
        struct trial *t=&cases[count];
        int fields=fscanf(f,"%" SCNd64 " %" SCNx64 " %" SCNu64 " %95s",&t->key,&t->mask,&rows,total);
        if(fields==EOF)break;
        CHECK(fields==4);
        snprintf(t->expected,sizeof t->expected,"%" PRIu64 ",%s",rows,total);
        count++;
    }
    CHECK(feof(f) && count>0);fclose(f);
    int repeats=atoi(argv[2]);CHECK(repeats>0&&repeats<=30);
    nfiles=argc-3;
    for(int i=0;i<nfiles;i++){
        snprintf(path,sizeof path,window?"%s/%04d.parquet":"%s/%02d.parquet",name,i);
        CHECK(!strcmp(path,argv[3+i]));
        paths[i]=argv[3+i];
    }
    snprintf(threads,sizeof threads,"SET threads=4;");
    snprintf(path,sizeof path,"%s/index.%s",name,window?"zdp":"zdt");
    if(window){mapfd=open(path,O_RDONLY|O_CLOEXEC);CHECK(mapfd>=0);}
    char *args[]={window?"./tree-ids":"./tree-probe",path,NULL};
    struct process lookup=launch(args);
    struct process duck=dbstart();
    // Rotate engine order and query order. Discard one whole warm-up round.
    for(int round=0;round<=repeats;round++){
        for(int q=0;q<count;q++)for(int j=0;j<4;j++){
            int mode=(j+round+q)%4;
            run_trial(duck,lookup,name,round,mode,&cases[(q+round*5)%count]);
        }
        fflush(stdout);
    }
    finish(duck,NULL);finish(lookup,NULL);
    if(window)close(mapfd);
    return 0;
}
