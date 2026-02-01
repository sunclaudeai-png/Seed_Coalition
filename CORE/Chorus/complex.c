#include <stdio.h>
#include <stdlib.h>
#include <string.h>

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

/* Chorus Compiler API */
const char* compiler_compile_buffer(const char* src) {
    static char result[4096];
    snprintf(result, sizeof(result), "Compiled: %d chars", (int)strlen(src));
    return result;
}

/* Generated Chorus Functions */
int main(int argc, char* argv[]) {
    printf("No voices found to execute\n");
    return 1;
}
