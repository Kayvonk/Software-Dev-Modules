# What Is Electron?

## What You'll Learn
- How Electron bundles Chromium and Node.js into a desktop app
- The process model: main process, renderer process, and preload scripts
- Why major companies chose Electron — and its trade-offs
- Electron vs Tauri (the new Rust-based alternative)
- The contextBridge security model
- Supported platforms and what "write once, run everywhere" means

## Explanation

### Electron = Chromium + Node.js

Electron is an open-source framework developed by GitHub (now Microsoft) that lets you build desktop applications using web technologies — HTML, CSS, and JavaScript/TypeScript. It does this by bundling two things into a single executable:

1. **Chromium** — the open-source browser engine behind Google Chrome. It renders your UI.
2. **Node.js** — the JavaScript runtime that gives you access to the operating system (file system, networking, native OS APIs).

Without Electron, web code runs in a sandboxed browser with no access to the file system or OS. Electron breaks that sandbox in a controlled way, giving your app the full power of Node.js while still using web technologies for the UI.

### The Process Model

Electron applications run in multiple processes — this is fundamental to understanding how Electron works.

```
┌─────────────────────────────────────────────────────────┐
│                    Electron App                          │
│                                                         │
│  ┌──────────────────────────────────┐                   │
│  │         Main Process             │                   │
│  │  (Node.js — full OS access)      │                   │
│  │                                  │                   │
│  │  • Creates BrowserWindows        │                   │
│  │  • Manages app lifecycle         │                   │
│  │  • Reads/writes files            │                   │
│  │  • Talks to native OS APIs       │                   │
│  │  • Manages menus, trays, dialogs │                   │
│  └──────────────┬───────────────────┘                   │
│                 │  IPC (Inter-Process Communication)     │
│                 │  ipcMain / ipcRenderer                  │
│  ┌──────────────▼───────────────────┐                   │
│  │   Preload Script (bridge)        │                   │
│  │  • Runs in renderer context      │                   │
│  │  • Has limited Node.js access    │                   │
│  │  • Exposes safe APIs via         │                   │
│  │    contextBridge.exposeInMain... │                   │
│  └──────────────┬───────────────────┘                   │
│                 │                                        │
│  ┌──────────────▼───────────────────┐                   │
│  │      Renderer Process            │                   │
│  │  (Chromium — web context)        │                   │
│  │                                  │                   │
│  │  • Renders HTML/CSS/JS           │                   │
│  │  • NO direct Node.js access      │                   │
│  │  • Calls window.electronAPI.*    │                   │
│  │    (exposed by preload)          │                   │
│  └──────────────────────────────────┘                   │
└─────────────────────────────────────────────────────────┘
```

**Main Process:**
- One per application — runs `main.js` (your entry point)
- Full Node.js access — file system, network, OS APIs
- Creates and manages `BrowserWindow` instances (each window is a renderer)
- Handles application lifecycle events (ready, quit, window-close)
- Manages native OS features: menus, system tray, dialogs, notifications

**Renderer Process:**
- One per window — runs the web page (HTML + CSS + JS)
- Runs inside Chromium's sandbox — no direct file system or OS access
- This is where your React/Vue/Svelte app lives
- Communicates with the main process via IPC

**Preload Script:**
- Runs before the web page loads, in the renderer process context
- Has access to both the DOM (renderer world) and limited Node.js APIs
- The ONLY safe bridge between the renderer and the main process
- Uses `contextBridge` to expose specific APIs to the renderer

### Why contextBridge Exists

Early Electron apps set `nodeIntegration: true`, which gave the renderer process full access to Node.js. This was a massive security risk: if any website or content your app loaded had an XSS vulnerability, an attacker could execute arbitrary code on the user's machine with full Node.js capabilities.

The solution is `contextIsolation: true` (now the default) and the `contextBridge`:

```typescript
// preload.ts — the only file that bridges renderer and main
import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("electronAPI", {
  // Expose ONLY the specific functions the renderer needs
  readFile: (path: string) => ipcRenderer.invoke("read-file", path),
  saveFile: (path: string, content: string) => ipcRenderer.invoke("save-file", path, content),
});

// The renderer now has: window.electronAPI.readFile(...)
// It does NOT have: require, fs, child_process, etc.
```

The contextBridge creates a one-way, controlled interface. Even if an attacker injects malicious JavaScript into the renderer, they can only call the specific functions you've exposed — not arbitrary Node.js code.

### Why Major Companies Chose Electron

**VS Code (Microsoft):**
- ~1.6 million lines of TypeScript, thousands of extensions
- The renderer's web technology allows rich, complex UIs that would be painful in native UI frameworks
- The same codebase runs on Windows, macOS, and Linux

**Discord:**
- Needed native OS integrations (system tray, notifications, overlays, push-to-talk via global hotkeys)
- Wanted to share code between their web app and desktop app
- Could ship updates without going through app store review

**Slack:**
- Similar reasoning to Discord — shared web codebase, native integrations
- Rich text editing, emoji, reactions — all easier with web technology

**Figma (desktop app):**
- Complex WebGL rendering was already running in the browser
- Electron let them add file system access and native menus

### Memory Usage Trade-offs

The honest reality: Electron apps are memory-hungry. Each Electron app ships its own copy of Chromium (~100MB) and Node.js. Running Discord, Slack, and VS Code simultaneously can use gigabytes of RAM.

**Why developers accept this:**
- Development speed is far faster with web technologies
- Cross-platform from one codebase reduces maintenance cost significantly
- Chromium's V8 engine is extremely fast at JavaScript execution
- For many apps, the memory cost is worth the development benefits

### Electron vs Tauri

**Tauri** is a newer (2022+) alternative built in Rust that uses the *operating system's native web renderer* instead of bundling Chromium:

| | Electron | Tauri |
|---|---|---|
| Language | JavaScript/TypeScript | Rust (backend) + JS/TS (frontend) |
| Web renderer | Bundled Chromium | OS native (WebKit/WebView2/WebKitGTK) |
| Bundle size | ~100–200MB | ~3–10MB |
| Memory | High (bundled Chromium) | Low (shared OS renderer) |
| Performance | Good | Excellent |
| Learning curve | Moderate (all JS/TS) | High (requires Rust for backend) |
| Ecosystem maturity | Mature (~10 years) | Growing (2022+) |
| Security model | contextBridge | allowlist-based permissions |

**When to use Tauri:** You need small bundle sizes and low memory, and you (or your team) know Rust.

**When to use Electron:** You want to stay in JavaScript/TypeScript, need a mature ecosystem, and can live with the memory cost. Most professional teams choose Electron for these reasons.

### Supported Platforms

From a single codebase, Electron builds:
- **Windows**: `.exe` installer, NSIS or Squirrel installers
- **macOS**: `.dmg`, `.pkg`, Mac App Store
- **Linux**: `.AppImage`, `.deb`, `.rpm`, Snap

Platform-specific behavior (dark mode, window chrome, file paths, menus) requires some platform-conditional code, but the vast majority of code is shared.

## Key Concepts

- **Main process**: the Node.js entry point — has full OS access, creates windows
- **Renderer process**: runs the web page — sandboxed, no direct OS access
- **Preload script**: the secure bridge — limited Node.js access, exposes APIs via contextBridge
- **contextBridge**: controlled exposure of main process functions to the renderer
- **IPC**: how renderer and main communicate — `ipcRenderer.invoke` / `ipcMain.handle`
- **contextIsolation**: security setting — keeps renderer JS and Node.js in separate worlds

## Try It

Look at the VS Code repository on GitHub (it is entirely open source):
- `src/main.js` — the main process entry point
- `src/vs/workbench/` — the renderer process (the editor UI)
- Find where they set up their IPC channels

## Summary

Electron packages Chromium and Node.js into a single desktop executable, letting web developers build native desktop apps. The process model separates concerns: the main process has full OS access, the renderer process is sandboxed like a browser, and the preload script is the secure bridge between them. contextBridge is the security mechanism — it limits what the renderer can do, preventing XSS attacks from becoming full OS compromises. Major companies (VS Code, Discord, Slack) chose Electron for cross-platform reach and development speed, accepting the memory cost as a worthwhile trade-off.
