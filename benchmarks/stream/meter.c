/* Benchmark tool only. Start a new SQL executable, preserve stdout and stderr,
 * and record the elapsed time and kernel resource counters for that process. */
#define _POSIX_C_SOURCE 200809L
#define _GNU_SOURCE
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static int64_t ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    return (int64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}
static int64_t us(struct timeval t) {
    return (int64_t)t.tv_sec * 1000000 + t.tv_usec;
}

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    int64_t start = ns();
    pid_t child = fork();
    if (!child) {
        execvp(argv[2], argv + 2);
        _exit(127);
    }
    int status;
    struct rusage r;
    if (child < 0 || wait4(child, &status, 0, &r) != child) return 1;
    int64_t elapsed = ns() - start;
    int code = WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
    FILE *out = fopen(argv[1], "w");
    if (!out) return 1;
    int rc = fprintf(out, "%d,%" PRId64 ",%" PRId64 ",%" PRId64 ",%ld\n",
                     code, elapsed, us(r.ru_utime), us(r.ru_stime), r.ru_maxrss);
    if (fclose(out) || rc < 0) return 1;
    return code;
}
