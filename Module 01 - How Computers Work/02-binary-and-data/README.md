# Binary and Data

## What You'll Learn

- Why computers use binary (base-2) instead of decimal (base-10)
- How to convert between binary, decimal, and hexadecimal
- What bits, bytes, kilobytes, and megabytes mean
- How text, images, and other data are encoded as numbers
- What ASCII and Unicode are and why they exist

---

## Explanation

Computers are built from billions of tiny electronic switches called **transistors**. Each transistor has exactly two states: ON or OFF. This is why computers speak in **binary** — a number system with only two digits: `0` (off) and `1` (on). Everything a computer does — running programs, storing photos, playing music — ultimately boils down to enormous sequences of zeros and ones being switched on and off at incredible speed.

Think of it like light switches in a room. One switch gives you two states: light on or light off. Two switches give you four possible combinations (off-off, off-on, on-off, on-on). Eight switches give you 256 combinations. This is exactly how binary works. Each binary digit is called a **bit**, and eight bits grouped together form a **byte**. A single byte can represent 256 different values (0 through 255), which is enough to encode a single character of text, or a shade of red in an image.

Numbers in everyday life use **base-10** (decimal), meaning each digit position represents a power of 10 (ones, tens, hundreds, thousands…). Binary uses **base-2**, so each position represents a power of 2 (ones, twos, fours, eights, sixteens…). **Hexadecimal** (base-16) is a shorthand that programmers use because one hex digit maps cleanly to exactly four binary digits, making it far easier to read large binary numbers. You'll see hex everywhere in programming — in color codes (`#ff5733`), memory addresses, and file inspection tools.

Text is stored by mapping each character to a number. The oldest standard is **ASCII**, which maps 128 characters (English letters, digits, punctuation) to numbers 0–127. Because ASCII couldn't handle global languages, **Unicode** was created — a universal standard that can encode over 1.1 million characters covering virtually every human writing system. The most common encoding for Unicode on the web is **UTF-8**, which is backward-compatible with ASCII.

---

## Key Concepts

### Binary Counting

```
Decimal:   0   1   2   3   4   5   6   7   8   9  10  11  12  13  14  15
Binary:    0   1  10  11 100 101 110 111 1000 1001 1010 1011 1100 1101 1110 1111
Hex:       0   1   2   3   4   5   6   7   8    9    A    B    C    D    E    F
```

### Place Values in Binary

```
Binary number: 1 0 1 1 0 1
               │ │ │ │ │ └─ 2^0 = 1   × 1 =  1
               │ │ │ │ └─── 2^1 = 2   × 0 =  0
               │ │ │ └───── 2^2 = 4   × 1 =  4
               │ │ └─────── 2^3 = 8   × 1 =  8
               │ └───────── 2^4 = 16  × 0 =  0
               └─────────── 2^5 = 32  × 1 = 32
                                          ────
                                    Total = 45
```

So binary `101101` = decimal `45`.

### Converting Decimal to Binary

```
Divide by 2, record the remainder, repeat until quotient is 0:

45 ÷ 2 = 22 remainder 1  ← least significant bit
22 ÷ 2 = 11 remainder 0
11 ÷ 2 =  5 remainder 1
 5 ÷ 2 =  2 remainder 1
 2 ÷ 2 =  1 remainder 0
 1 ÷ 2 =  0 remainder 1  ← most significant bit

Read remainders bottom-to-top: 101101
```

### Hexadecimal Shorthand

```
Each hex digit = 4 binary digits (a "nibble")

Binary:  1010  1111
Hex:       A     F    → 0xAF = 175 in decimal

Web colors use 3 hex byte pairs (R, G, B):
  #FF5733 → Red=FF(255), Green=57(87), Blue=33(51)
```

### Units of Data

```
1 bit           = one binary digit (0 or 1)
8 bits          = 1 byte
1,024 bytes     = 1 kilobyte (KB)
1,024 KB        = 1 megabyte (MB)
1,024 MB        = 1 gigabyte (GB)
1,024 GB        = 1 terabyte (TB)

Note: Storage manufacturers use powers of 1,000 (decimal),
      while OSes often use powers of 1,024 (binary).
      This is why a "500 GB" drive shows ~465 GB in Windows.
```

### ASCII Table (partial)

```
Character | Decimal | Binary   | Hex
----------|---------|----------|----
'A'       |   65    | 01000001 | 41
'B'       |   66    | 01000010 | 42
'a'       |   97    | 01100001 | 61
'0'       |   48    | 00110000 | 30
' '       |   32    | 00100000 | 20
```

The string `"Hi"` in memory is: `01001000 01101001` (72, 105)

### Unicode and UTF-8

```
ASCII:    128 characters  (English only)
Unicode:  1,114,112 code points (all human languages + emoji)

UTF-8 encoding:
  - ASCII characters: 1 byte (backward compatible)
  - Common Latin/European chars: 2 bytes
  - Asian scripts: 3 bytes
  - Emoji and rare chars: 4 bytes

Example:
  'A'  → U+0041 → 0x41          (1 byte in UTF-8)
  '€'  → U+20AC → 0xE2 0x82 0xAC (3 bytes in UTF-8)
  '😀' → U+1F600 → 4 bytes in UTF-8
```

---

## Try It

### Exercise 1 — Binary Conversion by Hand

Convert the following decimal numbers to binary without a calculator. Then verify with Python:

```
Numbers to convert: 13, 42, 100, 255
```

Work it out on paper first, then check:

```python
# Run in Python (python3 in your terminal)
for n in [13, 42, 100, 255]:
    print(f"{n} in binary is {bin(n)}  (hex: {hex(n)})")
```

Expected output:
```
13 in binary is 0b1101    (hex: 0xd)
42 in binary is 0b101010  (hex: 0x2a)
100 in binary is 0b1100100  (hex: 0x64)
255 in binary is 0b11111111  (hex: 0xff)
```

Notice that `255` is `11111111` in binary — all 8 bits set. This is the maximum value of one byte and is why many limits in computing are 255 or 256.

---

### Exercise 2 — Text as Numbers

See how a string is stored as bytes in Python:

```python
# Open a Python shell: python3
message = "Hello"

# Get the bytes
print(list(message.encode('utf-8')))
# Output: [72, 101, 108, 108, 111]

# Show in hex
print([hex(b) for b in message.encode('utf-8')])
# Output: ['0x48', '0x65', '0x6c', '0x6c', '0x6f']

# Now try a string with non-ASCII characters
emoji = "Hi 😀"
print(list(emoji.encode('utf-8')))
# The emoji takes 4 bytes!
```

Look up the decimal values in an ASCII table and confirm they match the characters.

---

### Exercise 3 — Hex Color Codes

Web colors are 3 bytes written in hex (RRGGBB). Decode these colors:

```
#FF0000 → Red=255, Green=0,   Blue=0   → Pure Red
#00FF00 → Red=?,   Green=?,   Blue=?   → ?
#0000FF → Red=?,   Green=?,   Blue=?   → ?
#FFFFFF → Red=?,   Green=?,   Blue=?   → ?
#000000 → Red=?,   Green=?,   Blue=?   → ?
#FF8C00 → Red=?,   Green=?,   Blue=?   → (this is Dark Orange — verify!)
```

Verify in Python:
```python
color = "FF8C00"
r = int(color[0:2], 16)
g = int(color[2:4], 16)
b = int(color[4:6], 16)
print(f"R={r}, G={g}, B={b}")
```

---

## Summary

Computers represent all data — numbers, text, images, video — as binary: sequences of 0s and 1s that map directly to the on/off states of transistors. Eight bits form a byte, and bytes can be grouped into kilobytes, megabytes, and beyond. Understanding binary and hexadecimal gives you a fundamental insight into how computers store and manipulate information at the hardware level, and it explains many constraints and conventions you'll encounter throughout your programming career.
