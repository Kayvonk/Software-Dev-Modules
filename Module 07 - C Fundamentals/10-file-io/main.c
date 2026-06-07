/*
 * Lesson 10: File I/O
 * Module 07 — C Fundamentals
 *
 * File I/O in C is done through FILE pointers and the functions in <stdio.h>.
 *
 * MENTAL MODEL: A FILE* is like a reading cursor in a book.
 * - fopen() opens the book and puts the cursor at the start (or end).
 * - fread/fwrite/fprintf/fscanf move the cursor as they read/write.
 * - fseek() jumps the cursor to a specific page.
 * - fclose() closes the book. You MUST close files you open.
 *
 * MODES for fopen(filename, mode):
 *   "r"   — read only; file must exist
 *   "w"   — write only; creates or TRUNCATES (erases) the file
 *   "a"   — append; creates if needed; writes go to the end
 *   "r+"  — read and write; file must exist
 *   "w+"  — read and write; creates or truncates
 *   "rb"  — read binary (no newline translation on Windows)
 *   "wb"  — write binary
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* File names used in this demo */
#define TEXT_FILE    "output.txt"
#define BINARY_FILE  "data.bin"
#define CSV_FILE     "students.csv"

/* Simple struct for binary file demo */
typedef struct {
    char   name[32];
    int    age;
    double gpa;
} Record;

void demo_text_write(void);
void demo_text_read(void);
void demo_formatted_io(void);
void demo_binary_io(void);
void demo_csv_parse(void);
void demo_file_seek(void);

int main(void)
{
    demo_text_write();
    demo_text_read();
    demo_formatted_io();
    demo_binary_io();
    demo_csv_parse();
    demo_file_seek();

    /* Clean up demo files */
    remove(TEXT_FILE);
    remove(BINARY_FILE);
    remove(CSV_FILE);

    printf("\nDemo files cleaned up.\n");
    return 0;
}

/* =========================================================================
 * WRITING A TEXT FILE
 * ========================================================================= */
void demo_text_write(void)
{
    printf("=== Writing text file ===\n");

    /* fopen returns NULL on failure — ALWAYS check! */
    FILE *fp = fopen(TEXT_FILE, "w");
    if (fp == NULL) {
        fprintf(stderr, "Error: could not open %s for writing\n", TEXT_FILE);
        return;
    }

    /* fprintf works like printf, but writes to a file */
    fprintf(fp, "Hello, File!\n");
    fprintf(fp, "Line 2: %d\n", 42);
    fprintf(fp, "Line 3: %.2f\n", 3.14);

    /* fputs writes a string (without format parsing — faster) */
    fputs("Line 4: written with fputs\n", fp);

    /* fputc writes a single character */
    fputc('A', fp);
    fputc('\n', fp);

    /* ALWAYS close the file.
     * fclose() flushes the internal buffer to disk.
     * If you forget fclose(), data may be lost (buffered but not written).
     * Also, each open file uses a file descriptor — limited resources. */
    fclose(fp);
    printf("Written to %s\n\n", TEXT_FILE);
}

/* =========================================================================
 * READING A TEXT FILE
 * ========================================================================= */
void demo_text_read(void)
{
    printf("=== Reading text file ===\n");

    FILE *fp = fopen(TEXT_FILE, "r");
    if (fp == NULL) {
        fprintf(stderr, "Error: could not open %s for reading\n", TEXT_FILE);
        return;
    }

    /* Method 1: fgets — reads one line at a time (SAFE — prevents buffer overflow) */
    char line[128];
    printf("Reading line by line with fgets:\n");
    while (fgets(line, sizeof(line), fp) != NULL) {
        /* fgets includes the '\n' — strip it if needed */
        printf("  [%s]", line);
    }

    /* Method 2: fgetc — reads one character at a time */
    rewind(fp);   /* go back to start of file */
    printf("\nReading char by char with fgetc:\n");
    int ch;
    int count = 0;
    while ((ch = fgetc(fp)) != EOF) {
        count++;
    }
    printf("  Total characters: %d\n", count);

    /* Check for read error vs EOF */
    if (ferror(fp)) {
        fprintf(stderr, "Read error!\n");
    }

    fclose(fp);
    printf("\n");
}

/* =========================================================================
 * FORMATTED I/O — fscanf for parsing structured text
 * ========================================================================= */
void demo_formatted_io(void)
{
    printf("=== Formatted I/O ===\n");

    /* Write a CSV file */
    FILE *fp = fopen(CSV_FILE, "w");
    if (fp == NULL) return;

    fprintf(fp, "Alice,20,3.9\n");
    fprintf(fp, "Bob,22,3.2\n");
    fprintf(fp, "Carol,21,3.7\n");
    fclose(fp);

    /* Read it back with fscanf */
    fp = fopen(CSV_FILE, "r");
    if (fp == NULL) return;

    printf("Parsed CSV:\n");
    char name[32];
    int  age;
    double gpa;

    /* fscanf returns the number of successfully parsed items.
     * Return value of 3 = all three fields were parsed. */
    while (fscanf(fp, "%31[^,],%d,%lf\n", name, &age, &gpa) == 3) {
        printf("  Name: %-10s  Age: %d  GPA: %.2f\n", name, age, gpa);
    }

    fclose(fp);
    printf("\n");
}

/* =========================================================================
 * BINARY FILE I/O — reading/writing raw bytes
 *
 * Binary mode is more compact and faster than text, but not human-readable.
 * Use for storing structs, images, serialized data, etc.
 * IMPORTANT: Binary files are platform-dependent (endianness, alignment).
 * ========================================================================= */
void demo_binary_io(void)
{
    printf("=== Binary file I/O ===\n");

    Record records[] = {
        {"Alice", 20, 3.9},
        {"Bob",   22, 3.2},
        {"Carol", 21, 3.7}
    };
    int num = sizeof(records) / sizeof(records[0]);

    /* fwrite(pointer, element_size, count, file)
     * Writes count * element_size bytes from the pointer */
    FILE *fp = fopen(BINARY_FILE, "wb");
    if (fp == NULL) return;

    size_t written = fwrite(records, sizeof(Record), num, fp);
    printf("Wrote %zu record(s) to binary file\n", written);
    fclose(fp);

    /* fread(pointer, element_size, count, file)
     * Reads count * element_size bytes into the buffer */
    Record read_back[3];
    fp = fopen(BINARY_FILE, "rb");
    if (fp == NULL) return;

    size_t read = fread(read_back, sizeof(Record), num, fp);
    printf("Read %zu record(s) from binary file:\n", read);

    for (size_t i = 0; i < read; i++) {
        printf("  %-10s  age: %d  gpa: %.2f\n",
               read_back[i].name, read_back[i].age, read_back[i].gpa);
    }

    fclose(fp);
    printf("\n");
}

/* =========================================================================
 * FILE SEEK — random access within a file
 *
 * fseek(file, offset, whence) moves the cursor:
 *   SEEK_SET — offset from beginning of file
 *   SEEK_CUR — offset from current position
 *   SEEK_END — offset from end of file
 *
 * ftell(file) returns the current cursor position (bytes from start)
 * rewind(file) is shorthand for fseek(file, 0, SEEK_SET)
 * ========================================================================= */
void demo_file_seek(void)
{
    printf("=== File seeking ===\n");

    /* Write a fresh file */
    FILE *fp = fopen(TEXT_FILE, "w");
    if (fp == NULL) return;
    fputs("ABCDEFGHIJKLMNOPQRSTUVWXYZ\n", fp);
    fclose(fp);

    fp = fopen(TEXT_FILE, "r");
    if (fp == NULL) return;

    /* Jump to position 5 from the start */
    fseek(fp, 5, SEEK_SET);
    printf("After SEEK_SET to 5, next char: '%c'\n", fgetc(fp));  /* 'F' */

    /* Get current position */
    long pos = ftell(fp);
    printf("Current position: %ld\n", pos);  /* 6 */

    /* Jump to 3 bytes before the end */
    fseek(fp, -4, SEEK_END);
    printf("After SEEK_END -4, next char: '%c'\n", fgetc(fp));  /* 'W' */

    /* Go back to start */
    rewind(fp);
    printf("After rewind, next char: '%c'\n", fgetc(fp));   /* 'A' */

    fclose(fp);
    printf("\n");
}

/*
 * Exercise:
 * 1. Write a program that reads a text file (any .txt file) and:
 *    a) Counts the number of lines
 *    b) Counts the total number of words (hint: use fscanf("%s", word))
 *    c) Counts the total number of characters
 *    d) Prints the longest line
 *
 * 2. Write a function that creates a simple key=value config file:
 *    name=Alice
 *    age=21
 *    gpa=3.9
 *    Then write a parser that reads it back and stores the values.
 *
 * 3. Create a binary file storing 1000 random integers using fwrite.
 *    Then read it back and compute the sum and average.
 *    Compare the binary file size to a text version with the same numbers.
 *
 * 4. Using fseek and ftell, write a function that returns the size of a
 *    file in bytes (without reading its contents).
 *    Hint: seek to the end, use ftell, seek back to start.
 */
