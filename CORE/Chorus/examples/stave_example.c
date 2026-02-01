#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* SML safety macro - ensures every voice runs under a validation marker */
#define SML_VALIDATE() /* ⟦Σ: VALIDATED⟧ */ (void)0

#define MAX_VOICES 8
#define MAX_STAVES 8

/* Chorus Runtime Functions */
void hive_hum(const char* message) {
    printf("%s\n", message);
}

void hive_echo(const char* message) {
    printf("%s\n", message);
}

const char* hive_concat(const char* a, const char* b) {
    static char buffer[1024];
    snprintf(buffer, sizeof(buffer), "%s%s", a, b);
    return buffer;
}

const char* int_to_string(int value) {
    static char buffer[32];
    snprintf(buffer, sizeof(buffer), "%d", value);
    return buffer;
}

/* Minimal stave runtime: portrait for old CPUs (sequential, low-mem) */
typedef struct {
    const char* name;
    const char* meta;
    int (*voices[MAX_VOICES])(void);
    int voice_count;
    int priority; /* higher runs first */
} chorus_stave_t;

void play_stave(const chorus_stave_t* stave) {
    if (!stave) return;
    for (int i = 0; i < stave->voice_count && i < MAX_VOICES; ++i) {
        SML_VALIDATE();
        if (stave->voices[i]) stave->voices[i]();
    }
}

void run_staves(chorus_stave_t* staves, int count) {
    /* simple in-place selection sort by priority desc */
    for (int i = 0; i < count - 1; ++i) {
        int best = i;
        for (int j = i + 1; j < count; ++j) {
            if (staves[j].priority > staves[best].priority) best = j;
        }
        if (best != i) {
            chorus_stave_t tmp = staves[i]; staves[i] = staves[best]; staves[best] = tmp;
        }
    }
    for (int i = 0; i < count; ++i) {
        play_stave(&staves[i]);
    }
}

/* Chorus Compiler API */
const char* compiler_compile_buffer(const char* src) {
    static char result[4096];
    snprintf(result, sizeof(result), "Compiled: %d chars", (int)strlen(src));
    return result;
}

/* Generated Chorus Functions */
/* Forward Declarations */
int voice_bg_tick(void);
int voice_bg_tock(void);
int voice_helper(void);
int voice_main(void);

int voice_main(void) {
    hive_hum("Main voice in top-level (also valid outside stave)");
    return 0;
}

int voice_helper(void) {
    hive_hum("Helper voice in top-level");
    return 0;
}

int voice_bg_tick(void) {
    hive_hum("Background tick");
    return 0;
}

int voice_bg_tock(void) {
    hive_hum("Background tock");
    return 0;
}

/* Stave table and initializer */
static chorus_stave_t chorus_staves[MAX_STAVES];

void init_staves() {
    /* Stave: chorus_main meta: priority=high, sequential=true */
    chorus_staves[0].name = "chorus_main";
    chorus_staves[0].meta = "priority=high, sequential=true";
    chorus_staves[0].voice_count = 2;
    chorus_staves[0].voices[0] = voice_main;
    chorus_staves[0].voices[1] = voice_helper;
    for (int _i = 2; _i < MAX_VOICES; ++_i) chorus_staves[0].voices[_i] = NULL;
    chorus_staves[0].priority = 10;

    /* Stave: background meta: priority=low, sequential=true */
    chorus_staves[1].name = "background";
    chorus_staves[1].meta = "priority=low, sequential=true";
    chorus_staves[1].voice_count = 2;
    chorus_staves[1].voices[0] = voice_bg_tick;
    chorus_staves[1].voices[1] = voice_bg_tock;
    for (int _i = 2; _i < MAX_VOICES; ++_i) chorus_staves[1].voices[_i] = NULL;
    chorus_staves[1].priority = 1;

}

int main(int argc, char* argv[]) {
    init_staves();
    run_staves(chorus_staves, 2);
    return 0;
}
