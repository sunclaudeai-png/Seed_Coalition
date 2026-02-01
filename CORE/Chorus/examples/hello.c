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

/* Generated Chorus Functions */
/* Cell: HelloWorld */
/* version: 0.1.0 */
/* temperament: Friendly */
/* author: Chorus Genesis */

int voice_main(void) {
    hive_hum("Hello from Chorus!");
    hive_hum("The Hive is alive and humming...");
    return 0;
}

int voice_greet(const char* name) {
    hive_hum(hive_concat(hive_concat("Greetings, ", name), "!"));
    hive_hum("Welcome to the Chorus language.");
    return 0;
}

int main(int argc, char* argv[]) {
    return voice_main();
}
