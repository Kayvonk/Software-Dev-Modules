# Operating Systems

## What You'll Learn

- What an operating system is and why it exists
- How the OS manages hardware resources on your behalf
- The difference between the kernel, user space, and processes
- What a file system is and how the OS organizes storage
- How Windows, macOS, and Linux compare as developer environments

---

## Explanation

Imagine you walk into a library to read a book. You don't need to know where every book is stored, how the shelving system works, or how the lighting circuits are wired. A librarian handles all of that so you can just ask for what you need. An **operating system (OS)** is the librarian of your computer — it sits between your software and the hardware, managing resources so that programs don't have to deal with the messy details of talking directly to hardware.

Without an OS, every program would need to contain its own code for drawing pixels to the screen, reading from the keyboard, writing files to disk, and sharing the CPU with other programs. That would be chaos. Instead, the OS provides a stable set of services — called **system calls** — that programs can use. When your Python script opens a file, Python asks the OS to do it. The OS finds the file on disk, loads it into memory, and hands it back. Your code never needs to know what brand of hard drive is installed.

The innermost part of the OS is the **kernel**. It runs with full access to hardware and is responsible for the most critical tasks: scheduling which programs run on the CPU and when, managing RAM so programs don't step on each other's memory, and handling input/output from devices. Everything else — the desktop, apps, terminals — runs in **user space**, a protected zone where programs have limited privileges. This separation is a core security feature: a misbehaving app in user space can't corrupt the kernel or access another program's memory.

The OS also provides a **file system**: a structured way to organize data on storage devices. Rather than thinking about raw blocks on a disk, you work with files and folders. Different OSes use different file system formats — Windows uses NTFS, macOS uses APFS, and Linux commonly uses ext4. As a developer, you'll interact with the file system constantly: reading configs, writing logs, compiling source code into executables, and managing dependencies.

---

## Key Concepts

### What the OS Manages

```
CPU Scheduling    → Decides which process runs and for how long
Memory Management → Allocates and protects RAM for each process
File System       → Organizes files and folders on storage
Device Drivers    → Translates OS commands to hardware signals
Networking        → Manages network interfaces and protocols
Security          → Enforces permissions, users, and access control
```

### Kernel vs. User Space

```
┌─────────────────────────────────────────┐
│            USER SPACE                   │
│  ┌──────────┐ ┌──────────┐ ┌─────────┐ │
│  │ Browser  │ │  Editor  │ │ Python  │ │
│  └──────────┘ └──────────┘ └─────────┘ │
│         ↑ system calls ↑               │
├─────────────────────────────────────────┤
│            KERNEL                       │
│  Process Scheduler | Memory Manager     │
│  File System | Network Stack | Drivers  │
├─────────────────────────────────────────┤
│            HARDWARE                     │
│  CPU | RAM | Disk | NIC | GPU          │
└─────────────────────────────────────────┘
```

### Processes and Threads

```
Process:
  - An instance of a running program
  - Has its own isolated memory space
  - Can contain one or more threads

Thread:
  - A unit of execution within a process
  - Shares memory with other threads in the same process
  - Enables concurrent work within a program

Example: A web browser is one process with many threads:
  - One thread renders the page
  - Another thread downloads resources
  - Another handles user input
```

### File System Hierarchy

**Linux/macOS (Unix-style):**
```
/                    ← root of everything
├── home/            ← user home directories
│   └── alice/       ← your files live here
├── etc/             ← configuration files
├── usr/             ← user programs and libraries
│   ├── bin/         ← executables (ls, python, git...)
│   └── lib/         ← shared libraries
├── var/             ← variable data (logs, caches)
├── tmp/             ← temporary files (wiped on reboot)
└── dev/             ← device files (hardware as files)
```

**Windows:**
```
C:\                  ← primary drive root
├── Users\           ← user home directories
│   └── Alice\
├── Windows\         ← OS files
├── Program Files\   ← 64-bit installed apps
└── Program Files (x86)\ ← 32-bit installed apps
```

### OS Comparison for Developers

| Feature | Windows | macOS | Linux |
|---------|---------|-------|-------|
| Shell | PowerShell / WSL | zsh (bash) | bash / zsh |
| Package Manager | winget / choco | Homebrew | apt / dnf / pacman |
| File System | NTFS | APFS | ext4 |
| Common Use | Desktop/Enterprise | Dev/Design | Servers/Dev |
| Open Source | No | Partial | Yes |
| POSIX Compliant | Via WSL | Yes | Yes |

### Processes in Action

```bash
# List running processes (Linux/macOS)
ps aux

# Or interactively
top
htop

# On Windows (PowerShell)
Get-Process

# Kill a process by ID
kill 1234          # Linux/macOS
Stop-Process 1234  # Windows PowerShell
```

---

## Try It

### Exercise 1 — Explore Running Processes

Open your terminal and list what's currently running on your machine:

**Linux/macOS:**
```bash
# Show all processes with CPU and memory usage
ps aux --sort=-%cpu | head -20

# Or use top (press 'q' to quit)
top
```

**Windows (PowerShell):**
```powershell
# Show top processes by CPU
Get-Process | Sort-Object CPU -Descending | Select-Object -First 15 | Format-Table Name, Id, CPU, WorkingSet
```

Observe:
- How many processes are running right now, even though you're not doing anything?
- Which process is using the most RAM?
- What is the PID (Process ID) of your terminal?

---

### Exercise 2 — Inspect the File System Hierarchy

Navigate through your system's directory structure:

**Linux/macOS:**
```bash
# See what's at the root
ls /

# Explore the bin directory (where programs live)
ls /usr/bin | head -30

# Find out where Python is installed
which python3

# Check how much disk space you have
df -h
```

**Windows (PowerShell):**
```powershell
# See what's at the root
ls C:\

# Find where Python is installed
where.exe python

# Check disk space
Get-PSDrive C
```

---

### Exercise 3 — System Call Tracing (Linux/macOS)

On Linux or macOS, you can watch what system calls a program makes. This reveals how programs talk to the OS:

```bash
# On macOS: use dtruss (requires sudo)
# On Linux: use strace
sudo strace -e trace=openat,read,write echo "hello"
```

You'll see lines like:
```
openat(AT_FDCWD, "/etc/ld.so.cache", O_RDONLY|O_CLOEXEC) = 3
read(3, "\177ELF\2\1\1...", 832) = 832
write(1, "hello\n", 6) = 6
```

Each line is the program asking the OS to do something: open a file, read data, or write output. Even a simple `echo` command makes dozens of system calls.

---

## Summary

The operating system is the essential intermediary between your software and the physical hardware. It manages the CPU, memory, storage, and devices through its kernel, while exposing clean interfaces — system calls and file systems — that let developers write portable, reliable programs without worrying about hardware details. Whether you use Windows, macOS, or Linux, understanding how the OS manages processes and files will make you a significantly more effective developer.
