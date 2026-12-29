// Warm transport for two unmodified ZeroLang executables. No SQL parser,
// index decisions or mask operations here. Only launch, pipe bytes and
// time the original SQL on the staged files in file-number order.
#define main movie_unused_main
#include "../movielens/runner.c"
#undef main

#define HOME_DIR "/inputs/census/native/"
#define MANY 4096
static char frame[1<<20];
static char statement[8193],paths[MANY][90];

int main(void){
    signal(SIGPIPE,SIG_IGN);
    struct process planner={0};
    uint32_t msg[3];
    bool bound=false;
    sendall(1,"pipe",4);
    for(;;){
        receive(0,msg,sizeof msg);
        uint32_t op=msg[0],n=msg[1],id=msg[2];
        if(op==0){
            CHECK(!planner.pid);
            return 0;
        }else if(op==1){
            CHECK(!planner.pid && n>0 && n<sizeof statement);
            receive(0,statement,n);
            CHECK(!memchr(statement,0,n));statement[n]=0;
            char *args[]={HOME_DIR "planner","--sql",statement,"","",HOME_DIR "schema.parquet",NULL};
            bound=false;
            planner=launch(args);
        }else if(op==2){
            CHECK(planner.pid && n>0 && n<=sizeof frame);
            receive(0,frame,n);
            sendall(planner.tx,frame,n);
        }else if(op==3){
            CHECK(planner.pid && n>0 && n<=sizeof frame);
            receive(planner.rx,frame,n);
            sendall(1,frame,n);
        }else if(op==4){
            CHECK(planner.pid);
            close(planner.tx);
            planner.tx=-1;
            CHECK(read(planner.rx,frame,1)==0);
            finish(planner,NULL);
            planner.pid=0;bound=true;
            sendall(1,"done",4);
        }else if(op==5){
            CHECK(!planner.pid && bound && n>0 && n<=MANY && id);
            char *args[MANY+6]={"./zero","--sql",statement,"",""};
            for(uint32_t j=0;j<n;j++){
                int k=snprintf(paths[j],sizeof paths[j],"/inputs/census/project/q%u/%04u.parquet",id,j);
                CHECK(k>0 && k<(int)sizeof paths[j]);
                args[j+5]=paths[j];
            }
            char reply[160];
            uint64_t start=stamp();
            struct process z=launch(args);
            close(z.tx);z.tx=-1;
            line(z.rx,reply,sizeof reply,false);
            finish(z,NULL);
            uint64_t info[]={stamp()-start,strlen(reply)};
            sendall(1,info,sizeof info);
            sendall(1,reply,info[1]);
            // The bound SQL remains immutable for repeated execution. Only a
            // fresh op 1 can replace it. Never retain data or query answers.
        }else CHECK(false);
    }
}
