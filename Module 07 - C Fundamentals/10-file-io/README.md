# File I/O

## What You'll Learn
- How to open, read, write, and close files using `FILE*` and `<stdio.h>`
- Text mode vs. binary mode file operations
- Safe line-by-line reading with `fgets`
- Formatted file output with `fprintf` and parsing with `fscanf`
- Random access with `fseek`, `ftell`, and `rewind`
- Binary file I/O with `fread` and `fwrite`

## Explanation

File I/O in C is built around the `FILE` type — an opaque structure managed by the standard library that represents an open file. Think of a `FILE*` as a bookmark in a very large book. `fopen()` opens the book and places the bookmark at the beginning (or end, depending on the mode). Every read or write operation moves the bookmark forward. `fseek()` lets you jump the bookmark to any page. And `fclose()` is like closing the book — if you skip it, any data still in the internal buffer might never make it to disk.

The most important safety rule for file I/O is: always check the return value of `fopen`. If a file doesn't exist, permissions are wrong, or the disk is full, `fopen` returns `NULL`. Calling `fprintf` or `fread` on a `NULL` file pointer crashes your program immediately. This check is so fundamental that any C code without it is considered buggy by default.

Text files and binary files differ in how newlines are handled (on Windows, `\n` in text mode translates to `\r\n` on disk) and how data is encoded (text stores human-readable characters; binary stores raw bytes). Binary mode is faster and more compact for structured data (like arrays of structs), but the files aren't portable across different CPU architectures without careful attention to byte order (endianness) and struct padding. For maximum portability, text format is preferred for config files and logs; binary is preferred for large datasets and media files.

## Key Concepts

```c
#include <stdio.h>

/* Opening a file — always check for NULL! */
FILE *fp = fopen("data.txt", "r");   /* "r"=read, "w"=write, "a"=append */
if (fp == NULL) {
    perror("fopen");   /* prints system error message */
    return 1;
}
/* ... use file ... */
fclose(fp);   /* ALWAYS close — flushes buffers to disk */
```

```c
/* Writing text */
FILE *fp = fopen("out.txt", "w");
fprintf(fp, "Name: %s, Age: %d\n", "Alice", 20);  /* like printf to file */
fputs("a plain string\n", fp);                      /* no formatting */
fputc('Z', fp);                                     /* single character */
fclose(fp);
```

```c
/* Reading text safely */
FILE *fp = fopen("out.txt", "r");
char line[256];

while (fgets(line, sizeof(line), fp) != NULL) {
    /* fgets reads at most sizeof(line)-1 chars — SAFE, no overflow */
    /* line includes the '\n' character */
    printf("%s", line);
}
fclose(fp);
```

```c
/* Binary I/O — reading/writing raw bytes */
typedef struct { char name[32]; int age; } Record;
Record r = {"Bob", 25};

FILE *fp = fopen("data.bin", "wb");
fwrite(&r, sizeof(Record), 1, fp);   /* write 1 record */
fclose(fp);

Record r2;
fp = fopen("data.bin", "rb");
fread(&r2, sizeof(Record), 1, fp);   /* read 1 record */
fclose(fp);
```

```c
/* Random access */
fseek(fp, 0, SEEK_END);      /* jump to end */
long size = ftell(fp);       /* file size in bytes */
fseek(fp, 0, SEEK_SET);      /* jump back to start */
rewind(fp);                  /* same as SEEK_SET to 0 */
```

## Common Mistakes

**Mistake 1: Not checking `fopen` for `NULL`**
If the file can't be opened for any reason, `fopen` returns `NULL`. Using a `NULL` file pointer in any subsequent call crashes immediately.

```c
FILE *fp = fopen("nonexistent.txt", "r");
fprintf(fp, "hello\n");   /* CRASH: fp is NULL */

/* Correct */
FILE *fp = fopen("nonexistent.txt", "r");
if (fp == NULL) { perror("fopen"); return 1; }
fprintf(fp, "hello\n");   /* safe */
```

**Mistake 2: Using `gets()` or `scanf("%s")` — both overflow-prone**
`gets()` reads until newline with no length limit — banned in C11. `scanf("%s")` stops at whitespace but has no length limit. Both can overflow buffers.

```c
char buf[10];
gets(buf);           /* DANGEROUS: no length limit — NEVER USE */
scanf("%s", buf);    /* DANGEROUS: no length limit */

fgets(buf, sizeof(buf), stdin);   /* SAFE: reads at most 9 chars + '\0' */
scanf("%9s", buf);                /* SAFE: limit with format specifier */
```

**Mistake 3: Forgetting to call `fclose`**
Unclosed files can lose data (buffers not flushed), and each open file descriptor is a limited resource. Programs that open many files without closing them eventually fail.

```c
FILE *fp = fopen("log.txt", "a");
fprintf(fp, "event happened\n");
/* Missing fclose — data may not be written to disk! */

/* Fix: always close */
fclose(fp);
```

## Try It

1. Write a program that reads any text file and prints: number of lines, number of words, number of characters, and the longest line. Handle the case where the file doesn't exist gracefully.

2. Write a function `long file_size(const char *filename)` that returns the size of a file in bytes using `fseek` and `ftell`, without reading its contents.

3. Create a binary file storing 100 `int` values (0 through 99) with `fwrite`. Read them back with `fread` and verify they match. Then compare the file size to a text version of the same numbers — how much space does binary save?

## Summary

File I/O in C uses `FILE*` handles opened with `fopen` and closed with `fclose`. Always check `fopen` for `NULL`. Text mode uses `fprintf`/`fputs` for writing and `fgets` for safe line-by-line reading. Binary mode uses `fwrite`/`fread` for efficient bulk transfer of raw memory. `fseek`, `ftell`, and `rewind` provide random access within a file. The discipline of always closing files and always checking for errors separates robust C code from fragile code.
