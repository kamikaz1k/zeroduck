// DuckDB-only diagnostic. The main four-arm trials always include planning.
// Reuse their renderer and exact group probe. Build exactly two SQL texts per
// request. Here the only experimental change is reusing the prepared plan.
#define ROWS
#define main campaign_entry
#include "runner.c"
#undef main

static void barrier(struct process p){
    char result[100];
    const char *sync="SELECT 7;\n";
    sendall(p.tx,sync,strlen(sync));
    line(p.rx,result,sizeof result,true);
    CHECK(!strcmp(result,"7"));
}

static int occurrences(const char *text,const char *token){
    int n=0;
    while((text=strstr(text,token))){n++;text+=strlen(token);}
    return n;
}

static int timed(struct process db,const char *text,char result[200],uint64_t *delta){
    size_t n=strlen(text);
    uint64_t start=stamp();
    sendall(db.tx,text,n);
    line(db.rx,result,200,true);
    *delta=stamp()-start;
    return (int)n;
}

int main(int argc,char **argv){
    CHECK(argc>=4 && argc<=MAXF+3);
    seed=8701;
    signal(SIGPIPE,SIG_IGN);
    row_width=(unsigned)strtoul(argv[2],0,10);
    nfiles=argc-3;
    CHECK(MAXF%nfiles==0 && row_width && row_width<UINT32_MAX/MAXF);
    for(int i=0;i<nfiles;i++)files[i]=argv[i+3];
    strcpy(threads,"SET threads=4;");
    FILE *input=fopen(argv[1],"r");CHECK(input);
    int order[MAXQ],n=0;
    size_t size=0;
    char *buffer=NULL;
    while(getline(&buffer,&size,input)>0){
        CHECK(n<MAXQ);loadreq(req+n,buffer);
        int pos=rng()%(n+1);
        if(pos!=n)order[n]=order[pos];
        order[pos]=n++;
    }
    fclose(input);
    free(buffer);
    struct process probe=istart("g256.zdi"),db=dbstart();
    printf("id,family,pass,seat,arm,ns,scans,ranges,chars,answer\n");
    for(int i=0;i<n;i++){
        struct request *q=&req[order[i]];
        uint32_t mask[8]={0};
        int units=MAXF;
        if(q->frame[0]){
            sendall(probe.tx,q->frame,sizeof q->frame);
            receive(probe.rx,mask,sizeof mask);
            units=transport(mask);
        }
        bool filter=false;
        for(int j=0;j<8;j++)filter|=mask[j]!=0;
        char *paths[MAXF+6];
        int live=render(q,paths,mask,filter,false);
        char text[2][LEN];
        strcpy(text[0],sql);
        if(filter && units<live*(MAXF/nfiles))duck_ranges(q,mask,live,false);
        strcpy(text[1],sql);
        const char *send[]={text[0],text[1],"EXECUTE f;\n","EXECUTE g;\n"};
        for(int a=0;a<2;a++){
            const char *prefix=a?"PREPARE g AS ":"PREPARE f AS ";
            sendall(db.tx,prefix,strlen(prefix));
            sendall(db.tx,text[a],strlen(text[a]));
            barrier(db);
        }
        int rotation[4];
        for(int j=0;j<4;j++){
            int z=rng()%(j+1);
            if(z!=j)rotation[j]=rotation[z];
            rotation[z]=j;
        }
        for(int pass=-1;pass<=8;pass++){
            for(int seat=0;seat<4;seat++){
                int arm=rotation[(seat+pass+3)%4];
                const char *base=text[arm%2];
                char result[200];
                uint64_t delta;
                timed(db,send[arm],result,&delta);
                printf("%s,%s,%d,%d,%d,%"PRIu64",%d,%d,%zu,\"%s\"\n",q->id,q->family,pass,seat,arm,delta,
                    occurrences(base,"read_parquet("),occurrences(base,"file_row_number BETWEEN"),strlen(base),result);
            }
        }
        // No profiled call enters the timings. Save only aggregate counters.
        for(int arm=0;arm<4;arm++){
            char enable[256],result[200];
            uint64_t delta;
            int len=snprintf(enable,sizeof enable,
                "SET enable_profiling='json'; SET profiling_output='profiles-admin/pc-%s-%d.json';\n",q->id,arm);
            CHECK(len>0 && len<(int)sizeof enable);
            sendall(db.tx,enable,len);
            timed(db,send[arm],result,&delta);
            const char *reset="RESET enable_profiling;\n";
            sendall(db.tx,reset,strlen(reset));barrier(db);
            printf("%s,%s,9,%d,%d,0,0,0,0,\"%s\"\n",q->id,q->family,arm,arm,result);
        }
        const char *drop="DEALLOCATE f; DEALLOCATE g;\n";
        sendall(db.tx,drop,strlen(drop));barrier(db);
        fflush(stdout);
    }
    finish(db,NULL);finish(probe,NULL);
    return 0;
}
