/* Diagnostic only. QEMU 7.2 linux-user, ARM64 ELF executables. Counts
 * guest instruction dispatches, never elapsed time or hardware cycles. */
#include <qemu-plugin.h>
#include <assert.h>
#include <pthread.h>
#include <stdatomic.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>

QEMU_PLUGIN_EXPORT int qemu_plugin_version = QEMU_PLUGIN_VERSION;

enum { MAX_FORKS = 16, MAX_THREADS = 128 };
static uint64_t first, last;
static size_t slots;
static pid_t original;
static int gated;
static _Atomic unsigned phase;
static _Atomic unsigned *workers;
static uint64_t *shared, *local;
static uint64_t *bank[MAX_THREADS];
static const char *out;

/* ZeroDuck's SQL scans fork workers. Start each child on a fresh row of
 * a shared mapping. It never inherits the parent's counters. */
static void child(void) {
    unsigned k = atomic_fetch_add(workers, 1);
    if (k >= MAX_FORKS) _exit(120);
    local = shared + slots*k;
}
static void process_hit(unsigned cpu, void *index) {
    local[(uintptr_t)index]++;
}

/* In the resident CLI each guest thread has its own index. calloc leaves
 * unused counters uncommitted. The last slot counts other images. */
static void thread_hit(unsigned cpu, void *index) {
    if (atomic_load_explicit(&phase, memory_order_relaxed) != 1) return;
    assert(cpu < MAX_THREADS);
    if (!bank[cpu]) {
        bank[cpu] = calloc(slots, sizeof(uint64_t));
        assert(bank[cpu]);
    }
    bank[cpu][(uintptr_t)index]++;
}

static void observe(qemu_plugin_id_t id, struct qemu_plugin_tb *tb) {
    size_t n = qemu_plugin_tb_n_insns(tb);
    for (size_t i = 0; i < n; i++) {
        struct qemu_plugin_insn *insn = qemu_plugin_tb_get_insn(tb, i);
        uint64_t pc = qemu_plugin_insn_vaddr(insn);
        assert(!(pc & 3) && qemu_plugin_insn_size(insn)==4);
        uintptr_t k = pc >= first && pc < last ? (pc-first)/4 : slots-1;
        qemu_plugin_register_vcpu_insn_exec_cb(insn, gated ? thread_hit : process_hit,
                                               QEMU_PLUGIN_CB_NO_REGS, (void *)k);
    }
}

/* Each .print delimiter produces one stdout write of a unique length.
 * CSV is written to a different descriptor. Stop before .quit. */
static void mark(qemu_plugin_id_t id, unsigned cpu, int64_t nr,
                 uint64_t fd, uint64_t buf, uint64_t size, uint64_t d,
                 uint64_t e, uint64_t f, uint64_t g, uint64_t h) {
    if (nr != 64 || fd != 1) return;
    if (size == 613) { assert(phase == 0); phase = 1; }
    else if (size == 727) { assert(phase == 1); phase = 2; }
}
static void done(qemu_plugin_id_t id, void *unused) {
    if (getpid() != original) return;
    uint64_t *total = calloc(slots, sizeof(uint64_t));
    assert(total);
    unsigned count = 0;
    if (gated) {
        assert(phase == 2);
    } else {
        assert(*workers <= MAX_FORKS);
        for (unsigned i = 0; i < *workers; i++) bank[i] = shared + slots*i;
    }
    FILE *file = fopen(out, "w");
    assert(file);
    for (unsigned i = 0; i < MAX_THREADS; i++) if (bank[i]) {
        uint64_t n = 0;
        for (size_t k = 0; k < slots; k++) {
            total[k] += bank[i][k];
            n += bank[i][k];
        }
        assert(n);
        fprintf(file, "worker,%u,%lu\n", i, n);
        count++;
    }
    assert(count);
    fprintf(file, "outside,0,%lu\n", total[slots-1]);
    for (size_t k = 0; k < slots-1; k++)
        if (total[k]) fprintf(file, "pc,%lx,%lu\n", first + 4*k, total[k]);
    assert(!ferror(file) && !fclose(file));
}

QEMU_PLUGIN_EXPORT int qemu_plugin_install(qemu_plugin_id_t id, const qemu_info_t *info,
                                           int argc, char **argv) {
    assert(!info->system_emulation && !strcmp(info->target_name, "aarch64"));
    assert(argc == 4);
    original = getpid();
    assert(!strncmp(argv[0], "first=", 6) && !strncmp(argv[1], "last=", 5));
    assert(!strncmp(argv[2], "out=", 4) && !strncmp(argv[3], "mode=", 5));
    first = strtoull(argv[0]+6, NULL, 0);
    last = strtoull(argv[1]+5, NULL, 0);
    assert(first < last && !((first|last)&3) && last-first < (64ul<<20));
    slots = (last-first)/4+1;
    out = strdup(argv[2]+4);
    gated = !strcmp(argv[3]+5, "window");
    if (gated) {
        qemu_plugin_register_vcpu_syscall_cb(id, mark);
    } else {
        assert(!strcmp(argv[3]+5, "full"));
        shared = mmap(NULL, MAX_FORKS*slots*8+64, PROT_READ|PROT_WRITE,
                      MAP_SHARED|MAP_ANONYMOUS, -1, 0);
        assert(shared != MAP_FAILED);
        workers = (void *)(shared+MAX_FORKS*slots);
        atomic_init(workers, 1);
        local = shared;
        assert(!pthread_atfork(NULL, NULL, child));
    }
    qemu_plugin_register_vcpu_tb_trans_cb(id, observe);
    qemu_plugin_register_atexit_cb(id, done, NULL);
    return 0;
}
