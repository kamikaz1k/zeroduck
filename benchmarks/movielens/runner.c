// Workload transport and CLOCK_MONOTONIC timer only. The index lookup, SQL,
// binding and scans run in separate binaries. No query answers in this process
// until after the stop time. Compile only the test harness, never the engines.
#define _GNU_SOURCE
#include <sys/wait.h>
#include <sys/resource.h>
#include <sys/types.h>
#include <stdint.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <fcntl.h>
#include <errno.h>
#include <signal.h>
#include <unistd.h>
#include <time.h>
#include <assert.h>

#define DB "/store/parquet/duckdb"
#define MAXF 256
#define MAXQ 1024
#define LEN 32768
#define CHECK(cond) do{if(!(cond)){fprintf(stderr,"failure line %d: %s (errno %d)\n",__LINE__,#cond,errno);exit(2);}}while(0)
struct process { pid_t pid; int tx,rx; };
struct request { char id[48], family[32], pred[384]; int32_t frame[17]; };
static struct request req[MAXQ];
static char *files[MAXF],sql[LEN],threads[48],index_path[256];
static int nfiles;
static uint64_t seed;
static uint64_t stamp(void){
    struct timespec t;CHECK(clock_gettime(CLOCK_MONOTONIC,&t)==0);
    return (uint64_t)t.tv_sec*1000000000+t.tv_nsec;
}
static uint64_t micros(struct timeval t){return (uint64_t)t.tv_sec*1000000+t.tv_usec;}
static uint32_t rng(void){
    seed=seed*6364136223846793005ULL+1442695040888963407ULL;
    return seed>>32;
}
static struct process launch(char *const argv[]){
    int a[2],b[2];CHECK(pipe2(a,O_CLOEXEC)==0 && pipe2(b,O_CLOEXEC)==0);
    pid_t p=fork();CHECK(p>=0);
    if(!p){
        if(dup2(a[0],0)<0 || dup2(b[1],1)<0)_exit(126);
        execv(argv[0],argv);_exit(127);
    }
    close(a[0]);close(b[1]);
    return (struct process){p,a[1],b[0]};
}
static void finish(struct process p, struct rusage *usage){
    if(p.tx>=0)close(p.tx);
    close(p.rx);
    int status=0;
    CHECK(wait4(p.pid,&status,0,usage)==p.pid);
    if(status){fprintf(stderr,"child exit %d, SQL %.240s\n",status,sql);exit(3);}
}
static void sendall(int fd,const void *buf,size_t n){
    const char *s=buf;
    while(n){ssize_t k=write(fd,s,n);CHECK(k>0);s+=k;n-=k;}
}
static void receive(int fd,void *buf,size_t n){
    char *s=buf;
    while(n){ssize_t k=read(fd,s,n);CHECK(k>0);s+=k;n-=k;}
}
// Protocol deliberately limited to one scalar CSV row. A warm DuckDB process
// can only produce one row per request. stop when its newline arrives.
static void line(int fd,char *s,size_t cap,bool warm){
    size_t i=0;
    for(;;){
        CHECK(i+1<cap);
        ssize_t k=read(fd,s+i,cap-i-1);CHECK(k>=0);
        if(!k)break;
        i+=k;
        if(warm && s[i-1]=='\n')break;
    }
    if(!i||s[i-1]!='\n'){
        fprintf(stderr,"no full result for %.400s\n",sql);exit(4);
    }
    s[i-1]=0;CHECK(!strchr(s,'\n'));
}
static struct process dbstart(void){
    char *argv[]={"/usr/bin/stdbuf","-oL",DB,"-batch","-bail","-csv","-noheader","-nullvalue","NULL",NULL};
    struct process d=launch(argv);
    char init[256],answer[200];
    int n=snprintf(init,sizeof init,"%s SELECT current_setting('threads');\n",threads);
    sendall(d.tx,init,n);line(d.rx,answer,sizeof answer,true);
    CHECK(atoi(answer)==atoi(strchr(threads,'=')+1));
    return d;
}
static struct process istart(char *path){
    char *argv[]={"./probe",path,NULL};
    return launch(argv);
}
#if defined(GROUPS) || defined(ROWS)
// Serialize the probe's 256-bit answer in the experimental reader's order.
// Only the prevalidated equal-group-count layouts enter this comparison.
static char group_mask[MAXF*2+1];
static int transport(uint32_t mask[8]){
    CHECK(nfiles>0 && MAXF%nfiles==0);
    uint32_t fileset[8]={0};
    int stride=MAXF/nfiles,at=0,count=0;
    for(int f=0;f<nfiles;f++){
        int start=at;
        for(int j=stride-1;j>=0;j--){
            int g=f*stride+j;
            int bit=(mask[g>>5]>>(g&31))&1;
            group_mask[at++]='0'+bit;
            if(bit){fileset[f>>5]|=1u<<(f&31);count++;}
        }
        if((fileset[f>>5]>>(f&31))&1)group_mask[at++]=',';
        else at=start;
    }
    group_mask[at]=0;
    memcpy(mask,fileset,sizeof fileset);
    return count?count:MAXF;
}
#endif
#ifdef ROWS
// Give DuckDB the same exact masks through its SQL API. Local row numbers
// require verified fixed group widths. The final group can be shorter.
// Send files with identical masks to a single scan. Retain all predicates.
static unsigned row_width;
static void duck_ranges(struct request *q,const uint32_t mask[8],int selected,bool count){
    const char *patterns[MAXF],*ordered[MAXF];
    int stride=MAXF/nfiles,used=0;
    for(int i=0;i<nfiles;i++){
        if(!((mask[i>>5]>>(i&31))&1))continue;
        ordered[used]=files[i];
        patterns[used]=group_mask+used*(stride+1);
        CHECK(patterns[used][stride]==',');
        used++;
    }
    CHECK(used==selected);
    int at=0,scans=0;
    bool done[MAXF]={0};
#define ADD(...) do {int b=snprintf(sql+at,LEN-at,__VA_ARGS__);CHECK(b>=0 && b<LEN-at);at+=b;} while(0)
    ADD("SELECT count(*)%s FROM (",count?"":",sum(rating_x2)");
    for(int i=0;i<selected;i++){
        if(done[i])continue;
        if(scans++)ADD(" UNION ALL ");
        ADD("SELECT %s FROM read_parquet([",count?"1":"rating_x2");
        for(int j=i;j<selected;j++){
            if(memcmp(patterns[i],patterns[j],stride))continue;
            done[j]=true;
            ADD("%s'%s'",j==i?"":",",ordered[j]);
        }
        ADD("],file_row_number=true) WHERE (%s)",q->pred);
        const char *pattern=patterns[i];
        if(!memchr(pattern,'0',stride))continue;
        int ranges=0;
        for(int g=0;g<stride;){
            if(pattern[stride-1-g]!='1'){g++;continue;}
            unsigned start=g;
            do{g++;}while(g<stride&&pattern[stride-1-g]=='1');
            ADD("%sfile_row_number BETWEEN %u AND %u",ranges++?" OR ":" AND (",
                start*row_width,g*row_width-1);
        }
        CHECK(ranges);
        ADD(")");
    }
    ADD(");\n");
#undef ADD
}
#endif
static void loadreq(struct request *q,char *s){
    char *save=NULL,*id=strtok_r(s,"\t",&save),*fam=strtok_r(NULL,"\t",&save);
    char *keys=strtok_r(NULL,"\t",&save),*pred=strtok_r(NULL,"\n",&save);
    CHECK(id&&fam&&keys&&pred&&strlen(pred)<sizeof q->pred&&strlen(id)<sizeof q->id&&strlen(fam)<sizeof q->family);
    strcpy(q->id,id);strcpy(q->family,fam);
    strcpy(q->pred,strcmp(pred,"-")?pred:"");
    if(strcmp(keys,"-")){
        for(char *p=strtok_r(keys,",",&save);p;p=strtok_r(NULL,",",&save)){
            char *end;long v=strtol(p,&end,10);
            CHECK(!*end && v>=INT32_MIN && v<=INT32_MAX && q->frame[0]<16);
            q->frame[++q->frame[0]]=(int32_t)v;
        }
    }
}
static int render(struct request *q,char **argv,const uint32_t mask[8],bool filter,bool count){
    int at=snprintf(sql,LEN,"SELECT count(*)%s FROM read_parquet([",count?"":",sum(rating_x2)");
    int k=0;
    for(int i=0;i<nfiles;i++){
        if(filter && !((mask[i>>5]>>(i&31))&1))continue;
        CHECK(at<LEN-512);
        at+=snprintf(sql+at,LEN-at,"%s'%s'",k?",":"",files[i]);
        argv[5+k++]=files[i];
    }
    CHECK(k && at<LEN-512);
    at+=snprintf(sql+at,LEN-at,"])%s%s;\n",*q->pred?" WHERE ":"",q->pred);
    CHECK(at<LEN);
    argv[5+k]=NULL;
    return k;
}
static const char *names[]={"D","DI","Z","ZI"};
int main(int argc,char **argv){
    CHECK(argc>=10);
    // requests index cpus passes cap-per-family mode projection seed files...
    char *mode=argv[6];
    bool warm=!strcmp(mode,"warm"),count=!strcmp(argv[7],"count");
    CHECK(warm||!strcmp(mode,"fresh"));
    CHECK(count||!strcmp(argv[7],"sum"));
    signal(SIGPIPE,SIG_IGN);
    CHECK(strlen(argv[2])<sizeof index_path);strcpy(index_path,argv[2]);
    int cpus=atoi(argv[3]),passes=atoi(argv[4]),cap=atoi(argv[5]);
    snprintf(threads,sizeof threads,"SET threads=%d;",cpus);
    nfiles=argc-9;CHECK(nfiles<=MAXF && nfiles>0 && passes>=1 && cpus>=1);
#ifdef ROWS
    CHECK(getenv("GROUP_ROWS"));
    row_width=(unsigned)strtoul(getenv("GROUP_ROWS"),NULL,10);
    CHECK(row_width>0 && row_width<=UINT32_MAX/MAXF && MAXF%nfiles==0);
#endif
    for(int i=0;i<nfiles;i++){
        files[i]=argv[9+i];CHECK(strlen(files[i])<100&&!strchr(files[i],39));
    }
#ifdef REPLAY
    int slot[MAXF];FILE *map=fopen("ordinals","r");CHECK(map);
    for(int j=0;j<nfiles;j++)CHECK(fscanf(map,"%d",&slot[j])==1 && slot[j]>=-1 && slot[j]<256);
    fclose(map);
#endif
    seed=strtoull(argv[8],NULL,10);
    FILE *f=fopen(argv[1],"r");CHECK(f);
    size_t size=0;char *text=NULL;int n=0;
    while(getline(&text,&size,f)>0){
        struct request q={0};loadreq(&q,text);
        int prior=0;
        for(int i=0;i<n;i++)if(!strcmp(q.family,req[i].family))prior++;
        if(cap>0&&prior>=cap)continue;
        CHECK(n<MAXQ);req[n++]=q;
    }
    CHECK(n>0&&!ferror(f));fclose(f);free(text);
    int rotation[MAXQ][4],order[MAXQ];
    for(int i=0;i<n;i++){
        order[i]=i;
        for(int j=0;j<4;j++){
            int x=rng()%(j+1);
            if(j!=x)rotation[i][j]=rotation[i][x];
            rotation[i][x]=j;
        }
    }
    struct process duck={0},index={0};
    if(warm){duck=dbstart();index=istart(index_path);}
#if defined(GROUPS) || defined(ROWS)
    struct process group={0};
    if(warm)group=istart("g256.zdi");
    printf("id,family,pass,seat,engine,ns,route_ns,files,user_us,system_us,peak_kib,groups,answer\n");
#else
    printf("id,family,pass,seat,engine,ns,route_ns,files,user_us,system_us,peak_kib,answer\n");
#endif
    for(int pass=-1;pass<=passes;pass++){
        for(int i=n-1;i>0;--i){
            int j=rng()%(i+1),tmp=order[i];order[i]=order[j];order[j]=tmp;
        }
        for(int i=0;i<n;i++){
            int id=order[i];
            struct request *q=&req[id];
            for(int seat=0;seat<4;seat++){
                int engine=rotation[id][(seat+pass+3)%4];
                bool indexed=engine%2,zd=engine>=2,filter=false;
                char *za[MAXF+6]={"./zero","--sql",sql,"",""};
                char *da[]={DB,"-batch","-bail","-csv","-noheader","-nullvalue","NULL","-cmd",threads,"-c",sql,NULL};
                struct rusage r={0};
                char result[200];
                uint32_t mask[8]={0};
                uint64_t start=stamp();
                bool lookup=indexed && q->frame[0] && nfiles>1;
                struct process *channel=&index;
                char *catalog=index_path;
#ifdef BOUND
                char locator[288];
                if(engine==3){
#ifdef GROUPED
#ifdef PAGED
                    za[0]="./paged";
                    snprintf(locator,sizeof locator,"movie_id:%s.zdp",index_path);
#else
#ifdef CAPPED
                    za[0]="./capped";
#else
                    za[0]="./grouped";
#endif
                    snprintf(locator,sizeof locator,"movie_id:%s.zdg",index_path);
#endif
#else
                    za[0]="./bound";
                    snprintf(locator,sizeof locator,"movie_id:%s",index_path);
#endif
                    za[3]=locator;
                    lookup=false; // route from the SQL plan inside ZeroDuck
                }
#endif
#ifdef GROUPS
                int units=MAXF;
                if(engine==3){
                    za[0]="./groups";channel=&group;catalog="g256.zdi";
                    lookup=q->frame[0]!=0;
                }
#endif
#ifdef ROWS
                int units=MAXF;
                if(engine==1){
                    channel=&group;catalog="g256.zdi";
                    lookup=q->frame[0]!=0;
                }
#endif
                if(lookup){
                    if(!warm)*channel=istart(catalog);
                    sendall(channel->tx,q->frame,sizeof q->frame);
                    receive(channel->rx,mask,sizeof mask);
                    if(!warm)finish(*channel,NULL);
#ifdef GROUPS
                    if(engine==3){units=transport(mask);za[3]=group_mask;}
#endif
#ifdef ROWS
                    if(engine==1)units=transport(mask);
#endif
#ifdef REPLAY
                    // Expand catalog bits to the active manifest in order. Always
                    // include files with no pinned coverage. Only replay uses this.
                    uint32_t source[8];memcpy(source,mask,sizeof mask);memset(mask,0,sizeof mask);
                    for(int j=0;j<nfiles;j++){
                        int k=slot[j];
                        if(k<0 || (source[k>>5]&(1u<<(k&31))))mask[j>>5]|=1u<<(j&31);
                    }
#endif
                    for(int j=0;j<8;j++)filter|=mask[j]!=0;
                }
                int selected=render(q,za,mask,filter,count);
#ifdef ROWS
                if(engine==1 && filter){
                    int whole=selected*(MAXF/nfiles);
                    if(units<whole)duck_ranges(q,mask,selected,count);
                }
#endif
                uint64_t routed=stamp();
                if(zd||!warm){
                    struct process p=launch(zd?za:da);
                    close(p.tx);p.tx=-1;
                    line(p.rx,result,sizeof result,false);finish(p,&r);
                }else{
#ifdef INSPECT_RANGES
                    if(engine==1){
                        char setup[250];
                        int length=snprintf(setup,sizeof setup,"SET enable_profiling='json'; SET profiling_output='profiles-admin/%s.json';\n",q->id);
                        CHECK(length>0 && length<(int)sizeof setup);
                        sendall(duck.tx,setup,length);
                    }
#endif
                    sendall(duck.tx,sql,strlen(sql));line(duck.rx,result,sizeof result,true);
#ifdef INSPECT_RANGES
                    if(engine==1){
                        const char *end="RESET enable_profiling;\n";
                        sendall(duck.tx,end,strlen(end));
                    }
#endif
                }
                uint64_t stop=stamp();
                printf("%s,%s,%d,%d,%s,%"PRIu64",%"PRIu64",%d,%"PRIu64",%"PRIu64",%ld,",q->id,q->family,pass,seat,names[engine],
                       stop-start,routed-start,selected,micros(r.ru_utime),micros(r.ru_stime),r.ru_maxrss);
#ifdef GROUPS
                printf("%d,",engine==3?units:selected*(MAXF/nfiles));
#endif
#ifdef ROWS
                // Native Z+i probes inside SQL. Zero means unobserved.
                printf("%d,",engine==1?units:(engine==3?0:MAXF));
#endif
                printf("\"%s\"\n",result);
            }
            fflush(stdout);
        }
    }
    if(warm){
        struct rusage r;
#if defined(GROUPS) || defined(ROWS)
        finish(group,&r);fprintf(stderr,"groups us %"PRIu64" %"PRIu64" KiB %ld\n",micros(r.ru_utime),micros(r.ru_stime),r.ru_maxrss);
#endif
        finish(index,&r);fprintf(stderr,"probe us %"PRIu64" %"PRIu64" KiB %ld\n",micros(r.ru_utime),micros(r.ru_stime),r.ru_maxrss);
        finish(duck,&r);fprintf(stderr,"duck us %"PRIu64" %"PRIu64" KiB %ld\n",micros(r.ru_utime),micros(r.ru_stime),r.ru_maxrss);
    }
    return 0;
}
