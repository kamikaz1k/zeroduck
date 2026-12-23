// External Linux launcher. Apply only to the newly launched process tree.
#include <sys/prctl.h>
#include <stdio.h>
#include <unistd.h>
#include <string.h>
int main(int argc,char **argv) {
    if(argc<3) return 2;
    if(!strcmp(argv[1],"small")) {
        if(prctl(PR_SET_THP_DISABLE,1,0,0,0) || prctl(PR_GET_THP_DISABLE,0,0,0,0)!=1){
            perror("disable transparent huge pages"); return 3;
        }
    } else if(strcmp(argv[1],"default")) return 2;
    execvp(argv[2],argv+2);
    perror("exec");return 4;
}
