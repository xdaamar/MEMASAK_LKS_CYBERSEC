/* Lab 20 — Format string vulnerability membaca flag di memori proses. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

char flag_buf[128];

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    const char *flag = getenv("LAB_FLAG");
    if (flag) {
        strncpy(flag_buf, flag, sizeof(flag_buf) - 1);
        flag_buf[sizeof(flag_buf) - 1] = '\0';
    }
    char buf[256];
    printf("Masukkan pesan: ");
    if (!fgets(buf, sizeof(buf), stdin)) {
        return 0;
    }
    printf(buf);
    putchar('\n');
    return 0;
}
