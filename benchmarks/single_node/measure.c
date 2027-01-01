/* Linux-only timing shim. Instrument the actual binaries without modifying
 * them. Parent and engine have disjoint affinity during the startup probe.
 * The result and stderr fds are regular files opened before this timer.
 */
#define _GNU_SOURCE
#include <errno.h>
#include <inttypes.h>
#include <poll.h>
#include <sched.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/inotify.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void fail(const char *s) { perror(s); exit(121); }

static int64_t tick(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC_RAW, &t)) fail("clock");
    return (int64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}

static void pin(int start, int n) {
    cpu_set_t mask;
    CPU_ZERO(&mask);
    for (int i = 0; i < n; i++) CPU_SET(start + i, &mask);
    if (sched_setaffinity(0, sizeof mask, &mask)) fail("affinity");
}

static int64_t usec(struct timeval t) {
    return (int64_t)t.tv_sec * 1000000 + t.tv_usec;
}

int main(int argc, char **argv) {
    /* NCPUS OBSERVED_PATH|- CSV_FILE STDERR_FILE COMMAND ... */
    if (argc < 6) return 120;
    const int n = atoi(argv[1]);
    if (n != 1 && n != 4 && n != 8) return 120;
    cpu_set_t allowed;
    if (sched_getaffinity(0, sizeof allowed, &allowed)) fail("getaffinity");
    int available = CPU_COUNT(&allowed);
    if (available < n || available < 2) return 120;
    for (int i = 0; i < available; i++) if (!CPU_ISSET(i, &allowed)) return 120;
    const int probe = argv[2][0] != '-';
    int watch = -1;
    if (probe) {
        watch = inotify_init1(IN_CLOEXEC);
        if (watch < 0 || inotify_add_watch(watch, argv[2], IN_OPEN | IN_ONESHOT) < 0)
            fail("watch");
    }
    FILE *out = fopen(argv[3], "wb"), *err = fopen(argv[4], "wb");
    if (!out || !err) fail("result");
    /* A single observer on the last CPU, otherwise idle while the CLI runs.
     * Pin the child before exec. Include fork, redirection and affinity. */
    pin(available - 1, 1);
    const int64_t start = tick();
    pid_t pid = fork();
    if (pid < 0) fail("fork");
    if (pid == 0) {
        pin(0, n);
        if (dup2(fileno(out), 1) < 0 || dup2(fileno(err), 2) < 0) _exit(124);
        close(fileno(out));
        close(fileno(err));
        execv(argv[5], argv + 5);
        _exit(125);
    }
    int64_t opened = 0;
    if (probe) {
        struct pollfd fd = { .fd = watch, .events = POLLIN };
        struct inotify_event event;
        if (poll(&fd, 1, 5000) == 1 && (fd.revents & POLLIN) &&
            read(watch, &event, sizeof event) == sizeof event && (event.mask & IN_OPEN))
            opened = tick() - start;
    }
    struct rusage r;
    int status;
    if (wait4(pid, &status, 0, &r) != pid) fail("wait4");
    const int64_t wall = tick() - start;
    if (probe && !opened) {
        fprintf(stderr, "first open not observed\n");
        return 123;
    }
    if (watch != -1) close(watch);
    if (fclose(out) || fclose(err)) fail("close");
    printf("%" PRId64 " %" PRId64 " %" PRId64 " %ld %ld %ld %ld %ld %d\n",
           wall, opened, usec(r.ru_utime) + usec(r.ru_stime), r.ru_maxrss,
           r.ru_minflt, r.ru_majflt, r.ru_inblock, r.ru_oublock,
           WIFEXITED(status) ? WEXITSTATUS(status) : -WTERMSIG(status));
    return 0;
}
