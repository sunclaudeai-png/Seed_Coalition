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
/* Cell: ComplexExample */
/* version: 1.0 */
/* temperament: Demonstrative */
/* author: Chorus Team */

int voice_main(void) {
    hive_hum("Complex Chorus Example");
    /* TODO: assignment */ result = calculate(10, 5);
    hive_hum(hive_concat("10 + 5 = ", result));
    check_number(result);
    check_number(/* unsupported expr: UnaryOp */);
    /* weave: concurrent execution */
    task_one();
    task_two();
    return 0;
}

int voice_calculate(int a, int b) {
    /* TODO: assignment */ sum = hive_concat(a, b);
    hive_echo(sum);
    return 0;
}

int voice_check_number(int num) {
    if ((num > 0)) {
        hive_hum(hive_concat(hive_concat("Number ", num), " is positive"));
    } else {
        if ((num < 0)) {
            hive_hum(hive_concat(hive_concat("Number ", num), " is negative"));
        } else {
            hive_hum("Number is zero");
        }
    }
    return 0;
}

int voice_task_one(void) {
    hive_hum("Task one executing...");
    /* TODO: assignment */ counter = 0;
    /* unsupported stmt: RecurStmt */
    return 0;
}

int voice_task_two(void) {
    hive_hum("Task two executing...");
    /* TODO: assignment */ items = /* unsupported expr: ListExpr */;
    hive_hum(hive_concat("Processing items: ", items));
    return 0;
}

int main(int argc, char* argv[]) {
    return voice_main();
}
