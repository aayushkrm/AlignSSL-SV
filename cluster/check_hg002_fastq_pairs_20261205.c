#define _POSIX_C_SOURCE 200809L
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <zlib.h>

#define LINE_CAP 8192

typedef struct {
    uint64_t count;
    size_t min_len;
    size_t max_len;
} stats_t;

static int read_line(gzFile stream, char *buf, const char *path,
                     uint64_t record, int line_number) {
    if (gzgets(stream, buf, LINE_CAP) == NULL) {
        int errnum = Z_OK;
        const char *message = gzerror(stream, &errnum);
        if (gzeof(stream) && (errnum == Z_OK || errnum == Z_STREAM_END))
            return 0;
        fprintf(stderr, "gzip read error in %s at record=%" PRIu64
                        " line=%d: %s\n",
                path, record, line_number, message ? message : "unknown");
        return -1;
    }
    size_t n = strlen(buf);
    if (n == 0) {
        fprintf(stderr, "empty FASTQ line in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    if (buf[n - 1] != '\n' && !gzeof(stream)) {
        fprintf(stderr, "FASTQ line exceeds %d bytes in %s at record=%" PRIu64 "\n",
                LINE_CAP - 1, path, record);
        return -1;
    }
    while (n > 0 && (buf[n - 1] == '\n' || buf[n - 1] == '\r'))
        buf[--n] = '\0';
    return 1;
}

static int normalized_name(const char *header, int expected_mate,
                           char *out, size_t out_cap, uint64_t record,
                           const char *path) {
    if (header[0] != '@') {
        fprintf(stderr, "header does not start with @ in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    char copy[LINE_CAP];
    if (snprintf(copy, sizeof(copy), "%s", header + 1) >= (int)sizeof(copy)) {
        fprintf(stderr, "header exceeds limit in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    char *save = NULL;
    char *name = strtok_r(copy, " \t", &save);
    char *mate_field = strtok_r(NULL, " \t", &save);
    if (name == NULL || name[0] == '\0') {
        fprintf(stderr, "empty read name in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    size_t n = strlen(name);
    if (n >= 2 && name[n - 2] == '/' && (name[n - 1] == '1' || name[n - 1] == '2')) {
        int suffix_mate = name[n - 1] - '0';
        if (suffix_mate != expected_mate) {
            fprintf(stderr, "wrong /%d suffix in %s at record=%" PRIu64 "\n",
                    suffix_mate, path, record);
            return -1;
        }
        name[n - 2] = '\0';
        n -= 2;
    }
    if (mate_field != NULL && (mate_field[0] == '1' || mate_field[0] == '2') &&
        mate_field[1] == ':' && mate_field[0] - '0' != expected_mate) {
        fprintf(stderr, "wrong CASAVA mate field in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    if (n == 0 || n + 1 > out_cap) {
        fprintf(stderr, "invalid normalized read name in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    memcpy(out, name, n + 1);
    return 0;
}

static int read_record(gzFile stream, const char *path, int mate,
                       uint64_t record, char *name_out, size_t name_cap,
                       size_t *sequence_len) {
    char header[LINE_CAP], sequence[LINE_CAP], plus[LINE_CAP], quality[LINE_CAP];
    int status = read_line(stream, header, path, record, 1);
    if (status <= 0)
        return status;
    if (read_line(stream, sequence, path, record, 2) != 1 ||
        read_line(stream, plus, path, record, 3) != 1 ||
        read_line(stream, quality, path, record, 4) != 1) {
        fprintf(stderr, "truncated FASTQ record in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    if (plus[0] != '+') {
        fprintf(stderr, "plus line does not start with + in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    size_t seq_len = strlen(sequence);
    if (seq_len == 0 || seq_len != strlen(quality)) {
        fprintf(stderr, "sequence/quality length mismatch in %s at record=%" PRIu64 "\n",
                path, record);
        return -1;
    }
    if (normalized_name(header, mate, name_out, name_cap, record, path) != 0)
        return -1;
    *sequence_len = seq_len;
    return 1;
}

static int close_stream(gzFile stream, const char *path) {
    int status = gzclose(stream);
    if (status != Z_OK) {
        fprintf(stderr, "gzip close/CRC error in %s (zlib status %d)\n", path, status);
        return -1;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 3) {
        fprintf(stderr, "usage: %s R1.fastq.gz R2.fastq.gz\n", argv[0]);
        return 2;
    }
    gzFile r1 = gzopen(argv[1], "rb");
    if (r1 == NULL) {
        fprintf(stderr, "cannot open %s\n", argv[1]);
        return 2;
    }
    gzFile r2 = gzopen(argv[2], "rb");
    if (r2 == NULL) {
        fprintf(stderr, "cannot open %s\n", argv[2]);
        gzclose(r1);
        return 2;
    }

    stats_t s1 = {0, SIZE_MAX, 0};
    stats_t s2 = {0, SIZE_MAX, 0};
    int failed = 0;
    for (uint64_t record = 1; ; ++record) {
        char name1[LINE_CAP], name2[LINE_CAP];
        size_t len1 = 0, len2 = 0;
        int a = read_record(r1, argv[1], 1, record, name1, sizeof(name1), &len1);
        int b = read_record(r2, argv[2], 2, record, name2, sizeof(name2), &len2);
        if (a == 0 && b == 0)
            break;
        if (a != 1 || b != 1) {
            if (a == 0 || b == 0)
                fprintf(stderr, "R1/R2 record counts differ at pair=%" PRIu64 "\n", record);
            failed = 1;
            break;
        }
        if (strcmp(name1, name2) != 0) {
            fprintf(stderr, "R1/R2 name/order mismatch at pair=%" PRIu64 ": %s != %s\n",
                    record, name1, name2);
            failed = 1;
            break;
        }
        ++s1.count;
        ++s2.count;
        if (len1 < s1.min_len) s1.min_len = len1;
        if (len1 > s1.max_len) s1.max_len = len1;
        if (len2 < s2.min_len) s2.min_len = len2;
        if (len2 > s2.max_len) s2.max_len = len2;
    }
    if (close_stream(r1, argv[1]) != 0) failed = 1;
    if (close_stream(r2, argv[2]) != 0) failed = 1;
    if (failed || s1.count == 0)
        return 1;

    printf("paired_records\t%" PRIu64 "\n", s1.count);
    printf("r1_read_length_min\t%zu\n", s1.min_len);
    printf("r1_read_length_max\t%zu\n", s1.max_len);
    printf("r2_read_length_min\t%zu\n", s2.min_len);
    printf("r2_read_length_max\t%zu\n", s2.max_len);
    printf("pair_name_order\tPASS\n");
    printf("gzip_streams\tPASS\n");
    return 0;
}
