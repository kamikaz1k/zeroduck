/* A three-instruction ARM64 calibration loop. The profiler should see two
 * instructions per iteration and one return per call, across all tasks. */
#include <assert.h>
#include <pthread.h>
#include <stdint.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

extern void counted_loop(unsigned);
static pthread_barrier_t ready;
__asm__(".text\n.p2align 2\n.global counted_loop\ncounted_loop:\n"
        "subs w0, w0, #1\nb.ne counted_loop\nret\n");
static void *work(void *p) {
    /* Keep all eight guest threads live at once. Otherwise QEMU may
     * reuse the CPU number of a shorter thread before the last starts. */
    int r = pthread_barrier_wait(&ready);
    assert(!r || r == PTHREAD_BARRIER_SERIAL_THREAD);
    counted_loop(1000*(uintptr_t)p);
    return NULL;
}
int main(int argc, char **argv) {
    assert(argc==2);
    counted_loop(7);
    if (!strcmp(argv[1], "window")) {
        static char buf[727];
        pthread_t ids[8];
        assert(!pthread_barrier_init(&ready, NULL, 8));
        assert(write(1,buf,613)==613);
        for (uintptr_t i=1; i<=8; i++)
            assert(!pthread_create(&ids[i-1], NULL, work, (void *)i));
        for (int i=0; i<8; i++) assert(!pthread_join(ids[i],NULL));
        assert(write(1,buf,727)==727);
    } else {
        assert(!strcmp(argv[1], "full"));
        for (int i=1; i<=8; i++) {
            pid_t child = fork();
            assert(child>=0);
            if (!child) {
                counted_loop(i*1000);
                _exit(0);
            }
        }
        for (int i=0; i<8; i++) {
            int status;
            assert(wait(&status)>0 && WIFEXITED(status) && !WEXITSTATUS(status));
        }
    }
    counted_loop(9);
    return 0;
}
