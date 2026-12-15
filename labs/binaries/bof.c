/* Lab 19 — Stack buffer overflow klasik (x86_64, no PIE, no stack protector). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

__attribute__((noinline)) void win(void) {
    const char *flag = getenv("LAB_FLAG");
    if (!flag) {
        flag = "LKS{flag_tidak_tersedia}";
    }
    const char *msg = "\n[+] Akses istimewa tercapai. Flag: ";
    write(1, msg, strlen(msg));
    write(1, flag, strlen(flag));
    write(1, "\n", 1);
    _exit(0);
}

__attribute__((noinline)) void vuln(void) {
    char buf[64];
    const char *prompt = "Masukkan nama panggilan: ";
    write(1, prompt, strlen(prompt));
    ssize_t n = read(0, buf, 240);
    if (n <= 0) {
        return;
    }
    const char *hello = "Halo, ";
    write(1, hello, strlen(hello));
    write(1, buf, (size_t)n);
    write(1, "!\n", 2);
}

int main(void) {
    vuln();
    return 0;
}
