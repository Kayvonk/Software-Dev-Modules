# Hardware and the CPU

## What You'll Learn

- What the major physical components of a computer are and what each one does
- How the CPU (Central Processing Unit) processes instructions
- The difference between RAM and long-term storage
- How components communicate through a motherboard and buses
- Why clock speed and cores matter for performance

---

## Explanation

Think of a computer like a busy restaurant kitchen. The **CPU** is the head chef — fast, precise, and capable of executing complex instructions, but only one or a few tasks at a time. The **RAM** is the prep counter right in front of the chef — everything actively being cooked sits there within easy reach. The **hard drive or SSD** is the walk-in refrigerator in the back — it holds far more food, but it takes longer to retrieve anything from it. The **motherboard** is the kitchen floor and plumbing that connects everything together, allowing the chef, prep counter, and refrigerator to work in coordination.

The CPU is the true brain of the computer. It continuously runs a cycle called **fetch, decode, execute**: it fetches the next instruction from memory, decodes what that instruction means, and then executes it. Modern CPUs can do this billions of times per second, which is measured in **gigahertz (GHz)**. A 3.5 GHz CPU completes 3.5 billion of these cycles every second.

RAM (Random Access Memory) is fast, temporary storage. When you open a program, the operating system loads it from the hard drive into RAM so the CPU can access it quickly. When you shut down your computer, everything in RAM is erased — it needs power to hold data. Your hard drive or SSD stores data permanently. SSDs (Solid State Drives) use flash memory and are dramatically faster than older spinning HDDs (Hard Disk Drives), but both are much slower than RAM.

The **GPU** (Graphics Processing Unit) is a specialized processor designed for parallel work — originally for rendering images, now also used for machine learning and simulations. The **power supply unit (PSU)** converts wall electricity into the voltages the components need. Every component connects through the **motherboard**, which contains pathways called **buses** that carry data between parts.

---

## Key Concepts

### Major Hardware Components

| Component | Role | Speed |
|-----------|------|-------|
| CPU | Executes instructions | Fastest (GHz) |
| RAM | Temporary working memory | Very Fast |
| SSD | Permanent storage (flash) | Fast |
| HDD | Permanent storage (spinning disk) | Slow |
| GPU | Parallel processing / graphics | Fast for parallel tasks |
| Motherboard | Connects all components | — |
| PSU | Provides power | — |

### The CPU Fetch-Decode-Execute Cycle

```
1. FETCH   → CPU reads the next instruction from RAM
2. DECODE  → CPU figures out what the instruction means
3. EXECUTE → CPU carries out the instruction
4. Repeat  → billions of times per second
```

### Clock Speed vs. Cores

```
Clock Speed (GHz) = how fast one core runs per second
Cores             = how many independent CPUs are on the chip

A 4-core 3.0 GHz CPU can handle 4 instructions simultaneously,
each at 3 billion cycles per second.
```

### Cache Memory

The CPU has small, ultra-fast memory banks built directly onto the chip called **cache** (L1, L2, L3). The CPU checks cache before going to RAM:

```
L1 Cache → Smallest, fastest  (~32–64 KB, per core)
L2 Cache → Larger, slightly slower (~256 KB – 1 MB, per core)
L3 Cache → Largest cache, shared (~4–64 MB, shared across cores)
RAM      → Much larger, slower access (~8–64 GB typical)
```

### RAM vs. Storage at a Glance

```
RAM:
  - Volatile (loses data on power off)
  - Typically 8 GB – 64 GB
  - Access time: nanoseconds

SSD:
  - Non-volatile (data persists)
  - Typically 256 GB – 4 TB
  - Access time: microseconds

HDD:
  - Non-volatile (data persists)
  - Typically 500 GB – 20 TB
  - Access time: milliseconds
```

---

## Try It

### Exercise 1 — Identify Your Hardware

Open a terminal and run the following commands to inspect your own machine's specs:

**On Windows (PowerShell):**
```powershell
# CPU information
Get-WmiObject -Class Win32_Processor | Select-Object Name, NumberOfCores, MaxClockSpeed

# RAM information
Get-WmiObject -Class Win32_ComputerSystem | Select-Object TotalPhysicalMemory

# Disk information
Get-WmiObject -Class Win32_DiskDrive | Select-Object Model, Size
```

**On macOS:**
```bash
# CPU and RAM
sysctl -n machdep.cpu.brand_string
sysctl -n hw.memsize

# Disk
diskutil list
```

**On Linux:**
```bash
# CPU info
lscpu

# RAM info
free -h

# Disk info
lsblk
```

Look at the output. How many cores does your CPU have? How much RAM? What kind of storage?

---

### Exercise 2 — RAM in Action

Watch RAM usage change as you open programs:

1. Open your system's task manager or activity monitor:
   - **Windows:** Press `Ctrl + Shift + Esc`
   - **macOS:** Open `Activity Monitor` from Applications > Utilities
   - **Linux:** Run `htop` in the terminal (install with `sudo apt install htop` if needed)

2. Note the current RAM usage percentage.
3. Open a web browser and load 5–10 tabs.
4. Watch the RAM usage climb.
5. Close all the browser tabs and observe RAM decrease.

This demonstrates that RAM is your computer's active workspace — more open programs = more RAM consumed.

---

### Exercise 3 — Speed Comparison Thought Experiment

Consider the following access times and answer the questions below:

```
L1 Cache:  ~1 nanosecond
RAM:        ~100 nanoseconds
SSD:        ~100 microseconds (100,000 ns)
HDD:        ~10 milliseconds  (10,000,000 ns)
```

Questions to think about:
1. If the CPU can access L1 cache in 1 ns, how many times slower is RAM?
2. How many times slower is an HDD compared to an SSD?
3. Why does it matter where the operating system stores frequently used data?

*(Answers: RAM is ~100x slower than L1. HDD is ~100x slower than SSD. The OS uses caching to keep hot data closer to the CPU.)*

---

## Summary

A computer is a coordinated system of hardware components: the CPU executes billions of instructions per second, RAM provides fast temporary storage for active tasks, and drives provide slower but permanent storage. Understanding these components and their speed tradeoffs helps you write better software — code that minimizes slow disk access and works efficiently within available memory will always outperform code that doesn't.
